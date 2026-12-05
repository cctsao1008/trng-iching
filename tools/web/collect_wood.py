"""Collect one designated TWSE OpenAPI snapshot into the Pages data archive.

Run from repository root: python -m tools.web.collect_wood
Normal TLS certificate and hostname verification via system curl; no redirects,
credentials, retries, TAIFEX, QRNG or fabricated historical retrieval times.
The workflow alone decides whether to commit/publish the resulting file.
"""
import hashlib
import json
import subprocess
import tempfile
from datetime import timedelta
from pathlib import Path

from trng_iching.observations import wood_daily as wood
from trng_iching.transport import _decode_response, iso, utcnow

ROOT = Path(__file__).resolve().parents[2]
ARCHIVE = ROOT / "data" / "twse_mfi94u_snapshots.json"
SOURCE_MAX = 65536
MAX_SNAPSHOTS = 128


def empty_archive():
    return dict(schema=wood.ARCHIVE_SCHEMA, dataset=11871,
                source_endpoint=wood.SOURCE_URL, snapshots=[])


def append_snapshot(doc, raw, requested, received):
    """Pure merge; preserve original UTF-8 bytes and actual collection time."""
    if not requested <= received:
        raise ValueError("TWSE collection clock moved backwards")
    wood.parse_rows(raw)  # validates the body; raises before any merge
    sha = hashlib.sha256(raw).hexdigest()
    snapshot = dict(requested_at_utc=iso(requested), retrieved_at_utc=iso(received),
                    sha256=sha, body_utf8=raw.decode("utf-8"))
    previous = wood.validate_archive(doc, received)
    snapshots = [s for s, _, _, end in previous
                 if end >= received - timedelta(days=wood.RETENTION_DAYS)]
    if not snapshots or snapshots[-1]["sha256"] != sha:
        snapshots.append(snapshot)
    result = dict(empty_archive(), snapshots=snapshots[-MAX_SNAPSHOTS:])
    # Reject invalid source dates/chronology before writing any new archive.
    wood.validate_archive(result, received)
    # Reject future dates even for an identical body that was not appended.
    wood.validate_archive(dict(empty_archive(), snapshots=[snapshot]), received)
    return result


def fetch():
    # curl verifies the certificate chain and hostname using the system CA store.
    # No -k / --insecure or redirect-following option. --disable ignores curlrc.
    with tempfile.TemporaryDirectory(prefix="wood-twse-") as tmp:
        path = Path(tmp) / "source.json"
        requested = utcnow()
        result = subprocess.run(
            ["curl", "--disable", "--silent", "--show-error", "--fail",
             "--proto", "=https", "--max-redirs", "0", "--max-time", "30",
             "--max-filesize", str(SOURCE_MAX),
             "--header", "Accept: application/json",
             "--header", "Cache-Control: no-cache",
             "--output", str(path), "--write-out",
             "%{http_code}\n%{url_effective}\n%{content_type}",
             wood.SOURCE_URL],
            check=True, capture_output=True, text=True, timeout=40)
        received = utcnow()
        status, url, content_type = result.stdout.split("\n", 2)
        with path.open("rb") as handle:
            body = handle.read(SOURCE_MAX + 1)
    _decode_response(wood.SOURCE_URL,
                     dict(status=int(status), url=url, content_type=content_type),
                     body, max_bytes=SOURCE_MAX)
    return body, requested, received


def main():
    raw, requested, received = fetch()
    old_bytes = ARCHIVE.read_bytes() if ARCHIVE.exists() else None
    if old_bytes is not None and len(old_bytes) > wood.MAX_BYTES:
        raise ValueError("existing Wood archive too large")
    doc = json.loads(old_bytes) if old_bytes is not None else empty_archive()
    merged = append_snapshot(doc, raw, requested, received)
    payload = (json.dumps(merged, ensure_ascii=False, indent=2,
                          allow_nan=False) + "\n").encode("utf-8")
    if len(payload) > wood.MAX_BYTES:
        raise ValueError("Wood archive too large")
    if payload != old_bytes:
        # Never truncate an existing valid archive if collection/validation fails.
        with tempfile.NamedTemporaryFile(dir=ARCHIVE.parent, delete=False) as handle:
            tmp = Path(handle.name)
            handle.write(payload)
        try:
            tmp.replace(ARCHIVE)
        finally:
            tmp.unlink(missing_ok=True)
    print("TWSE source rows:", len(wood.parse_rows(raw)),
          "retained snapshots:", len(merged["snapshots"]),
          "retrieved UTC:", iso(received), "changed:", payload != old_bytes)


if __name__ == "__main__":
    main()
