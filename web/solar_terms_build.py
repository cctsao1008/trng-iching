#!/usr/bin/env python3
"""Build web/solar_terms.json from the native pinned astronomy path (#27).

Claude, 2026-12-04. Run from the repository root:

    python3 web/solar_terms_build.py            # build, then verify
    python3 web/solar_terms_build.py --verify   # verify an existing table only

The Web App needs only the solar-term state at a casting instant: the current
solar term and the solar year/month used by the four pillars (and therefore
Najia month break). Those change only when the Sun's apparent ecliptic
longitude crosses a multiple of 15 degrees. This script finds every such
crossing from 1900-01-01 to 2101-01-01 UTC, to 1 ms, by evaluating the same
Skyfield calls as astronomy.PinnedEphemeris.snapshot with the same pinned
DE440s kernel and builtin timescale. No new astronomical model is introduced.

Two crossing instants are recorded per boundary, because the native code uses
two criteria:
  * term:   int((sun % 360) // 15) % 24       -> snapshot current_solar_term
  * pillar: int(round(sun % 360, 9) // 15) % 24 -> rounded longitude passed to
            lunisolar.calculate_four_pillars (year: Li Chun at 315 deg; month:
            the twelve Jie every 30 deg from 315 deg)
The rounded criterion can cross up to ~0.05 ms earlier, so the two instants
are usually equal at 1 ms resolution; the difference is stored explicitly.

Verification compares the table lookup with the native snapshot and
calculate_four_pillars at every boundary (m-1, m for both criteria) and at
seeded random instants. It is a build check, not a test suite.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from trng_iching.astronomy import PinnedEphemeris  # noqa: E402
from trng_iching.lunisolar import calculate_four_pillars  # noqa: E402

OUT = ROOT / "web" / "solar_terms.json"
KERNEL = ROOT / "data" / "de440s.bsp"
EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)
START = datetime(1900, 1, 1, tzinfo=timezone.utc)
END = datetime(2101, 1, 1, tzinfo=timezone.utc)
STEP_MS = 6 * 3600 * 1000  # the Sun moves about 0.25 deg per step; terms are 15 deg apart


def ms_of(value: datetime) -> int:
    delta = value - EPOCH
    return (delta.days * 86400 + delta.seconds) * 1000 + delta.microseconds // 1000


def instant(ms: int) -> datetime:
    return EPOCH + timedelta(milliseconds=ms)


class Sun:
    """Scalar Sun longitude using exactly the snapshot's Skyfield calls."""

    def __init__(self, session: PinnedEphemeris):
        from skyfield.framelib import ecliptic_frame
        self.session = session
        self.frame = ecliptic_frame
        self.earth = session.kernel["earth"]
        self.sun = session.kernel["sun"]

    def __call__(self, ms: int) -> float:
        t = self.session.ts.from_datetime(instant(ms))
        _, angle, _ = self.earth.at(t).observe(self.sun).apparent().frame_latlon(self.frame)
        return float(angle.degrees) % 360.0


