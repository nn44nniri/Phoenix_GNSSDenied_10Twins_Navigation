"""Render fields actually produced by DT4 during TDOC; never run CFD here."""
from pathlib import Path
from collections import Counter
import base64,csv,gzip,hashlib,html,json,math
import numpy as np
from .provenance import file_hash,write_json
from .insights import PHASES,COLORS
from .ffd_suite import enhance_viewer,VIEWS


def load_field(item):
    p=Path(item['path']);raw=p.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=item['sha256']:raise ValueError('Produced DT4 field hash changed')
    unpacked=gzip.decompress(raw) if p.suffix=='.gz' else raw
    if item.get('uncompressed_sha256') and hashlib.sha256(unpacked).hexdigest()!=item['uncompressed_sha256']:raise ValueError('DT4 raw field hash mismatch')
    return json.loads(unpacked)


def build(out,rows,frame,grid,config,summary):
    out=Path(out);packets=[((r['L3'].get('specialists') or {}).get('twins',{}).get('DT4',{}).get('outputs') or {}) for r in rows]
    roots={x['live_root'] for x in packets if x.get('live_root')}
    if len(roots)!=1:raise ValueError('Expected one actual persistent DT4 source run')
    root=Path(roots.pop());run=json.loads((root/'RUN.json').read_text());spec=json.loads(Path(run['assets']).read_text())
    expected_clock=summary.get('native_session_id') or summary['run_id']
    if run['clock_id']!=expected_clock:raise ValueError('FFD source clock/session differs from this mission')
    if file_hash(Path(run['assets']))!=run['assets_sha256']:raise ValueError('FFD source asset identity changed')
    if run.get('status')!='PASS':raise ValueError('Persistent DT4 run is incomplete: '+str(root))
    index=[json.loads(l) for l in (root/'INDEX.jsonl').read_text().splitlines()];requests=[json.loads(l) for l in (root/'REQUESTS.jsonl').read_text().splitlines()]
    times=[x['field_time_s'] for x in index]
    if not times or times[0]!=0 or max(np.diff(times),default=0)>1.000001:raise ValueError('DT4 field timeline does not cover every mission second')
    counts=Counter();receipt=[];queries=[]
    for r,t,p in zip(rows,frame.time_s,packets):
        assessment=r['L4'].get('dec_assessment') or {};candidate=r['L5'].get('FFD_environmental_constraint_consumed') or {};consumed='DT4' in assessment.get('consumed_twins',[])
        item={'transaction_id':r['transaction_id'],'time_s':float(t),'phase':r['phase'],'field_index':p.get('field_index'),'field_sha256':p.get('field_sha256'),'field_time_s':p.get('field_time_s'),'source_timestamp_s':p.get('source_timestamp_s'),'field_age_s':p.get('field_age_s'),'query_covered':p.get('query_covered'),'query_cell_ijk':p.get('query_cell_ijk'),'DT4_L4_consumed':consumed,'L4_L5_assessment_equal':assessment==r['L5'].get('dec_assessment_consumed'),'environment_constraint_used':candidate.get('consumed') is True,'candidate_constraint_field_matches':candidate.get('field_sha256')==p.get('field_sha256') if candidate.get('consumed') else None,'physical_independent_validation':False}
        receipt.append(item);queries.append({**item,'wind_neu_m_s':p.get('wind_neu_m_s')})
        if consumed and p.get('field_sha256'):counts[p['field_sha256']]+=1
    with (out/'FFD_DECISION_RECEIPTS.jsonl').open('w') as f:
        for d in receipt:f.write(json.dumps(d)+'\n')
    write_json(out/'FFD_QUERY_HISTORY.json',queries)
    with (out/'FFD_RUNTIME_PARTICIPATION.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(receipt[0]));writer.writeheader();writer.writerows(receipt)
    for d in index:d['actual_L4_consumption_cycles']=counts[d['terrain']['sha256']]
    step_statistics={}
    for kind in ('terrain','body'):
        step_rows=list(csv.DictReader((root/kind/'steps.csv').open()))
        stats={};ends=np.array([float(r['t1_s']) for r in step_rows]);previous=-1e-9
        for record in index:
            stamp=record['field_time_s'];start=int(np.searchsorted(ends,previous+1e-8,side='right'));stop=int(np.searchsorted(ends,stamp+1e-8,side='right'));segment=step_rows[start:stop]
            stats[record['index']]={'accepted_steps':len(segment),**{key+'_interval_max':max((float(r[key]) for r in segment),default=None) for key in ['cfl','relative_net_flux','poisson_residual_s_inv2']}}
            previous=stamp
        step_statistics[kind]={'intervals':stats,'total_accepted_steps':len(step_rows),'source_sha256':file_hash(root/kind/'steps.csv')}

    scope={'schema':'DT4-produced-runtime-fields-v1','run_id':summary['run_id'],'model_id':summary['model_id'],'mission_mode':summary.get('mode'),'source_run':str(root),'source_run_sha256':file_hash(root/'RUN.json'),'source_index_sha256':file_hash(root/'INDEX.jsonl'),'source_request_sha256':file_hash(root/'REQUESTS.jsonl'),'binary_sha256':run['binary_sha256'],'source_cycles':len(rows),'field_frames':len(index),'first_field_time_s':times[0],'last_field_time_s':times[-1],'maximum_field_gap_s':max(np.diff(times),default=0),'accepted_internal_steps':{k:step_statistics[k]['total_accepted_steps'] for k in ('terrain','body')},'viewer_sources_sha256':{name:file_hash(Path(__file__).with_name(name)) for name in ('ffd_runtime_viewer.js','ffd_runtime_overlay.js')},'cells_by_kind':{k:index[0][k]['cells'] for k in ('terrain','body')},'runtime_production':True,'post_run_solver_calls':0,'L4_consumption_cycles':sum(x['DT4_L4_consumed'] for x in receipt),'L5_environment_constraint_cycles':sum(x['environment_constraint_used'] for x in receipt),'unique_consumed_fields':len(counts),'field_age_p95_s':(float(np.percentile([p['field_age_s'] for p in packets if p.get('field_age_s') is not None],95)) if any(p.get('field_age_s') is not None for p in packets) else None),'physical_validation':False,'body_mesh_FRD_registration':None,'diagnostic_guidance_coupled':False,'body_role':'Live source CFD response to causal relative-inflow magnitude; native +X assumption, no direct force application','terrain_role':'Evolving terrain-masked field queried by L4/L5 at MESA location; not an independent observation','numerical_model':'Existing source 3D MAC projection, SL_LINEAR, Smagorinsky; coarse prototype','full_formalism':False,'display_precision':'Float32 channels for display; exact source Float64 JSON preserved and hashed'}
    scope['delivery_latency_s']={kind:{'max':max((x[kind].get('received_monotonic_s',x.get('received_monotonic_s',0))-q.get('request_monotonic_s',x[kind].get('received_monotonic_s',0)) for x,q in zip(index,requests)),default=None)} for kind in ('terrain','body')}
    write_json(out/'FFD_RUNTIME_SCOPE.json',scope);write_json(out/'FFD_LABORATORY_SCOPE.json',{**scope,'cell_count':index[0]['terrain']['cells'],'grid_shape':json.loads((root/'terrain/meta.json').read_text())['shape'],'rendered_frames':len(index)})
    write_json(out/'FFD_VISUAL_SCOPE.json',{'runtime_fields':scope,'diagnostic_cases':[],'diagnostic_guidance_coupled':False,'body_mesh_FRD_registration':None,'numerical_validation_is_physical_validation':False,'counterfactual_guidance_ablation':'NOT_RUN'})
    write_json(out/'FFD_CONSUMED_FIELD.json',{'schema':'DT4-runtime-consumed-field-index-v1','frames':index,'actual_consumption_counts':dict(counts),'source':str(root)})
    a=spec['flow_heading_rad'];ca,sa=math.cos(a),math.sin(a);origin=rows[0]['L3']['origin']
    def xyz(n,e,z):return [ca*n+sa*e,-sa*n+ca*e,z]
    path=[xyz(*r['L2']['navigation']['position_ned_m'][:2],origin['altitude_msl_m']-r['L2']['navigation']['position_ned_m'][2])+[float(t),r['phase'],r['transaction_id']] for r,t in zip(rows,frame.time_s)]
    reference=[xyz(float(n),float(e),float(z)) for n,e,z in zip(frame.north_m,frame.east_m,frame.altitude_msl_m)]
    write_json(out/'FFD_RUNTIME_SOURCE_INDEX.json',{'run':run,'frames':index,'requests':requests})
    for kind in ('terrain','body'):
        tensor_path=out/('FFD_'+kind+'_tensor.tmp');tensor=np.memmap(tensor_path,mode='w+',dtype='<f4',shape=(len(index),index[0][kind]['cells'],49));metadata=[];summaries=[[] for _ in range(49)];limits=np.array([[np.inf,-np.inf] for _ in range(49)],float)
        for fi,(rec,req) in enumerate(zip(index,requests)):
            d=load_field(rec[kind]);arr=np.array([[np.nan if v is None else v for v in cell] for cell in d['cells']],dtype=np.float32)
            if arr.shape[1]!=49:raise ValueError('DT4 source column contract differs')
            tensor[fi,:,:]=arr;diag={**d['diag'],**step_statistics[kind]['intervals'][rec['index']]}
            if d['t']==0:diag={**diag,'cfl':None,'step_ms':None}
            metadata.append({'t':d['t'],'diag':diag,'phase':req['phase'],'transaction_id':req['transaction_id'],'source_clock_s':req['source_clock_s'],'source_elapsed_s':req['source_elapsed_s'],'actual_L4_consumption_cycles':rec['actual_L4_consumption_cycles'] if kind=='terrain' else 0,'paired_terrain_consumption_cycles':rec['actual_L4_consumption_cycles'],'source_field_sha256':rec[kind]['sha256'],'worker_wall_s':rec['worker_wall_s']})
            for k in range(49):
                vals=arr[:,k];vals=vals[np.isfinite(vals)];lo=float(vals.min()) if len(vals) else None;hi=float(vals.max()) if len(vals) else None
                if vals.size:limits[k,0]=min(limits[k,0],lo);limits[k,1]=max(limits[k,1],hi)
                summaries[k].append({'t':d['t'],'min':lo,'max':hi,'mean':float(np.mean(vals,dtype=np.float64)) if len(vals) else None,'count':len(vals)})
        tensor.flush()
        folder=out/'assets'/('ffd_'+kind+'_channels');folder.mkdir(parents=True,exist_ok=True);channel_hashes={}
        for k in range(49):
            if not np.isfinite(limits[k,0]):continue
            raw=np.ascontiguousarray(tensor[:,:,k],dtype='<f4').tobytes();packed=base64.b64encode(gzip.compress(raw,compresslevel=6,mtime=0)).decode();target=folder/f'channel_{k:02d}.js';target.write_text('window.TDDT_FFD_CHANNELS=window.TDDT_FFD_CHANNELS||{};window.TDDT_FFD_CHANNELS['+str(k)+']='+json.dumps(packed)+';');channel_hashes[target.name]=file_hash(target)
        del tensor
        tensor_path.unlink()
        meta=json.loads((root/kind/'meta.json').read_text());geometry=json.loads((root/kind/'report_geometry.json').read_text())
        if kind=='terrain' and grid:
            east,north=np.meshgrid(np.asarray(grid['east_m']),np.asarray(grid['north_m']));height=np.array(grid['elevation_msl_m'],float);vertices=[];remap={}
            for i,(n,e,z) in enumerate(zip(north.flat,east.flat,height.flat)):
                if not np.isfinite([n,e,z]).all():continue
                remap[i]=len(vertices);vertices.append(xyz(float(n),float(e),float(z)))
            triangles=[];ny,nx=height.shape
            for j in range(ny-1):
                for i in range(nx-1):
                    k=j*nx+i
                    for face in ([k,k+1,k+nx],[k+1,k+nx+1,k+nx]):
                        if all(v in remap for v in face):triangles.append([remap[v] for v in face])
            geometry={**geometry,'vertices':vertices,'triangles':triangles,'display_note':'Higher-resolution source DEM reference; actual numerical mask remains the declared coarse voxel grid'}

        payload={'meta':meta,'frames':metadata,'limits':[[float(v) if np.isfinite(v) else None for v in x] for x in limits],'summaries':summaries,'field_cells':metadata and index[0][kind]['cells'],'channel_folder':('ffd_terrain_channels' if kind=='terrain' else '../../assets/ffd_body_channels'),'scope':scope,'kind':kind,'phase_labels':PHASES,'phase_colors':COLORS,'path':path,'reference':reference,'geometry':geometry,'requests':[{k:x[k] for k in ['field_time_s','source_elapsed_s','boundary_wind_flow_m_s','relative_inflow_m_s','theta_dry_K','density_kg_m3','pressure_Pa','phase','transaction_id']} for x in requests]}
        target=out/'assets/ffd_mission_laboratory.html' if kind=='terrain' else out/'ffd_diagnostics/body/laboratory.html';target.parent.mkdir(parents=True,exist_ok=True)
        viewer(config,target,payload,kind=='terrain')
        write_json(folder/'MANIFEST.json',{'encoding':'gzip base64 little-endian Float32; row-major [frame,fluid_cell]','files':channel_hashes,'source_unchanged':True})
    portal(out,scope,requests,index,summary)
    return scope


def viewer(config,target,payload,mission):
    package=config.path_value('TDDT_FFD_ROOT');template=(package/'tools/report_template.html').read_text();geometry=payload['geometry']
    # A higher-resolution reference DEM is available independently of the coarse
    # numerical mask. Its frame/grid association remains explicit in metadata.
    title='Terrain and mission: actual evolving DT4 field' if mission else 'Phoenix body: actual evolving DT4 field'
    banner='<div class="panel"><h1>'+title+'</h1><p>Actual fields produced during the TDOC loop, one saved frame per mission second plus the final endpoint. No post-run CFD reconstruction. Numerical time is mission elapsed time. Body geometry registration and physical validation remain unavailable.</p><label>Mission phase <select id="mission-phase">'+''.join('<option value="'+name+'">'+PHASES.get(name,name)+'</option>' for name in dict.fromkeys(f['phase'] for f in payload['frames']))+'</select></label><p id="mission-clock"></p><pre id="mission-sample"></pre><label><input id="mission-route" type="checkbox" checked> MESA route</label><label><input id="mission-reference" type="checkbox" checked> Independent evaluation route</label></div>'
    document=template.replace('<h1>FFD-EORT',banner+'<h1>FFD-EORT',1).replace('</style>','#view{height:auto;aspect-ratio:15/8}</style>',1)
    inputs='<div class="panel"><h2>Actual source boundary inputs and TDOC consumption</h2><p>These are the recorded source jobs. Density is a fixed Boussinesq reference in the PDE; its live source history is shown separately. Zero external heat/acceleration means no such model input was supplied, not a measured zero. Numerical conservation residuals near zero are expected.</p><div class="plotgrid">'+''.join('<div><b>'+title+'</b><canvas id="'+key+'" width="620" height="260"></canvas></div>' for key,title in [('inletplot','Applied boundary wind in declared grid axes'),('thetainputplot','Dry potential-temperature boundary derived from p/rho'),('densityinputplot','MicroMet density source history'),('pressureinputplot','MicroMet pressure source history'),('consumptionplot','Actual consumption of each produced terrain field')])+'</div></div>'
    document=document.replace('<div class="panel"><b>Frame diagnostics</b>',inputs+'<div class="panel"><b>Frame diagnostics</b>',1)

    prelude='const payload='+json.dumps(payload,separators=(',',':'),allow_nan=False)+';\n'+(Path(__file__).with_name('ffd_runtime_viewer.js')).read_text()+'\n'
    document=document.replace('/*DATA*/',prelude)
    start=document.index('const limits=fields.map(');end=document.index('\nfunction project',start);document=document[:start]+'const limits=payload.limits.map(v=>[v[0]===null?Infinity:v[0],v[1]===null?-Infinity:v[1]]);'+document[end:]
    start=document.index('const summaryCache=');end=document.index('\nfunction seriesFrom',start);document=document[:start]+'function summary(k){return payload.summaries[k]}'+document[end:]
    document=document.replace("fmt(pointcell?.[i])","(payload.limits[i][0]!==null&&!channels.has(i)?'Stored: select this channel':fmt(pointcell?.[i]))")
    document=document.replace('renderAnalysis(f,k,idx)}',"renderAnalysis(f,k,idx);drawRuntimeOverlay()}")
    # Definitions must precede the original template's first render call.
    hook=(Path(__file__).with_name('ffd_runtime_overlay.js')).read_text();document=document.replace('let point=decode(',hook+'\nlet point=decode(',1)
    document=enhance_viewer(document,mission=mission)
    document=document.replace('Math.ceil(geometry.triangles.length/8000)','Math.ceil(geometry.triangles.length/50000)')
    document=document.replace('s=zoom*390/maxdim', 's=zoom*Math.min(cv.width*.76,cv.height*1.4)/maxdim').replace('width="1200" height="540"','width="1800" height="960"')
    document=document.replace("window.addEventListener('message',event=>", "window.addEventListener('message',async event=>").replace('sel.value=String(field);','await ensureChannel(field);sel.value=String(field);')
    document=document.replace('if(!false)slider.value=slider.max;render();','render();').replace('if(!true)slider.value=slider.max;render();','render();')
    document=document.replace("const field=v.endsWith('extensions')?36:","const field=v.endsWith('extensions')?0:")
    # All JS remains in one async closure so local file script loading works in
    # browsers without server/CORS workarounds. Only one channel is fetched on demand.
    start=document.index('<script>');end=document.rindex('</script>');script=document[start+8:end]
    final="\nsel.onchange=async()=>{await ensureChannel(Number(sel.value));render()};window.TDDT_FFD_CHANNEL_SELECT=async k=>{await ensureChannel(k);sel.value=k;render();return true};window.TDDT_FFD_RUNTIME_READY=true;render();if(parent!==window)parent.postMessage({kind:'TDDT_FFD_BOOT_READY'},'*');\n"
    document=document[:start]+'<script>async function boot(){'+script+final+'}\nboot().catch(e=>{document.getElementById("warning").textContent="Field loading failed: "+e;window.TDDT_FFD_ERROR=String(e)});'+document[end:]
    target.write_text(document)


def portal(out,scope,requests,index,summary):
    views=[{'id':i,'label':l,'reference':r} for i,l,r in VIEWS];phases=list(dict.fromkeys(x['phase'] for x in requests));payload={'schema':'TDDT-FFD-runtime-report-v3','views':views,'scope':scope,'phases':phases,'times':[x['field_time_s'] for x in index],'mode':summary['mode'],'run_id':summary['run_id']}
    content='''<!doctype html><html lang="en" data-ffd-report-version="2"><meta charset="utf-8"><title>FFD full mission runtime fields</title><style>body{margin:0;font:15px system-ui;background:#edf2f7;color:#172b3c}header{padding:18px;background:#122a3b;color:white}header a{color:#8fd5ff}button,select{font:inherit;padding:8px;margin:3px;background:white;border:1px solid #a8b8c5;border-radius:5px}button[aria-selected=true]{background:#146c94;color:white}.bar{padding:9px 18px;background:white;border-bottom:1px solid #ccd8df;display:flex;gap:9px;flex-wrap:wrap;align-items:center}#viewer{width:100%;height:calc(100vh - 210px);min-height:850px;border:0}#scope{padding:10px 18px;background:#fff7e8}pre{white-space:pre-wrap;overflow-wrap:anywhere}details{padding:12px;background:white}</style><header><h1>FFD: fields produced during the complete TDDT mission</h1><p id="run-kind"></p><a href="MISSION_MANAGEMENT_DASHBOARD.html">Mission</a> · <a href="FFD_RUNTIME_SCOPE.json">Production and consumption scope</a> · <a href="FFD_RUNTIME_PARTICIPATION.csv">Every decision receipt</a></header><div class="bar" id="views"></div><div class="bar"><label>Mission phase <select id="phase"></select></label><span id="context"></span><a id="standalone" target="_blank">Open current view separately</a></div><div id="scope"></div><iframe id="viewer" title="Actual DT4 full mission field laboratory"></iframe><details><summary>Provenance and limitations</summary><pre id="provenance"></pre><p>Actual evolving source-solver fields, not repeated steady frames or post-run experiments. Numerical conservation residuals can legitimately remain near zero. Uniform or zero model inputs are identified as model assumptions; missing measured thermal flux, wall calibration, rotor wakes, RH and covariance are not invented. The coarse body grid is not validated aerodynamic CFD. Body inflow is the causal relative speed magnitude in native +X because mesh-to-FRD registration is unavailable. Terrain is a real DEM-derived voxel boundary; its Native contact datum remains unqualified.</p></details><script>const DATA=PAYLOAD;window.TDDT_FFD_REPORT=DATA;const $=x=>document.getElementById(x);$('run-kind').textContent=(DATA.mode==='OFFLINE_SE'?'Independent Offline model':DATA.mode==='ONLINE_JSBSIM'?'Online JSBSim SITL':'Unqualified recorded-input probe')+' · '+DATA.run_id;let current='dem',time=0,loaded='';for(const v of DATA.views){const b=document.createElement('button');b.textContent=v.label;b.dataset.view=v.id;b.dataset.reference=v.reference;b.onclick=()=>show(v.id);$('views').append(b)}for(const p of DATA.phases){const o=document.createElement('option');o.value=p;o.textContent=p.replaceAll('_',' ');$('phase').append(o)}$('provenance').textContent=JSON.stringify(DATA,null,2);function send(){const v=DATA.views.find(v=>v.id===current);$('viewer').contentWindow.postMessage({kind:'TDDT_FFD_VIEW',view:current,label:v.label,phase:$('phase').value,mission_time:time},'*')}function show(v){current=v;const body=v.startsWith('phoenix')||v==='verification',url=body?'ffd_diagnostics/body/laboratory.html':'assets/ffd_mission_laboratory.html';$('standalone').href=url;$('scope').textContent=(body?'LIVE BODY MODEL':'LIVE TERRAIN FIELD')+' · 0–'+DATA.scope.last_field_time_s.toFixed(3)+' mission s · '+DATA.scope.field_frames+' actual produced frames · no post-run CFD';$('context').textContent=DATA.scope.L4_consumption_cycles+' Layer 4 receipts · '+DATA.scope.L5_environment_constraint_cycles+' Layer 5 environmental constraints';for(const b of $('views').children)b.setAttribute('aria-selected',b.dataset.view===v);if(loaded!==url){loaded=url;$('viewer').onload=send;$('viewer').src=url}else send();window.TDDT_FFD_STATE={view:v,current_source:url,phase:$('phase').value,mission_cycles:DATA.scope.source_cycles,reference_name:DATA.views.find(x=>x.id===v).reference}}
$('phase').onchange=()=>{time=null;send()};window.addEventListener('message',e=>{if(e.source!==$('viewer').contentWindow)return;if(e.data?.kind==='TDDT_FFD_BOOT_READY')send();if(e.data?.kind==='TDDT_FFD_READY')window.TDDT_FFD_RENDER=e.data;if(e.data?.kind==='TDDT_FFD_MISSION_POSITION'){time=e.data.time_s;$('phase').value=e.data.phase;if(window.TDDT_FFD_STATE){window.TDDT_FFD_STATE.phase=e.data.phase;window.TDDT_FFD_STATE.field_time_s=time}}});show('dem');</script></html>'''.replace('PAYLOAD',json.dumps(payload,separators=(',',':')))
    (out/'FFD_FLOW_3D_REPORT.html').write_text(content)
