function drawRuntimeOverlay(){
 const fi=Number(slider.value),f=frames[fi],t=f.t;let i=0;while(i+1<payload.path.length&&payload.path[i+1][3]<=t)i++;
 if(payload.kind==='terrain'){
  const pos=p=>project(p.slice(0,3).map((x,d)=>x-O[d]-ext[d]/2));
  function path(points,color,until,dashed){cx.save();cx.strokeStyle=color;cx.lineWidth=3;cx.setLineDash(dashed?[8,5]:[]);cx.beginPath();for(let k=0;k<points.length;k++){if(until!==null&&payload.path[k][3]>until)break;const q=pos(points[k]);if(k===0)cx.moveTo(q[0],q[1]);else cx.lineTo(q[0],q[1])}cx.stroke();cx.restore()}
  if($('mission-reference').checked)path(payload.reference,'#ffffff',null,true);
  if($('mission-route').checked){path(payload.path,'#738594',null,false);path(payload.path,'#22e8f5',t,false)}
  const q=pos(payload.path[i]);cx.fillStyle=payload.phase_colors[f.phase]||'#fbbf24';cx.beginPath();cx.arc(q[0],q[1],8,0,Math.PI*2);cx.fill();
  window.TDDT_FFD_CURRENT_POSITION=payload.path[i].slice(0,3).map((x,d)=>x-O[d]-ext[d]/2);
  window.TDDT_FFD_CURRENT_CELL=payload.path[i].slice(0,3).map((x,d)=>Math.max(0,Math.min(N[d]-1,Math.floor((x-O[d])/H[d]))));
 }
 const req=payload.requests[fi];$('mission-phase').value=f.phase;$('mission-clock').textContent=t.toFixed(3)+' mission s · '+payload.phase_labels[f.phase]+' · '+f.actual_L4_consumption_cycles+(payload.kind==='terrain'?' actual Layer 4 field-consumption cycles':' direct Layer 4 body-field uses; body model is diagnostic');
 $('mission-sample').textContent=JSON.stringify({field_time_s:t,actual_source_elapsed_s:f.source_elapsed_s,source_clock_s:f.source_clock_s,phase:payload.phase_labels[f.phase],transaction_id:f.transaction_id,source_field_sha256:f.source_field_sha256,role:payload.kind==='terrain'?'Local field queried by L4/L5':'Live body model; no direct force application',display_precision:'Float32; exact Float64 source retained'},null,2);
 if(parent!==window)parent.postMessage({kind:'TDDT_FFD_MISSION_POSITION',phase:f.phase,time_s:t},'*');
 const source=payload.requests,body=payload.kind==='body';
 drawChart('inletplot',[0,1,2].map((d)=>seriesFrom(['X','Y','Z'][d],['#216b9a','#bb7138','#299673'][d],source.map(s=>[s.field_time_s,body?(d===0?s.relative_inflow_m_s:0):s.boundary_wind_flow_m_s[d]]))),timeUnit,'m/s',t);
 drawChart('thetainputplot',[seriesFrom('Derived dry theta','#216b9a',source.map(s=>[s.field_time_s,s.theta_dry_K]))],timeUnit,'K',t);
 drawChart('densityinputplot',[seriesFrom('Recorded MicroMet density','#216b9a',source.map(s=>[s.field_time_s,s.density_kg_m3]))],timeUnit,'kg/m³',t);
 drawChart('pressureinputplot',[seriesFrom('Recorded MicroMet pressure','#216b9a',source.map(s=>[s.field_time_s,s.pressure_Pa]))],timeUnit,'Pa',t);
 drawChart('consumptionplot',[seriesFrom('Actual L4 receipts','#216b9a',frames.map(s=>[s.t,payload.kind==='terrain'?s.actual_L4_consumption_cycles:s.paired_terrain_consumption_cycles]))],timeUnit,'TDOC cycles',t);
}
$('mission-phase').onchange=()=>{const i=frames.findIndex(f=>f.phase===$('mission-phase').value);if(i>=0){slider.value=i;render()}};
for(const id of ['mission-route','mission-reference'])$(id).onchange=render;

// Plot accepted-step maxima alongside saved last-step diagnostics. A flat
// maximum CFL can result from the solver's adaptive CFL controller.
const renderRuntimeOverlayBase=drawRuntimeOverlay;
drawRuntimeOverlay=function(){renderRuntimeOverlayBase();const f=frames[Number(slider.value)],t=f.t;for(const [id,key,name,unit] of [['cflplot','cfl','Advection CFL','1'],['fluxplot','relative_net_flux','Relative boundary flux','1'],['poissonplot','poisson_residual_s_inv2','Pressure residual','s⁻²']])drawChart(id,[seriesFrom('Saved last step','#216b9a',frames.map(x=>[x.t,x.diag[key]??null])),seriesFrom('Maximum accepted step in interval','#bb7138',frames.map(x=>[x.t,x.diag[key+'_interval_max']??null]))],timeUnit,unit,t)};
