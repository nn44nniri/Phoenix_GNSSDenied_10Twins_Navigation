#!/usr/bin/env python3
"""Record repeated invocations and preserve their complete run/report trees.

Only newly created runs from this invocation are relocated. A compatibility link
keeps original report and evidence paths usable until the next factory reset.
"""
import argparse
from datetime import datetime, timezone
import html
import json
import os
from pathlib import Path
import shutil
import sys
import uuid


def read_json(path):
    try:
        return json.loads(Path(path).read_text())
    except (OSError, ValueError):
        return {}


def write_json(path, value):
    path = Path(path)
    temp = path.with_name(path.name + '.tmp')
    temp.write_text(json.dumps(value, indent=2) + '\n')
    temp.replace(path)


def run_names(base):
    runs = Path(base) / 'runs'
    return sorted(p.name for p in runs.iterdir() if p.is_dir()) if runs.is_dir() else []


def publish(logs, entries):
    write_json(logs / 'REPEATED_RUNS.json', {'schema': 'phoenix-repeated-runs-v1', 'runs': entries})
    rows = []
    for item in entries:
        dashboard = item.get('dashboard')
        link = ('<a href="' + html.escape(os.path.relpath(dashboard, logs), quote=True) + '">Open full report</a>') if dashboard else 'No completed dashboard'
        rows.append('<tr>' + ''.join('<td>' + html.escape(str(item.get(k, ''))) + '</td>'
                    for k in ('stage', 'iteration', 'attempt', 'status', 'mission_status', 'qualification_status', 'report_scope', 'actual_goal_error_m', 'online_prior_generation', 'online_published_generation')) +
                    '<td>' + link + '</td><td><a href="' + html.escape(item['log_name'], quote=True) + '">Log</a></td></tr>')
    (logs / 'RUN_REPORTS.html').write_text(
        '<!doctype html><html lang="en"><meta charset="utf-8"><title>Repeated run reports</title>'
        '<h1>Independent Offline / Online run reports</h1><p>Each row is one invocation. '
        'FAIL results remain FAIL; latest-report aliases are only shortcuts. '
        'Archived full report trees survive factory reset.</p><table border="1">'
        '<tr><th>Stage</th><th>Iteration</th><th>Attempt</th><th>Command</th><th>Mission</th>'
        '<th>Qualification</th><th>Report scope</th><th>Actual goal error [m]</th><th>Online prior generation</th><th>Published generation</th><th>Dashboard</th><th>Stage log</th></tr>' + ''.join(rows) + '</table>')


