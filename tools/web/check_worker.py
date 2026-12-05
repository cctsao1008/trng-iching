"""Offline check of the Python embedded in web/astronomy-worker.js (#27).

Run from the repository root:  python -m tools.web.check_worker

Pyodide is not needed. The script:
1. runs pyflakes on the concatenated embedded Python, when pyflakes is installed,
   and fails on undefined names;
2. executes that Python natively, against a temporary copy of the project modules
   and the pinned DE440s kernel;
3. checks that every Python entry point the Worker's JavaScript calls exists;
4. plans all six Myriad channels and computes the snapshot and the modeled Earth
   channel;
5. feeds both research channels an invalid body, so that each must reach its own
   parser instead of failing on a missing helper;
6. runs the Heaven and Earth Worker path on synthetic, test-only provider bodies
   (NOAA JSON and synthetic TWSE snapshots; Earth from the real kernel):
   native preflight, assembly and canonical record projection, which runs
   validate_heaven_earth_record, then Human View. Also checks that a pending Wood
   source leaves the cast unresolved, and that tampered evidence is rejected.

No network requests. A temporary directory is created and removed.
"""
import base64
from datetime import datetime, timedelta, timezone
import importlib.util
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WORKER = ROOT / "web" / "astronomy-worker.js"
STAMP = "2026-12-05T11:40:00.000Z"


def python_blocks(js):
    return [b.replace("\\\\", "\\") for b in re.findall(r"runPythonAsync\(`(.*?)`\)", js, re.S)]


HE_ANCHOR = "2026-12-03T03:00:00.000Z"  # Thursday 11:00 Asia/Taipei


def _meta(url, content_type="application/json"):
    now = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    return dict(status=200, url=url, content_type=content_type, http_date=None, last_modified=None,
                requested_at=now, received_at=now, elapsed_seconds=0.1)


def _noaa_bodies(anchor):
    """Test-only NOAA documents with exact native grids and clean QC."""
    end = anchor.replace(second=0, microsecond=0) - timedelta(minutes=2)
    minutes = [end - timedelta(minutes=m) for m in range(120, -1, -1)]
    label = lambda t: t.strftime("%Y-%m-%dT%H:%M:%S")
    metal = [dict(time_tag=label(t), source="SOLAR1", active=True, bt=round(5 + i * 0.01, 2),
                  overall_quality=0, max_telemetry_flag=0, max_data_flag=0) for i, t in enumerate(minutes)]
    flags = dict.fromkeys(("overall_quality", "max_convergence_flag", "max_data_flag", "max_error_count_flag",
                           "max_processing_flag", "max_range_flag", "max_sample_count_flag", "max_telemetry_flag"), 0)
    fire = [dict(time_tag=label(t), source="SOLAR1", active=True, proton_density=round(4 - i * 0.005, 3),
                 proton_temperature=100000 + i * 37, **flags) for i, t in enumerate(minutes)]
    six = [t for t in minutes if t.minute % 6 == 0]
    water = dict(metadata=dict(id="9414290", name="San Francisco"),
                 data=[dict(t=t.strftime("%Y-%m-%d %H:%M"), v=f"{1.5 + 0.013 * i:.3f}", s="0.004", f="0,0,0,0", q="p")
                       for i, t in enumerate(six)])
    return {"metal": metal, "fire": fire, "water": water}


