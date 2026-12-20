#!/usr/bin/env python3
"""Verify actual DT4 production and typed consumers, separately from flight accuracy."""
from pathlib import Path
import argparse,gzip,json,math,hashlib
import numpy as np
from online_reports.provenance import file_hash
from online_reports.data import digest


def audit(report):
    report=Path(report);scope=json.loads((report/'FFD_RUNTIME_SCOPE.json').read_text());manifest=json.loads((report/'REPORT_MANIFEST.json').read_text());summary=json.loads((report/'MISSION_SUMMARY.json').read_text());root=Path(scope['source_run']);run=json.loads((root/'RUN.json').read_text());index=[json.loads(x) for x in (root/'INDEX.jsonl').read_text().splitlines()];requests=[json.loads(x) for x in (root/'REQUESTS.jsonl').read_text().splitlines()];checks={};counts={k:0 for k in ('cycles','valid_queries','L4_consumptions','L5_constraints','R07_FMI_receipts','R03_boundary_receipts','source_identity_errors','timestamp_errors','invalid_consumptions','wing_wind_errors','constraint_mismatch','future_source_jobs')}
    checks['runtime_source_identity']=run['status']=='PASS' and file_hash(root/'RUN.json')==scope['source_run_sha256'] and file_hash(root/'INDEX.jsonl')==scope['source_index_sha256'] and file_hash(root/'REQUESTS.jsonl')==scope['source_request_sha256']
    expected_clock=summary.get('native_session_id') or summary['run_id'];checks['same_session_clock']=run['clock_id']==expected_clock
    times=np.array([x['field_time_s'] for x in index]);checks['every_mission_second']=len(times)>=int(scope['last_field_time_s'])+1 and times[0]==0 and (np.diff(times)>0).all() and np.diff(times).max()<=1.000001 and abs(times[-1]-summary['flight_duration_s'])<1e-6
    checks['all_jobs_completed']=len(requests)==len(index)==run['frames']==run['requests']
    by_hash={x['terrain']['sha256']:x for x in index};source=Path(manifest['source_files']['cycles.jsonl']['path']);source_start=run['start_source_clock_s'];numerics=[];samples=set([0,len(index)-1])
    for phase in dict.fromkeys(x['phase'] for x in requests):
        ids=[i for i,x in enumerate(requests) if x['phase']==phase];samples.update([ids[0],ids[len(ids)//2],ids[-1]])
    files_valid=True;sample_valid=True
    for i,item in enumerate(index):
        for kind in ('terrain','body'):
            d=item[kind];files_valid &= Path(d['path']).is_file() and file_hash(d['path'])==d['sha256']
            diag=d['diag'];numerics.append(diag['max_div_s_inv']<=1e-6 and diag['relative_net_flux']<=1e-5 and diag['poisson_residual_s_inv2']<=1e-7 and diag['cfl']<=.500001)
            if i in samples:
                raw=json.loads(gzip.decompress(Path(d['path']).read_bytes()));meta=json.loads((root/kind/'meta.json').read_text());expected=math.prod(meta['shape'])-len(meta['solid'])
                sample_valid &= abs(raw['t']-item['field_time_s'])<1e-8 and len(raw['cells'])==d['cells']==expected and all(len(c)==49 for c in raw['cells'])
                if kind=='terrain':
                    query=np.fromfile(d['query_tensor_path'],dtype='<f8').reshape(expected,12);cells=np.array([[np.nan if v is None else v for v in c[:3]+c[13:22]] for c in raw['cells']],float)
                    sample_valid &= np.allclose(query,cells,atol=1e-7,rtol=1e-7,equal_nan=True)
            if kind=='terrain':files_valid &= file_hash(d['query_tensor_path'])==d['query_tensor_sha256']
        req=requests[i];counts['future_source_jobs']+=req['source_elapsed_s']>req['field_time_s']+1e-8
    checks['all_produced_field_and_query_hashes']=bool(files_valid);checks['sampled_grid_time_and_query_parity_all_phases']=bool(sample_valid);checks['all_saved_numerical_acceptance_checks']=all(numerics)
    for line in source.open():
        r=json.loads(line);counts['cycles']+=1;p=r['L3']['specialists']['twins']['DT4'];v=p.get('outputs') or {};assessment=r['L4'].get('dec_assessment') or {};consumed='DT4' in assessment.get('consumed_twins',[]);field=by_hash.get(v.get('field_sha256'))
        if v.get('query_covered'):counts['valid_queries']+=1
        if consumed:counts['L4_consumptions']+=1
        if v.get('field_sha256'):
            counts['source_identity_errors']+=field is None or p.get('model_sha256')!=run['binary_sha256']
            counts['timestamp_errors']+=abs(p['time_s']-v['source_timestamp_s'])>1e-8 or abs(v['source_timestamp_s']-(source_start+v['field_time_s']))>1e-8
        if consumed:counts['invalid_consumptions']+=not (v.get('query_covered') and v.get('fresh') and 0<=v['field_age_s']<=2.000001 and v.get('terrain_query_coverage_valid'))
        env=r['L5'].get('FFD_environmental_constraint_consumed') or {}
        if env.get('consumed'):
            counts['L5_constraints']+=1;counts['constraint_mismatch']+=env.get('field_sha256')!=v.get('field_sha256') or env!=r['L5']['prediction'].get('environmental_constraint')
        receipts=r['L3']['specialists'].get('coupling_receipts',[])
        for receipt in receipts:
            if receipt['edge_id']=='R03' and receipt.get('consumed'):counts['R03_boundary_receipts']+=1
            if receipt['edge_id']=='R07' and receipt.get('consumed'):
                counts['R07_FMI_receipts']+=1;product=r['L2']['wing'].get('ffd_model_evaluation') or {};inp=product.get('inputs') or {};wind=v.get('wind_neu_m_s')
                counts['wing_wind_errors']+=not (product.get('operation')==27 and product.get('field_sha256')==v.get('field_sha256') and receipt['source_packet_hash']==digest(p) and wind is not None and np.allclose([inp.get('wind_n'),inp.get('wind_e'),inp.get('wind_d')],[wind[0],wind[1],-wind[2]],rtol=0,atol=1e-10))
    checks['causal_source_jobs']=counts['future_source_jobs']==0
    checks['genuine_field_and_timestamp_identity']=counts['source_identity_errors']==counts['timestamp_errors']==0
    checks['only_fresh_fluid_queries_consumed']=counts['invalid_consumptions']==0 and counts['L4_consumptions']==counts['valid_queries']
    checks['meaningful_mission_participation']=counts['L4_consumptions']>=.8*counts['cycles'] and counts['L5_constraints']>.75*counts['cycles']
    checks['actual_microMet_to_FFD_jobs']=counts['R03_boundary_receipts']>=int(times[-1])
    checks['actual_FFD_to_Wing_FMI_consumer']=counts['R07_FMI_receipts']==counts['valid_queries'] and counts['wing_wind_errors']==0
    checks['actual_L5_candidate_constraint_consumption']=counts['constraint_mismatch']==0
    checks['body_diagnostic_not_false_force_authority']=scope['body_mesh_FRD_registration'] is None and scope['diagnostic_guidance_coupled'] is False and scope['post_run_solver_calls']==0
    checks={k:bool(v) for k,v in checks.items()}
    return {'status':'PASS' if all(checks.values()) else 'FAIL','scope':'Numerical source/consumer and every-second coverage; not physical CFD certification','checks':checks,'observations':{'run_id':summary['run_id'],'field_frames':len(index),'last_field_time_s':float(times[-1]),'sampled_frame_indices':sorted(samples),'participation_fraction':counts['L4_consumptions']/counts['cycles'],'counts':counts,'source_run':str(root),'research_acceptance_minimum_participation':.8}}

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('report',type=Path);p.add_argument('--output',type=Path,required=True);a=p.parse_args();r=audit(a.report);a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2));raise SystemExit(0 if r['status']=='PASS' else 2)
