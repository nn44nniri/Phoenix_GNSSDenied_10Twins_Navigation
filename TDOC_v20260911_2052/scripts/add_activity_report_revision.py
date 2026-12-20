#!/usr/bin/env python3
"""Publish activity from completed evidence, preserving original reports and large data."""
import argparse,gc,json,os,re,shutil,uuid
from pathlib import Path
from tddt_tdoc.config import TDOCConfig
from online_reports.twin_activity import build,PAGE,PRODUCTS
from online_reports.provenance import file_hash,write_json,snapshot
from online_reports.generate import publish_latest
from online_reports.catalog import write_dataset_index


def revise(cfg,mode,from_original=False):
    base=cfg.reports_root/mode;run=(base/'latest').resolve(strict=True);original=(base/'mission').resolve(strict=True)
    current_summary=json.loads((original/'MISSION_SUMMARY.json').read_text())
    if current_summary.get('activity_report') and from_original:
        original=Path(current_summary['presentation_revision']['base_report_directory']).resolve(strict=True)
    old_manifest=json.loads((original/'REPORT_MANIFEST.json').read_text());base_sha=file_hash(original/'REPORT_MANIFEST.json')
    summary=json.loads((original/'MISSION_SUMMARY.json').read_text());source=Path(summary['source_directory'])
    result=json.loads((source/'MISSION_RESULT.json').read_text())
    if summary.get('activity_report'):raise ValueError('Current report already has an activity revision; preserve it before another revision')
    if summary['qualification']['status']!='PASS':raise ValueError('This publication command requires a completed accepted mission')
    revision=run/('mission_activity_'+uuid.uuid4().hex[:10]);revision.mkdir()
    for p in original.iterdir():
        target=revision/p.name
        if p.is_file() and p.suffix in ('.html','.json'):shutil.copy2(p,target)
        else:target.symlink_to(p.resolve(),target_is_directory=p.is_dir())
    rows=[json.loads(line) for line in (source/'cycles.jsonl').open()]
    metrics=build(revision,rows,result,summary);del rows;gc.collect()
    if metrics['status']!='PASS':raise ValueError('Activity integrity failed; unpublished revision retained at '+str(revision))
    link='<a href="'+PAGE+'">Twin activity and closed loops</a>'
    for p in revision.glob('*.html'):
        if p.name==PAGE:continue
        text=p.read_text();text=re.sub(r'(<nav\b[^>]*>)(.*?)(</nav>)',lambda m:m[1]+m[2]+' · '+link+m[3],text,flags=re.S)
        text=text.replace('FFD is an offline steady horizontal field sharing MicroMet lineage.','FFD terrain fields evolve in the source solver and feed valid timestamped queries to Wing/L4/L5; body fields remain diagnostic. MicroMet lineage is shared.')
        p.write_text(text)
    p=revision/'DEC_TDDT_PARTICIPATION.json'
    if p.is_file():
        d=json.loads(p.read_text());d['limits']=[x.replace('FFD is an offline steady horizontal field sharing MicroMet lineage.','FFD source fields evolve; only fresh covered queries are consumed. Body fields remain diagnostic and share MicroMet lineage.') for x in d.get('limits',[])];write_json(p,d)
    summary['presentation_revision']={'kind':'ACTIVITY_EXTENSION','base_report_directory':str(original),'base_manifest_sha256':base_sha,'new_training_or_flight':False}
    write_json(revision/'MISSION_SUMMARY.json',summary)
    eq=revision/'REPORT_EQUIVALENCE.json'
    if eq.is_file():
        d=json.loads(eq.read_text());d.setdefault('artifacts',[]).extend({'offline_artifact':name,'online_artifact':name,'created':True,'semantics':'Mode-specific activity from independent recorded evidence'} for name in [PAGE,*PRODUCTS]);write_json(eq,d)
    manifest={**old_manifest,'pages':summary['report_pages'],'presentation_revision':summary['presentation_revision'],
        'activity_extension_sources':{name:file_hash(Path(__file__).parent/name) for name in ['online_reports/twin_activity.py','add_activity_report_revision.py']}}
    paths={x['path'] for x in old_manifest['files']}|set(PRODUCTS)|{PAGE}
    manifest['files']=[{'path':name,'sha256':file_hash(revision/name),'bytes':(revision/name).stat().st_size} for name in sorted(paths)]
    write_json(revision/'REPORT_MANIFEST.json',manifest)
    if file_hash(original/'REPORT_MANIFEST.json')!=base_sha:raise ValueError('Original report manifest changed')
    # Reuse the original export; never duplicate its large raw CSV/KStore products.
    datasets=cfg.package_root/'reports/datasets';marker=datasets/(('LATEST_' if mode=='offline' else 'LATEST_ONLINE_')+cfg.profile+'.json')
    old_dataset=Path(json.loads(marker.read_text())['dataset_directory']);dm=json.loads((old_dataset/'DATASET_MANIFEST.json').read_text())
    dataset=old_dataset.with_name(old_dataset.name+'-activity-'+uuid.uuid4().hex[:8]);dataset.mkdir()
    for p in old_dataset.iterdir():
        if p.name!='DATASET_MANIFEST.json':(dataset/p.name).symlink_to(p.resolve(),target_is_directory=p.is_dir())
    for name in PRODUCTS:
        if (dataset/name).is_symlink():(dataset/name).unlink()
        shutil.copy2(revision/name,dataset/name)
    dm['presentation_revision']={'base_dataset_manifest':str(old_dataset/'DATASET_MANIFEST.json'),'base_dataset_manifest_sha256':file_hash(old_dataset/'DATASET_MANIFEST.json'),'new_training_or_flight':False}
    dm['source_report_directory']=str(revision);dm['files'].update({name:file_hash(dataset/name) for name in PRODUCTS});write_json(dataset/'DATASET_MANIFEST.json',dm)
    write_json(marker,{'dataset_directory':str(dataset),'run_id':summary['run_id']});write_dataset_index(datasets)
    publish_latest(base,run,summary,report_dir=revision)
    return {'mode':mode,'status':metrics['status'],'report_directory':str(revision),'original_report_directory':str(original),'original_manifest_sha256':base_sha,'dataset_directory':str(dataset),'cycles':metrics['cycles'],'complete_command_loops':metrics['loops']['strict_completed_command_loops']}


def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--profile',default='dec_tddt_10twin');ap.add_argument('--output',type=Path,required=True);ap.add_argument('--from-original',action='store_true',help='Create another revision from preserved original evidence');args=ap.parse_args()
    cfg=TDOCConfig.from_yaml(Path(__file__).resolve().parents[1]/'configs/tdoc.yaml',profile=args.profile);cfg.activate_profile_environment()
    before=snapshot(cfg)
    if not before['handoff_gate']['ok']:raise ValueError('Matching accepted prior required')
    revisions=[revise(cfg,mode,args.from_original) for mode in ['offline','online']];after=snapshot(cfg)
    checks={k:before[k]==after[k] for k in ['model_dependencies','config_sha256','handoff_sha256','forcing_sha256','kstore_files']}
    checks['handoff_ready_after']=after['handoff_gate']['ok']
    result={'status':'PASS' if all(checks.values()) else 'FAIL','scope':'Read-only evidence extension; no new training or Native flight; original mission reports retained','control_identity_checks':checks,'revisions':revisions}
    write_json(args.output,result);print(json.dumps(result,indent=2))
    if result['status']!='PASS':raise SystemExit(2)


if __name__=='__main__':main()
