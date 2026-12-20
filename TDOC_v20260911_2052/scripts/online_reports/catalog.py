"""Publish default reports views and run-scoped dataset exports without data loss."""
from pathlib import Path
from datetime import datetime,timezone
import json,os,shutil,uuid,html
from .provenance import file_hash,write_json

SPECIALIST_PRODUCTS=['TWIN_ACTIVITY_METRICS.json','TWIN_ACTIVITY_HISTORY.csv','CLOSED_LOOP_EVENTS.csv','SENSOR_HEALTH_DETAIL.csv','LANDING_FOOT_HISTORY.csv','ENERGY_MANEUVER_WIND.csv',
 'ENERGY_MANEUVER_PHASES.json','MISSION_OBJECTIVES_SUMMARY.json','EVIDENCE_LINEAGE_VISUALS.json',
 'FFD_RUNTIME_PARTICIPATION.csv','FFD_RUNTIME_SCOPE.json','FFD_RUNTIME_SOURCE_INDEX.json','KNOWLEDGE_TRANSFER_HISTORY.csv','EXECUTION_EVIDENCE_HISTORY.csv','FFD_VISUAL_SCOPE.json','FFD_CONSUMED_FIELD.json','FFD_QUERY_HISTORY.json','FFD_DECISION_RECEIPTS.jsonl','FFD_LABORATORY_SCOPE.json','NAVIGATION_CALIBRATION.json']


def write_dataset_index(base):
    base=Path(base);items=sorted(base.glob('*/*/DATASET_MANIFEST.json'),key=lambda p:p.stat().st_mtime,reverse=True);rows=[]
    for p in items:
        data=json.loads(p.read_text());missing=[Path(name) for name in data.get('source_files',{}) if not Path(name).is_file()];archives=set();unresolved=False
        for source in missing:
            found=False
            for parent in source.parents:
                marker=parent/'ARCHIVED.json'
                if marker.is_file():
                    archive=json.loads(marker.read_text()).get('archive')
                    if archive:archives.add(archive);found=True;break
            if not found:unresolved=True
        state='MISSING' if unresolved else ('ARCHIVED — Restorable' if missing else 'EXPANDED')
        rows.append('<tr><td><a href="'+p.relative_to(base).as_posix()+'">'+html.escape(p.parent.name)+'</a></td><td>'+html.escape(data.get('source_kind','UNKNOWN'))+'</td><td>'+state+'</td></tr>')
    (base/'INDEX.html').write_text('<!doctype html><html lang="en" dir="ltr"><meta charset="utf-8"><h1>datasets independent Offline and Online</h1><p>sources historical may is for reduction volume, as lossless archive performed be; ARCHIVED.json in route source contains the restoration command. last execution each state expanded remaining remains.</p><p><a href="../archives/INDEX.html">index archives and restoration</a></p><table><tr><th>execution</th><th>type source</th><th>Raw-source availability</th></tr>'+''.join(rows)+'</table>')


def publish_default(cfg,mode,report_dir,summary):
    root=cfg.package_root/'reports';source=Path(report_dir).resolve();target=root/mode/'mission'
    marker=target/'ACTIVE_REPORT_VIEW.json'
    if target.exists() and not marker.exists():
        archive=root/'archives'/('before_default_views_'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'_'+uuid.uuid4().hex[:8]);archive.mkdir(parents=True)
        files={p.relative_to(target).as_posix():file_hash(p) for p in target.rglob('*') if p.is_file()}
        # A legacy run-relative directory link must still resolve after rename.
        # Preserve its target's contents; only normalize the archived pointer.
        if target.is_symlink():
            legacy_directory=target.resolve(strict=True)
            target.unlink();target.symlink_to(legacy_directory,target_is_directory=True)
        target.rename(archive/(mode+'_mission'))
        if mode=='offline' and (archive/(mode+'_mission')/'MISSION_TIMELINE.csv').is_file():
            target.mkdir(parents=True,exist_ok=True)
            shutil.copy2(archive/(mode+'_mission')/'MISSION_TIMELINE.csv',target/'MISSION_TIMELINE.csv')
            write_json(target/'INITIALIZATION_REFERENCE.json',{'scope':'retained static launch-reference input; current training uses FULL_EPISODE_HISTORY.csv in the profile report','source_archive':str(archive/(mode+'_mission')/'MISSION_TIMELINE.csv')})
        write_json(archive/'PRESERVATION.json',{'original_directory':str(target),'archived_directory':str(archive/(mode+'_mission')),'files':files,'operation':'rename; no historical contents changed'})
    target.mkdir(parents=True,exist_ok=True)
    # Plain HTML redirects, never a writable directory symlink into accepted
    # profile reports. Legacy writers cannot modify the new profile through it.
    for name,title in summary['report_pages'].items():
        relative=os.path.relpath(source/name,target)
        (target/name).write_text('<!doctype html><html lang="en" dir="ltr"><meta charset="utf-8"><meta http-equiv="refresh" content="0;url='+html.escape(relative,quote=True)+'"><title>'+html.escape(title)+'</title><a href="'+html.escape(relative,quote=True)+'">'+html.escape(title)+'</a></html>')
    write_json(marker,{'profile':cfg.profile,'mode':mode,'source_report_directory':str(source),'run_id':summary.get('execution_run_id',summary.get('run_id')),'view_only':True})
    links=''.join('<li><a href="mission/'+n+'">'+html.escape(t)+'</a></li>' for n,t in summary['report_pages'].items())
    (root/mode/'INDEX.html').write_text('<!doctype html><html lang="en" dir="ltr"><meta charset="utf-8"><h1>'+mode+' — '+cfg.profile+'</h1><p>execution: '+html.escape(str(summary.get('execution_run_id',summary.get('run_id'))))+'</p><ul>'+links+'</ul>')
    (root/'INDEX.html').write_text('<!doctype html><html lang="en" dir="ltr"><meta charset="utf-8"><h1>reports TDOC</h1><p><a href="offline/INDEX.html">training Offline complete</a> · <a href="online/INDEX.html">guidance Online SITL</a> · <a href="datasets/INDEX.html">datasets</a> · <a href="archives/INDEX.html">archive and restoration</a> · <a href="BUNDLE_OPTIMIZATION_REPORT.html">structure new and optimization bundle</a></p><p>runs current expanded; evidence historical may is with verification hash compressed performed be. training and guidance data separate have.</p>')
    write_json(root/'LATEST_RUNS.json',{m:json.loads((root/m/'mission/ACTIVE_REPORT_VIEW.json').read_text()) for m in ('offline','online') if (root/m/'mission/ACTIVE_REPORT_VIEW.json').exists()})


