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
                    for k in ('stage', 'iteration', 'status', 'mission_status', 'reports_complete', 'actual_goal_error_m', 'online_prior_generation', 'online_published_generation')) +
                    '<td>' + link + '</td><td><a href="' + html.escape(item['log_name'], quote=True) + '">Log</a></td></tr>')
    (logs / 'RUN_REPORTS.html').write_text(
        '<!doctype html><html lang="en"><meta charset="utf-8"><title>Repeated run reports</title>'
        '<h1>Independent Offline / Online run reports</h1><p>Each row is one invocation. '
        'FAIL results remain FAIL; latest-report aliases are only shortcuts. '
        'Archived full report trees survive factory reset.</p><table border="1">'
        '<tr><th>Stage</th><th>Iteration</th><th>Command</th><th>Mission</th>'
        '<th>Reports complete</th><th>Actual goal error [m]</th><th>Online prior generation</th><th>Published generation</th><th>Dashboard</th><th>Stage log</th></tr>' + ''.join(rows) + '</table>')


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


def record(phase, logs, base, stage, iteration, total, code=0, archive=True):
    logs, base = Path(logs).resolve(), Path(base).resolve()
    token = f'{stage}_{iteration:03d}'
    entries = read_json(logs / 'REPEATED_RUNS.json').get('runs', [])
    if phase == 'begin':
        if any(e['stage'] == stage and e['iteration'] == iteration for e in entries):
            raise ValueError('Attempt already recorded: ' + token)
        write_json(logs / (token + '.before.json'), {'runs': run_names(base)})
        entry = {'stage': stage, 'iteration': iteration, 'requested_runs': total,
                 'status': 'RUNNING', 'started_at': datetime.now(timezone.utc).isoformat(),
                 'log_name': token + '.log', 'report_runs': [],
                 'reports_complete': False, 'mission_status': 'UNKNOWN', 'dashboard': None}
        entries.append(entry)
    else:
        entry = next(e for e in entries if e['stage'] == stage and e['iteration'] == iteration)
        previous = set(read_json(logs / (token + '.before.json')).get('runs', []))
        created = [name for name in run_names(base) if name not in previous]
        entry.update(status='PASS' if code == 0 else 'FAIL', returncode=code,
                     finished_at=datetime.now(timezone.utc).isoformat())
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
                entry['reports_complete'] = dashboard.is_file() and (mission / 'REPORT_MANIFEST.json').is_file()
                entry['dashboard'] = str(dashboard) if dashboard.is_file() else None
                entry['mission_status'] = summary.get('mission_status', (summary.get('qualification') or {}).get('status', 'UNKNOWN'))
                result = read_json(target/'evidence/native/MISSION_RESULT.json')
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
        except Exception as error:
            entry['status'] = 'ARCHIVE_FAILED'
            entry['archive_error'] = repr(error)
            publish(logs, entries)
            raise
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
    parser.add_argument('--code', type=int, default=0)
    parser.add_argument('--archive', choices=['0', '1'], default='1')
    args = parser.parse_args()
    try:
        item = record(args.phase, args.logs, args.base, args.stage, args.iteration,
                      args.total, args.code, args.archive == '1')
    except Exception as error:
        parser.exit(3, 'Cannot preserve per-run reports: ' + str(error) + '\n')
    if args.phase == 'end':
        print(f'[{args.stage} {args.iteration}/{args.total}] {item["status"]}; reports: '
              f'{item.get("dashboard") or "not generated"}', flush=True)


if __name__ == '__main__':
    main()
