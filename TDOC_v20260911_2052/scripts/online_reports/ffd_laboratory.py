"""Reuse the original FFD field laboratory for recorded TDDT mission evidence."""
from pathlib import Path
import html,json,math,subprocess
import numpy as np
from .provenance import file_hash,write_json
from .insights import PHASES,COLORS


def build(out,rows,frame,grid,cache,cases,config,summary):
    if cache is None or config is None:return ''
    out=Path(out);package=config.path_value('TDDT_FFD_ROOT');template_path=package/'tools/report_template.html'
    template=template_path.read_text();p=cache['parameters'];shape=[p['n'+a] for a in 'xyz'];spacing=[p['d'+a] for a in 'xyz'];origin=[p['origin_'+a] for a in 'xyz'];a=cache['flow_heading_rad'];ca,sa=math.cos(a),math.sin(a)
    meta={'case':'TDDT recorded mission cache','shape':shape,'spacing':spacing,'origin':origin,'solid':[],
        'frame':cache['frame'],'source':'Immutable FMU cell queries from the accepted model product',
        'status':'MODEL_BACKGROUND_ONLY_UNVALIDATED','uncertainty':None,'reliability':None,
        'mission_mode':'OFFLINE_MODEL' if frame.attrs['offline'] else 'ONLINE_SITL',
        'physical_validation':False,'temporal_assumption':cache['temporal_assumption'],
        'field_time_s':cache['field']['field_time'],'mission_frame_time_is_not_solver_evolution':True}
    scalar=cache.get('cell_scalar_samples',{});cells=[]
    scalar_map={4:'query_theta',5:'query_pressure',31:'query_N2',36:'query_input_density',37:'query_input_RH',39:'query_input_cov_uu',40:'query_input_cov_vv',41:'query_input_cov_ww',42:'query_input_cov_uv',43:'query_input_cov_uw',44:'query_input_cov_vw',28:'query_background_pressure'}
    # Match the original package's field-column contract exactly. Unsupported
    # channels remain null; no vortices, pressure or uncertainty are invented.
    for i,cell in enumerate(cache['cell_velocity_samples']):
        values=[None]*49;values[:3]=cell[3:];values[3]=float(np.linalg.norm(cell[3:]));values[7]=max(0.,cell[5]);values[8]=max(0.,-cell[5])
        for index,key in scalar_map.items():
            if key in scalar:values[index]=scalar[key][i]
        cells.append(values)
    selected=set(np.linspace(0,len(rows)-1,min(80,len(rows)),dtype=int).tolist())
    for phase in dict.fromkeys(frame.phase):
        indices=np.flatnonzero(frame.phase.to_numpy()==phase);selected.update([int(indices[0]),int(indices[len(indices)//2]),int(indices[-1])])
    selected=sorted(selected);frames=[]
    for i in selected:
        frames.append({'t':float(frame.time_s.iloc[i]),'cells':cells,'diag':{'div_rms_s_inv':cache['field']['div_rms']},
            'phase':rows[i]['phase'],'transaction_id':rows[i]['transaction_id'],'cache_field_time_s':cache['field']['field_time']})
    def position(n,e,z):return [ca*n+sa*e,-sa*n+ca*e,z]
    path=[position(*r['L2']['navigation']['position_ned_m'][:2],-r['L2']['navigation']['position_ned_m'][2])+[float(t),r['phase'],r['transaction_id']] for r,t in zip(rows,frame.time_s)]
    reference=[position(float(n),float(e),float(z)-frame.attrs['origin']['altitude_msl_m']) for n,e,z in zip(frame.north_m,frame.east_m,frame.altitude_msl_m)]
    geometry={'shape':shape,'spacing':spacing,'origin':origin,'vertices':[],'triangles':[],'kind':'dem-context-only'}
    if grid:
        east=np.array(grid['east_m'],dtype=float);north=np.array(grid['north_m'],dtype=float);z=np.array(grid['elevation_msl_m'],dtype=float)
        if east.ndim==north.ndim==1:east,north=np.meshgrid(east,north)
        step=max(1,int(math.ceil(max(z.shape)/55)));east=east[::step,::step];north=north[::step,::step];z=z[::step,::step]
        remap={}
        for index,(n,e,h) in enumerate(zip(north.flat,east.flat,z.flat)):
            if not np.isfinite([n,e,h]).all():continue
            remap[index]=len(geometry['vertices']);geometry['vertices'].append(position(float(n),float(e),float(h)-frame.attrs['origin']['altitude_msl_m']))
        ny,nx=z.shape
        for j in range(ny-1):
            for i in range(nx-1):
                k=j*nx+i
                if all(q in remap for q in [k,k+1,k+nx,k+nx+1]):geometry['triangles'].extend([[remap[q] for q in [k,k+1,k+nx]],[remap[q] for q in [k+1,k+nx+1,k+nx]]])
    context={'source_cycles':len(rows),'rendered_frames':len(frames),'cell_count':len(cells),'source_field_sha256':file_hash(Path(next(v['L3']['specialists']['twins']['DT4']['outputs']['field_ref'] for v in rows if v['L3']['specialists']['twins'].get('DT4',{}).get('outputs')))),
        'template_sha256':file_hash(template_path),'phase_labels':PHASES,'phase_colors':COLORS,'source_kind':'MODEL_CACHE_QUERY','field_solver_time_s':cache['field']['field_time'],'physical_reference_is_navigation_input':False,'mesh_frame_registration':None}
    title='Recorded mission flow laboratory: consumed field, route and DEM'
    banner='<div class="panel"><h1>'+title+'</h1><p>Mission-clock views of the actual accepted steady field; changing this slider does not claim new CFD evolution. The cyan route is the MESA query trajectory. The white route is independent '+('model' if frame.attrs['offline'] else 'JSBSim')+' evaluation only. DEM is a reference surface, not a solved boundary or a qualified contact datum.</p><label>Flight phase <select id="mission-phase">'+''.join('<option value="'+name+'">'+PHASES.get(name,name)+'</option>' for name in dict.fromkeys(frame.phase))+'</select></label><label><input id="mission-route" type="checkbox" checked> MESA query route</label> <label><input id="mission-reference" type="checkbox" checked> Independent evaluation route</label><p id="mission-clock" style="font-weight:600"></p><details><summary>Transaction, coordinate and source-hash details</summary><pre id="mission-sample"></pre></details></div>'
    payload='const meta='+json.dumps(meta)+';const frames='+json.dumps(frames,separators=(',',':'),allow_nan=False)+';const perf=null;const auditManifest=[];const timeScale=1;const timeUnit="mission s";const initialView="combined";const referenceGeometry='+json.dumps(geometry,allow_nan=False)+';const missionCells='+json.dumps([(r['L3']['specialists']['twins']['DT4'].get('outputs') or {}).get('query_cell_ijk') for r in rows],separators=(',',':'))+';const missionPath='+json.dumps(path,separators=(',',':'))+';const missionReference='+json.dumps(reference,separators=(',',':'))+';const missionContext='+json.dumps(context)+';'
    script='''
window.TDDT_MISSION_LAB=missionContext;
function drawMissionPath(){
 const c=$('view').getContext('2d'),t=frames[Number(slider.value)].t;
 const point=p=>project(p.slice(0,3).map((x,d)=>x-O[d]-ext[d]/2));
 function path(points,color,until,dashed){c.save();c.strokeStyle=color;c.lineWidth=2;c.setLineDash(dashed?[5,4]:[]);c.beginPath();let started=false;for(let i=0;i<points.length;i++){if(until!==null&&missionPath[i][3]>until)break;const q=point(points[i]);if(!started)c.moveTo(q[0],q[1]);else c.lineTo(q[0],q[1]);started=true;}c.stroke();c.restore();}
 if($('mission-reference').checked)path(missionReference,'#ffffff',null,true);
 if($('mission-route').checked){path(missionPath,'#657c8c',null,false);path(missionPath,'#38e2f3',t,false);}
 let i=0;while(i+1<missionPath.length&&missionPath[i+1][3]<=t)i++;const q=point(missionPath[i]);c.fillStyle=missionContext.phase_colors[missionPath[i][4]]||'#ffb652';c.beginPath();c.arc(q[0],q[1],6,0,Math.PI*2);c.fill();
 window.TDDT_FFD_CURRENT_CELL=missionCells[i];
 window.TDDT_FFD_CURRENT_POSITION=missionPath[i].slice(0,3).map((x,d)=>x-O[d]-ext[d]/2);
 $('mission-phase').value=missionPath[i][4];
 if(parent!==window)parent.postMessage({kind:'TDDT_FFD_MISSION_POSITION',phase:missionPath[i][4],time_s:t},'*');
 $('mission-clock').textContent=t.toFixed(2)+' mission s · '+missionContext.phase_labels[missionPath[i][4]]+' · '+missionContext.cell_count+' recorded field cells';
 $('mission-sample').textContent=JSON.stringify({mission_time_s:t,phase:missionContext.phase_labels[missionPath[i][4]],transaction_id:missionPath[i][5],flow_XYZ_m:missionPath[i].slice(0,3),cache_solver_time_s:missionContext.field_solver_time_s,field_sha256:missionContext.source_field_sha256,physical_validation:false},null,2);
}
$('mission-phase').onchange=()=>{const name=$('mission-phase').value;const i=frames.findIndex(f=>f.phase===name);if(i>=0){slider.value=i;render();}};
for(const id of ['mission-route','mission-reference'])$(id).onchange=render;
$('reference').checked=true;$('vectors').checked=true;render();
'''
    lab=template.replace('<h1>FFD-EORT',banner+'<h1>FFD-EORT',1).replace('/*DATA*/',payload).replace("if($('reference').checked)drawReference();","if($('reference').checked)drawReference();drawMissionPath();")
    # Define the overlay before the original template's first render call.
    lab=lab.replace('let point=decode(',script.split("$('mission-phase').onchange")[0]+'\nlet point=decode(',1)
    lab=lab.rsplit('</script>',1);lab='</script>'.join([lab[0]+script[script.index("$('mission-phase').onchange"):],lab[1]])
    from .ffd_suite import enhance_viewer,portal
    lab=enhance_viewer(lab,mission=True)
    target=out/'assets/ffd_mission_laboratory.html';target.parent.mkdir(exist_ok=True);target.write_text(lab)
    write_json(out/'FFD_LABORATORY_SCOPE.json',context)
    # Use the package CLI and its unchanged report template for every fresh
    # mission-conditioned body experiment, including all stored local frames.
    binary=package/'build/profiles'/config.profile/'ffd_eort';links=[]
    for case in cases:
        if case['status']!='PASS':continue
        directory=out/case['directory'];root=directory.parent;identity=case['identity'];custom=root/'mission_template.html'
        scope='<div class="panel"><h2>'+html.escape(PHASES.get(identity['phase'],identity['phase']))+' — mission-conditioned Phoenix experiment</h2><p>Conditioned at mission t='+str(identity['mission_time_s'])+' s; transaction '+html.escape(identity['source_transaction_id'])+'. The slider below is local solver time, not mission time. Mesh XYZ has no verified FRD registration; inlet direction is package +X. This post-run diagnostic was not used for guidance.</p></div>'
        custom.write_text(template.replace('<h1>FFD-EORT',scope+'<h1>FFD-EORT',1));output=directory/'laboratory.html'
        with (root/'laboratory.log').open('w') as log:
            proc=subprocess.run([str(binary),'report','--case','phoenix','--root',str(root),'--output',str(output),'--template',str(custom)],cwd=package,stdout=log,stderr=subprocess.STDOUT,timeout=90)
        if proc.returncode:raise RuntimeError('FFD package laboratory generation failed: '+str(root/'laboratory.log'))
        output.write_text(enhance_viewer(output.read_text(),mission=False))
        links.append('<a href="'+output.relative_to(out).as_posix()+'">'+html.escape(PHASES.get(identity['phase'],identity['phase']))+' body-field laboratory</a>')
    return portal(out,context,cases,summary)