def export_dataset(cfg,run,result,summary,report_dir=None):
    run=Path(run);out=cfg.package_root/'reports/datasets'/cfg.profile/result['run_id']
    if out.exists():out=out.with_name(out.name+'-reports-'+uuid.uuid4().hex[:8])
    out.mkdir(parents=True,exist_ok=False)
    mission=Path(report_dir) if report_dir else run/'mission'
    for p in mission.glob('*'):
        if p.is_file() and (p.suffix=='.csv' or p.name in SPECIALIST_PRODUCTS+['TEN_TWIN_MODEL_REGISTRY.json','FULL_EPISODE_SUMMARY.json','OFFLINE_QUALIFICATION.json','BUNDLE_LAYOUT.json']):shutil.copy2(p,out/p.name)
    write_json(out/'TRAINED_KNOWLEDGE.json',result.get('learned_knowledge',{}))
    store=cfg.path_value('TDDT_LAYER5_KSTORE_ROOT')
    if store and store.exists():shutil.copytree(store,out/'SS_SETD_KSTORE',symlinks=False)
    sources={str(p.resolve()):file_hash(p) for p in [run/'evidence/cycles.jsonl',run/'evidence/MISSION_RESULT.json'] if p.is_file()}
    write_json(out/'DATASET_MANIFEST.json',{'run_id':result['run_id'],'source_kind':'MODEL','scope':'one full independent model episode; no Online observations','model_id':result['model_id'],
        'duration_s':summary.get('flight_duration_s'),'cycles':result['cycles'],'twin_ids':['DT'+str(i) for i in range(1,11)],'source_files':sources,
        'source_manifest':result.get('source_manifest'),'files':{p.relative_to(out).as_posix():file_hash(p) for p in out.rglob('*') if p.is_file()}})
    base=cfg.package_root/'reports/datasets'

    write_json(base/('LATEST_'+cfg.profile+'.json'),{'dataset_directory':str(out),'run_id':result['run_id']})
    write_dataset_index(base)
    return out


def export_online_dataset(cfg, run, summary, report_dir=None):
    """Export recorded SITL products, with no Offline knowledge or training label."""
    run=Path(run).resolve();mission=Path(report_dir or run/'mission').resolve()
    root=cfg.package_root/'reports/datasets';out=root/cfg.profile/('online-'+run.name)
    if out.exists():out=out.with_name(out.name+'-reports-'+uuid.uuid4().hex[:8])
    out.mkdir(parents=True,exist_ok=False)
    names=['FULL_EPISODE_HISTORY.csv','ATTITUDE_PHASE_SUMMARY.csv','FULL_EPISODE_SUMMARY.json','LANDING_QUALITY.json','NATIVE_QUALIFICATION.json','BATTERY_BUDGET.json','BUNDLE_LAYOUT.json']
    names += [f'DT{i}_DOMAIN_HISTORY.csv' for i in range(4,11)]
    names += SPECIALIST_PRODUCTS
    for name in names:
        if (mission/name).is_file():shutil.copy2(mission/name,out/name)
    sources={str(p.resolve()):file_hash(p) for p in (run/'evidence/native/cycles.jsonl',run/'evidence/native/MISSION_RESULT.json') if p.is_file()}
    write_json(out/'DATASET_MANIFEST.json',{'run_id':summary.get('execution_run_id',summary.get('run_id')),
        'source_kind':'SIMULATED','mode':'ONLINE_SITL','scope':'recorded Online episode; SIM_STATE is evaluation only; not an Offline training product',
        'model_id':summary['model_id'],'duration_s':summary.get('flight_duration_s'),'qualification':summary['qualification']['status'],
        'source_files':sources,'source_report_directory':str(mission),'twin_ids':['DT'+str(i) for i in range(1,11)],
        'files':{p.relative_to(out).as_posix():file_hash(p) for p in out.rglob('*') if p.is_file()}})
    write_json(root/('LATEST_ONLINE_'+cfg.profile+'.json'),{'dataset_directory':str(out),'run_id':summary.get('execution_run_id',summary.get('run_id'))})
    write_dataset_index(root)
    return out