def number_attempt(base, logs, entry):
    """Expose immutable attempt numbers beside latest aliases; never replace runs."""
    base, logs = Path(base), Path(logs)
    profile_layout=base.parent.parent.name=='profiles' and base.parents[2].name=='reports'
    base.mkdir(parents=True, exist_ok=True)
    path = base/'RUNS_INDEX.json'
    items = read_json(path).get('runs', [])
    key = str(logs)+':'+entry['stage']+':'+str(entry['iteration'])
    if entry.get('attempt',1)>1:key+=':'+str(entry['attempt'])
    existing = next((e for e in items if e['attempt_key']==key), None)
    if existing:
        number = existing['number']
    else:
        occupied = [int(p.name) for p in base.iterdir() if p.name.isdecimal()]
        number = max([e['number'] for e in items]+occupied+[0])+1
    row = {**entry, 'attempt_key':key, 'number':number, 'batch_directory':str(logs)}
    runs = row.get('report_runs') or []
    if runs:
        source = Path(runs[0]['directory'])
        alias = base/str(number)
        if alias.is_symlink() or alias.exists():
            if alias.resolve()!=source.resolve(): raise ValueError('Numbered report already belongs to another run')
        else:
            alias.symlink_to(os.path.relpath(source,base),target_is_directory=True)
        row['numbered_directory'] = str(alias)
        if entry['stage']=='online':
            result = read_json(source/'evidence/native/MISSION_RESULT.json')
            learning = result.get('online_learning') or {}
            receipt = {'attempt_number':number,
                'mission_run_id':result.get('run_id'), 'learning':learning,
                'published_new_knowledge':bool(learning.get('published')),
                'note':'A failed startup does not consume or erase previous knowledge.'}
            write_json(source/'KNOWLEDGE.json', receipt)
            if profile_layout:
                runtime=base.parents[3]/'runtime/profiles'/base.parent.name/'knowledge/online/attempts'
                runtime.mkdir(parents=True,exist_ok=True)
                write_json(runtime/(str(number)+'.json'),receipt)
    if existing:items[items.index(existing)] = row
    else:items.append(row)
    write_json(path, {'schema':'phoenix-numbered-attempts-v1','runs':items})
    # A public view exists alongside the profile view. The timestamped and
    # externally archived trees remain the only owners of report bytes.
    public = base.parents[2]/entry['stage'] if profile_layout else base
    public.mkdir(parents=True,exist_ok=True)
    if runs:
        link = public/str(number)
        if not link.exists() and not link.is_symlink():
            link.symlink_to(os.path.relpath(base/str(number),public),target_is_directory=True)
    for view in dict.fromkeys((base,public)):
        rows=[]
        for item in items:
            target = item.get('dashboard')
            dashboard = ('<a href="'+html.escape(os.path.relpath(target,view),quote=True)+'">Full report</a>') if target else 'Unavailable'
            knowledge = Path(item['numbered_directory'])/'KNOWLEDGE.json' if item.get('numbered_directory') else None
            detail = ('<a href="'+html.escape(os.path.relpath(knowledge,view),quote=True)+'">Knowledge</a>') if knowledge and knowledge.is_file() else ''
            cells=[item['number'],Path(item['batch_directory']).name,item['iteration'],item.get('attempt',1),item['status'],item.get('report_scope'),item.get('qualification_status',item.get('mission_status')),item.get('actual_goal_error_m'),item.get('online_prior_generation'),item.get('online_published_generation')]
            rows.append('<tr>'+''.join('<td>'+html.escape(str(x))+'</td>' for x in cells)+'<td>'+dashboard+'</td><td>'+detail+'</td></tr>')
        (view/'INDEX.html').write_text('<!doctype html><html lang="en"><meta charset="utf-8"><title>Numbered run reports</title><h1>'+entry['stage'].title()+' reports: '+base.parent.name+'</h1><p>Every attempt is retained, including startup failures. Numbers are cumulative across batches; batch iteration is separate. Mission completion and report qualification are distinct. Changes in error alone do not prove a causal learning benefit.</p><table border="1"><tr><th>Number</th><th>Batch</th><th>Iteration</th><th>Attempt</th><th>Command status</th><th>Report scope</th><th>Qualification</th><th>Actual goal error [m]</th><th>Consumed generation</th><th>Published generation</th><th>Report</th><th>Knowledge</th></tr>'+''.join(rows)+'</table>')
    return number


def preserve_tree(source, destination):
    """Move, do not duplicate, large reports; preserve links and original paths."""
    source, destination = Path(source), Path(destination)
    if source.is_symlink():
        raise ValueError('New run unexpectedly is already a symlink: ' + str(source))
    if destination.exists():
        raise FileExistsError(destination)
    # Relative internal links remain relative; external references are copied
    # into the saved tree. Existing report checksums concern the referenced bytes.
    for directory, dirs, files in os.walk(source, followlinks=False):
        for name in dirs + files:
            link = Path(directory) / name
            if not link.is_symlink():
                continue
            target = link.resolve(strict=True)
            if target.is_relative_to(source):
                value = os.path.relpath(target, link.parent)
                link.unlink()
                link.symlink_to(value, target_is_directory=target.is_dir())
            else:
                # A report/replay may link to shared raw evidence or assets.
                # Materialize those references so later reset cannot erase them.
                temporary = link.with_name('.preserved-' + uuid.uuid4().hex)
                try:
                    if target.is_dir():
                        shutil.copytree(target, temporary)
                    else:
                        shutil.copy2(target, temporary)
                    link.unlink()
                    temporary.rename(link)
                finally:
                    if temporary.is_dir(): shutil.rmtree(temporary)
                    elif temporary.exists(): temporary.unlink()
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(source), str(destination))
    try:
        source.symlink_to(os.path.relpath(destination, source.parent), target_is_directory=True)
    except OSError:
        shutil.move(str(destination), str(source))
        raise


