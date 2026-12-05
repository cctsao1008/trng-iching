"""Browser check of the page's Worker lifecycle with a fake Worker (#27).

Run from the repository root:
    python -m tools.web.check_lifecycle                    # Playwright's bundled Chromium
    python -m tools.web.check_lifecycle --channel msedge   # or chrome
Needs: pip install playwright (and `python -m playwright install chromium` for the default).

Serves the repository on a local port and replaces astronomy-worker.js with a fake
Worker that follows the real message protocol (init delay, "ready", cancel set, assembly
lock after init) and records acquisitions. All external requests are blocked. Checks
cancel/keep/restart, init and operation time limits (fake clock), late cancel and
recast-after-cancel, and Heaven and Earth (public selection, cancel, busy refusal,
240 s limit, init failure, record identity failure). No Pyodide, no providers, no files written.

    python -m tools.web.check_lifecycle --pyodide-init _site   # real Pyodide, production Worker (#29)
serves DIR (CI: the Jekyll-built Pages artifact) and initializes the production Worker in
real Pyodide: a snapshot, then heaven-earth:cast up to its "ready" message (astronomy,
physical and Heaven and Earth runtimes), after which the Worker is terminated. Requests
(the Worker's included) to any host other than the Pyodide/PyPI hosts and the local server
are aborted in the browser, so no observation, Wood archive or QRNG request leaves it;
nothing is cast.
"""
import argparse
import asyncio
import functools
import hashlib
import json
import sys
import subprocess
import threading
import tempfile
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parents[2]
URL = None
WRAP = "(()=>{const W=window.Worker;window.__w={made:0,term:0};window.Worker=function(u,o){const w=new W(u,o);__w.made++;const t=w.terminate.bind(w);w.terminate=()=>{__w.term++;t()};return w};})()"


def fake(init_ms, mode):
    # Models the real Worker protocol: cancel set, lock taken after init, acquisition beacon.
    return f"""let initDone=null,assembling=false;const cancelled=new Set();
self.onmessage=async({{data}})=>{{
 if(data.cancel!==undefined){{if('{mode}'!=='ignorecancel')cancelled.add(data.cancel);return}}
 if(!initDone)initDone=new Promise(r=>setTimeout(r,{init_ms}));
 await initDone;
 if('{mode}'==='initfail'){{postMessage({{id:data.id,ok:false,error:'astronomy_unavailable',stage:'astronomy_initialize'}});return}}
 if(cancelled.delete(data.id))return;
 if(data.operation&&assembling){{postMessage({{id:data.id,ok:false,error:'astronomy_unavailable',stage:'assembly_lock'}});return}}
 if(data.operation)assembling=true;
 if(data.progress===true)postMessage({{id:data.id,progress:'ready'}});
 await new Promise(r=>setTimeout(r,200));
 fetch('/__acquire?id='+data.id).catch(()=>{{}});
 if('{mode}'==='hang'||'{mode}'==='ignorecancel')return;
 if('{mode}'==='badrecord'){{assembling=false;postMessage({{id:data.id,ok:true,result:{{status:'formed',domains:[],record_json:'{{"mode":"other"}}'}}}});return}}
 assembling=false;
 postMessage({{id:data.id,ok:false,error:'astronomy_unavailable',stage:'mph_assembly',detail:'x'}});
}};"""
results=[]
def check(name,cond,info=""):
    results.append((name,bool(cond))); print(("PASS " if cond else "FAIL ")+name, info)
async def page_for(b, init_ms, mode, clock=False, real_time_reference=False):
    ctx=await b.new_context(locale="zh-TW")
    p=await ctx.new_page()
    await p.add_init_script(WRAP)
    async def w(r): await r.fulfill(status=200,content_type="text/javascript",body=fake(init_ms,mode))
    await p.route("**/astronomy-worker.js?*",w)
    await p.route("https://**",lambda r: r.abort())   # no external traffic
    p.acq=[]
    async def acq(r): p.acq.append(r.request.url); await r.fulfill(status=204,body="")
    await p.route("**/__acquire*",acq)
    if clock: await p.clock.install()
    await p.goto(URL)
    if not real_time_reference:
        # Lifecycle tests use the fake clock, not a real HTTP exchange.
        await p.evaluate("""synchronizeWebClock = async () => ({now: () => Date.now(),
            reference: {method: "http_date", source: location.origin}})""")
    await p.check('input[value="mph"]')
    return p
