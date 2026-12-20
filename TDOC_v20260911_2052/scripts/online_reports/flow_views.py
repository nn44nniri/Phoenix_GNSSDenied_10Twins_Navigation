"""FFD views with a strict separation between consumed fields and new diagnostics."""
import csv,json,math,os,subprocess
from pathlib import Path
import numpy as np
import plotly.graph_objects as go
from scipy.spatial.transform import Rotation
from plotly.subplots import make_subplots
from .provenance import write_json,file_hash
from .insights import PHASES,COLORS,figure


def cone(xyz,uvw,name,length=1.,**extra):
    return go.Cone(x=xyz[:,0].tolist(),y=xyz[:,1].tolist(),z=xyz[:,2].tolist(),
        u=uvw[:,0].tolist(),v=uvw[:,1].tolist(),w=uvw[:,2].tolist(),name=name,
        sizemode='absolute',sizeref=length,anchor='tail',colorscale='Viridis',
        colorbar={'title':'Speed [m/s]'},**extra)


def diagnostic_cases(out,rows,frame,d,config):
    """Run the package solver AFTER the episode, never inside a TDOC tick.

    Native mesh XYZ has no verified FRD transform. Only incoming-speed magnitude
    conditions these experiments; direction is explicitly the package's +X.
    """
    cases=[]
    if config is None:return cases
    package=config.path_value('TDDT_FFD_ROOT')
    if package is None:return cases
    binary=package/'build/profiles'/config.profile/'ffd_eort'
    cfg=package/'configs/phoenix.cfg'
    for phase in dict.fromkeys(frame.phase):
        indices=np.flatnonzero(frame.phase.to_numpy()==phase);i=int(indices[len(indices)//2]);r=rows[i]
        speed=float(np.linalg.norm(d.loc[i,['relative_inflow_body_X_m_s','relative_inflow_body_Y_m_s','relative_inflow_body_Z_m_s']].to_numpy(dtype=float)))
        rho=float(r['L2']['climate']['air_density_kg_m3']);root=out/'ffd_diagnostics'/phase;case=root/'phoenix'
        identity={'binary_sha256':file_hash(binary),'config_sha256':file_hash(cfg),
            'mask_sha256':file_hash(package/'data/phoenix/mask.txt'),
            'geometry_sha256':file_hash(package/'data/phoenix/report_geometry.json'),
            'phase':phase,'source_transaction_id':r['transaction_id'],'mission_time_s':float(frame.time_s.iloc[i]),
            'wind_magnitude_m_s':speed,'rho_kg_m3':rho,'inlet_direction':'native mesh +X (assumed diagnostic direction; not a registered body direction)',
            'conditioning_source':'recorded MicroMet wind minus MESA velocity; magnitude only',
            'guidance_input':False,'frame_registration_to_FRD':None,'physical_validation':False}
        record=root/'DIAGNOSTIC_SCOPE.json'
        try:
            if record.is_file():
                previous=json.loads(record.read_text())
                recorded=previous.get('identity',{})
                if any(recorded.get(k)!=v for k,v in identity.items() if k!='conditioning_source'):raise ValueError('Existing diagnostic identity differs; use a new report directory')
                item=previous
            else:
                root.mkdir(parents=True,exist_ok=True)
                command=[str(binary),'run','--config',str(cfg),'--root',str(root),'--wind',str(speed),'--rho',str(rho),'--mac-snapshots','0']
                with (root/'solver.log').open('w') as stream:
                    proc=subprocess.run(command,cwd=package,stdout=stream,stderr=subprocess.STDOUT,timeout=120)
                run=json.loads((case/'run_summary.json').read_text()) if (case/'run_summary.json').is_file() else {}
                item={'identity':identity,'command':command,'cwd':str(package),'status':'PASS' if proc.returncode==0 and run.get('completed') is True else 'FAIL','run_summary':run}
                write_json(record,item)
            item={**item,'directory':str(case.relative_to(out))}
        except Exception as exc:item={'identity':identity,'status':'FAIL','reason':repr(exc),'directory':str(case.relative_to(out))};write_json(record,item)
        cases.append(item)
    return cases


def native_field(case,out):
    root=out/case['directory'];meta=json.loads((root/'meta.json').read_text());index=list(csv.DictReader((root/'index.csv').open()))
    raw=json.loads((root/index[-1]['file']).read_text());n=meta['shape'];solid=set(meta['solid']);ids=np.array([i for i in range(math.prod(n)) if i not in solid]);cells=np.array([[v if v is not None else np.nan for v in a] for a in raw['cells']],float)
    ijk=np.column_stack([ids%n[0],(ids//n[0])%n[1],ids//(n[0]*n[1])]);xyz=np.array(meta['origin'])+(ijk+.5)*meta['spacing'];return meta,raw,ijk,xyz,cells


def build(out,rows,result,summary,config,page,frame,grid,d,evidence):
    if any((r['L3'].get('specialists',{}).get('twins',{}).get('DT4',{}).get('outputs') or {}).get('runtime_production') for r in rows):
        from .ffd_runtime_report import build as build_runtime
        return build_runtime(out,rows,frame,grid,config,summary)
    outputs=[((r['L3'].get('specialists') or {}).get('twins',{}).get('DT4',{}).get('outputs') or {}) for r in rows]
    ref=next((v.get('field_ref') for v in outputs if v.get('field_ref')),None)
    if ref is None:raise ValueError('No recorded consumed FFD field is available')
    cache=json.loads(Path(ref).read_text());sha=file_hash(Path(ref));expected={v.get('field_sha256') for v in outputs if v.get('field_sha256')}
    if expected!={sha}:raise ValueError('Recorded FFD field identity differs from its source')
    record={'status':'PASS','source_path':ref,'sha256':sha,'recorded_hash_verified':True,'fmu_sha256':cache['fmu_sha256'],'forcing_sha256':cache['forcing_sha256'],'physical_validation':cache['physical_validation'],'frame':cache['frame'],'temporal_assumption':cache['temporal_assumption']}
    write_json(out/'FFD_CONSUMED_FIELD.json',cache);queries=[];receipts=[]
    for r,t,v in zip(rows,frame.time_s,outputs):
        relative=None;nav=r['L2']['navigation'];wind=v.get('wind_neu_m_s')
        if wind is not None and v.get('query_covered'):
            q=nav['q_wxyz'];relative=Rotation.from_quat([*q[1:],q[0]]).inv().apply(np.array([wind[0],wind[1],-wind[2]])-nav['velocity_ned_m_s']).tolist()
        queries.append({'transaction_id':r['transaction_id'],'time_s':float(t),'phase':r['phase'],'query_covered':v.get('query_covered'),'query_cell_ijk':v.get('query_cell_ijk'),'field_sha256':v.get('field_sha256'),'relative_body_FRD_m_s':relative,'independent_observation':False})
        assessment=r['L4'].get('dec_assessment',{});receipts.append({'transaction_id':r['transaction_id'],'time_s':float(t),'phase':r['phase'],'field_sha256':v.get('field_sha256'),'query_cell_ijk':v.get('query_cell_ijk'),'query_covered':v.get('query_covered'),'DT4_L4_consumed':'DT4' in assessment.get('consumed_twins',[]),'L4_L5_assessment_equal':assessment==r['L5'].get('dec_assessment_consumed'),'command_causal_ablation':None})
    write_json(out/'FFD_QUERY_HISTORY.json',queries)
    with (out/'FFD_DECISION_RECEIPTS.jsonl').open('w') as stream:
        for item in receipts:stream.write(json.dumps(item)+'\n')
    cases=diagnostic_cases(out,rows,frame,d,config)
    write_json(out/'FFD_VISUAL_SCOPE.json',{'consumed_cache':record,'diagnostic_cases':cases,'diagnostic_guidance_coupled':False,'body_mesh_FRD_registration':None,'route_on_DEM':'raw MSL; not a registered Native support surface','numerical_validation_is_physical_validation':False,'counterfactual_guidance_ablation':'NOT_RUN','presentation':'original-template eight-view replacement'})
    from .ffd_laboratory import build as build_laboratory
    build_laboratory(out,rows,frame,grid,cache,cases,config,summary)
