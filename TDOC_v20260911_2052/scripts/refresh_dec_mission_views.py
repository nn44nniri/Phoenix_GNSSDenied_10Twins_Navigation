#!/usr/bin/env python3
"""Refresh a draft's new views from immutable evidence, without rerunning models."""
from pathlib import Path
import argparse,json
from tddt_tdoc.config import TDOCConfig
from online_reports.mission_views import build,report_page
from online_reports.provenance import file_hash,write_json
from online_reports.data import rows_from

p=argparse.ArgumentParser(description=__doc__);p.add_argument('--reports',type=Path,required=True);p.add_argument('--source',type=Path,required=True);p.add_argument('--profile',default='dec_tddt_10twin');a=p.parse_args()
cfg=TDOCConfig.from_yaml(Path(__file__).resolve().parents[1]/'configs/tdoc.yaml',profile=a.profile)
out=a.reports.resolve();source=a.source.resolve();result=json.loads((source/'MISSION_RESULT.json').read_text());summary=json.loads((out/'MISSION_SUMMARY.json').read_text())
assert summary['model_id']==result['model_id']
assert (summary.get('execution_run_id') or summary['run_id'])==result['run_id']
assert source!=out and not out.is_relative_to(source)
before={name:file_hash(source/name) for name in ('MISSION_RESULT.json','cycles.jsonl')}
rows=list(rows_from(source/'cycles.jsonl'))
if result.get('independent_offline'):writer=report_page
else:
    from online_reports.generate import _page
    writer=_page
build(out,rows,result,summary,cfg,writer,source if result.get('independent_offline') else source.parent)
quality=out/'ENERGY_DATA_QUALITY.json'
if not result.get('independent_offline') and quality.is_file():
    energy=json.loads(quality.read_text())
    energy.update(energy_budget_used_by_mission_decision=bool(rows and (rows[-1]['L5'].get('energy_policy') or {}).get('budget_hash')),
        decision_scope='DT5 route budget is consumed by L4/L5 mission policy and next-cycle contingency; tracking MPC scalar cost remains unchanged')
    write_json(quality,energy)
write_json(out/'MISSION_SUMMARY.json',summary)
manifest=json.loads((out/'REPORT_MANIFEST.json').read_text());manifest['report_generator_sources']={p.name:file_hash(p) for p in (Path(__file__).parent/'online_reports').glob('*.py')};manifest['files']=[{'path':p.relative_to(out).as_posix(),'bytes':p.stat().st_size,'sha256':file_hash(p)} for p in out.rglob('*') if p.is_file() and p.name!='REPORT_MANIFEST.json']
write_json(out/'REPORT_MANIFEST.json',manifest)
assert before=={name:file_hash(source/name) for name in before}
print(json.dumps({'status':'PASS','mode':summary['mode'],'duration_s':summary['full_episode']['full_episode_duration_s'],'pages':len(summary['report_pages']),'source_unchanged':True}))