st=lambda p:p.evaluate("({status:statusKey,busy,warm:astronomyWarm,rec:record&&record.reason||record&&record.status||null,w:{...__w},cancelHidden:document.getElementById('cancel-cast').hidden,cast:document.getElementById('cast').textContent})")
async def main(launch):
    async with async_playwright() as pw:
        b=await pw.chromium.launch(**launch)
        # Network clock: deliberately different server time, then stale-cache rejection.
        p=await page_for(b,100,"hang",real_time_reference=True)
        async def fresh_clock(r):
            await r.fulfill(status=200, headers={"Date":"Sat, 05 Dec 2026 17:41:28 GMT","Age":"0"})
        await p.route("**/index.html?clock=*",fresh_clock)
        value=await p.evaluate("""async () => {const c=await synchronizeWebClock();
            return {now:c.now(),method:c.reference.method}}""")
        check("T1 network Date drives clock", value["method"]=="http_date"
              and 1796492488000 <= value["now"] < 1796492494000, value)
        await p.unroute("**/index.html?clock=*")
        async def stale_clock(r):
            await r.fulfill(status=200, headers={"Date":"Sat, 05 Dec 2026 17:41:28 GMT","Age":"60"})
        await p.route("**/index.html?clock=*",stale_clock)
        await p.check('input[value="quantum"]')
        samples=[]
        async def unexpected_sample(r):
            samples.append(r.request.url)
            await r.abort()
        await p.route("https://api.trng.info/**",unexpected_sample)
        await p.click("#cast")
        await p.wait_for_function("!busy && record?.status==='no_hexagram'")
        check("T2 stale time rejected before QRNG", await p.evaluate("record.reason")=="time_reference_unavailable" and not samples)
        await p.close()
        # A: cancel during init keeps worker; cancel during operation restarts it
        p=await page_for(b,2000,"hang")
        await p.click("#cast"); await p.wait_for_timeout(300); s=await st(p)
        check("A1 loading status + cancel visible", s["status"]=="mphLoading" and s["busy"] and not s["cancelHidden"], s)
        await p.click("#cancel-cast"); await p.wait_for_timeout(100); s=await st(p)
        check("A2 cancel during init: no record, worker kept", s["status"]=="mphCancelled" and not s["busy"] and s["rec"] is None and s["w"]=={"made":1,"term":0} and s["cancelHidden"], s)
        await p.wait_for_timeout(2200); await p.click("#cast"); await p.wait_for_timeout(300); s=await st(p)
        check("A3 warm worker reused, acquiring status", s["status"]=="mphBusy" and s["w"]["made"]==1, s)
        await p.click("#cancel-cast"); await p.wait_for_timeout(100); s=await st(p)
        check("A4 cancel during acquisition terminates worker", s["status"]=="mphCancelled" and s["w"]=={"made":1,"term":1} and not s["warm"], s)
        await p.close()
        # B: reported failure keeps warm runtime
        p=await page_for(b,200,"fail")
        await p.click("#cast"); await p.wait_for_timeout(800); s=await st(p)
        check("B1 reported failure: no_hexagram, worker kept", s["rec"]=="research_worker_failed" and s["w"]=={"made":1,"term":0} and not s["busy"], s)
        await p.close()
        # C: init limit 600 s and operation limit 180 s, fake clock
        p=await page_for(b,10**9,"hang",clock=True)
        await p.click("#cast"); await p.clock.run_for(599000); s=await st(p)
        check("C1 still loading at 599 s", s["busy"] and s["status"]=="mphLoading" and s["w"]["term"]==0, s)
        await p.clock.run_for(2000); await p.wait_for_timeout(100); s=await st(p)
        check("C2 init limit -> research_timeout, worker restarted", s["rec"]=="research_timeout" and s["w"]["term"]==1 and not s["busy"], s)
        await p.close()
        p=await page_for(b,100,"hang",clock=True)
        await p.click("#cast"); await p.clock.run_for(1000); await p.wait_for_timeout(300); await p.clock.run_for(1000); s=await st(p)
        check("C3 ready -> acquiring", s["status"]=="mphBusy" and s["busy"], s)
        await p.clock.run_for(178000); s=await st(p)
        check("C4 still acquiring before 180 s", s["busy"] and s["w"]["term"]==0, s)
        await p.clock.run_for(3000); await p.wait_for_timeout(100); s=await st(p)
        check("C5 operation limit -> research_timeout + restart", s["rec"]=="research_timeout" and s["w"]["term"]==1, s)
        await p.close()
        # D: precise-longitude snapshot cancelled by a new cast keeps an initializing worker
        p=await page_for(b,3000,"hang")
        await p.check('input[value="quantum"]')
        await p.route("https://api.trng.info/**",lambda r: r.fulfill(status=200,content_type="application/json",body=json.dumps({"data":"c92625"})))
        await p.click("#cast"); await p.wait_for_timeout(500)
        await p.evaluate("setTimeout(()=>startAstronomy(currentContext))"); await p.wait_for_timeout(300)
        a=await p.evaluate("currentContext.astro")
        await p.click("#cast"); await p.wait_for_timeout(500); s=await st(p)
        b2=await p.evaluate("currentContext.astro"); check("D1 snapshot cancelled by new cast: worker kept", a=="loading" and b2=="idle" and s["w"]=={"made":1,"term":0}, (a,b2,s))
        await p.close()
        # Export both depths from one offline, fixed-input Quantum transaction.
        from trng_iching.human_view import render_human
        p=await page_for(b,100,"hang")
        await p.check('input[value="quantum"]')
        samples=[]
        async def sample(r):
            samples.append(r.request.url)
            await r.fulfill(status=200,content_type="application/json",body=json.dumps({"data":"c92625"}))
        await p.route("https://api.trng.info/**",sample)
        await p.click("#cast")
        await p.wait_for_function("record?.status==='formed' && !currentContext?.lunarPending && !currentContext?.solarPending")
        core=await p.evaluate("record.exportRecord")
        async def download_record(mode):
            await p.locator('[data-depth="'+mode+'"]').click()
            async with p.expect_download() as dl:
                await p.get_by_role("button",name="匯出 JSON（"+("簡明" if mode=="brief" else "詳細")+"）",exact=True).click()
            download=await dl.value
            with tempfile.TemporaryDirectory(prefix="web-export-") as tmp:
                path=Path(tmp)/"record.json"
                await download.save_as(path)
                payload=json.loads(path.read_text(encoding="utf-8"))
            render_human(payload)
            return payload,download.suggested_filename
        brief,brief_name=await download_record("brief")
        detail,detail_name=await download_record("detail")
        bp,dp=brief.pop("web_presentation"),detail.pop("web_presentation")
        check("X1 export depths preserve native record and one sample",
              brief==detail==core and len(samples)==1 and brief_name.endswith("-brief.json") and detail_name.endswith("-detail.json"))
        check("X2 selected depth controls classical passages and traditions",
              bp["depth"]=="brief" and dp["depth"]=="detail" and "traditions" not in bp
              and set(dp["traditions"])=={"bianzhan","meihua","najia"}
              and len(dp["classical_text"])>len(bp["classical_text"])
              and bp["classical_sources"]==dp["classical_sources"])
        await p.click("#en")
        check("X3 localized single title, language controls and export label",
              await p.locator("#heading").inner_text()=="Just Ask!"
              and await p.locator("#zh").inner_text()=="繁體中文"
              and await p.locator("#en").inner_text()=="English"
              and await p.get_by_role("button",name="Export JSON（Detailed）",exact=True).count()==1)
        await p.close()
        # F: cancel during init, immediate recast: second request proceeds, cancelled one acquires nothing
        p=await page_for(b,1500,"hang")
        await p.click("#cast"); await p.wait_for_timeout(200); await p.click("#cancel-cast"); await p.wait_for_timeout(50)
        await p.click("#cast"); await p.wait_for_timeout(2200); s=await st(p)
        check("F1 recast after init-cancel acquires once, no busy failure", s["status"]=="mphBusy" and s["busy"] and len(p.acq)==1 and s["w"]=={"made":1,"term":0}, (s,p.acq))
        await p.close()
        # G: cancel arrives too late (Worker already past init): page restarts, nothing acquired
        p=await page_for(b,400,"ignorecancel")
        await p.click("#cast"); await p.wait_for_timeout(150); await p.click("#cancel-cast"); await p.wait_for_timeout(1000); s=await st(p)
        check("G1 late cancel restarts Worker before acquisition", s["status"]=="mphCancelled" and s["w"]["term"]==1 and len(p.acq)==0, (s,p.acq))
        await p.close()
        # H: public Heaven and Earth entry shares the lifecycle, with its own limit (240 s)
        he="setTimeout(()=>{window.__he=runHeavenEarth(true).catch(e=>'threw:'+e.message)})"
        p=await page_for(b,2000,"hang")
        await p.check('input[value="heaven-earth"]')
        ready = await p.evaluate('({method, label:document.getElementById("cast").textContent, terms:document.getElementById("mph-terms-text").textContent})')
        check("H0 HE publicly selectable, correct cast label and terms", ready["method"]=="heaven-earth" and ready["label"]=="起天地卦" and "證交所" in ready["terms"], ready)
        await p.click("#cast"); await p.wait_for_timeout(300); s=await st(p)
        terms=await p.evaluate("document.getElementById('mph-terms').hidden")
        check("H1 HE loading, cancel visible, terms hidden while busy", s["status"]=="heLoading" and s["busy"] and not s["cancelHidden"] and terms, (s,terms))
        busy=await p.evaluate("runHeavenEarth(true).then(()=>'ran',e=>e.message)")
        check("H2 second HE call while busy is refused", busy=="busy", busy)
        await p.click("#cancel-cast"); await p.wait_for_timeout(100); s=await st(p)
        check("H3 HE cancel during init: no record, worker kept", s["status"]=="mphCancelled" and s["rec"] is None and s["w"]=={"made":1,"term":0}, s)
        await p.wait_for_timeout(2200); await p.evaluate(he); await p.wait_for_timeout(300); s=await st(p)
        check("H4 warm worker reused, HE acquiring", s["status"]=="heBusy" and s["w"]["made"]==1, s)
        await p.click("#cancel-cast"); await p.wait_for_timeout(100); s=await st(p)
        check("H5 HE cancel during acquisition terminates worker", s["status"]=="mphCancelled" and s["w"]=={"made":1,"term":1} and not s["warm"], s)
        await p.close()
        p=await page_for(b,100,"hang",clock=True)
        await p.evaluate(he); await p.clock.run_for(1000); await p.wait_for_timeout(300); await p.clock.run_for(1000); s=await st(p)
        check("H6 HE ready -> acquiring", s["status"]=="heBusy" and s["busy"], s)
        await p.clock.run_for(237000); s=await st(p)
        check("H7 HE still acquiring before 240 s", s["busy"] and s["w"]["term"]==0, s)
        await p.clock.run_for(3000); await p.wait_for_timeout(100); s=await st(p)
        check("H8 HE operation limit -> heaven_earth_timeout + restart", s["rec"]=="heaven_earth_timeout" and s["w"]["term"]==1 and not s["busy"], s)
        await p.close()
        p=await page_for(b,100,"initfail")
        await p.evaluate(he); await p.wait_for_timeout(600); s=await st(p)
        check("H9 HE init failure restarts worker", s["rec"]=="heaven_earth_worker_failed" and s["w"]["term"]==1 and not s["busy"], s)
        await p.close()
        p=await page_for(b,100,"badrecord")
        await p.evaluate(he); await p.wait_for_timeout(800); s=await st(p)
        text=await p.locator("#result").inner_text()
        check("H10 formed result failing identity -> no_hexagram, not stuck busy", s["rec"]=="heaven_earth_record_identity" and not s["busy"] and s["w"]["term"]==0 and "成卦紀錄未通過身分檢查" in text, (s,text[-80:]))
        await p.close()
        p=await page_for(b,100,"initfail")
        await p.click("#cast"); await p.wait_for_timeout(600); s=await st(p)
        check("E1 init failure restarts worker", s["rec"]=="research_worker_failed" and s["w"]["term"]==1, s)
        await p.close()
        await b.close()
    passed=sum(ok for _,ok in results)
    print(passed,"/",len(results))
    return 0 if passed==len(results) else 1


