"""Check failure handling and final cleanup without launching a simulator."""
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location("workflow", Path(__file__).with_name("run_full_workflow.py"))
workflow = importlib.util.module_from_spec(spec)
spec.loader.exec_module(workflow)


class WorkflowTests(unittest.TestCase):
    def test_failure_blocks_dependent_stages_and_still_resets(self):
        calls = []
        def stage(root, name, output, env, **_):
            calls.append(name)
            return {"stage": name, "returncode": 7 if name == "datasets" else 0}
        with tempfile.TemporaryDirectory() as directory:
            logs = Path(directory) / "new-logs"
            with patch.object(sys, "argv", ["workflow", "--from", "datasets", "--reset-after", "--logs-dir", str(logs)]), patch.object(workflow, "run_stage", side_effect=stage):
                self.assertEqual(workflow.main(), 2)
            result = json.loads((logs / "RESULT.json").read_text())
        self.assertEqual(calls, ["datasets", "reset"])
        self.assertEqual(result["status"], "FAIL")
        self.assertEqual(result["blocked_stages"], ["prototype", "offline", "online"])

    def test_dry_run_does_not_create_output(self):
        with tempfile.TemporaryDirectory() as directory:
            logs = Path(directory) / "must-not-exist"
            with patch.object(sys, "argv", ["workflow", "--dry-run", "--logs-dir", str(logs)]), patch.object(workflow, "run_stage") as stage:
                self.assertEqual(workflow.main(), 0)
                stage.assert_not_called()
            self.assertFalse(logs.exists())

    def test_logs_inside_bundle_are_refused(self):
        root = Path(workflow.__file__).resolve().parents[1]
        with patch.object(sys, "argv", ["workflow", "--logs-dir", str(root / "reports/unsafe")]):
            with self.assertRaises(SystemExit) as error:
                workflow.main()
        self.assertEqual(error.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
