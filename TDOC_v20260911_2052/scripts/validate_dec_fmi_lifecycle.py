#!/usr/bin/env python3
"""Independent FMPy execution of all ten freshly built FMI 2 CS archives.

XML starts are explicitly labelled interface test values, never Phoenix
calibration. Numeric accuracy is tested separately by the package parity suites.
"""
import json
from pathlib import Path
import sys
import uuid
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from tddt_tdoc.config import TDOCConfig
from tddt_tdoc.dec_build import load_registry,built_artifacts
from tddt_tdoc.dec_fmi import PersistentFMU


def main():
    cfg=TDOCConfig.from_yaml(ROOT/'configs/tdoc.yaml',profile='dec_tddt_10twin')
    artifacts=built_artifacts(cfg);results={}
    def value(p):
        v=p.get('start')
        if p['type']=='Real':return None if v in (None,'NaN') else float(v)
        if p['type']=='Integer':return int(v or 0)
        if p['type']=='Boolean':return v=='true'
        return v or ''
    for e in load_registry(cfg)['twins']:
        tid=e['twin_id'];params={p['name']:value(p) for p in e['ports'] if p['causality']=='parameter'}
        inputs={p['name']:value(p) for p in e['ports'] if p['causality']=='input'}
        if tid=='DT5':
            source=cfg.path_value('TDDT_ENERGY_ROOT')/'config/battery_bench.cfg';ocv=[];vals={}
            for line in source.read_text().splitlines():
                if not line or line.startswith('#'):continue
                k,v=line.split('=',1)
                if k=='ocv':ocv.append([float(x) for x in v.split(',')])
                else:vals[k]=v
            for k in params:
                if k in vals:params[k]=float(vals[k])
            for label,row in zip(['0','05','1'],ocv):params['ocv_'+label]=row[1];params['ocv_slope_'+label]=row[2]
        if tid=='DT6':
            import csv
            source=cfg.path_value('TDDT_PROPULSION_ROOT')/'data/motor_bench.csv'
            row=next(csv.DictReader(source.open()))
            inputs={name:float(row[name]) if row.get(name) not in (None,'','null') else None for name in inputs}
        if tid=='DT9':
            source=cfg.path_value('TDDT_SENSOR_HEALTH_ROOT')/'config/fault.cfg'
            for line in source.read_text().splitlines():
                if '=' not in line:continue
                k,v=line.split('=',1)
                if k in params:params[k]=(v=='1') if isinstance(params[k],bool) else float(v)
        try:
            with PersistentFMU(artifacts[tid]['path'],parameters=params,initial_inputs=inputs) as host:
                outputs=host.step(current_time=0.,step_size=.01,inputs=inputs)
                assert host.time==.01
                try:host.step(current_time=0.,step_size=.01,inputs=inputs)
                except ValueError:pass
                else:raise AssertionError('Stale communication point accepted by adapter')
                results[tid]={'status':'PASS','outputs':len(outputs),'unknown_outputs':sum(v is None for v in outputs.values()),
                    'fmu_sha256':host.sha256,'scope':'FMPy lifecycle + explicit interface test step; not physics qualification'}
        except Exception as exc:results[tid]={'status':'FAIL','error':repr(exc)}
    out=cfg.reports_root/'qualification'/('fmi-'+uuid.uuid4().hex);out.mkdir(parents=True,exist_ok=False)
    report={'status':'PASS' if all(r['status']=='PASS' for r in results.values()) else 'FAIL',
        'source_kind':'SYNTHETIC_INTERFACE_TEST','results':results,'output':str(out)}
    (out/'FMI_EXECUTION_REPORT.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
    return 0 if report['status']=='PASS' else 2


if __name__=='__main__':raise SystemExit(main())
