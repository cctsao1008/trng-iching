// ChatGPT (#27): transport-independent Heaven and Earth transaction.
// No fetch, fallback, retry or public activation here. Provider identities are pinned.
// Adapters must enforce source identity and use native Python evidence replay.
const ACQUISITION_ORDER=Object.freeze(["Metal","Wood","Water","Fire","Earth"]);
const LINE_ORDER=Object.freeze(["Water","Earth","Wood","Fire","Metal"]);
const UNRESOLVED=new Set(["no_observation","stale","missing_endpoint","duplicate_epoch",
 "source_mismatch","off_grid","ineligible_endpoint","invalid_value","zero_change","nonfinite",
 "missing_expected_session","duplicate_date","invalid_expected_row"]);
const QRNG_IDENTITIES=Object.freeze({
 "trng.info":Object.freeze(["https://api.trng.info/random/bytes?length=3","browser_fetch"]),
 "lfdr.de":Object.freeze(["https://trng-iching-relay.chiacheng-tsao.workers.dev/qrng/lfd","cloudflare_worker_relay_v1"])
});
const SOURCES=new Set(Object.keys(QRNG_IDENTITIES));
const TIME_SEMANTICS="client request and reception, not TRNG hardware generation";
const require=(ok,code)=>{if(!ok)throw Error(code)};
const validLine=v=>[6,7,8,9].includes(v);
const utc=ms=>new Date(ms).toISOString();
const validMs=ms=>Number.isSafeInteger(ms)&&Number.isFinite(Date.parse(utc(ms)));
const stampMs=stamp=>{
 require(typeof stamp==="string"&&/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d{3}Z$/.test(stamp),"invalid_qrng_timestamp");
 const ms=Date.parse(stamp);
 require(Number.isFinite(ms)&&utc(ms)===stamp,"invalid_qrng_timestamp");
 return ms;
};
const clone=value=>JSON.parse(JSON.stringify(value));
function freeze(value){
 if(value&&typeof value==="object"){for(const item of Object.values(value))freeze(item);Object.freeze(value)}
 return value;
}

// All acquisition and assembly adapters are explicit dependencies. A preflight
// result is the symbolic bottom-to-top five lines, not an authorization token.
// A future live binding must use the actual native validators and provider
// adapters; this module is not an authorization mechanism or record writer.
export function createHeavenEarthTransaction({prepare,observe,preflight,acquireSample,assemble,now=Date.now}){
 for(const adapter of [prepare,observe,preflight,acquireSample,assemble,now])require(typeof adapter==="function","missing_adapter");
 let busy=false;const formedAnchors=new Set();
 return async function run(source){
  require(!busy,"transaction_busy");
  require(SOURCES.has(source),"invalid_qrng_source");
  busy=true;
  const summary={status:"aborted",source,events:[],domains:[],resolved_domains:0,
   five_domain_http_attempts:0,qrng_logical_attempts:0,hexagram_assembled:false,
   actual_source_use_approved:false,ready_for_production:false};
  let phase="dependency_preflight",formed=null,last=-Infinity;
  const clock=()=>{const value=now();require(validMs(value)&&value>=last,"clock_error");last=value;return value};
  try{
   await prepare();
   phase="casting_time_guard";
   const anchor=clock();summary.anchor_utc=utc(anchor);
   require(!formedAnchors.has(anchor),"duplicate_time");
   phase="five_domain_acquisition";summary.events.push(phase);
   const records=[],recordsJson=[];
   for(const domain of ACQUISITION_ORDER){
    if(domain!=="Earth")summary.five_domain_http_attempts++;
    let r,raw=null;
    try{
     // Keep native evidence JSON byte-for-byte; JS Number must not round evidence.
     raw=await observe(domain,summary.anchor_utc);
     require(typeof raw==="string"&&raw.length>0&&raw.length<=16*1024*1024,"invalid_observation_json");
     r=freeze(JSON.parse(raw));
     require(r?.domain===domain,"domain_identity");
    }catch{raw=null;r=freeze({domain,status:"incomplete",reason:"execution_failed",error_type:"observation_error"})}
    records.push(r);recordsJson.push(raw);
    summary.domains.push({domain,status:r.status,reason:r.reason});
   }
   const completed=clock();summary.five_domain_completed_at_utc=utc(completed);
   phase="five_domain_preflight";summary.events.push(phase);
   summary.resolved_domains=records.filter(r=>r.status==="candidate_resolved").length;
   if(summary.resolved_domains!==5){
    if(records.filter(r=>r.status!=="candidate_resolved").every(r=>r.status==="incomplete"&&UNRESOLVED.has(r.reason)&&!r.error_type)){
     summary.status="unresolved";summary.failure_phase=phase;summary.events.push("no_hexagram");
     return {summary:freeze(summary),formed:null};
    }
    throw Error("incomplete_five_domain_evaluation");
   }
   const ordered=Object.freeze([...recordsJson]);
   const five=freeze(clone(await preflight(ordered,summary.anchor_utc,utc(completed))));
   require(Array.isArray(five)&&five.length===5&&five.every((v,i)=>validLine(v)&&v===records.find(r=>r.domain===LINE_ORDER[i]).line),"invalid_preflight_lines");
   const before=clock();summary.preflight_completed_at_utc=utc(before);summary.events.push("five_domain_preflight_pass");
   phase="qrng_acquisition";summary.events.push(phase);summary.qrng_logical_attempts=1;
   const sample=freeze(clone(await acquireSample(source)));
   const after=clock();
   phase="qrng_response_validation";summary.events.push(phase);
   require(sample?.source===source&&sample.source_endpoint===QRNG_IDENTITIES[source][0]&&sample.source_transport===QRNG_IDENTITIES[source][1]&&typeof sample.raw_hex==="string"&&/^[0-9a-f]{6}$/.test(sample.raw_hex)&&sample.timestamp_semantics===TIME_SEMANTICS,"invalid_qrng_identity");
   const requested=stampMs(sample.request_time_utc),received=stampMs(sample.receive_time_utc);
   require(before<=requested&&requested<=received&&received<=after,"qrng_chronology");
   summary.qrng_request_time_utc=sample.request_time_utc;summary.qrng_receive_time_utc=sample.receive_time_utc;
   phase="top_line_validation";summary.events.push(phase);
   // Native adapter folds entropy and assembles, without contacting a source.
   const cast=freeze(clone(await assemble(five,sample.raw_hex)));
   require(cast?.hexagram?.lines_bottom_to_top?.length===6&&five.every((v,i)=>v===cast.hexagram.lines_bottom_to_top[i])&&validLine(cast.hexagram.lines_bottom_to_top[5])&&/^[01]{4}$/.test(cast.top_line_bits),"invalid_assembly");
   summary.events.push("top_line_validation_pass","assembly_pass");
   summary.status="assembled";summary.hexagram_assembled=true;formedAnchors.add(anchor);
   formed=freeze({anchor_utc:summary.anchor_utc,sample,records_json:LINE_ORDER.map(d=>recordsJson[records.findIndex(r=>r.domain===d)]),cast});
  }catch(e){
   summary.failure_phase=phase;summary.error_type="transaction_error";
   // Do not copy provider bodies or exception strings into saved diagnostics.
   summary.events.push("abort");
  }finally{busy=false}
  // Projection and calendar enrichment are deliberately outside this function.
  return {summary:freeze(summary),formed};
 };
}