def _wood_record(ns, anchor):
    """Test-only TWSE archive, including a previous-month close."""
    import hashlib
    from trng_iching.observations import wood_daily as market
    schedule = market.schedule(anchor)
    snapshots = []
    for month in sorted({s["day"][:7] for s in schedule}):
        selected = [(i, s) for i, s in enumerate(schedule) if s["day"][:7] == month]
        body = json.dumps([dict(Date=s["day"].replace("-", ""),
                                TAIEXTotalReturnIndex=str(40000 + 37 * i))
                           for i, s in selected], ensure_ascii=False)
        received = ns["parse_iso"](selected[-1][1]["time"]) + timedelta(hours=1)
        snapshots.append(dict(requested_at_utc=(received-timedelta(seconds=1)).isoformat(),
                              retrieved_at_utc=received.isoformat(),
                              sha256=hashlib.sha256(body.encode()).hexdigest(), body_utf8=body))
    archive = dict(schema=market.ARCHIVE_SCHEMA, dataset=11871, source_endpoint=market.SOURCE_URL,
                   snapshots=snapshots)
    meta = _meta(market.ARCHIVE_URL)
    def normalize(doc):
        body = json.dumps(doc, ensure_ascii=False).encode()
        return json.loads(ns["web_he_wood_json"](HE_ANCHOR, json.dumps(meta),
                                                base64.b64encode(body).decode()))
    from tools.web.collect_wood import append_snapshot, empty_archive
    merged = empty_archive()
    for snap in snapshots:
        merged = append_snapshot(merged, snap["body_utf8"].encode("utf-8"),
                                 ns["parse_iso"](snap["requested_at_utc"]),
                                 ns["parse_iso"](snap["retrieved_at_utc"]))
    if merged != archive:
        raise ValueError("collector/archive parity mismatch")
    last = snapshots[-1]
    repeated = append_snapshot(merged, last["body_utf8"].encode("utf-8"),
                               ns["parse_iso"](last["requested_at_utc"]) + timedelta(minutes=1),
                               ns["parse_iso"](last["retrieved_at_utc"]) + timedelta(minutes=1))
    if repeated != merged:
        raise ValueError("unchanged TWSE snapshot was duplicated")
    result = normalize(merged)
    if json.loads(result)["status"] != "candidate_resolved":
        raise ValueError("complete cross-month Wood archive did not resolve")
    if json.loads(normalize(dict(archive, snapshots=snapshots[:-1])))["reason"] != "missing_expected_session":
        raise ValueError("missing scheduled close accepted")
    bad = dict(archive, snapshots=[dict(snapshots[0], sha256="0"*64), *snapshots[1:]])
    try:
        normalize(bad)
    except ValueError:
        pass
    else:
        raise ValueError("tampered snapshot accepted")
    print("Wood: cross-month archive, missing close and digest checks pass")
    return result


def heaven_earth_path(ns, failures):
    now = lambda: datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    anchor = ns["parse_iso"](HE_ANCHOR)
    bodies = _noaa_bodies(anchor)
    records = {}
    for domain in ("Metal", "Wood", "Water", "Fire", "Earth"):
        if domain == "Earth":
            records[domain] = json.loads(ns["web_he_earth_json"](HE_ANCHOR, now()))
        elif domain == "Wood":
            records[domain] = _wood_record(ns, anchor)
        else:
            op = "live-noaa:heaven-earth:" + domain.lower()
            url = json.loads(ns["web_noaa_plan"](op, HE_ANCHOR))["url"]
            body = json.dumps(bodies[domain.lower()]).encode()
            records[domain] = json.loads(ns["web_he_observation_json"](
                op, HE_ANCHOR, json.dumps(_meta(url)), base64.b64encode(body).decode()))
    completed = now()
    pre = json.loads(ns["web_he_preflight"](HE_ANCHOR, completed, json.dumps(records)))
    print("HE preflight:", pre["status"], [(d["domain"], d["status"], d["line"]) for d in pre["domains"]])
    if pre["status"] != "validated":
        failures.append("HE preflight on clean test data: " + str(pre["domains"]))
        return
    before = now()
    sample = dict(source="trng.info", raw_hex="3a7f0c", source_endpoint="https://api.trng.info/random/bytes?length=3",
                  source_transport="browser_fetch", request_time_utc=now(), receive_time_utc=now(),
                  timestamp_semantics="client request and reception, not TRNG hardware generation")
    record = json.loads(json.loads(ns["web_he_project"](HE_ANCHOR, completed, before, json.dumps(records), json.dumps(sample))))
    h = record["hexagram"]
    print("HE record:", record["mode"], record["status"], h["lines_bottom_to_top"],
          h["primary"]["number"], "->", h["relating"]["number"])
    # Human View is native-only (not in the Worker manifests). Resolve it and its
    # dependencies from the checkout after the copied Worker modules, as the flat
    # layout did; the Worker-path calls above saw only the manifest modules.
    package = sys.modules["trng_iching"]
    if str(ROOT / "trng_iching") not in package.__path__:
        package.__path__.append(str(ROOT / "trng_iching"))
    from trng_iching.human_view import render_human
    from trng_iching.records import validate_heaven_earth_record
    validate_heaven_earth_record(record)
    render_human(record)
    print("HE record: native validator and Human View accept it")

    pending = dict(records, Wood=json.dumps(dict(domain="Wood", status="incomplete", reason="wood_source_pending")))
    pre = json.loads(ns["web_he_preflight"](HE_ANCHOR, now(), json.dumps(pending)))
    wood = next(d for d in pre["domains"] if d["domain"] == "Wood")
    print("HE with Wood pending:", pre["status"], wood["reason"])
    if pre["status"] != "unresolved" or pre["five"] is not None or wood["reason"] != "wood_source_pending":
        failures.append("pending Wood did not leave the cast unresolved")

    tampered = json.loads(records["Water"])
    tampered["line"] = 6 if tampered["line"] != 6 else 7
    bad = dict(records, Water=json.dumps(tampered))
    pre = json.loads(ns["web_he_preflight"](HE_ANCHOR, now(), json.dumps(bad)))
    water = next(d for d in pre["domains"] if d["domain"] == "Water")
    print("HE with tampered Water line:", pre["status"], water["reason"])
    if pre["status"] != "unresolved" or water["status"] != "error":
        failures.append("tampered Water evidence was not rejected")