async def live_he(launch):
    """Explicit one-shot acceptance against deployed Pages; never run on schedule."""
    from trng_iching.observations import wood_daily as wood
    from trng_iching.records import validate_heaven_earth_record, validate_record_context
    from trng_iching.human_view import render_human
    from trng_iching.transport import default_fetch, utcnow, iso

    archive = ROOT / "data" / "twse_mfi94u_snapshots.json"
    anchor = utcnow()
    meta, raw = default_fetch()(wood.ARCHIVE_URL, timeout=30, max_bytes=wood.MAX_BYTES)
    receipt = utcnow()
    # Compare against the committed Git blob, not checkout bytes: Windows
    # core.autocrlf may change the outer JSON's line endings. Never normalize
    # provider bytes or the actual HTTP body used for provenance validation.
    committed = subprocess.check_output(
        ["git", "show", "HEAD:data/twse_mfi94u_snapshots.json"], cwd=ROOT)
    local = archive.read_bytes()
    if local != committed:
        if local.replace(b"\r\n", b"\n") == committed:
            print("Local archive checkout: CRLF only; comparing committed Git bytes.", flush=True)
        else:
            print("Local archive differs from HEAD; using committed Git bytes for comparison.", flush=True)
    if raw != committed:
        raise ValueError("deployed archive differs from checked Git revision; "
                         "Pages SHA256=" + hashlib.sha256(raw).hexdigest()
                         + "; Git HEAD SHA256=" + hashlib.sha256(committed).hexdigest()
                         + "; check git pull and Pages deployment status")
    observed = wood.from_archive(anchor, dict(meta, requested_at=iso(anchor),
                                               received_at=iso(receipt)), raw)
    print("LIVE Pages archive HTTP 200; SHA256:", hashlib.sha256(raw).hexdigest(),
          "Wood status:", observed["status"], "line:", observed["line"], flush=True)
    if observed["status"] != "candidate_resolved":
        raise ValueError("actual Wood observation unresolved: " + observed["reason"])
    async with async_playwright() as pw:
        browser = await pw.chromium.launch(**launch)
        try:
            context = await browser.new_context(locale="zh-TW", accept_downloads=True)
            page = await context.new_page()
            requests, failures = [], []
            context.on("request", lambda req: requests.append(req.url))
            context.on("requestfailed", lambda req: failures.append((req.url.split("?")[0], req.failure)))
            page.on("pageerror", lambda e: print("Page error:", str(e)[:500], flush=True))
            page.on("console", lambda msg: print("Worker:", msg.text[:500], flush=True)
                    if msg.type == "error" and "[he-cast]" in msg.text else None)
            response = await page.goto("https://cctsao1008.github.io/trng-iching/web/",
                                       wait_until="domcontentloaded", timeout=60000)
            if response is None or response.status != 200:
                raise ValueError("Pages HTML unavailable")
            # Existing internal entry: same real Worker, no fake requests or injected data.
            # Exactly one deliberate cast, no retries or resampling.
            # Use the public control after activation; retain the return value for
            # exact transaction/record validation by observing the same function.
            result = await asyncio.wait_for(page.evaluate("runHeavenEarth(true)"), timeout=840)
            print("LIVE HE outcome:", json.dumps({k:v for k,v in result.items()
                                                if k != "record_json"}, ensure_ascii=False), flush=True)
            print("Network failures:", failures, flush=True)
            if result["status"] != "formed":
                if result.get("qrng_requests") == 0:
                    print("Fail-closed: no quantum sample requested.", flush=True)
                return 2
            if result.get("qrng_requests") != 1 or not result.get("hexagram_formed"):
                raise ValueError("unexpected formed transaction counters")
            qrng = [u for u in requests if u.startswith("https://api.trng.info/")]
            if len(qrng) != 1:
                raise ValueError("unexpected observed QRNG request count: " + str(len(qrng)))
            if requests.count(wood.ARCHIVE_URL) != 1:
                raise ValueError("unexpected observed Wood archive request count")
            # Download the actual UI export, then read through the native validators.
            # A partial reference context is legal; no need to re-cast for calendar.
            async with page.expect_download(timeout=30000) as download:
                await page.get_by_role("button", name="匯出 JSON（簡明）", exact=True).click()
            item = await download.value
            with tempfile.TemporaryDirectory(prefix="he-live-") as tmp:
                path = Path(tmp) / "record.json"
                await item.save_as(path)
                record = json.loads(path.read_text(encoding="utf-8"))
                validate_heaven_earth_record(record)
                validate_record_context(record)
                render_human(record)
            worker_record = json.loads(result["record_json"])
            if (record["hexagram"] != worker_record["hexagram"]
                    or record["heaven_earth"] != worker_record["heaven_earth"]
                    or record["randomness"] != worker_record["randomness"]):
                raise ValueError("export changed the formed record")
            print("LIVE HE export/native readback PASS:", json.dumps({
                "timestamp":record["timestamp"],"status":record["status"],
                "hexagram":record["hexagram"],"observations":result["domains"],
                "source":record["randomness"]["source"]}, ensure_ascii=False), flush=True)
            return 0
        finally:
            await browser.close()


