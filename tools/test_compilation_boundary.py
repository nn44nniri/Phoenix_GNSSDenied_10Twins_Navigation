"""Test the strict build/data boundary and preparation output liveness."""
import importlib.util
import os
from pathlib import Path
import sys
import time
import unittest
from unittest.mock import patch

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "TDOC_v20260911_2052/src"))
from tddt_tdoc.dec_build import build


class CompilationBoundaryTests(unittest.TestCase):
    def test_post_build_phase_rejects_compilation_before_any_subprocess(self):
        with patch.dict(os.environ, {"TDDT_COMPILATION_ALLOWED": "0"}), patch("tddt_tdoc.dec_build.run_command") as command:
            with self.assertRaisesRegex(RuntimeError, "Compilation is closed"):
                build(None)
            command.assert_not_called()

    def test_preparation_rejects_implicit_compile_when_phase_is_closed(self):
        path = root / "TDOC_v20260911_2052/scripts/prepare_all.py"
        spec = importlib.util.spec_from_file_location("preparation_boundary", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        with patch.dict(os.environ, {"TDDT_COMPILATION_ALLOWED": "0"}), patch.object(sys, "argv", ["prepare_all", "--no-install"]):
            with self.assertRaises(SystemExit) as error:
                module.main()
        self.assertEqual(error.exception.code, 2)

    def test_buffered_lines_are_forwarded_while_child_is_still_running(self):
        path = root / "TDOC_v20260911_2052/scripts/prepare_all.py"
        spec = importlib.util.spec_from_file_location("preparation_stream", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        seen = []
        def capture(*args, **kwargs):
            seen.append((time.monotonic(), " ".join(map(str, args))))
        command = [sys.executable, "-u", "-c", 'import time; print("first\\nsecond",flush=True); time.sleep(.6); print("last",flush=True)']
        with patch("builtins.print", side_effect=capture):
            code, tail, elapsed = module._run_live(command, root, heartbeat_s=0)
        self.assertEqual(code, 0)
        first = next(t for t, text in seen if "first" in text)
        second = next(t for t, text in seen if "second" in text)
        self.assertLess(second - first, .3)
        self.assertIn("last", tail)


if __name__ == "__main__":
    unittest.main()
