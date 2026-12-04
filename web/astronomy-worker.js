// ChatGPT: browser adapter for the existing Python scientific model (#27).
// No entropy, question, or observation provider requests are made here.
"use strict";
const PYODIDE="https://cdn.jsdelivr.net/pyodide/v0.29.3/full/";
const KERNEL_SHA256="c1c7feeab882263fc493a9d5a5b2ddd71b54826cdf65d8d17a76126b260a49f2";
const KERNEL_BYTES=32726016;
let runtime=null;
async function sameOriginFile(path,maxBytes){
 const response=await fetch(new URL(path,self.location.href),{credentials:"omit",redirect:"error"});
 if(!response.ok)throw Error("asset_unavailable");
 const declared=Number(response.headers.get("content-length"));
 if(declared>maxBytes)throw Error("asset_size");
 const bytes=new Uint8Array(await response.arrayBuffer());
 if(bytes.byteLength>maxBytes)throw Error("asset_size");
 return bytes;
}
async function initialize(){
 // Pin the runtime and scientific dependencies; the kernel is checked again by
 // PinnedEphemeris itself. All original project modules are read from Pages.
 const {loadPyodide}=await import(PYODIDE+"pyodide.mjs");
 const py=await loadPyodide({indexURL:PYODIDE});
 await py.loadPackage(["numpy","micropip","certifi"]);
 await py.runPythonAsync("import micropip\nawait micropip.install(['skyfield==1.55','jplephem==2.24','sgp4==2.27'])");
 const directory="/tmp/trng_iching_web";
 py.FS.mkdirTree(directory);
 for(const file of ["timeutil.py","astronomy.py","lunisolar.py"]){
  const bytes=await sameOriginFile("../"+file,262144);
  py.FS.writeFile(directory+"/"+file,bytes);
 }
 const kernel=await sameOriginFile("../data/de440s.bsp",KERNEL_BYTES);
 if(kernel.length!==KERNEL_BYTES)throw Error("kernel_size");
 const digest=Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",kernel)),b=>b.toString(16).padStart(2,"0")).join("");
 if(digest!==KERNEL_SHA256)throw Error("kernel_hash");
 py.FS.writeFile(directory+"/de440s.bsp",kernel);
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
self.onmessage=async ({data})=>{
 const id=data?.id;
 try{
  if(typeof data?.timestamp!=="string"||!Number.isFinite(Date.parse(data.timestamp)))throw Error("invalid_timestamp");
  if(!runtime)runtime=initialize();
  const py=await runtime;
  // Passing the instant via globals avoids constructing executable Python from input.
  py.globals.set("web_timestamp",data.timestamp);
  try{
   const result=JSON.parse(py.runPython("web_snapshot(web_timestamp)"));
   self.postMessage({id,ok:true,result});
  }finally{py.globals.delete("web_timestamp")}
 }catch(e){self.postMessage({id,ok:false,error:"astronomy_unavailable"});}
};
