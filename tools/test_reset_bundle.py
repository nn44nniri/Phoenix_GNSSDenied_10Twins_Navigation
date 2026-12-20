"""Exercise destructive reset in disposable trees, never against a live bundle."""
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

spec = importlib.util.spec_from_file_location("reset_bundle", Path(__file__).with_name("reset_bundle.py"))
reset_bundle = importlib.util.module_from_spec(spec)
spec.loader.exec_module(reset_bundle)


class FactoryResetTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / "relocated-bundle"
        self.root.mkdir()
        self.write("MANIFEST.json", json.dumps({"reset_contract": "source-only-v1"}))
        self.write("src/model.cpp", "// locally edited source\n")
        self.write("config/vehicle.json", '{"mass": 1}')
        self.write("data/generate.py", "print('source')\n")
        self.write("data/geometry.msh", "$MeshFormat\n2.2 0 8\n")
        self.protected = ["MANIFEST.json", "src/model.cpp", "config/vehicle.json",
                          "data/generate.py", "data/geometry.msh"]
        self.inventory()

    def write(self, name, value):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(value, bytes):
            path.write_bytes(value)
        else:
            path.write_text(value)
        return path

    def inventory(self):
        self.write("BUNDLE_SOURCE_INVENTORY.json", json.dumps({
            "schema": "phoenix-source-inventory-v1", "files": dict.fromkeys(self.protected, {}),
            "directories": ["src", "config", "data", "runtime", "internet_datasets"],
        }))

    def populate(self):
        for path in ["runtime/profiles/dec_tddt_10twin/knowledge/handoff/offline.json.gz",
                     "runtime/profiles/baseline_3twin/state.json", "reports/mission/result.json",
                     "internet_datasets/map.tif", "DT1/fmus/MESA_NAV.fmu", "DT1/build/model.o",
                     "DT1/resources/tddt_layer2/MESA_NAV/tep/manifest.json", "data/training.csv",
                     "layer4_v20260907_0608/resources/rom/pod_metadata.json",
                     "layer4_v20260907_0608/resources/pareto/explicit_regions.json",
                     ".venv/lib/site-packages/package.py", "tests/cycle_output.json",
                     "src/libmodule.so.1", "src/__pycache__/model.pyc", "mav.tlog.raw",
                     "tools/precompiled.jar", "src/extension.wasm"]:
            self.write(path, "generated")
        self.write("bin/extensionless-executable", b"\x7fELF\x02\x01")
        self.write("boulder/cache/response.json", '{"downloaded": true}')
        self.write("scratch/download.gpkg", b"SQLite format 3\0test-only")

    def test_dry_run_never_changes_tree(self):
        self.populate()
        before = sorted(str(p.relative_to(self.root)) for p in self.root.rglob("*"))
        report = reset_bundle.reset(self.root, dry_run=True)
        self.assertGreater(report["target_count"], 0)
        self.assertEqual(before, sorted(str(p.relative_to(self.root)) for p in self.root.rglob("*")))

    def test_full_reset_and_second_reset_are_clean(self):
        self.populate()
        self.write("src/new_code.py", "# new source survives\n")
        self.write(".git/HEAD", "ref: refs/heads/main\n")
        reset_bundle.reset(self.root)
        for path in self.protected + ["src/new_code.py", ".git/HEAD"]:
            self.assertTrue((self.root / path).is_file(), path)
        self.assertFalse((self.root / ".venv").exists())
        self.assertFalse((self.root / "bin/extensionless-executable").exists())
        self.assertEqual(list((self.root / "internet_datasets").iterdir()), [])
        self.assertEqual(reset_bundle.reset(self.root)["target_count"], 0)

    def test_dataset_symlink_never_deletes_external_data(self):
        outside = Path(self.temp.name) / "original-datasets"
        outside.mkdir()
        (outside / "keep.csv").write_text("must survive")
        (self.root / "internet_datasets").symlink_to(outside, target_is_directory=True)
        reset_bundle.reset(self.root)
        self.assertEqual((outside / "keep.csv").read_text(), "must survive")
        self.assertFalse((self.root / "internet_datasets").is_symlink())

    def test_source_symlink_is_preserved(self):
        self.protected.append("src/common")
        (self.root / "src/common").symlink_to("../data", target_is_directory=True)
        self.inventory()
        reset_bundle.reset(self.root)
        self.assertEqual((self.root / "src/common").readlink(), Path("../data"))

    def test_exported_nested_git_is_removed_but_root_git_survives(self):
        self.write("SOURCE_EXPORTS.json", json.dumps({"repositories": [{"path": "FlightStack/ardupilot"}]}))
        self.write("FlightStack/ardupilot/.git/HEAD", "temporary build identity")
        self.write(".git/HEAD", "main project")
        reset_bundle.reset(self.root)
        self.assertFalse((self.root / "FlightStack/ardupilot/.git").exists())
        self.assertEqual((self.root / ".git/HEAD").read_text(), "main project")

    def test_corrupt_inventory_refuses_before_deletion(self):
        self.populate()
        self.write("BUNDLE_SOURCE_INVENTORY.json", json.dumps({
            "schema": "phoenix-source-inventory-v1", "files": {"../escape": {}}, "directories": []}))
        with self.assertRaises(ValueError):
            reset_bundle.reset(self.root)
        self.assertTrue((self.root / "reports/mission/result.json").is_file())

    def test_protected_path_symlink_parent_is_not_followed(self):
        outside = Path(self.temp.name) / "outside-source"
        outside.mkdir()
        (outside / "training.csv").write_text("outside")
        (self.root / "data/geometry.msh").unlink()
        (self.root / "data/generate.py").unlink()
        (self.root / "data").rmdir()
        (self.root / "data").symlink_to(outside, target_is_directory=True)
        reset_bundle.reset(self.root)
        self.assertEqual((outside / "training.csv").read_text(), "outside")


if __name__ == "__main__":
    unittest.main()