# Runtime downloads only; every other request (Worker included) is aborted in the browser.
RUNTIME_HOSTS = ("cdn.jsdelivr.net", "pypi.org", "files.pythonhosted.org")
INIT_JS = """async () => {
    const w = new Worker("astronomy-worker.js?load=pyodide-init-check", {type: "module"});
    const t0 = performance.now(), out = {};
    const send = (msg) => new Promise(resolve => {
        const timer = setTimeout(() => resolve({ok: false, error: "timeout_600s"}), 600000);
        w.onmessage = ({data}) => { clearTimeout(timer); resolve(data); };
        w.onerror = (e) => { clearTimeout(timer); resolve({ok: false, error: String(e.message || "worker_error")}); };
        w.postMessage(msg);
    });
    try {
        const snap = await send({id: 1, operation: "snapshot", timestamp: "2026-12-05T17:41:28.000Z"});
        out.snapshot = snap.ok === true ? {ok: true, ganzhi: snap.result.ganzhi, s: (performance.now() - t0) / 1000}
                                        : {ok: false, stage: snap.stage, detail: snap.detail || snap.error};
        if (!out.snapshot.ok) return out;
        const t1 = performance.now();
        const he = await send({id: 2, operation: "heaven-earth:cast", timestamp: "2026-12-05T17:41:28.000Z",
                               clock_utc_ms: Date.parse("2026-12-05T17:41:28.000Z"),
                               clock_monotonic_ms: performance.timeOrigin+performance.now(),
                               heaven_earth_acknowledged: true, progress: true});
        out.heaven_earth = he.progress === "ready" ? {ok: true, s: (performance.now() - t1) / 1000}
                         : {ok: false, stage: he.stage, detail: he.detail || he.error || "unexpected_result"};
        return out;
    } finally { w.terminate(); }
}"""


