"""Measure the Web scientific runtime's cold and warm start (#27).

Run from the repository root (needs: pip install playwright):
    python -m tools.web.measure_cold_start --channel msedge
    python -m tools.web.measure_cold_start --channel msedge --url http://127.0.0.1:8000/web/index.html

Loads the deployed page in a fresh on-disk browser profile (empty HTTP cache) and starts
the same Worker initialization that a Myriad cast needs: Pyodide, numpy, micropip
packages, project modules and the DE440s kernel. It does this through a snapshot
request, so it contacts no observation provider and no QRNG and forms no hexagram.
It then repeats the run in a new page of the same profile (HTTP cache warm). The
profile is a temporary on-disk one, like a real user's, because a non-persistent
browser context keeps an in-memory cache that may not hold the 31 MiB kernel.
The temporary profile is deleted afterwards.

For each run it prints the time until the Worker reports "ready", and the bytes
transferred, grouped by origin and asset kind.

With --he it measures the extra Heaven and Earth runtime instead: through the archived
tools/web/heaven-earth-fixture-worker.js it runs the offline "heaven-earth:wood-plan"
operation, which also loads pandas and exchange-calendars and computes the XTAI Wood
schedule. It makes no market, observation or QRNG request.
"""
import argparse
import asyncio
import shutil
import sys
import tempfile
import time
from collections import defaultdict
from urllib.parse import urlparse

from playwright.async_api import async_playwright

DEFAULT_URL = "https://cctsao1008.github.io/trng-iching/web/"


def kind(url):
    path = urlparse(url).path
    host = urlparse(url).hostname or ""
    if path.endswith("de440s.bsp"):
        return "DE440s kernel"
    if "pyodide" in path and ("pyodide.asm" in path or path.endswith(("pyodide.mjs", "pyodide-lock.json", "python_stdlib.zip"))):
        return "Pyodide core"
    if host == "cdn.jsdelivr.net":
        return "Pyodide packages (numpy, micropip, certifi, ...)"
    if host in ("pypi.org", "files.pythonhosted.org"):
        return "PyPI (skyfield, jplephem, sgp4; exchange-calendars, tzdata with --he)"
    if path.endswith(".py"):
        return "project Python modules"
    if path.endswith("solar_terms.json"):
        return "solar-term table"
    if path.endswith((".html", ".js")) or path.endswith("/web/"):
        return "page and Worker"
    return "other: " + host


HE_JS = """async () => {
    const t0 = performance.now();
    const w = new Worker(new URL("../tools/web/heaven-earth-fixture-worker.js", location.href), {type: "module"});
    try {
        const m = await new Promise((resolve, reject) => {
            w.onmessage = e => resolve(e.data); w.onerror = e => reject(new Error(e.message || "worker error"));
            w.postMessage({id: 1, timestamp: new Date().toISOString(), operation: "heaven-earth:wood-plan",
                           fixture_acknowledged: true});
        });
        return m.ok ? {ok: true, ready: null, total: performance.now() - t0}
                    : {ok: false, error: m.stage + ": " + m.detail, ready: null, total: performance.now() - t0};
    } finally { w.terminate(); }
}"""
SNAPSHOT_JS = """async () => {
        const t0 = performance.now(); let ready = null;
        try {
            await requestAstronomy(new Date().toISOString(), undefined, "snapshot",
                                   () => { ready = performance.now() - t0; });
            return {ok: true, ready, total: performance.now() - t0};
        } catch (e) {
            return {ok: false, error: String(e && e.message || e), ready, total: performance.now() - t0};
        }
    }"""


async def run(context, url, label, he=False):
    page = await context.new_page()
    sizes, pending = defaultdict(int), []

    async def finished(request):
        try:
            s = await request.sizes()
            sizes[kind(request.url)] += s["responseBodySize"] + s["responseHeadersSize"]
        except Exception:
            pass

    page.on("requestfinished", lambda r: pending.append(asyncio.ensure_future(finished(r))))
    worker_requests = []
    page.on("worker", lambda w: worker_requests.append(w.url))
    t0 = time.perf_counter()
    await page.goto(url, wait_until="load")
    loaded = time.perf_counter() - t0
    result = await page.evaluate(HE_JS if he else SNAPSHOT_JS)
    await page.wait_for_timeout(500)
    await asyncio.gather(*pending)
    total = sum(sizes.values())
    done = "Wood plan" if he else "snapshot"
    ready = f"ready {result['ready'] / 1000:.1f} s, " if result["ready"] is not None else ""
    print(f"\n[{label}] page load {loaded:.1f} s; runtime "
          + (f"{ready}{done} done {result['total'] / 1000:.1f} s"
             if result["ok"] else f"FAILED: {result['error']} after {result['total'] / 1000:.1f} s"))
    for k, v in sorted(sizes.items(), key=lambda kv: -kv[1]):
        print(f"  {v / 1048576:8.2f} MiB  {k}")
    print(f"  {total / 1048576:8.2f} MiB  total transferred (headers + bodies; cached responses count ~0)")
    await page.close()
    return result["ok"]


async def main(url, launch, he=False):
    profile = tempfile.mkdtemp(prefix="trng-iching-profile-")
    try:
        async with async_playwright() as p:
            # Fresh on-disk profile: empty, persistent HTTP cache like a real browser.
            context = await p.chromium.launch_persistent_context(profile, **launch)
            ok = await run(context, url, "cold: empty cache", he)
            ok = await run(context, url, "warm: same profile, new page (HTTP cache only)", he) and ok
            await context.close()
    finally:
        shutil.rmtree(profile, ignore_errors=True)
    print("\nThe warm run still starts Pyodide from scratch in a new Worker; only downloads are cached.")
    return 0 if ok else 1


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--url", default=DEFAULT_URL)
    ap.add_argument("--channel", help="installed browser channel, e.g. msedge or chrome")
    ap.add_argument("--executable", help="path to a Chromium-based browser")
    ap.add_argument("--he", action="store_true", help="measure the Heaven and Earth runtime (pandas, exchange-calendars)")
    a = ap.parse_args()
    launch = {"channel": a.channel} if a.channel else (
        {"executable_path": a.executable, "args": ["--no-sandbox"]} if a.executable else {})
    sys.exit(asyncio.run(main(a.url, launch, a.he)))
