// ChatGPT: browser adapter for the existing Python scientific model (#27).
// No entropy or question requests. Synthetic operations remain offline.
// Explicit live-noaa operations fetch one native NOAA response for a bounded internal probe.
"use strict";
const PYODIDE="https://cdn.jsdelivr.net/pyodide/v0.29.3/full/";
const KERNEL_SHA256="c1c7feeab882263fc493a9d5a5b2ddd71b54826cdf65d8d17a76126b260a49f2";
const KERNEL_BYTES=32726016;
let runtime=null,physicalRuntime=null;
const DIRECTORY="/tmp/trng_iching_web";
async function sameOriginFile(path,maxBytes){
 const response=await fetch(new URL(path,self.location.href),{credentials:"omit",redirect:"error"});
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
 await loadModules(py,["timeutil.py","astronomy.py","lunisolar.py"]);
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
from timeutil import parse_iso
from astronomy import PinnedEphemeris
from lunisolar import calculate_four_pillars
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
 // The native observations/__init__.py contains only a docstring. Jekyll may
 // omit underscore-prefixed files, so create the package marker in WASM FS.
 py.FS.mkdirTree(DIRECTORY+"/observations");
 py.FS.writeFile(DIRECTORY+"/observations/__init__.py",new Uint8Array(0));
 await loadModules(py,["iching.py","method_profiles.py","transport.py","observations/common.py","observations/noaa.py","observations/myriad.py","observations/heaven_earth.py","observations/market.py"]);
 await py.runPythonAsync(`
import hashlib, base64
from datetime import timedelta
from decimal import Decimal
from astronomy import validate_earth_endpoint
from observations.myriad import myriad_window, myriad_block_trend
from observations.heaven_earth import normalize, from_http
from transport import endpoint, validate_payload, _decode_response, iso
from observations.noaa import parse_water, parse_solar_product
from timeutil import iso_utc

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
// No polling, retries, redirects, credentials, fallback or caller-supplied URL.
async function acquireNoaa(url, anchor){
 const u=new URL(url);
 if(u.protocol!=="https:"||u.username||u.password||u.port||u.hash||
    !((u.hostname==="api.tidesandcurrents.noaa.gov"&&u.pathname==="/api/prod/datagetter")||
      (u.hostname==="services.swpc.noaa.gov"&&["/json/rtsw/rtsw_mag_1m.json","/json/rtsw/rtsw_wind_1m.json"].includes(u.pathname)&&!u.search)))throw Error("noaa_endpoint");
 const max=16*1024*1024, controller=new AbortController(),timer=setTimeout(()=>controller.abort(),15000);
 const requested=Date.now(),started=performance.now();
 try{
  if(requested<Date.parse(anchor))throw Error("clock_error");
  const res=await fetch(url,{method:"GET",mode:"cors",credentials:"omit",cache:"no-store",redirect:"error",signal:controller.signal});
  if(res.status!==200)throw Error("HTTP "+res.status);
  if(res.url!==url)throw Error("noaa_response_url");
  const content_type=res.headers.get("content-type")||"";
  if(!/json/i.test(content_type)||!res.body)throw Error("noaa_content_type");
  // Content-Length may reflect compressed bytes; cap the actual decoded entity.
  const reader=res.body.getReader();let size=0;const chunks=[];
  while(true){const {done,value}=await reader.read();if(done)break;size+=value.byteLength;if(size>max){await reader.cancel();throw Error("noaa_body_size")}chunks.push(value)}
  const received=Date.now();
  if(received<requested)throw Error("clock_error");
  if(!size)throw Error("noaa_body_size");
  const bytes=new Uint8Array(size);let offset=0;
  for(const chunk of chunks){bytes.set(chunk,offset);offset+=chunk.byteLength}
  let binary="";for(let i=0;i<size;i+=8192)binary+=String.fromCharCode(...bytes.subarray(i,i+8192));
  return {body:btoa(binary),meta:{status:res.status,url:res.url,content_type,http_date:res.headers.get("date"),
      last_modified:res.headers.get("last-modified"),requested_at:new Date(requested).toISOString(),
      received_at:new Date(received).toISOString(),elapsed_seconds:(performance.now()-started)/1000}};
 }catch(e){if(controller.signal.aborted)throw Error("noaa_timeout");throw e}finally{clearTimeout(timer)}
}
function runWithGlobals(py,values,expression){
 try{for(const [key,value] of Object.entries(values))py.globals.set(key,value);return JSON.parse(py.runPython(expression))}
 finally{for(const key of Object.keys(values))py.globals.delete(key)}
}
self.onmessage=async ({data})=>{
 const id=data?.id;
 let stage="validate_request";
 try{
  if(typeof data?.timestamp!=="string"||!Number.isFinite(Date.parse(data.timestamp)))throw Error("invalid_timestamp");
  const operation=data.operation||"snapshot";
  const live=/^live-noaa:(mph|heaven-earth):(water|fire|metal)$/.test(operation);
  if(operation!=="snapshot"&&!live&&!/^(mph|heaven-earth):(earth|water|fire|metal)$/.test(operation))throw Error("unsupported_operation");
  if(live&&data.payload!==undefined)throw Error("unexpected_live_payload");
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
  if(live){
   stage="noaa_plan";
   const args={web_timestamp:data.timestamp,web_operation:operation};
   const plan=runWithGlobals(py,args,"web_noaa_plan(web_operation, web_timestamp)");
   stage="noaa_acquire";
   const acquired=await acquireNoaa(plan.url,data.timestamp);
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
 }
};