async def pyodide_init(launch, directory):
    """Real Pyodide initialization of the production Worker; no providers, no cast (#29)."""
    server = ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(directory)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    local = f"127.0.0.1:{server.server_port}"
    hosts = {}
    try:
        async with async_playwright() as p:
            browser = await p.chromium.launch(**launch)
            context = await browser.new_context()
            async def allow_runtime_only(route):
                host = route.request.url.split("/")[2]
                if host in RUNTIME_HOSTS or host == local:
                    await route.continue_()
                else:
                    hosts.setdefault(host, set()).add("blocked")
                    await route.abort("blockedbyclient")
            await context.route("**/*", allow_runtime_only)
            page = await context.new_page()
            def seen(request):
                host = request.url.split("/")[2]
                if host not in RUNTIME_HOSTS and host != local:
                    hosts.setdefault(host, set()).add("completed")
            page.on("requestfinished", seen)
            await page.goto(f"http://127.0.0.1:{server.server_port}/web/index.html")
            out = await page.evaluate(INIT_JS)
            await browser.close()
    finally:
        server.shutdown()
    print("snapshot:", out.get("snapshot"))
    print("heaven-earth init (astronomy, physical, Heaven and Earth):", out.get("heaven_earth", "not run"))
    print("other hosts attempted:", {h: sorted(v) for h, v in hosts.items()} or "none")
    leaked = [h for h, v in hosts.items() if "completed" in v]
    ok = out.get("snapshot", {}).get("ok") and out.get("heaven_earth", {}).get("ok") and not leaked
    print("RESULT:", "PASS" if ok else "FAIL" + (f" (non-runtime host completed: {leaked})" if leaked else ""))
    return 0 if ok else 1


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--channel",help="installed browser channel, e.g. msedge or chrome")
    ap.add_argument("--executable",help="path to a Chromium-based browser")
    ap.add_argument("--live-he", action="store_true", help="One explicit live Pages HE acceptance; no retry")
    ap.add_argument("--pyodide-init", metavar="DIR", type=Path,
                    help="Real Pyodide initialization of the production Worker served from DIR; no providers")
    a=ap.parse_args()
    launch={"channel":a.channel} if a.channel else {"executable_path":a.executable,"args":["--no-sandbox"]} if a.executable else {}
    if a.live_he:
        sys.exit(asyncio.run(live_he(launch)))
    if a.pyodide_init:
        sys.exit(asyncio.run(pyodide_init(launch, a.pyodide_init)))
    server=ThreadingHTTPServer(("127.0.0.1",0),functools.partial(Quiet,directory=str(ROOT)))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    URL=f"http://127.0.0.1:{server.server_port}/web/index.html"
    try:
        sys.exit(asyncio.run(main(launch)))
    finally:
        server.shutdown()
