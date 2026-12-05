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
   parser instead of failing on a missing helper.

No network requests. A temporary directory is created and removed.
"""
import base64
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
        (tmp / "observations").mkdir(exist_ok=True)
        (tmp / "observations" / "__init__.py").touch()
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
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    print("RESULT:", "PASS" if not failures else "FAIL " + "; ".join(map(str, failures)))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
