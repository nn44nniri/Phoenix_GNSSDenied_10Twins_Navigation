"""Controlled repeated invocations; fixtures are never application flight data."""
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'run_all.sh'
spec = importlib.util.spec_from_file_location('run_records', ROOT / 'tools/pipeline_run_records.py')
records = importlib.util.module_from_spec(spec)
spec.loader.exec_module(records)


class RepetitionTests(unittest.TestCase):
    def pipeline(self, folder, stage, count, fail_at=0, extra_config='', final_reset=False):
        folder = Path(folder)
        fixture = folder / 'controlled TDOC'
        fixture.mkdir()
        marks = folder / 'calls'
        logs = folder / 'external logs'
        code = r'''source "$1"
shift
# Fixtures select their own stage, independent of the user's edited switches.
printf -v "${SWITCH[$TEST_STAGE]}" '%s' 1
prepare_environment() { export TDDT_ORCHESTRATOR_ROOT="$FIXTURE_TDOC"; }
stage_reset() { rm -rf -- "$FIXTURE_TDOC/reports"; }
make_controlled_run() {
    printf '%s\n' "$TEST_STAGE" >> "$MARKS"
    local index run
    index=$(wc -l < "$MARKS")
    run="$FIXTURE_TDOC/reports/profiles/$PROFILE/$TEST_STAGE/runs/controlled_$index"
    mkdir -p -- "$run/mission/assets" "$run/evidence"
    printf 'CONTROLLED_%s' "$index" > "$run/mission/MISSION_MANAGEMENT_DASHBOARD.html"
    printf 'ASSET_%s' "$index" > "$run/mission/assets/details.js"
    printf 'RAW_%s' "$index" > "$run/evidence/controlled.txt"
    printf '{}' > "$run/mission/REPORT_MANIFEST.json"
    local state=PASS
    if (( index == FAIL_AT )); then state=FAIL; fi
    printf '{"mission_status":"%s"}' "$state" > "$run/mission/MISSION_SUMMARY.json"
    if [[ "${TEST_RETRY:-0}" == 1 && "$state" == FAIL ]]; then
        mkdir -p "$run/evidence/native"
        printf '{"retryable_incomplete_mission":true,"cycles":0}' > "$run/evidence/native/MISSION_RESULT.json"
    fi
    printf '{"invocation":%s}' "$index" > "$FIXTURE_TDOC/reports/profiles/$PROFILE/TRAINING_WORKFLOW_SUMMARY.json"
    if (( index == FAIL_AT )); then return 2; fi
}
stage_offline_once() { make_controlled_run; }
stage_online_once() { make_controlled_run; }
'''
        code += '\n' + extra_config + '\nmain "$@"\n'
        args = ['--from', stage, '--through', stage, f'--{stage}-runs', str(count), '--logs-dir', str(logs)]
        if final_reset:
            args.append('--reset-after')
        env = {**os.environ, 'FIXTURE_TDOC': str(fixture), 'MARKS': str(marks),
               'TEST_STAGE': stage, 'FAIL_AT': str(fail_at)}
        result = subprocess.run(['bash', '-c', code, 'repetition-test', str(SCRIPT), *args],
                                env=env, cwd=folder, text=True, capture_output=True)
        summary = json.loads((logs / 'RESULT.json').read_text())
        return result, summary, logs, fixture, marks

    def test_three_online_runs_have_independent_complete_reports_and_logs(self):
        with tempfile.TemporaryDirectory() as d:
            result, summary, logs, fixture, marks = self.pipeline(d, 'online', 3)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(len(marks.read_text().splitlines()), 3)
            attempts = summary['repeated_runs']
            self.assertEqual(len(attempts), 3)
            self.assertEqual(len({r['dashboard'] for r in attempts}), 3)
            for i, item in enumerate(attempts, 1):
                self.assertTrue(item['reports_complete'])
                self.assertEqual(Path(item['dashboard']).read_text(), f'CONTROLLED_{i}')
                archived = Path(item['report_runs'][0]['directory'])
                self.assertEqual((archived / 'mission/assets/details.js').read_text(), f'ASSET_{i}')
                self.assertEqual((archived / 'evidence/controlled.txt').read_text(), f'RAW_{i}')
                self.assertTrue(Path(item['report_runs'][0]['original_directory']).is_symlink())
                self.assertTrue((logs / f'online_{i:03d}.log').is_file())
            self.assertTrue((logs / 'RUN_REPORTS.html').is_file())

    def test_failed_online_attempt_does_not_hide_failure_or_stop_default_batch(self):
        with tempfile.TemporaryDirectory() as d:
            result, summary, _, _, marks = self.pipeline(d, 'online', 3, fail_at=2)
            self.assertEqual(result.returncode, 2, result.stderr)
            self.assertEqual(len(marks.read_text().splitlines()), 3)
            self.assertEqual(summary['status'], 'FAIL')
            self.assertEqual([r['status'] for r in summary['repeated_runs']], ['PASS', 'FAIL', 'PASS'])
            self.assertEqual([r['mission_status'] for r in summary['repeated_runs']], ['PASS', 'FAIL', 'PASS'])
            self.assertTrue(all(r['reports_complete'] for r in summary['repeated_runs']))

    def test_stop_on_online_failure_is_configurable(self):
        with tempfile.TemporaryDirectory() as d:
            result, summary, _, _, marks = self.pipeline(
                d, 'online', 3, fail_at=1, extra_config='CONTINUE_ONLINE_FAILURE=0')
            self.assertEqual(result.returncode, 2)
            self.assertEqual(len(marks.read_text().splitlines()), 1)
            self.assertEqual(len(summary['repeated_runs']), 1)

    def test_repeated_offline_saves_each_shared_summary(self):
        with tempfile.TemporaryDirectory() as d:
            result, summary, _, _, _ = self.pipeline(d, 'offline', 2)
            self.assertEqual(result.returncode, 0, result.stderr)
            snapshots = [json.loads(Path(r['training_summary']).read_text()) for r in summary['repeated_runs']]
            self.assertEqual(snapshots, [{'invocation': 1}, {'invocation': 2}])

    def test_offline_failure_stops_before_using_invalid_knowledge(self):
        with tempfile.TemporaryDirectory() as d:
            result, summary, _, _, marks = self.pipeline(d, 'offline', 3, fail_at=1)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(len(marks.read_text().splitlines()), 1)
            self.assertEqual(len(summary['repeated_runs']), 1)

    def test_full_reports_survive_final_in_bundle_cleanup(self):
        with tempfile.TemporaryDirectory() as d:
            result, summary, logs, fixture, _ = self.pipeline(d, 'online', 3, final_reset=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertFalse((fixture / 'reports').exists())
            self.assertEqual(summary['final_reset']['status'], 'PASS')
            for item in summary['repeated_runs']:
                self.assertTrue(Path(item['dashboard']).is_file())
                self.assertTrue(Path(item['report_runs'][0]['directory'], 'evidence/controlled.txt').is_file())
            self.assertIn('Open full report', (logs / 'RUN_REPORTS.html').read_text())

    def test_offline_preservation_hashes_still_cover_archived_reports(self):
        with tempfile.TemporaryDirectory() as d:
            folder = Path(d)
            module_path = ROOT / 'TDOC_v20260911_2052/scripts/online_reports/provenance.py'
            spec = importlib.util.spec_from_file_location('report_preservation', module_path)
            provenance = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(provenance)
            base = folder / 'profile/offline'
            run = base / 'runs/controlled_run'
            (run / 'mission/assets').mkdir(parents=True)
            artifact = run / 'mission/assets/details.js'
            artifact.write_text('CONTROLLED_REPORT_BYTES')
            before = provenance.tree_hashes(base)
            destination = folder / 'external/controlled_run'
            records.preserve_tree(run, destination)
            self.assertEqual(provenance.tree_hashes(base), before)
            (destination / 'mission/assets/details.js').write_text('CHANGED_CONTROLLED_BYTES')
            self.assertNotEqual(provenance.tree_hashes(base), before)

    def test_nonpositive_count_is_rejected_without_side_effects(self):
        with tempfile.TemporaryDirectory() as d:
            logs = Path(d) / 'not created'
            result = subprocess.run([str(SCRIPT), '--dry-run', '--online-runs', '0', '--logs-dir', str(logs)],
                                    text=True, capture_output=True)
            self.assertEqual(result.returncode, 2)
            self.assertIn('positive integer', result.stderr)
            self.assertFalse(logs.exists())

    def test_archive_moves_only_new_run_and_preserves_link_targets(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            logs = root / 'logs';logs.mkdir()
            base = root / 'profile/online'
            prior = base / 'runs/prior';prior.mkdir(parents=True)
            (prior / 'keep.txt').write_text('PRIOR_UNCHANGED')
            records.record('begin', logs, base, 'online', 1, 1)
            source = base / 'runs/new';(source / 'mission/assets').mkdir(parents=True)
            (source / 'mission/MISSION_MANAGEMENT_DASHBOARD.html').write_text('CONTROLLED_NEW')
            (source / 'mission/REPORT_MANIFEST.json').write_text('{}')
            (source / 'mission/assets/data.js').write_text('CONTROLLED_ASSET')
            (source / 'mission/assets/internal.js').symlink_to('data.js')
            external = root / 'outside.js';external.write_text('EXTERNAL_CONTROLLED')
            (source / 'mission/assets/external.js').symlink_to(os.path.relpath(external, source/'mission/assets'))
            item = records.record('end', logs, base, 'online', 1, 1)
            moved = Path(item['report_runs'][0]['directory'])
            self.assertTrue(source.is_symlink())
            self.assertEqual((moved/'mission/assets/internal.js').read_text(), 'CONTROLLED_ASSET')
            external.unlink()
            self.assertEqual((moved/'mission/assets/external.js').read_text(), 'EXTERNAL_CONTROLLED')
            self.assertEqual((prior / 'keep.txt').read_text(), 'PRIOR_UNCHANGED')

    def test_numbers_expose_all_attempts_in_profile_and_public_report_directories(self):
        with tempfile.TemporaryDirectory() as d:
            result, summary, logs, fixture, _ = self.pipeline(d, 'online', 3, fail_at=2)
            base=fixture/'reports/profiles/dec_tddt_10twin/online'
            self.assertEqual(result.returncode,2)
            self.assertEqual([r['report_number'] for r in summary['repeated_runs']],[1,2,3])
            for number in (1,2,3):
                self.assertTrue((base/str(number)/'mission/MISSION_MANAGEMENT_DASHBOARD.html').is_file())
                self.assertTrue((fixture/'reports/online'/str(number)/'KNOWLEDGE.json').is_file())
                self.assertTrue((fixture/'runtime/profiles/dec_tddt_10twin/knowledge/online/attempts'/f'{number}.json').is_file())
            self.assertIn('Number', (fixture/'reports/online/INDEX.html').read_text())

    def test_numbering_is_idempotent_and_does_not_overwrite_earlier_batches(self):
        with tempfile.TemporaryDirectory() as d:
            result, summary, logs, fixture, _ = self.pipeline(d, 'offline', 2)
            base=fixture/'reports/profiles/dec_tddt_10twin/offline'
            first=summary['repeated_runs'][0]
            self.assertEqual(records.number_attempt(base,logs,first),1)
            other=Path(d)/'later-batch';other.mkdir()
            self.assertEqual(records.number_attempt(base,other,first),3)
            self.assertEqual(json.loads((base/'1/KNOWLEDGE.json').read_text()),{'invocation':1})
            self.assertEqual(len(records.read_json(base/'RUNS_INDEX.json')['runs']),3)

    def test_retryable_incomplete_mission_retries_same_iteration_and_retains_every_report(self):
        with tempfile.TemporaryDirectory() as d:
            result, summary, logs, fixture, marks = self.pipeline(
                d,'online',3,fail_at=2,extra_config='export TEST_RETRY=1; ONLINE_RETRIES=2')
            attempts=summary['repeated_runs']
            self.assertEqual(result.returncode,2)  # Earlier failure remains visible.
            self.assertEqual([(r['iteration'],r['attempt']) for r in attempts],[(1,1),(2,1),(2,2),(3,1)])
            self.assertEqual([r['status'] for r in attempts],['PASS','FAIL','PASS','PASS'])
            self.assertEqual(attempts[1]['report_scope'],'STARTUP_DIAGNOSTICS')
            self.assertEqual(len(marks.read_text().splitlines()),4)
            self.assertEqual([r['report_number'] for r in attempts],[1,2,3,4])
            self.assertTrue(all(Path(r['dashboard']).is_file() for r in attempts))
            self.assertTrue((logs/'online_002_retry_001.log').is_file())

    def test_offline_version_archives_single_episode_store_and_restores_on_failure(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);base=root/'tdoc/reports/profiles/dec_tddt_10twin/offline';logs=root/'logs';logs.mkdir()
            runtime=root/'tdoc/runtime/profiles/dec_tddt_10twin'
            store=runtime/'layer5/kstore';store.mkdir(parents=True)
            (store/'OFFLINE_EPISODE_COMPLETED.json.gz').write_bytes(b'prior-store')
            knowledge=runtime/'knowledge';knowledge.mkdir();(knowledge/'prior.json').write_text('prior-knowledge')
            records.record('begin',logs,base,'offline',1,1)
            self.assertFalse(store.exists())
            store.mkdir();(store/'failed.json').write_text('partial-new-store')
            (knowledge/'prior.json').write_text('partial-new-knowledge')
            entry=records.record('end',logs,base,'offline',1,1,code=2)
            self.assertEqual((store/'OFFLINE_EPISODE_COMPLETED.json.gz').read_bytes(),b'prior-store')
            self.assertEqual((knowledge/'prior.json').read_text(),'prior-knowledge')
            self.assertEqual(entry['previous_offline_version']['status'],'PREVIOUS_VERSION_RESTORED')
            self.assertTrue((Path(entry['previous_offline_version']['backup'])/'failed_kstore/failed.json').is_file())


if __name__ == '__main__':
    unittest.main()
