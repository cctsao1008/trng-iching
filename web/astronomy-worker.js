// ChatGPT: browser adapter for the existing Python scientific model (#27).
// No entropy or question requests. Synthetic operations remain offline.
// Explicit live operations fetch one native response for a bounded internal probe.
// Restricted research sources require explicit per-operation acknowledgement.
"use strict";
const PYODIDE="https://cdn.jsdelivr.net/pyodide/v0.29.3/full/";
const KERNEL_SHA256="c1c7feeab882263fc493a9d5a5b2ddd71b54826cdf65d8d17a76126b260a49f2";
const KERNEL_BYTES=32726016;
const WOOD_ARCHIVE_URL="https://cctsao1008.github.io/trng-iching/data/twse_mfi94u_snapshots.json";
let runtime=null,physicalRuntime=null,heavenEarthRuntime=null;
const DIRECTORY="/tmp/trng_iching_web";
async function sameOriginFile(path,maxBytes){
 // Revalidate (ETag/304) so project modules and the kernel never lag a deployment.
 const response=await fetch(new URL(path,self.location.href),{credentials:"omit",redirect:"error",cache:"no-cache"});
 if(!response.ok)throw Error("asset_unavailable: "+path+" HTTP "+response.status);
 const declared=Number(response.headers.get("content-length"));
 if(declared>maxBytes)throw Error("asset_size: "+path);
 const bytes=new Uint8Array(await response.arrayBuffer());
 if(bytes.byteLength>maxBytes)throw Error("asset_size: "+path);
 return bytes;
}
async function loadModules(py,files){
 py.FS.mkdirTree(DIRECTORY);
 for(const file of files){
  const bytes=await sameOriginFile("../"+file,262144);
  if(file.includes("/"))py.FS.mkdirTree(DIRECTORY+"/"+file.slice(0,file.lastIndexOf("/")));
  py.FS.writeFile(DIRECTORY+"/"+file,bytes);
 }
}
async function initialize(){
 // Pin the runtime and scientific dependencies; the kernel is checked again by
 // PinnedEphemeris itself. All original project modules are read from Pages.
 const {loadPyodide}=await import(PYODIDE+"pyodide.mjs");
 const py=await loadPyodide({indexURL:PYODIDE});
 await py.loadPackage(["numpy","micropip","certifi"]);
 await py.runPythonAsync("import micropip\nawait micropip.install(['skyfield==1.55','jplephem==2.24','sgp4==2.27'])");
 // Jekyll does not publish _-prefixed files; create the package marker in WASM FS.
 // The WASM FS mirrors the repository (trng_iching/ beside web/ and data/) so the
 // modules' parents[1] data paths resolve the same way as in the native checkout.
 py.FS.mkdirTree(DIRECTORY+"/trng_iching");
 py.FS.writeFile(DIRECTORY+"/trng_iching/__init__.py",new Uint8Array(0));
 await loadModules(py,["trng_iching/timeutil.py","trng_iching/astronomy.py","trng_iching/lunisolar.py"]);
 const kernel=await sameOriginFile("../data/de440s.bsp",KERNEL_BYTES);
 if(kernel.length!==KERNEL_BYTES)throw Error("kernel_size");
 const digest=Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",kernel)),b=>b.toString(16).padStart(2,"0")).join("");
 if(digest!==KERNEL_SHA256)throw Error("kernel_hash");
 py.FS.writeFile(DIRECTORY+"/de440s.bsp",kernel);
 await py.runPythonAsync(`
import sys, json, skyfield
from pathlib import Path
from importlib.metadata import version
sys.path.insert(0, "/tmp/trng_iching_web")
from trng_iching.timeutil import parse_iso
from trng_iching.astronomy import PinnedEphemeris
from trng_iching.lunisolar import calculate_four_pillars
assert skyfield.__version__ == "1.55"
assert version("jplephem") == "2.24"
assert version("sgp4") == "2.27"
session = PinnedEphemeris(Path("/tmp/trng_iching_web/de440s.bsp"))
session.__enter__()
def web_snapshot(stamp):
    instant = parse_iso(stamp)
    snapshot = session.snapshot(instant)
    pillars = calculate_four_pillars(cast_time_utc=instant,
        sun_longitude_degrees=snapshot["sun_apparent_ecliptic_longitude_degrees"])
    return json.dumps({"astronomy": snapshot, "ganzhi": {
        key: pillars[key] for key in ("year", "month", "day", "hour")
    }}, ensure_ascii=False, allow_nan=False)

`);
 return py;
}
async function initializePhysical(py){
 // The native trng_iching/observations/__init__.py contains only a docstring. Jekyll
 // omits underscore-prefixed files, so create the package marker in WASM FS.
 py.FS.mkdirTree(DIRECTORY+"/trng_iching/observations");
 py.FS.writeFile(DIRECTORY+"/trng_iching/observations/__init__.py",new Uint8Array(0));
 await loadModules(py,["trng_iching/iching.py","trng_iching/method_profiles.py","trng_iching/transport.py","trng_iching/observations/common.py","trng_iching/observations/noaa.py","trng_iching/observations/myriad.py","trng_iching/observations/heaven_earth.py","trng_iching/observations/market.py","trng_iching/observations/wood_daily.py"]);
 await py.runPythonAsync(`
import hashlib, base64
from datetime import timedelta
from decimal import Decimal
from trng_iching.astronomy import validate_earth_endpoint
from trng_iching.observations.myriad import (myriad_window, myriad_block_trend, native_source_url,
    parse_intermagnet_iaga, parse_nmdb_nest, oulu_station_url, parse_oulu_station, oulu_candidate_trend,
    OULU_ASSEMBLY_OPERATIONS, assemble_oulu_candidate)
from trng_iching.method_profiles import MYRIAD_PRODUCTS
from urllib.parse import urlencode
from trng_iching.observations.heaven_earth import normalize, from_http
from trng_iching.transport import endpoint, validate_payload, _decode_response, iso
from trng_iching.observations.noaa import parse_water, parse_solar_product
from trng_iching.timeutil import iso_utc

def web_mph_plan():
    return json.dumps([operation for _, operation in OULU_ASSEMBLY_OPERATIONS])

def web_mph_assemble(stamp, entries_json):
    return json.dumps(assemble_oulu_candidate(parse_iso(stamp),json.loads(entries_json)),
                      ensure_ascii=False,allow_nan=False,default=str)

def web_noaa_plan(operation, stamp):
    profile, domain = operation.split(":")[1:]
    anchor = parse_iso(stamp)
    if anchor.utcoffset() != timedelta(0):
        raise ValueError("UTC required")
    start, end = myriad_window(anchor)
    source_anchor = end if profile == "mph" and domain == "water" else anchor
    return json.dumps({"url": endpoint(domain, source_anchor),
                       "source_anchor": iso(source_anchor)})

def web_noaa_result(operation, stamp, metadata_json, body_b64):
    profile, domain = operation.split(":")[1:]
    anchor = parse_iso(stamp)
    start, end = myriad_window(anchor)
    plan = json.loads(web_noaa_plan(operation, stamp))
    incoming = json.loads(metadata_json)
    body = base64.b64decode(body_b64, validate=True)
    url = plan["url"]
    count = validate_payload(domain, url, incoming, body)
    requested, received = parse_iso(incoming["requested_at"]), parse_iso(incoming["received_at"])
    if not anchor <= requested <= received:
        raise ValueError("client clock moved backwards")
    sha = hashlib.sha256(body).hexdigest()
    meta = dict(status="transport_shape_pass", source=domain,
                anchor=plan["source_anchor"], requested_at=iso(requested),
                received_at=iso(received), elapsed_seconds=incoming["elapsed_seconds"],
                transport="browser_fetch", http_status=incoming["status"],
                endpoint=url, content_type=incoming["content_type"],
                http_date=incoming.get("http_date"), last_modified=incoming.get("last_modified"),
                entity_bytes=len(body), entity_sha256=sha, row_count=count,
                source_qc_validated=False, publication_finality_verified=False,
                historical_as_of_verified=False, ready_for_cast=False, qrng_requests=0)
    if profile == "mph":
        native = {"water":"D12","fire":"D02","metal":"D03"}[domain]
        doc = _decode_response(url, incoming, body, parse_float=Decimal)
        rows = parse_water(doc) if domain == "water" else parse_solar_product(native, doc)
        result = myriad_block_trend(native, rows, start, end)
        result.update(input_sha256=sha, evidence_kind="native_observation_labels",
                      received_at=meta["received_at"])
    else:
        result = from_http(domain.capitalize(), meta, body, anchor)
    return json.dumps({"profile":profile, "operation":operation, "anchor_utc":iso_utc(anchor),
                       "window_start_utc":iso_utc(start) if profile=="mph" else None,
                       "window_end_utc":iso_utc(end) if profile=="mph" else None,
                       "transport":meta, "result":result, "ready_for_cast":False,
                       "actual_source_use_approved":False},
                       ensure_ascii=False, allow_nan=False, default=str)

def research_source(operation):
    return {"geomagnetic":"D06", "cosmic":"D26-NEST", "cosmic-oulu":"D26-OULU"}[operation.split(":")[-1]]

def web_research_plan(operation, stamp):
    anchor = parse_iso(stamp)
    start, end = myriad_window(anchor)
    source = research_source(operation)
    if source == "D06":
        # Match acquire_intermagnet, not the separate USGS one-second probe.
        days = ((end - timedelta(minutes=1)).date() - start.date()).days + 1
        url = "https://imag-data.bgs.ac.uk/GIN_V1/GINServices?" + urlencode(dict(
            Request="GetData", format="iaga2002", observatoryIagaCode="BOU",
            samplesPerDay=1440, dataStartDate=start.date().isoformat(),
            dataDuration=days, publicationState="best-avail", orientation="Native"))
    elif source == "D26-OULU":
        url = oulu_station_url(start, end)
    else:
        url = native_source_url(source, start, end)
    return json.dumps({"url":url,"source":source})

def web_research_result(operation, stamp, metadata_json, body_b64):
    anchor = parse_iso(stamp)
    start, end = myriad_window(anchor)
    source = research_source(operation)
    body = base64.b64decode(body_b64, validate=True)
    if not 0 < len(body) <= 16*1024*1024:
        raise ValueError("physical response size")
    live = operation.startswith("live-research:")
    meta = json.loads(metadata_json) if live else None
    received = None
    if live:
        plan = json.loads(web_research_plan(operation, stamp))
        if type(meta["status"]) is not int or meta["status"] != 200 or meta["url"] != plan["url"]:
            raise ValueError("physical response identity mismatch")
        requested, receipt = parse_iso(meta["requested_at"]), parse_iso(meta["received_at"])
        if not anchor <= requested <= receipt:
            raise ValueError("physical request chronology")
        received = iso(receipt)
        if source == "D26-NEST" and not any(m in meta["content_type"].lower() for m in ("text/plain","text/html")):
            raise ValueError("expected NEST ASCII response")
    text = body.decode("utf-8-sig")
    if source == "D26-OULU":
        # Reuse strict JSON decoding; fixture metadata is validation-only,
        # not acquisition evidence.
        decoder_meta = meta if live else dict(status=200,url="fixture",content_type="application/json")
        doc = _decode_response(decoder_meta["url"],decoder_meta,body,parse_float=Decimal)
        rows, headers = parse_oulu_station(doc,start,end)
        native = rows
        credits = ["Oulu neutron monitor data website and Sodankyla Geophysical Observatory, University of Oulu; noncommercial research."]
        terms = ["https://cosmicrays.oulu.fi/readme.html"]
    elif source == "D06":
        native, headers = parse_intermagnet_iaga(text)
        credits = ["INTERMAGNET and USGS Boulder magnetic observatory; data via BGS GIN. Noncommercial research; derived results, not official products."]
        terms = ["https://intermagnet.org/data_conditions.html"]
    else:
        native, headers = parse_nmdb_nest(text)
        if (headers["query_start_utc"], headers["query_end_utc"]) != (iso(start),iso(end)):
            raise ValueError("NEST response query bounds mismatch")
        credits = ["NMDB database, established under EU FP7 contract 213007; Oulu neutron monitor data website and Sodankyla Geophysical Observatory, University of Oulu."]
        terms = ["https://www.nmdb.eu/nest/statements.html","https://cosmicrays.oulu.fi/readme.html"]
    if source != "D26-OULU":
        rows = [dict(time=t,source=MYRIAD_PRODUCTS[source][0],value=v,
                     eligible=v is not None and (source=="D06" or v>0)) for t,v in native]
    sha = hashlib.sha256(body).hexdigest()
    result = oulu_candidate_trend(rows,start,end) if source=="D26-OULU" else myriad_block_trend(source,rows,start,end)
    result.update(input_sha256=sha,evidence_kind="native_observation_labels" if live else ("caller_supplied_native_json" if source=="D26-OULU" else "caller_supplied_native_text"),
                  received_at=received)
    if source in ("D06","D26-OULU"):
        result["native_metadata"]=headers
    return json.dumps(dict(profile="mph",operation=operation,anchor_utc=iso_utc(anchor),
        window_start_utc=iso_utc(start),window_end_utc=iso_utc(end),
        transport=dict(meta,entity_sha256=sha,entity_bytes=len(body),row_count=len(native)) if live else None,
        result=result,native_metadata=headers,attribution=credits,terms=terms,
        research_only=True,ready_for_cast=False,actual_source_use_approved=False,
        source_qc_validated=False,publication_finality_verified=False,historical_as_of_verified=False,
        qrng_requests=0),ensure_ascii=False,allow_nan=False,default=str)

def web_physical(operation, stamp, payload):
    # Fixed request time; caller may not override window, cadence or source.
    anchor = parse_iso(stamp)
    if anchor.utcoffset() != timedelta(0):
        raise ValueError("UTC required")
    profile, domain = operation.split(":")
    if profile not in ("mph", "heaven-earth"):
        raise ValueError("unsupported profile")
    start, end = myriad_window(anchor)
    if domain == "earth":
        if profile == "mph":
            stamps = [start + timedelta(seconds=360*i) for i in range(15)]
            rows, sha = session.earth_samples(stamps)
            result = myriad_block_trend("M01", rows, start, end)
        else:
            rows, sha = session.earth_observations(anchor)
            result = normalize("Earth", rows, anchor, sha, "modeled_point_samples")
            for endpoint in result.get("endpoints", []):
                validate_earth_endpoint(endpoint)
        result.update(input_sha256=sha, evidence_kind="modeled_point_samples", received_at=None)
    elif domain in ("water", "fire", "metal"):
        # Native JSON is parsed with Decimal; never round through JS Number.
        # No provider request is performed by this operation. A digest identifies
        # the supplied UTF-8 payload, not the authenticity of a remote response.
        if not isinstance(payload, str) or not payload:
            raise ValueError("missing native JSON")
        raw = payload.encode("utf-8")
        if len(raw) > 16 * 1024 * 1024:
            raise ValueError("payload too large")
        doc = json.loads(payload, parse_float=Decimal)
        native = {"water":"D12", "fire":"D02", "metal":"D03"}[domain]
        rows = parse_water(doc) if domain == "water" else parse_solar_product(native, doc)
        sha = hashlib.sha256(raw).hexdigest()
        if profile == "mph":
            result = myriad_block_trend(native, rows, start, end)
        else:
            name = {"water":"Water", "fire":"Fire", "metal":"Metal"}[domain]
            result = normalize(name, rows, anchor, sha, "caller_supplied_native_json")
        result.update(input_sha256=sha, evidence_kind="caller_supplied_native_json",
                      received_at=None, actual_source_use_approved=False)
    else:
        raise ValueError("unsupported domain")
    return json.dumps({
        "profile": profile, "operation": operation, "anchor_utc": iso_utc(anchor),
        "window_start_utc": iso_utc(start) if profile == "mph" else None,
        "window_end_utc": iso_utc(end) if profile == "mph" else None,
        "result": result, "ready_for_cast": False,
        "actual_source_use_approved": False
    }, ensure_ascii=False, allow_nan=False, default=str)
`);
 return py;
}
// Heaven and Earth only: Wood's XTAI calendar (pandas, exchange-calendars) and the
// shared native preflight/projection modules. Quantum and Myriad never load these.
async function initializeHeavenEarth(py){
 await py.loadPackage(["pandas"]);
 // pandas, numpy, pytz and python-dateutil come from the Pyodide 0.29.3 lock; pin the rest
 // to the versions in requirements.txt (#29) so the XTAI calendar does not float.
 await py.runPythonAsync("import micropip\nawait micropip.install(['exchange-calendars==4.13.1', 'tzdata==2025.3', 'pyluach==2.3.0', 'korean_lunar_calendar==0.4.0', 'toolz==1.0.0'])");
 await loadModules(py,["trng_iching/records.py","trng_iching/heaven_earth_fixture.py","trng_iching/heaven_earth_record.py"]);
 await py.runPythonAsync(`
from datetime import timedelta
from time import monotonic
from importlib.metadata import version
from zoneinfo import ZoneInfo
import exchange_calendars as xc
assert version("exchange-calendars") == xc.__version__ == "4.13.1"
ZoneInfo("Asia/Taipei")
from trng_iching.method_profiles import HEAVEN_EARTH_ACQUISITION_ORDER, HEAVEN_EARTH_LINE_ORDER

def web_he_observation_json(operation, stamp, metadata_json, body_b64):
    # The normalized native record travels as a JSON string to keep exact decimals.
    result = json.loads(web_noaa_result(operation, stamp, metadata_json, body_b64))
    return json.dumps(json.dumps(result["result"], ensure_ascii=False, allow_nan=False),
                      ensure_ascii=False, allow_nan=False)

def web_he_wood_json(stamp, metadata_json, body_b64):
    from trng_iching.observations.wood_daily import from_archive
    record = from_archive(parse_iso(stamp), json.loads(metadata_json),
                          base64.b64decode(body_b64, validate=True))
    return json.dumps(json.dumps(record, ensure_ascii=False, allow_nan=False, default=str),
                      ensure_ascii=False, allow_nan=False)

def web_he_earth_json(stamp, computed_start):
    started = monotonic()
    anchor = parse_iso(stamp)
    rows, sha = session.earth_observations(anchor)
    record = normalize("Earth", rows, anchor, sha, "local_model_candidate")
    # Browser clocks resolve milliseconds; truncate the computation time to match.
    now = parse_iso(computed_start) + timedelta(seconds=monotonic() - started)
    record.update(computed_at=iso(now.replace(microsecond=now.microsecond//1000*1000)),
                  model_reproduction_verified=False)
    return json.dumps(json.dumps(record, ensure_ascii=False, allow_nan=False, default=str),
                      ensure_ascii=False, allow_nan=False)

def web_he_preflight(stamp, completed, records_json):
    """Native validation of all five domains before any entropy is requested."""
    from trng_iching.observations.heaven_earth import validate_selected_observation
    anchor, end = parse_iso(stamp), parse_iso(completed)
    if anchor.utcoffset() != timedelta(0) or end.utcoffset() != timedelta(0) or end < anchor:
        raise ValueError("five-domain chronology")
    raw = json.loads(records_json)
    if list(raw) != list(HEAVEN_EARTH_ACQUISITION_ORDER):
        raise ValueError("five-domain acquisition order")
    domains, lines = [], {}
    for domain in HEAVEN_EARTH_ACQUISITION_ORDER:
        record = json.loads(raw[domain])
        if record.get("domain") != domain:
            domains.append(dict(domain=domain, status="error", reason="domain_identity", line=None))
        elif record.get("status") != "candidate_resolved":
            domains.append(dict(domain=domain, status="unresolved", reason=record.get("reason") or "unresolved", line=None))
        else:
            try:
                lines[domain] = validate_selected_observation(record, domain, anchor, end)
                domains.append(dict(domain=domain, status="validated", reason="ok", line=lines[domain]))
            except (ValueError, KeyError, TypeError):
                domains.append(dict(domain=domain, status="error", reason="invalid_channel_evidence", line=None))
    ok = len(lines) == 5
    return json.dumps(dict(status="validated" if ok else "unresolved", domains=domains,
                           five=[lines[d] for d in HEAVEN_EARTH_LINE_ORDER[:-1]] if ok else None))

def web_he_project(stamp, completed, before, records_json, sample_json):
    """Assemble once and project the canonical 0.5.0 record; native validators run inside."""
    from trng_iching.heaven_earth_fixture import assemble_validated_lines
    from trng_iching.heaven_earth_record import project_browser_formed
    raw = json.loads(records_json)
    symbolic = [raw[d] for d in HEAVEN_EARTH_LINE_ORDER[:-1]]
    sample = json.loads(sample_json)
    five = json.loads(web_he_preflight(stamp, completed, records_json))["five"]
    if five is None:
        raise ValueError("preflight did not pass")
    formed = dict(anchor_utc=stamp, records_json=symbolic, sample=sample,
                  cast=assemble_validated_lines(five, sample["raw_hex"]))
    summary = dict(status="assembled", hexagram_assembled=True, actual_source_use_approved=False,
                   ready_for_production=False, five_domain_http_attempts=4, qrng_logical_attempts=1,
                   source=sample["source"], anchor_utc=stamp, five_domain_completed_at_utc=completed,
                   preflight_completed_at_utc=before,
                   qrng_request_time_utc=sample["request_time_utc"],
                   qrng_receive_time_utc=sample["receive_time_utc"],
                   events=["five_domain_acquisition", "five_domain_preflight", "five_domain_preflight_pass",
                           "qrng_acquisition", "qrng_response_validation", "top_line_validation",
                           "top_line_validation_pass", "assembly_pass"])
    record = project_browser_formed(formed, summary)
    return json.dumps(json.dumps(record, ensure_ascii=False, allow_nan=False, default=str),
                      ensure_ascii=False, allow_nan=False)
`);
}
// No polling, retries, redirects, credentials, fallback or caller-supplied URL.
async function acquireObservation(url, anchor, now, research=false){
 const u=new URL(url);
 if(u.protocol!=="https:"||u.username||u.password||u.port||u.hash||
    !(research?((u.hostname==="imag-data.bgs.ac.uk"&&u.pathname==="/GIN_V1/GINServices")||(u.hostname==="www.nmdb.eu"&&u.pathname==="/nest/draw_graph.php")||(u.hostname==="cosmicrays.oulu.fi"&&u.pathname==="/webform/onlinequery.cgi")):((u.href===WOOD_ARCHIVE_URL)||(u.hostname==="api.tidesandcurrents.noaa.gov"&&u.pathname==="/api/prod/datagetter")||
      (u.hostname==="services.swpc.noaa.gov"&&["/json/rtsw/rtsw_mag_1m.json","/json/rtsw/rtsw_wind_1m.json"].includes(u.pathname)&&!u.search))))throw Error("observation_endpoint");
 const max=url===WOOD_ARCHIVE_URL?2*1024*1024:16*1024*1024, controller=new AbortController(),timer=setTimeout(()=>controller.abort(),research&&u.hostname==="imag-data.bgs.ac.uk"?60000:15000);
 const requested=now(),started=performance.now();
 try{
  if(requested<Date.parse(anchor))throw Error("clock_error");
  const res=await fetch(url,{method:"GET",mode:"cors",credentials:"omit",cache:"no-store",redirect:"error",signal:controller.signal});
  if(res.status!==200)throw Error("HTTP "+res.status);
  if(res.url!==url)throw Error("observation_response_url");
  const content_type=res.headers.get("content-type")||"";
  if(!res.body||(!research&&!/json/i.test(content_type)))throw Error("observation_content_type");
  // Content-Length may reflect compressed bytes; cap the actual decoded entity.
  const reader=res.body.getReader();let size=0;const chunks=[];
  while(true){const {done,value}=await reader.read();if(done)break;size+=value.byteLength;if(size>max){await reader.cancel();throw Error("observation_body_size")}chunks.push(value)}
  const received=now();
  if(received<requested)throw Error("clock_error");
  if(!size)throw Error("observation_body_size");
  const bytes=new Uint8Array(size);let offset=0;
  for(const chunk of chunks){bytes.set(chunk,offset);offset+=chunk.byteLength}
  let binary="";for(let i=0;i<size;i+=8192)binary+=String.fromCharCode(...bytes.subarray(i,i+8192));
  return {body:btoa(binary),meta:{status:res.status,url:res.url,content_type,http_date:res.headers.get("date"),
      last_modified:res.headers.get("last-modified"),requested_at:new Date(requested).toISOString(),
      received_at:new Date(received).toISOString(),elapsed_seconds:(performance.now()-started)/1000}};
 }catch(e){if(controller.signal.aborted)throw Error("observation_timeout");throw e}finally{clearTimeout(timer)}
}
function runWithGlobals(py,values,expression){
 try{for(const [key,value] of Object.entries(values))py.globals.set(key,value);return JSON.parse(py.runPython(expression))}
 finally{for(const key of Object.keys(values))py.globals.delete(key)}
}
// Fixed read-only archive; cast requests never collect upstream.
async function acquireWoodRecord(py,stamp,now){
 const acquired=await acquireObservation(WOOD_ARCHIVE_URL,stamp,now);
 return runWithGlobals(py,{web_timestamp:stamp,web_metadata:JSON.stringify(acquired.meta),web_body:acquired.body},
   "web_he_wood_json(web_timestamp, web_metadata, web_body)");
}
// One trng.info sample after a passed preflight; same checks as the page's Quantum.
const TRNG_URL="https://api.trng.info/random/bytes?length=3";
async function acquireTrngSample(now){
 const controller=new AbortController(),timer=setTimeout(()=>controller.abort(),15000),requested=now();
 try{
  const res=await fetch(TRNG_URL,{method:"GET",mode:"cors",credentials:"omit",cache:"no-store",redirect:"error",signal:controller.signal});
  if(res.status!==200||res.url!==TRNG_URL||!/json/i.test(res.headers.get("content-type")||"")||!res.body)throw Error("qrng_invalid_response");
  const reader=res.body.getReader();let length=0;const parts=[];
  while(true){const {done,value}=await reader.read();if(done)break;length+=value.byteLength;if(length>4096){await reader.cancel();throw Error("qrng_response_too_large")}parts.push(value)}
  const received=now();if(received<requested)throw Error("clock_error");
  const bytes=new Uint8Array(length);let offset=0;for(const p of parts){bytes.set(p,offset);offset+=p.length}
  let doc;try{doc=JSON.parse(new TextDecoder("utf-8",{fatal:true}).decode(bytes))}catch{throw Error("qrng_invalid_response")}
  const raw=doc&&typeof doc==="object"&&!Array.isArray(doc)?doc.data:null;
  if(typeof raw!=="string"||!/^[0-9a-fA-F]{6}$/.test(raw))throw Error("qrng_invalid_response");
  return {source:"trng.info",raw_hex:raw.toLowerCase(),source_endpoint:TRNG_URL,source_transport:"browser_fetch",
   request_time_utc:new Date(requested).toISOString(),receive_time_utc:new Date(received).toISOString(),
   timestamp_semantics:"client request and reception, not TRNG hardware generation"};
 }catch(e){if(controller.signal.aborted)throw Error("qrng_timeout");throw e}finally{clearTimeout(timer)}
}
// Live Heaven and Earth transaction: one frozen anchor, five domains in native
// acquisition order, native preflight, then exactly one QRNG request only if all
// five pass, then one assembly and the canonical record. No retry or fallback.
async function heavenEarthCast(py,now){
 const stamp=new Date(now()).toISOString(),records={},failures={};
 let httpAttempts=0;
 for(const domain of ["Metal","Wood","Water","Fire","Earth"]){
  try{
   if(domain==="Earth")records[domain]=runWithGlobals(py,{web_timestamp:stamp,web_computed_start:new Date(now()).toISOString()},"web_he_earth_json(web_timestamp, web_computed_start)");
   else if(domain==="Wood"){httpAttempts++;records[domain]=await acquireWoodRecord(py,stamp,now)}
   else{
    httpAttempts++;
    const args={web_timestamp:stamp,web_operation:"live-noaa:heaven-earth:"+domain.toLowerCase()};
    const plan=runWithGlobals(py,args,"web_noaa_plan(web_operation, web_timestamp)");
    const acquired=await acquireObservation(plan.url,stamp,now);
    records[domain]=runWithGlobals(py,{...args,web_metadata:JSON.stringify(acquired.meta),web_body:acquired.body},
      "web_he_observation_json(web_operation, web_timestamp, web_metadata, web_body)");
   }
  }catch(e){
   const code=/^(wood_source_pending|observation_timeout|HTTP \d{3})$/.test(e?.message)?e.message:"channel_error";
   console.error("[he-cast]",domain,e);failures[domain]=code;
   records[domain]=JSON.stringify({domain,status:"incomplete",reason:code});
  }
 }
 const completed=new Date(now()).toISOString();
 const preflight=runWithGlobals(py,{web_timestamp:stamp,web_completed:completed,web_records:JSON.stringify(records)},
   "web_he_preflight(web_timestamp, web_completed, web_records)");
 const base={anchor_utc:stamp,completed_at_utc:completed,domains:preflight.domains,observation_http_attempts:httpAttempts};
 if(preflight.status!=="validated"||httpAttempts!==4)return {...base,status:"unresolved",qrng_requests:0,hexagram_formed:false};
 const before=new Date(now()).toISOString();
 const sample=await acquireTrngSample(now);
 const record=runWithGlobals(py,{web_timestamp:stamp,web_completed:completed,web_before:before,
   web_records:JSON.stringify(records),web_sample:JSON.stringify(sample)},
   "web_he_project(web_timestamp, web_completed, web_before, web_records, web_sample)");
 return {...base,status:"formed",qrng_requests:1,hexagram_formed:true,record_json:record};
}
// Sequential, bounded, one common request anchor. No caller-supplied
// evidence, provider substitution, automatic retry, or QRNG in this transaction.
let assembling=false;
// Requests the page cancelled while the runtime was still initializing.
const cancelledRequests=new Set();
async function acquireMphCandidate(py,stamp,now){
 const operations=runWithGlobals(py,{},"web_mph_plan()");
 const entries=[];
 for(const operation of operations){
  let stage="channel_plan";
  const args={web_timestamp:stamp,web_operation:operation};
  try{
   let result;
   if(operation==="mph:earth"){
    stage="channel_compute";
    result=runWithGlobals(py,{...args,web_payload:""},"web_physical(web_operation, web_timestamp, web_payload)");
   }else{
    const research=operation.startsWith("live-research:");
    const plan=runWithGlobals(py,args,research?"web_research_plan(web_operation, web_timestamp)":"web_noaa_plan(web_operation, web_timestamp)");
    stage="channel_acquire";
    const acquired=await acquireObservation(plan.url,stamp,now,research);
    stage="channel_normalize";
    result=runWithGlobals(py,{...args,web_metadata:JSON.stringify(acquired.meta),web_body:acquired.body},
      research?"web_research_result(web_operation, web_timestamp, web_metadata, web_body)":"web_noaa_result(web_operation, web_timestamp, web_metadata, web_body)");
   }
   entries.push({operation,ok:true,result});
  }catch(e){
   const detail=String(e?.message||e).split("\n").filter(Boolean).at(-1)||"unknown";
   console.error("[mph-assembly]",operation,stage,e);
   entries.push({operation,ok:false,stage,detail:detail.slice(0,400)});
  }
 }
 return runWithGlobals(py,{web_timestamp:stamp,web_entries:JSON.stringify(entries)},"web_mph_assemble(web_timestamp, web_entries)");
}
self.onmessage=async ({data})=>{
 if(data?.cancel!==undefined){cancelledRequests.add(data.cancel);return}
 const id=data?.id;
 let stage="validate_request",ownsAssembly=false;
 try{
  if(typeof data?.timestamp!=="string"||!Number.isFinite(Date.parse(data.timestamp)))throw Error("invalid_timestamp");
  // Translate the page reference onto the shared monotonic timeline. Fixed-time
  // diagnostic messages without the pair retain their explicitly supplied instant.
  const entered=performance.timeOrigin+performance.now();
  const epoch=data.clock_utc_ms??Date.parse(data.timestamp),origin=data.clock_monotonic_ms??entered;
  if(!Number.isFinite(epoch)||!Number.isFinite(origin)||origin>entered+1)throw Error("invalid_clock_reference");
  const now=()=>Math.floor(epoch+Math.max(0,performance.timeOrigin+performance.now()-origin));
  const operation=data.operation||"snapshot";
  const assembly=operation==="live-research:mph:assemble-oulu";
  const heCast=operation==="heaven-earth:cast";
  const live=/^live-noaa:mph:(water|fire|metal)$/.test(operation);
  const research=/^live-research:mph:(geomagnetic|cosmic|cosmic-oulu)$/.test(operation);
  const fixture=/^mph:(geomagnetic|cosmic|cosmic-oulu)$/.test(operation);
  if((research||assembly)&&data.research_acknowledged!==true)throw Error("research_acknowledgement_required");
  // Heaven and Earth is an experimental method: require a deliberate cast request.
  if(heCast&&data.heaven_earth_acknowledged!==true)throw Error("heaven_earth_acknowledgement_required");
  if(operation!=="snapshot"&&!assembly&&!heCast&&!live&&!research&&!fixture&&!/^mph:(earth|water|fire|metal)$/.test(operation))throw Error("unsupported_operation");
  if((live||research||assembly||heCast)&&data.payload!==undefined)throw Error("unexpected_live_payload");
  if(operation!=="snapshot"&&!data.timestamp.endsWith("Z"))throw Error("invalid_timestamp");
  if(typeof data.payload==="string"&&data.payload.length>16*1024*1024)throw Error("asset_size");
  stage="astronomy_initialize";
  if(!runtime)runtime=initialize().catch(e=>{runtime=null;throw e});
  const py=await runtime;
  if(operation!=="snapshot"){
   stage="physical_initialize";
   if(!physicalRuntime)physicalRuntime=initializePhysical(py).catch(e=>{physicalRuntime=null;throw e});
   await physicalRuntime;
  }
  if(heCast){
   stage="heaven_earth_initialize";
   if(!heavenEarthRuntime)heavenEarthRuntime=initializeHeavenEarth(py).catch(e=>{heavenEarthRuntime=null;throw e});
   await heavenEarthRuntime;
  }
  // A request cancelled during initialization ends here: no acquisition, no reply.
  if(cancelledRequests.delete(id))return;
  // The assembly lock is taken only after initialization, so a cancelled request
  // that was waiting on the runtime never blocks the next one.
  stage="assembly_lock";
  if(assembly||heCast){if(assembling)throw Error("assembly_busy");assembling=true;ownsAssembly=true}
  // Initialization is complete; the page now applies its operation time limit.
  if(data.progress===true)self.postMessage({id,progress:"ready"});  // opt-in: older cached pages treat any message as a result
  if(heCast){
   stage="heaven_earth_cast";
   const result=await heavenEarthCast(py,now);
   self.postMessage({id,ok:true,result});return;
  }
  if(assembly){
   stage="mph_assembly";
   const result=await acquireMphCandidate(py,data.timestamp,now);
   self.postMessage({id,ok:true,result});return;
  }
  if(research||fixture){
   const args={web_timestamp:data.timestamp,web_operation:operation};
   let acquired;
   if(research){
    stage="research_plan";
    const plan=runWithGlobals(py,args,"web_research_plan(web_operation, web_timestamp)");
    stage="research_acquire";
    acquired=await acquireObservation(plan.url,data.timestamp,now,true);
   }else{
    stage="fixture_encode";
    if(typeof data.payload!=="string"||!data.payload)throw Error("missing_native_text");
    const bytes=new TextEncoder().encode(data.payload);
    if(bytes.length>16*1024*1024)throw Error("asset_size");
    let binary="";for(let i=0;i<bytes.length;i+=8192)binary+=String.fromCharCode(...bytes.subarray(i,i+8192));
    acquired={body:btoa(binary),meta:null};
   }
   stage="research_normalize";
   const result=runWithGlobals(py,{...args,web_metadata:JSON.stringify(acquired.meta),web_body:acquired.body},"web_research_result(web_operation, web_timestamp, web_metadata, web_body)");
   self.postMessage({id,ok:true,result});return;
  }
  if(live){
   stage="noaa_plan";
   const args={web_timestamp:data.timestamp,web_operation:operation};
   const plan=runWithGlobals(py,args,"web_noaa_plan(web_operation, web_timestamp)");
   stage="noaa_acquire";
   const acquired=await acquireObservation(plan.url,data.timestamp,now);
   stage="noaa_normalize";
   const result=runWithGlobals(py,{...args,web_metadata:JSON.stringify(acquired.meta),web_body:acquired.body},"web_noaa_result(web_operation, web_timestamp, web_metadata, web_body)");
   self.postMessage({id,ok:true,result});return;
  }
  // Passing the instant via globals avoids constructing executable Python from input.
  stage="compute";
  py.globals.set("web_timestamp",data.timestamp);
  py.globals.set("web_operation",operation);
  py.globals.set("web_payload",typeof data.payload==="string"?data.payload:"");
  try{
   const result=JSON.parse(py.runPython(operation==="snapshot"?"web_snapshot(web_timestamp)":"web_physical(web_operation, web_timestamp, web_payload)"));
   self.postMessage({id,ok:true,result});
  }finally{for(const key of ["web_timestamp","web_operation","web_payload"])py.globals.delete(key)}
 }catch(e){
  // Do not echo caller-supplied payloads or full Python tracebacks in responses.
  // The browser developer console can inspect the error type and stack locally.
  const detail=String(e?.message||e).split("\n").filter(Boolean).at(-1)||"unknown";
  console.error("[astronomy-worker]",stage,e);
  self.postMessage({id,ok:false,error:"astronomy_unavailable",stage,detail:detail.slice(0,400)});
 }finally{if(ownsAssembly)assembling=false}
};
