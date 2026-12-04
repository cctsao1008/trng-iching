// ChatGPT: browser adapter for the existing Python scientific model (#27).
// No entropy, question, or observation provider requests are made here.
// Physical observation operations consume local modeled samples or caller-supplied native JSON.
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
import hashlib
from datetime import timedelta
from decimal import Decimal
from astronomy import validate_earth_endpoint
from observations.myriad import myriad_window, myriad_block_trend
from observations.heaven_earth import normalize
from observations.noaa import parse_water, parse_solar_product
from timeutil import iso_utc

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
self.onmessage=async ({data})=>{
 const id=data?.id;
 let stage="validate_request";
 try{
  if(typeof data?.timestamp!=="string"||!Number.isFinite(Date.parse(data.timestamp)))throw Error("invalid_timestamp");
  const operation=data.operation||"snapshot";
  if(operation!=="snapshot"&&!/^(mph|heaven-earth):(earth|water|fire|metal)$/.test(operation))throw Error("unsupported_operation");
  if(operation!=="snapshot"&&!data.timestamp.endsWith("Z"))throw Error("invalid_timestamp");
  if(typeof data.payload==="string"&&data.payload.length>16*1024*1024)throw Error("asset_size");
  stage="astronomy_initialize";
  if(!runtime)runtime=initialize();
  const py=await runtime;
  if(operation!=="snapshot"){
   stage="physical_initialize";
   if(!physicalRuntime)physicalRuntime=initializePhysical(py).catch(e=>{physicalRuntime=null;throw e});
   await physicalRuntime;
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
