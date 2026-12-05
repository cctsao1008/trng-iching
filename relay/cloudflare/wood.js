// TWSE designated open dataset 11871. Collection is cron-only, read is KV-only.
const SOURCE = "https://openapi.twse.com.tw/v1/indicesReport/MFI94U";
const SCHEMA = "twse-mfi94u-snapshots-v1";
const KEY = "twse-mfi94u-v1";
const RETENTION = 60 * 86400000;
const MAX = 2 * 1024 * 1024;
const encoder = new TextEncoder();
const envelope = snapshots => ({schema:SCHEMA,dataset:11871,source_endpoint:SOURCE,snapshots});
function decode(text) {
  if (typeof text !== "string" || encoder.encode(text).length > MAX) throw Error("archive_size");
  const d = JSON.parse(text);
  if(d?.schema!==SCHEMA||d.dataset!==11871||d.source_endpoint!==SOURCE||!Array.isArray(d.snapshots)||d.snapshots.length>128)
    throw Error("archive_identity");
  let previous=-Infinity;
  for(const s of d.snapshots){
    const a=Date.parse(s.requested_at_utc),b=Date.parse(s.retrieved_at_utc);
    if(!Number.isFinite(a)||!Number.isFinite(b)||a>b||b<=previous||
      typeof s.body_utf8!=="string"||!/^[0-9a-f]{64}$/.test(s.sha256))throw Error("archive_snapshot");
    previous=b;
  }
  return d.snapshots;
}
export async function collectWood(env) {
  if(env.WOOD_ENABLED!=="true"||!env.WOOD_ARCHIVE)return;
  const requested_at_utc=new Date().toISOString(),controller=new AbortController();
  const timer=setTimeout(()=>controller.abort(),15000);
  let bytes;
  try{
    const r=await fetch(SOURCE,{method:"GET",redirect:"manual",cache:"no-store",
      headers:{Accept:"application/json","Cache-Control":"no-cache"},signal:controller.signal});
    if(r.status!==200||r.url!==SOURCE||!/json/i.test(r.headers.get("content-type")||"")||!r.body)
      throw Error("wood_upstream");
    const reader=r.body.getReader(),chunks=[];let size=0;
    while(true){const {done,value}=await reader.read();if(done)break;size+=value.length;
      if(size>65536){await reader.cancel();throw Error("wood_source_size")}chunks.push(value)}
    if(!size)throw Error("wood_source_empty");
    bytes=new Uint8Array(size);let offset=0;
    for(const chunk of chunks){bytes.set(chunk,offset);offset+=chunk.length}
  }finally{clearTimeout(timer)}
  const retrieved_at_utc=new Date().toISOString(),now=Date.parse(retrieved_at_utc);
  if(now<Date.parse(requested_at_utc))throw Error("wood_clock");
  const body_utf8=new TextDecoder("utf-8",{fatal:true,ignoreBOM:true}).decode(bytes);
  const rows=JSON.parse(body_utf8.replace(/^\uFEFF/,""));
  if(!Array.isArray(rows)||!rows.length||rows.length>31||rows.some(r=>!r||
    typeof r.Date!=="string"||!["string","number"].includes(typeof r.TAIEXTotalReturnIndex)||
    !Number.isFinite(Number(String(r.TAIEXTotalReturnIndex).replaceAll(",","")))||
    Number(String(r.TAIEXTotalReturnIndex).replaceAll(",",""))<=0))throw Error("wood_source_shape");
  const sha256=Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",bytes)),b=>b.toString(16).padStart(2,"0")).join("");
  const raw=await env.WOOD_ARCHIVE.get(KEY);
  let snapshots=(raw===null?[]:decode(raw)).filter(s=>Date.parse(s.retrieved_at_utc)>=now-RETENTION);
  if(snapshots.length&&Date.parse(snapshots.at(-1).retrieved_at_utc)>now)throw Error("wood_clock");
  if(snapshots.at(-1)?.sha256!==sha256){
    if(snapshots.length&&Date.parse(snapshots.at(-1).retrieved_at_utc)>=now)throw Error("wood_clock");
    snapshots.push({requested_at_utc,retrieved_at_utc,sha256,body_utf8});
  }
  const payload=JSON.stringify(envelope(snapshots.slice(-128)));
  if(encoder.encode(payload).length>MAX)throw Error("archive_size");
  await env.WOOD_ARCHIVE.put(KEY,payload,{expirationTtl:60*86400});
}
export async function readWood(env,origin,allowedOrigin,reply,error) {
  if(origin!==null&&origin!==allowedOrigin)return error("origin_not_allowed",403,origin);
  if(env.WOOD_ENABLED!=="true"||!env.WOOD_ARCHIVE)return error("wood_source_pending",503,origin);
  if(typeof env.LFD_RATE_LIMIT?.limit!=="function")return error("rate_limit_unconfigured",503,origin);
  try{
    if((await env.LFD_RATE_LIMIT.limit({key:"wood-read"})).success!==true)return error("rate_limited",429,origin);
    const raw=await env.WOOD_ARCHIVE.get(KEY);
    if(raw===null)return error("wood_archive_empty",503,origin);
    return reply(JSON.stringify(envelope(decode(raw).filter(s=>Date.parse(s.retrieved_at_utc)>=Date.now()-RETENTION))),200,origin);
  }catch{return error("wood_archive_unavailable",503,origin)}
}