def term_bucket(lon: float) -> int:
    return int(lon // 15.0) % 24


def pillar_bucket(lon: float) -> int:
    return int(round(lon, 9) // 15.0) % 24


def first_true(lo: int, hi: int, predicate) -> int:
    """Smallest m in (lo, hi] with predicate(m); predicate(lo) False, predicate(hi) True."""
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if predicate(mid):
            hi = mid
        else:
            lo = mid
    return hi


def build(session: PinnedEphemeris) -> dict:
    sun = Sun(session)
    start_ms, end_ms = ms_of(START), ms_of(END)
    boundaries = []
    prev_ms, prev_lon = start_ms, sun(start_ms)
    initial_term, initial_pillar = term_bucket(prev_lon), pillar_bucket(prev_lon)
    current = initial_term
    ms = start_ms
    while ms < end_ms:
        ms = min(ms + STEP_MS, end_ms)
        lon = sun(ms)
        new = term_bucket(lon)
        if new != current:
            if new != (current + 1) % 24:
                raise RuntimeError(f"skipped a term near {instant(ms).isoformat()}")
            old = current
            m_term = first_true(prev_ms, ms, lambda m: term_bucket(sun(m)) != old)
            # The rounded criterion crosses at or before the unrounded one.
            lo = m_term - 1
            while pillar_bucket(sun(lo)) != old:
                lo -= 1
            m_pillar = first_true(lo, m_term, lambda m: pillar_bucket(sun(m)) != old)
            if pillar_bucket(sun(m_pillar)) != new:
                raise RuntimeError("pillar crossing mismatch")
            boundaries.append([m_term, new, m_term - m_pillar])
            current = new
        prev_ms, prev_lon = ms, lon
    if pillar_bucket(sun(start_ms)) != initial_pillar:
        raise RuntimeError("initial state")
    return {
        "schema": "trng-iching-web-solar-terms-v1",
        "description": (
            "Solar-term crossings of the Sun's geocentric apparent ecliptic longitude "
            "(multiples of 15 deg), computed with the native pinned DE440s/Skyfield path. "
            "Each boundary is [first_ms_term, new_index, first_ms_term - first_ms_pillar]; "
            "times are Unix epoch milliseconds UTC."),
        "generator": "web/solar_terms_build.py",
        "source_commit": subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT,
                                        capture_output=True, text=True).stdout.strip() or None,
        "ephemeris_sha256": session.digest,
        "skyfield_version": session.skyfield_version,
        "timescale": "Skyfield builtin=True",
        "criteria": {
            "term": "int((sun % 360) // 15) % 24 (snapshot current_solar_term.index)",
            "pillar": "int(round(sun % 360, 9) // 15) % 24 (rounded longitude used by calculate_four_pillars)",
        },
        "range_utc": [START.isoformat().replace("+00:00", "Z"), END.isoformat().replace("+00:00", "Z")],
        "initial": {"term_index": initial_term, "pillar_bucket": initial_pillar},
        "boundaries": boundaries,
    }


def lookup(table: dict, ms: int) -> tuple[int, int] | None:
    """Python mirror of the Web lookup: (term_index, pillar_bucket) at ms."""
    lo_ms = ms_of(datetime.fromisoformat(table["range_utc"][0].replace("Z", "+00:00")))
    hi_ms = ms_of(datetime.fromisoformat(table["range_utc"][1].replace("Z", "+00:00")))
    if not lo_ms <= ms < hi_ms:
        return None
    b = table["boundaries"]
    lo, hi = 0, len(b)
    while lo < hi:
        mid = (lo + hi) // 2
        if b[mid][0] <= ms:
            lo = mid + 1
        else:
            hi = mid
    i = lo - 1
    term = b[i][1] if i >= 0 else table["initial"]["term_index"]
    pillar = b[i][1] if i >= 0 else table["initial"]["pillar_bucket"]
    if i + 1 < len(b) and b[i + 1][0] - b[i + 1][2] <= ms:
        pillar = b[i + 1][1]
    return term, pillar


def pillars_from_bucket(ms: int, bucket: int) -> tuple[str, str]:
    """Year/month pillars from the rounded 15-degree bucket (mirrors lunisolar)."""
    stems, branches = "甲乙丙丁戊己庚辛壬癸", "子丑寅卯辰巳午未申酉戌亥"
    local = instant(ms).astimezone(timezone(timedelta(hours=8)))
    before = local.month == 1 or (local.month == 2 and bucket < 21)
    year_index = (local.year - int(before) - 1984) % 60
    jie = ((bucket - 21) % 24) // 2
    month = stems[(2 * (year_index % 10 % 5) + 2 + jie) % 10] + branches[(2 + jie) % 12]
    return stems[year_index % 10] + branches[year_index % 12], month


def verify(session: PinnedEphemeris, table: dict, samples: int) -> dict:
    if table["ephemeris_sha256"] != session.digest or table["skyfield_version"] != session.skyfield_version:
        raise RuntimeError("table provenance does not match the pinned session")
    points = []
    for m, _, d in table["boundaries"]:
        points += [m - 1, m, m - d - 1, m - d]
    rng = random.Random(20261204)
    lo, hi = ms_of(START), ms_of(END) - 1
    points += [rng.randint(lo, hi) for _ in range(samples)]
    points = sorted(set(points))
    mismatches = []
    skipped_360 = 0
    for ms in points:
        snap = session.snapshot(instant(ms))
        native_term = snap["current_solar_term"]["index"]
        lon = snap["sun_apparent_ecliptic_longitude_degrees"]
        got = lookup(table, ms)
        try:
            native = calculate_four_pillars(cast_time_utc=instant(ms), sun_longitude_degrees=lon)
        except ValueError:
            skipped_360 += 1  # pre-existing native edge: rounded longitude == 360.0
            continue
        mine = pillars_from_bucket(ms, got[1])
        if got[0] != native_term or mine != (native["year"], native["month"]):
            mismatches.append((ms, got, native_term, mine, native["year"], native["month"]))
    return {"points": len(points), "boundaries": len(table["boundaries"]),
            "mismatches": mismatches[:10], "mismatch_count": len(mismatches),
            "native_360_edge_skipped": skipped_360}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--verify", action="store_true", help="verify the existing table only")
    parser.add_argument("--samples", type=int, default=20000)
    args = parser.parse_args()
    with PinnedEphemeris(KERNEL) as session:
        if not args.verify:
            table = build(session)
            text = json.dumps(table, ensure_ascii=False, separators=(",", ":")) + "\n"
            # Write canonical UTF-8 bytes, independent of platform newline translation.
            OUT.write_bytes(text.encode("utf-8"))
        table = json.loads(OUT.read_text(encoding="utf-8"))
        report = verify(session, table, args.samples)
    digest = hashlib.sha256(OUT.read_bytes()).hexdigest()
    print(json.dumps({"table": str(OUT.relative_to(ROOT)), "sha256": digest,
                      "bytes": OUT.stat().st_size, **report}, ensure_ascii=False, indent=1))
    return 0 if report["mismatch_count"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
