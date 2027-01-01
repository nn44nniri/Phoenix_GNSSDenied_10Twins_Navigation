"""Exercise editable shell control flow with controlled commands, not flight data."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'run_all.sh'
STAGES = ['reset', 'bootstrap', 'reference', 'twins', 'flightstack', 'layers',
          'datasets', 'prototype', 'offline', 'online']


class EditablePipelineTests(unittest.TestCase):
    def run_controlled(self, directory, args=(), config='', overrides=''):
        folder = Path(directory)
        marks = folder / 'controlled commands.txt'
        logs = folder / 'logs with spaces'
        functions = '\n'.join(
            f'stage_{name}() {{ printf "{name}\\n" >> "$MARKS"; }}'
            for name in STAGES
        )
        enabled = '\n'.join(f'RUN_{name.upper()}=1' for name in STAGES)
        code = ('source "$1"\nshift\n' + enabled + '\nprepare_environment() { :; }\n' + functions +
                '\n' + config + '\n' + overrides + '\nmain "$@"\n')
        result = subprocess.run(
            ['bash', '-c', code, 'controlled-pipeline', str(SCRIPT),
             '--logs-dir', str(logs), *args],
            cwd=folder, env={**os.environ, 'MARKS': str(marks)},
            text=True, capture_output=True,
        )
        commands = marks.read_text().splitlines() if marks.exists() else []
        summary = json.loads((logs / 'RESULT.json').read_text()) if (logs / 'RESULT.json').exists() else None
        return result, commands, summary

    def test_complete_selected_order_and_command_logging(self):
        with tempfile.TemporaryDirectory() as d:
            result, commands, summary = self.run_controlled(d)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(commands, STAGES)
            self.assertEqual(summary['status'], 'PASS')
            self.assertTrue((Path(d) / 'logs with spaces/online.log').is_file())

    def test_manual_switches_really_skip_training_online_and_final_reset(self):
        with tempfile.TemporaryDirectory() as d:
            result, commands, summary = self.run_controlled(
                d, config='RUN_OFFLINE=0\nRUN_ONLINE=0\nRUN_RESET_AFTER=0')
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(commands, STAGES[:-2])
            self.assertNotIn('final_reset', summary)
            skipped = {r['stage'] for r in summary['results'] if r['status'] == 'SKIPPED'}
            self.assertEqual(skipped, {'offline', 'online'})

    def test_resume_and_skip_do_not_reenable_disabled_stages(self):
        with tempfile.TemporaryDirectory() as d:
            result, commands, summary = self.run_controlled(
                d, args=['--from', 'offline'], config='RUN_OFFLINE=0')
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(commands, ['online'])
            self.assertEqual(summary['requested_stages'], ['online'])

    def test_failure_stops_within_stage_and_blocks_later_stages(self):
        with tempfile.TemporaryDirectory() as d:
            result, commands, summary = self.run_controlled(
                d, args=['--from', 'offline'],
                overrides='stage_offline() { printf "offline\\n" >> "$MARKS"; false; printf "BAD\\n" >> "$MARKS"; }')
            self.assertEqual(result.returncode, 1)
            self.assertEqual(commands, ['offline'])
            self.assertEqual(summary['status'], 'FAIL')
            self.assertEqual(summary['blocked_stages'], ['online'])

    def test_final_cleanup_runs_after_failure_when_enabled(self):
        with tempfile.TemporaryDirectory() as d:
            result, commands, summary = self.run_controlled(
                d, args=['--from', 'offline', '--reset-after'],
                overrides='stage_offline() { false; printf "BAD\\n" >> "$MARKS"; }')
            self.assertEqual(result.returncode, 1)
            self.assertEqual(commands, ['reset'])
            self.assertEqual(summary['final_reset']['status'], 'PASS')
            self.assertEqual(summary['status'], 'FAIL')

    def test_final_cleanup_commands_can_be_edited_independently(self):
        with tempfile.TemporaryDirectory() as d:
            result, commands, summary = self.run_controlled(
                d, args=['--through', 'reset', '--reset-after'],
                overrides='stage_final_reset() { printf "custom_final\\n" >> "$MARKS"; }')
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(commands, ['reset', 'custom_final'])
            self.assertEqual(summary['final_reset']['status'], 'PASS')

    def test_final_cleanup_failure_is_not_reported_as_success(self):
        with tempfile.TemporaryDirectory() as d:
            result, commands, summary = self.run_controlled(
                d, args=['--from', 'online', '--reset-after'],
                overrides='stage_reset() { printf "cleanup\\n" >> "$MARKS"; false; printf "BAD\\n" >> "$MARKS"; }')
            self.assertEqual(result.returncode, 1)
            self.assertEqual(commands, ['online', 'cleanup'])
            self.assertEqual(summary['final_reset']['status'], 'FAIL')
            self.assertEqual(summary['status'], 'FAIL')

    def test_cli_can_turn_off_configured_final_cleanup(self):
        with tempfile.TemporaryDirectory() as d:
            result, commands, summary = self.run_controlled(
                d, args=['--from', 'online', '--no-reset-after'], config='RUN_RESET_AFTER=1')
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(commands, ['online'])
            self.assertNotIn('final_reset', summary)

    def test_dry_run_displays_real_commands_without_creating_logs(self):
        with tempfile.TemporaryDirectory() as d:
            logs = Path(d) / 'must not exist'
            enabled = '\n'.join(f'RUN_{name.upper()}=1' for name in STAGES)
            code = 'source "$1"; shift\n' + enabled + '\nmain "$@"\n'
            result = subprocess.run(['bash', '-c', code, 'controlled-preview', str(SCRIPT), '--dry-run', '--skip', 'offline',
                                     '--skip', 'online', '--reset-after', '--logs-dir', str(logs)],
                                    cwd=d, text=True, capture_output=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn('build_all.sh', result.stdout)
            self.assertIn('--reuse-built-fmus', result.stdout)
            self.assertIn('[SKIP] offline', result.stdout)
            self.assertIn('[SKIP] online', result.stdout)
            self.assertIn('[FINAL_RESET] 1', result.stdout)
            self.assertLess(result.stdout.index('[PLAN] twins'), result.stdout.index('[PLAN] datasets'))
            self.assertFalse(logs.exists())

    def test_logs_inside_bundle_are_rejected_before_any_stage(self):
        with tempfile.TemporaryDirectory() as d:
            inside = ROOT / 'reports/should-not-be-created-by-editable-test'
            result, commands, summary = self.run_controlled(
                d, args=['--logs-dir', str(inside)])
            self.assertNotEqual(result.returncode, 0)
            self.assertIn('Logs must remain outside', result.stderr)
            self.assertEqual(commands, [])
            self.assertIsNone(summary)
            self.assertFalse(inside.exists())

    def test_identity_mismatch_is_detected_before_any_pipeline_operation(self):
        with tempfile.TemporaryDirectory() as d:
            folder = Path(d) / 'renamed_bundle'
            folder.mkdir()
            (folder / 'MANIFEST.json').write_text(json.dumps({'release': 'old_bundle'}))
            (folder / 'PROVENANCE_POLICY.json').write_text(json.dumps({'release': 'old_bundle'}))
            code = 'source "$1"; bundle_dir="$2"; bootstrap_python=/usr/bin/python3; validate_release_identity'
            result = subprocess.run(['bash', '-c', code, 'identity-check', str(SCRIPT), str(folder)],
                                    text=True, capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn('Release identity mismatch before execution', result.stderr)
            self.assertEqual(sorted(p.name for p in folder.iterdir()),
                             ['MANIFEST.json', 'PROVENANCE_POLICY.json'])
            for name in ('MANIFEST.json', 'PROVENANCE_POLICY.json'):
                (folder / name).write_text(json.dumps({'release': folder.name}))
            result = subprocess.run(['bash', '-c', code, 'identity-check', str(SCRIPT), str(folder)],
                                    text=True, capture_output=True)
            self.assertEqual(result.returncode, 0, result.stderr)

    def test_compilation_gate_and_reset_environment_selection(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            config = root / 'TDOC_v20260911_2052/configs/environment_fixed.sh'
            config.parent.mkdir(parents=True)
            config.write_text('export ENV_LOADED=1\n')
            code = '''source "$1"
bundle_dir="$2"
bootstrap_python=/usr/bin/python3
prepare_environment twins
[[ "$TDDT_COMPILATION_ALLOWED" == 1 && "$ENV_LOADED" == 1 ]]
unset ENV_LOADED
prepare_environment datasets
[[ "$TDDT_COMPILATION_ALLOWED" == 0 && "$ENV_LOADED" == 1 ]]
unset ENV_LOADED
prepare_environment reset
[[ -z "${ENV_LOADED:-}" ]]
'''
            result = subprocess.run(['bash', '-c', code, 'gate-test', str(SCRIPT), str(root)],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == '__main__':
    unittest.main()
