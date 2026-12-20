#!/usr/bin/env python3
"""Compare fresh CLI field/geometry fixtures with the rebuilt persistent FMUs."""
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from tddt_tdoc.config import TDOCConfig
from tddt_tdoc.dec_build import load_registry,built_artifacts
from tddt_tdoc.dec_fmi import PersistentFMU


def main():
    cfg=TDOCConfig.from_yaml(ROOT/'configs/tdoc.yaml',profile='dec_tddt_10twin')
    registry=load_registry(cfg);artifacts=built_artifacts(cfg);results={}
    def start(p):
        v=p.get('start')
        if p['type']=='Boolean':return v=='true'
        if p['type']=='Integer':return int(v or 0)
        if p['type']=='Real':return None if v in (None,'NaN') else float(v)
        return v or ''
    terrain=cfg.path_value('TDDT_TERRAIN_ROOT',required=True)
    entry=next(e for e in registry['twins'] if e['twin_id']=='DT7')
    by_vr={p['vr']:p['name'] for p in entry['ports']}
    rows=[json.loads(line) for line in (terrain/'reports/analytic_surface/samples.jsonl').open()]
    comparisons=0;maximum=0.
    columns=['height','gE','gN','slope','aspect','normalE','normalN','normalU','sigma','AGL','AGL_sigma']
    for mode in sorted({r['map'] for r in rows}):
        group=[r for r in rows if r['map']==mode]
        inputs={p['name']:start(p) for p in entry['ports'] if p['causality']=='input'}
        with PersistentFMU(artifacts['DT7']['path'],parameters={'profile':mode,'grid_path':''},
                           initial_inputs=inputs,start_time=group[0]['t']) as host:
            for r in group:
                inputs.update(query_E_m=r['E'],query_N_m=r['N'])
                actual=host.step(current_time=r['t'],step_size=1.,inputs=inputs)
                for vr,column in zip(range(5,16),columns):
                    a,b=actual[by_vr[vr]],r[column]
                    assert (a is None)==(b is None),(mode,column,a,b)
                    if a is not None:
                        maximum=max(maximum,abs(a-b));assert math.isclose(a,b,rel_tol=1e-12,abs_tol=1e-10),(mode,column,a,b)
                    comparisons+=1
    results['DT7']={'status':'PASS','samples':len(rows),'comparisons':comparisons,'max_abs_error_mixed_units':maximum,
        'source_kind':'SYNTHETIC','scope':'all eleven overlapping geometry/uncertainty outputs of CLI analytic profiles'}
    ffd=cfg.path_value('TDDT_FFD_ROOT',required=True);entry=next(e for e in registry['twins'] if e['twin_id']=='DT4')
    params={p['name']:start(p) for p in entry['ports'] if p['causality']=='parameter'}
    values={}
    for line in (ffd/'configs/verification.cfg').read_text().splitlines():
        if '=' in line:
            k,v=line.split('=',1);values[k]=v
    for key in ('nx','ny','nz'):params[key]=int(values[key])
    for key in ('dx','dy','dz'):params[key]=float(values[key])
    params.update(wind_x=float(values['wind']),dt_max=float(values['dt']))
    ffd_inputs={p['name']:start(p) for p in entry['ports'] if p['causality']=='input'}
    exe=cfg.path_value('TDDT_FFD_ROOT')/'build/profiles/dec_tddt_10twin/ffd_eort'
    with tempfile.TemporaryDirectory(prefix='dec-cli-parity-') as tmp:
        subprocess.run([str(exe),'run','--config','configs/verification.cfg','--root',tmp],cwd=ffd,check=True,capture_output=True)
        frames=sorted([json.loads(p.read_text()) for p in Path(tmp).rglob('frame_*.json')],key=lambda f:f['t'])
        maximum=0.;comparisons=0;previous=0.
        with PersistentFMU(artifacts['DT4']['path'],parameters=params,initial_inputs=ffd_inputs) as host:
            for frame in frames:
                if frame['t']==0:continue
                actual=host.step(current_time=previous,step_size=frame['t']-previous,inputs=ffd_inputs);previous=frame['t']
                index=(params['nz']//2*params['ny']+params['ny']//2)*params['nx']+params['nx']//2
                cell=frame['cells'][index]
                for name,column in [('u_center',0),('v_center',1),('w_center',2),('theta_center',4),('pi_center',5)]:
                    a,b=actual[name],cell[column];maximum=max(maximum,abs(a-b))
                    # CLI JSON stores ten significant digits; compare within its precision.
                    assert math.isclose(a,b,rel_tol=1e-8,abs_tol=1e-8),(frame['t'],name,a,b)
                    comparisons+=1
        results['DT4']={'status':'PASS','frames':len(frames)-1,'comparisons':comparisons,
            'max_abs_error_mixed_units':maximum,'source_kind':'SYNTHETIC',
            'scope':'five overlapping center flow/temperature/pressure outputs; runtime timing excluded'}
    print(json.dumps({'status':'PASS','results':results},indent=2))


if __name__=='__main__':main()