def prepare_offline_version(base, logs, token):
    """Retain the one-episode KStore as a version before explicit retraining."""
    if base.parent.parent.name!='profiles' or base.parents[2].name!='reports':return None
    runtime=base.parents[3]/'runtime/profiles'/base.parent.name
    kstore=runtime/'layer5/kstore'
    markers=('OFFLINE_EPISODE_COMPLETED.json','OFFLINE_EPISODE_COMPLETED.json.gz','ACTIVE_EPISODE.json','ACTIVE_EPISODE.json.gz')
    if not any((kstore/name).exists() for name in markers):return None
    backup=logs/'reports'/token/'previous_offline_version'
    backup.mkdir(parents=True,exist_ok=False)
    knowledge=runtime/'knowledge'
    if knowledge.exists():shutil.copytree(knowledge,backup/'knowledge',symlinks=True)
    shutil.move(str(kstore),str(backup/'kstore'))
    return {'runtime':str(runtime),'backup':str(backup)}


def finish_offline_version(entry, code):
    version=entry.get('previous_offline_version')
    if not version:return
    if code==0:
        version['status']='NEW_VERSION_ACCEPTED'
        return
    runtime=Path(version['runtime']);backup=Path(version['backup'])
    kstore=runtime/'layer5/kstore';knowledge=runtime/'knowledge'
    if kstore.exists():shutil.move(str(kstore),str(backup/'failed_kstore'))
    shutil.move(str(backup/'kstore'),str(kstore))
    if knowledge.exists():shutil.move(str(knowledge),str(backup/'failed_knowledge'))
    if (backup/'knowledge').exists():shutil.copytree(backup/'knowledge',knowledge,symlinks=True)
    version['status']='PREVIOUS_VERSION_RESTORED'


