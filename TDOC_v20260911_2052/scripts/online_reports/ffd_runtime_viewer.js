const meta=payload.meta,frames=payload.frames,perf=payload.scope,auditManifest=[],timeScale=1,timeUnit='mission s',initialView='combined',referenceGeometry=payload.geometry;
const channels=new Map(),pendingChannels=new Map(),fieldCells=payload.field_cells;
async function ensureChannel(k){
 if(channels.has(k)||payload.limits[k][0]===null)return;
 if(!pendingChannels.has(k))pendingChannels.set(k,(async()=>{
  await new Promise((ok,fail)=>{const s=document.createElement('script');s.src=payload.channel_folder+'/channel_'+String(k).padStart(2,'0')+'.js';s.onload=ok;s.onerror=()=>fail(Error('Missing recorded channel '+k));document.head.append(s)});
  const packed=atob(window.TDDT_FFD_CHANNELS[k]);delete window.TDDT_FFD_CHANNELS[k];const bytes=Uint8Array.from(packed,c=>c.charCodeAt(0));const stream=new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'));const data=new Float32Array(await new Response(stream).arrayBuffer());
  if(data.length!==frames.length*fieldCells)throw Error('Recorded channel shape mismatch');channels.set(k,data);
  // Keep velocity channels plus the selected extra channel; older channels can
  // be reloaded without retaining the entire mission tensor in browser RAM.
  for(const old of channels.keys())if(channels.size>8&&old>3&&old!==k){channels.delete(old);pendingChannels.delete(old)}
 })());
 await pendingChannels.get(k);
}
function sampleValue(f,c,k){const a=channels.get(k);if(!a)return null;const v=a[f*fieldCells+c];return Number.isFinite(v)?v:null}
function cellAt(f,c){return new Proxy({length:49},{get:(o,k)=>typeof k==='string'&&/^\d+$/.test(k)?sampleValue(f,c,Number(k)):o[k]})}
frames.forEach((f,fi)=>{f.cells=new Proxy({length:fieldCells,map(fn){return Array.from({length:fieldCells},(_,i)=>fn(cellAt(fi,i),i))},*[Symbol.iterator](){for(let i=0;i<fieldCells;i++)yield cellAt(fi,i)}},{get:(o,k)=>typeof k==='string'&&/^\d+$/.test(k)?cellAt(fi,Number(k)):o[k]})});
await Promise.all([0,1,2,3].map(ensureChannel));
window.TDDT_MISSION_LAB={...payload.scope,cell_count:fieldCells,rendered_frames:frames.length,source_kind:'ACTUAL_DT4_RUNTIME_FIELDS',field_solver_time_s:null};
window.TDDT_FFD_PANEL_DATA_COUNTS=Object.fromEntries(['div_rms_s_inv','cfl','relative_net_flux','poisson_residual_s_inv2','step_ms','kinetic_energy_J'].map(k=>[k,frames.filter(f=>Number.isFinite(f.diag[k])).length]));
window.TDDT_FFD_TIMELINE=frames.map(f=>f.t);
