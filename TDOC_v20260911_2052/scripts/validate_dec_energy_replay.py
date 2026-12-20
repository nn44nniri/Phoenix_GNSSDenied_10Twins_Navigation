#!/usr/bin/env python3
"""Transform the supplied SYNTHETIC EnergyTwin fixture into an exact TDOC replay.

This is not Phoenix calibration, a common ten-twin physical realization, or a
completed offline mission. It exercises persistent FMU transport/envelopes using
the original package's 1RC numerical parameters and every existing CSV sample.
"""
import csv
import json
import math
from pathlib import Path
import sys
import uuid

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from tddt_tdoc.config import TDOCConfig
from tddt_tdoc.dec_build import load_registry
from tddt_tdoc.dec_fmi import file_hash
from tddt_tdoc.dec_runtime import replay
from tddt_tdoc.dec_reports import generate


def main():
    cfg=TDOCConfig.from_yaml(ROOT/'configs/tdoc.yaml',profile='dec_tddt_10twin')
    root=cfg.path_value('TDDT_ENERGY_ROOT',required=True);entry=next(e for e in load_registry(cfg)['twins'] if e['twin_id']=='DT5')
    out=cfg.runtime_root/'experiments'/('energy-fixture-'+uuid.uuid4().hex);out.mkdir(parents=True,exist_ok=False)
    config=root/'config/battery_bench.cfg';data=root/'data/battery_bench.csv'
    values={};ocv=[]
    for line in config.read_text().splitlines():
        if not line or line.startswith('#'):continue
        k,v=line.split('=',1)
        if k=='ocv':ocv.append([float(x) for x in v.split(',')])
        else:values[k]=v
    assert values['numerical_only']=='true'
    params={p['name']:(None if p['start']=='NaN' else float(p['start'])) for p in entry['ports'] if p['causality']=='parameter'}
    for k in params:
        if k in values:params[k]=float(values[k])
    for label,row in zip(['0','05','1'],ocv,strict=True):
        params['ocv_'+label]=row[1];params['ocv_slope_'+label]=row[2]
    # current_min_A is the explicit zero-discharge boundary in the original XML.
    assert all(v is not None for v in params.values()),params
    rows=list(csv.DictReader(data.open()))
    def inputs(r):
        return {'battery_current_A':float(r['current_A']),'battery_voltage_V':float(r['voltage_V']),
            'battery_temperature_K':float(r['temp_K']),'current_quality':float(r['current_quality']),
            'voltage_quality':float(r['voltage_quality']),'temperature_quality':float(r['temperature_quality']),
            'predicted_dc_power_W':None,'auxiliary_power_W':None}
    contracts={p['name']:{'unit':p['unit'] or '1','frame':'not_applicable',
        'semantic_type':'EnergyTwin.'+p['name'],'kind':'scalar','applicability_domain':'original synthetic battery bench only'}
        for p in entry['ports'] if p['causality']=='output'}
    experiment={'schema':'DEC-TDDT-experiment-v1','command_influence':False,
        'description':'Existing SYNTHETIC 1RC fixture; no Phoenix parameter substitution; no physical validation',
        'receive_time_policy':'Synthetic replay delivery at source time; not a measured sensor arrival',
        'dependencies':[{'path':str(p),'sha256':file_hash(p),'kind':'data'} for p in [config,data,root/'fmu/modelDescription.xml']],
        'twins':{'DT5':{'source_kind':'SYNTHETIC','parameters':params,'initial_inputs':inputs(rows[0]),
            'start_time_s':float(rows[0]['time_s']),'sample_phase':'end','max_age_s':0.,'output_contracts':contracts,'tep_ref':None}}}
    manifest=out/'experiment.json';manifest.write_text(json.dumps(experiment,indent=2))
    records=out/'records.jsonl'
    with records.open('w') as f:
        previous=float(rows[0]['time_s'])
        for i,r in enumerate(rows[1:],1):
            t=float(r['time_s']);sample={'clock_id':'synthetic-battery-bench','source_time_s':t,'receive_time_s':t,
                'communication_time_s':previous,'communication_step_s':t-previous,'inputs':inputs(r),
                'sample_ids':['battery-bench:'+r['sample_id']],'source_chain':[str(data),'EnergyTwin'],
                'correlation_group':'synthetic-battery-bench','U':None,'Q':None,'V':None,'R':None}
            f.write(json.dumps({'transaction_id':'battery-'+str(i),'time_s':t,'clock_id':'synthetic-battery-bench','twins':{'DT5':sample}})+'\n');previous=t
    result=replay(cfg,experiment=manifest,records=records)
    reference=list(csv.DictReader((root/'reports/battery_bench.csv').open()))[1:]
    cycles=Path(result['output'])/'cycles.jsonl';actual=[json.loads(l) for l in cycles.open()]
    comparisons=0;maximum=0.
    for ref,r in zip(reference,actual,strict=True):
        packet=r['snapshot']['STD']['DT5']['packet']
        if packet is None:raise AssertionError(r['twins']['DT5'])
        for name,v in packet['ports'].items():
            column='coverage' if name=='energy_coverage' else name
            if column not in ref:raise AssertionError('Missing CLI comparison column: '+column)
            value=v['value'];expected=None if ref[column]=='' else float(ref[column])
            assert (value is None)==(expected is None),(name,value,expected)
            if expected is not None:
                error=abs(value-expected);maximum=max(maximum,error)
                assert math.isclose(value,expected,rel_tol=1e-12,abs_tol=1e-10),(name,value,expected)
            comparisons+=1
    validation={'status':'PASS','cycles':len(actual),'comparisons':comparisons,'max_abs_error_mixed_units':maximum,
        'scope':'TDOC persistent FMI adapter parity against original synthetic CLI fixture','replay_result':result}
    (out/'VALIDATION.json').write_text(json.dumps(validation,indent=2))
    reports=generate(cfg,cycles=cycles)
    print(json.dumps({'validation':validation,'reports':reports['output'],'experiment':str(out)},indent=2))


if __name__=='__main__':main()