def record(phase, logs, base, stage, iteration, total, code=0, archive=True, attempt=1):
    logs, base = Path(logs).resolve(), Path(base).resolve()
    token = f'{stage}_{iteration:03d}'
    if attempt>1:token+=f'_retry_{attempt-1:03d}'
    entries = read_json(logs / 'REPEATED_RUNS.json').get('runs', [])
    if phase == 'begin':
        if any(e['stage'] == stage and e['iteration'] == iteration and e.get('attempt',1)==attempt for e in entries):
            raise ValueError('Attempt already recorded: ' + token)
        write_json(logs / (token + '.before.json'), {'runs': run_names(base)})
        entry = {'stage': stage, 'iteration': iteration, 'attempt':attempt, 'requested_runs': total,
                 'status': 'RUNNING', 'started_at': datetime.now(timezone.utc).isoformat(),
                 'log_name': token + '.log', 'report_runs': [],
                 'reports_complete': False, 'report_scope':'UNAVAILABLE', 'mission_status': 'UNKNOWN', 'dashboard': None}
        if stage=='offline':
            version=prepare_offline_version(base,logs,token)
            if version:entry['previous_offline_version']=version
        entries.append(entry)
    else:
        entry = next(e for e in entries if e['stage'] == stage and e['iteration'] == iteration and e.get('attempt',1)==attempt)
        previous = set(read_json(logs / (token + '.before.json')).get('runs', []))
        created = [name for name in run_names(base) if name not in previous]
        entry.update(status='PASS' if code == 0 else 'FAIL', returncode=code,
                     finished_at=datetime.now(timezone.utc).isoformat())
        if stage=='offline':finish_offline_version(entry,code)
        if len(created) > 1:
            entry['status'] = 'ARCHIVE_FAILED'
            entry['archive_error'] = 'Multiple new runs detected; no unrelated run was relocated.'
            publish(logs, entries)
            raise ValueError(entry['archive_error'])
        try:
            for name in created:
                original = base / 'runs' / name
                target = logs / 'reports' / token / name if archive else original
                if archive:
                    preserve_tree(original, target)
                mission = target / 'mission'
                dashboard = mission / 'MISSION_MANAGEMENT_DASHBOARD.html'
                summary = read_json(mission / 'MISSION_SUMMARY.json')
                entry['report_runs'].append({'original_directory': str(original),
                    'directory': str(target), 'archived_outside_bundle': archive})
                entry['reports_complete'] = dashboard.is_file() and (mission / 'REPORT_MANIFEST.json').is_file() and all((mission/name).is_file() for name in summary.get('report_pages',{}))
                entry['dashboard'] = str(dashboard) if dashboard.is_file() else None
                entry['mission_status'] = summary.get('mission_status', (summary.get('qualification') or {}).get('status', 'UNKNOWN'))
                entry['qualification_status'] = (summary.get('qualification') or {}).get('status','UNKNOWN')
                result = read_json(target/'evidence/native/MISSION_RESULT.json')
                entry['recorded_cycles']=result.get('cycles')
                entry['mission_complete']=bool(result.get('touchdown_confirmed') and result.get('disarm_confirmed')) if stage=='online' else None
                entry['report_scope']=('FULL_MISSION' if entry['mission_complete'] else ('PARTIAL_MISSION' if result.get('cycles') else 'STARTUP_DIAGNOSTICS')) if stage=='online' else 'OFFLINE_TRAINING'
                entry['retryable']=bool(stage=='online' and result.get('retryable_incomplete_mission') is True and code!=0 and entry['reports_complete'])
                learning = result.get('online_learning') or {}
                consumed = learning.get('consumed') or {}
                published = learning.get('published') or {}
                entry.update(actual_goal_error_m=result.get('actual_goal_error_m'),
                    online_prior_generation=consumed.get('generation'),
                    online_published_generation=published.get('generation'),
                    online_learning=learning)
                if learning:
                    write_json(target/'ONLINE_LEARNING.json', learning)
            # Preserve the shared Offline workflow summary for THIS iteration;
            # the main training command overwrites that file on its next run.
            if stage == 'offline':
                summary = base.parent / 'TRAINING_WORKFLOW_SUMMARY.json'
                if summary.is_file():
                    saved = logs / 'reports' / token / 'TRAINING_WORKFLOW_SUMMARY.json'
                    saved.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(summary, saved)
                    entry['training_summary'] = str(saved)
                    for run_info in entry['report_runs']:
                        shutil.copy2(saved,Path(run_info['directory'])/'KNOWLEDGE.json')
        except Exception as error:
            entry['status'] = 'ARCHIVE_FAILED'
            entry['archive_error'] = repr(error)
            publish(logs, entries)
            raise
    if phase == 'end':
        entry['report_number'] = number_attempt(base,logs,entry)
    publish(logs, entries)
    return entry


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('phase', choices=['begin', 'end'])
    parser.add_argument('--logs', type=Path, required=True)
    parser.add_argument('--base', type=Path, required=True)
    parser.add_argument('--stage', choices=['offline', 'online'], required=True)
    parser.add_argument('--iteration', type=int, required=True)
    parser.add_argument('--total', type=int, required=True)
    parser.add_argument('--attempt',type=int,default=1)
    parser.add_argument('--code', type=int, default=0)
    parser.add_argument('--archive', choices=['0', '1'], default='1')
    args = parser.parse_args()
    try:
        item = record(args.phase, args.logs, args.base, args.stage, args.iteration,
                      args.total, args.code, args.archive == '1', args.attempt)
    except Exception as error:
        parser.exit(3, 'Cannot preserve per-run reports: ' + str(error) + '\n')
    if args.phase == 'end':
        if item.get('retryable'):
            (args.logs/(item['log_name']+'.retryable')).touch()
        print(f'[{args.stage} {args.iteration}/{args.total}, attempt {args.attempt}] {item["status"]}; reports: '
              f'{item.get("dashboard") or "not generated"}', flush=True)


if __name__ == '__main__':
    main()