def myriad_coverage_path(ns):
    """Offline v0.3 boundary tests, including the owner's four-null pattern."""
    from copy import deepcopy
    from decimal import Decimal
    from trng_iching.observations.noaa import parse_solar_product
    from trng_iching.observations.myriad import myriad_block_trend, myriad_window, valid_block_coverage
    anchor = ns["parse_iso"](STAMP)
    start, end = myriad_window(anchor)
    flags = dict.fromkeys(("overall_quality", "max_convergence_flag", "max_data_flag",
                           "max_error_count_flag", "max_processing_flag", "max_range_flag",
                           "max_sample_count_flag", "max_telemetry_flag"), 0)
    doc = [dict(time_tag=(start + timedelta(minutes=i)).strftime("%Y-%m-%dT%H:%M:%S"),
                source="SOLAR1", active=True, proton_density=4,
                proton_temperature=100000 + i * 100, **flags) for i in range(90)]
    for i in (11, 12, 23, 35):
        doc[i].update(proton_density=None, proton_temperature=None)
    rows = parse_solar_product("D02", doc)
    def reduce(items):
        return myriad_block_trend("D02", items, start, end)
    result = reduce(rows)
    counts = lambda x: [b["valid"] for b in x["block_coverage"]]
    if result["status"] != "candidate_resolved" or counts(result) != [27,29,30]:
        raise ValueError("four-null pattern rejected")
    if not valid_block_coverage(result, 60):
        raise ValueError("valid coverage rejected")
    expected = [sum(r["value"] for r in rows[i:i+30] if r["eligible"]) /
                Decimal(counts(result)[i//30]) for i in (0,30,60)]
    if result["values"] != [str(v) for v in expected]:
        # line_from_trend serializes Decimal inputs as exact decimal strings.
        if [Decimal(v) for v in result["values"]] != expected:
            raise ValueError("mean includes invalid samples")
    if reduce([r for r in rows if r["eligible"]])["values"] != result["values"]:
        raise ValueError("missing vs ineligible label changed eligible mean")
    fail = deepcopy(rows)
    fail[0]["eligible"] = False
    if reduce(fail)["reason"] != "insufficient_block_coverage":
        raise ValueError("26/30 accepted")
    bad = deepcopy(result)
    bad["block_coverage"][0]["valid"] = 26
    if valid_block_coverage(bad, 60):
        raise ValueError("tampered coverage accepted")
    if reduce(rows + [rows[0]])["reason"] != "duplicate_epoch":
        raise ValueError("duplicate accepted")
    wrong = deepcopy(rows)
    wrong[0]["source"] = "D02:WRONG"
    if reduce(wrong)["reason"] != "source_mismatch":
        raise ValueError("wrong source accepted")
    off = deepcopy(rows)
    off[0]["time"] += timedelta(seconds=1)
    if reduce(off)["reason"] != "off_grid":
        raise ValueError("off-grid label accepted")
    six = [dict(time=start+timedelta(minutes=6*i), source="9414290:MLLW",
                value=i+1, eligible=True) for i in range(15)]
    if myriad_block_trend("D12", six, start, end)["status"] != "candidate_resolved":
        raise ValueError("full six-minute coverage rejected")
    if myriad_block_trend("D12", six[1:], start, end)["reason"] != "insufficient_block_coverage":
        raise ValueError("4/5 accepted")
    op = "live-noaa:mph:fire"
    url = json.loads(ns["web_noaa_plan"](op, STAMP))["url"]
    meta = _meta(url)
    web = json.loads(ns["web_noaa_result"](op, STAMP, json.dumps(meta),
                        base64.b64encode(json.dumps(doc).encode()).decode()))["result"]
    for key in ("values", "line", "block_coverage", "valid_labels"):
        if web[key] != result[key]:
            raise ValueError("Worker/native coverage mismatch: " + key)
    print("Myriad v0.3: 27/30 boundary, null/missing exclusion, 26/30 rejection, six-minute grid, tampering, source/grid checks and Worker/native parity PASS")


def main():
    js = WORKER.read_text(encoding="utf-8")
    blocks = python_blocks(js)
    failures = []

    if importlib.util.find_spec("pyflakes"):
        with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False, encoding="utf-8") as f:
            f.write("\n".join(blocks))
        out = subprocess.run([sys.executable, "-m", "pyflakes", f.name], capture_output=True, text=True, encoding="utf-8").stdout
        Path(f.name).unlink()
        undefined = [line for line in out.splitlines() if "undefined name" in line]
        print("pyflakes:", "no undefined names" if not undefined else undefined)
        failures += undefined
    else:
        print("pyflakes: not installed, skipped (pip install pyflakes)")

    modules = re.findall(r'"([a-z_/]+\.py)"', " ".join(re.findall(r"loadModules\(py,\[(.*?)\]\)", js)))
    tmp = Path(tempfile.mkdtemp(prefix="trng_iching_web_"))
    try:
        for name in modules:
            (tmp / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(ROOT / name, tmp / name)
        # The Worker creates these markers (Jekyll does not publish _-prefixed files).
        # Without them tmp/trng_iching would be a namespace portion and the checkout's
        # regular package would shadow the copied modules.
        (tmp / "trng_iching" / "observations").mkdir(parents=True, exist_ok=True)
        (tmp / "trng_iching" / "__init__.py").touch()
        (tmp / "trng_iching" / "observations" / "__init__.py").touch()
        shutil.copy(ROOT / "data" / "de440s.bsp", tmp / "de440s.bsp")
        ns = {}
        for block in blocks:
            exec(compile(block.replace("/tmp/trng_iching_web", tmp.as_posix()), "astronomy-worker", "exec"), ns)

        called = sorted(set(re.findall(r'"(web_[a-z_]+)\(', js)) | set(re.findall(r"\?\"(web_[a-z_]+)\(", js)))
        missing = [name for name in called if not callable(ns.get(name))]
        print("entry points called from JS:", len(called), "missing:", missing or "none")
        failures += missing

        snapshot = json.loads(ns["web_snapshot"](STAMP))
        print("snapshot pillars:", snapshot["ganzhi"])
        for op in json.loads(ns["web_mph_plan"]()):
            try:
                if op == "mph:earth":
                    json.loads(ns["web_physical"](op, STAMP, ""))
                    print(f"{op:32s} computed")
                    continue
                research = op.startswith("live-research:")
                plan = json.loads(ns["web_research_plan" if research else "web_noaa_plan"](op, STAMP))
                print(f"{op:32s} {plan['url'][:70]}")
                if research:
                    meta = dict(status=200, url=plan["url"], content_type="text/plain", http_date=None,
                                last_modified=None, requested_at="2026-12-05T11:40:01Z",
                                received_at="2026-12-05T11:40:02Z", elapsed_seconds=1.0)
                    try:
                        ns["web_research_result"](op, STAMP, json.dumps(meta), base64.b64encode(b"x").decode())
                        failures.append(op + ": invalid body accepted")
                    except (NameError, AttributeError, KeyError, TypeError) as exc:
                        failures.append(f"{op}: {type(exc).__name__} {exc}")
                    except Exception as exc:  # expected: the channel's own parser rejects it
                        print(f"{'':32s} invalid body rejected by parser ({type(exc).__name__})")
            except Exception as exc:
                failures.append(f"{op}: {type(exc).__name__} {exc}")
        try:
            myriad_coverage_path(ns)
        except Exception as exc:
            failures.append(f"Myriad coverage path: {type(exc).__name__} {exc}")
        try:
            heaven_earth_path(ns, failures)
        except Exception as exc:
            failures.append(f"Heaven and Earth path: {type(exc).__name__} {exc}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    print("RESULT:", "PASS" if not failures else "FAIL " + "; ".join(map(str, failures)))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
