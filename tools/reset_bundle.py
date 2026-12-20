#!/usr/bin/env python3
"""Reset this source bundle using only the Python standard library.

No environment-supplied paths are used, and directory symlinks are never followed.
The inventory protects delivered source/configuration, including local edits.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import shutil
import sys

GENERATED_DIRS = {
    "build", "build-debug", "build-release", "CMakeFiles", "runtime", "reports",
    "results", "outputs", "generated", "logs", "data_output", "__pycache__",
    ".pytest_cache", ".mypy_cache", ".ruff_cache", ".cache", "cache", ".venv", "venv",
    "env", "venv-ardupilot-debian13", ".tox", ".nox", "dist", "site-packages",
    "node_modules", "kstore", "knowledge", "SS_SETD_KSTORE", "tep", "validation",
    "internet_datasets", "climate_dataset", ".phoenix_v3_preinstall_backups",
}
BINARY_SUFFIXES = {
    ".o", ".obj", ".a", ".so", ".dylib", ".dll", ".exe", ".elf", ".bin",
    ".hex", ".lib", ".pyd", ".pyc", ".pyo", ".fmu", ".apj", ".deb", ".whl",
    ".uf2", ".dfu", ".px4", ".vbrain", ".vrx", ".wasm", ".class", ".jar",
    ".bc", ".axf", ".ihx", ".dex", ".msi",
}
DATA_SUFFIXES = {
    ".csv", ".jsonl", ".npz", ".npy", ".tif", ".tiff", ".nc", ".grib",
    ".grib2", ".h5", ".hdf5", ".pkl", ".pickle", ".pt", ".pth", ".onnx",
    ".sqlite", ".sqlite3", ".db", ".grid", ".tlog", ".log", ".bag", ".pcap",
    ".gpkg", ".parquet", ".feather", ".arrow", ".las", ".laz",
}
SOURCE_SUFFIXES = {
    ".py", ".sh", ".c", ".cc", ".cpp", ".cxx", ".h", ".hh", ".hpp",
    ".f", ".f90", ".rs", ".js", ".ts", ".tsx", ".jsx", ".lua", ".m",
    ".cmake", ".in", ".vspscript", ".patch", ".diff", ".md", ".rst",
}
STATE_NAMES = {
    "eeprom.bin", "mav.parm", "mav.tlog", "mav.tlog.raw", ".flightstack_rev1",
    "CMakeCache.txt", "cmake_install.cmake", "CTestTestfile.cmake",
    "compile_commands.json", ".coverage", "coverage.xml", "tasklist.json",
}
LEARNED_ROOTS = {
    "layer4_v20260907_0608/resources/edge_model",
    "layer4_v20260907_0608/resources/rom",
    "layer4_v20260907_0608/resources/pareto",
}
MAGIC = (b"\x7fELF", b"!<arch>\n", b"MZ", b"\0asm", b"\xca\xfe\xba\xbe", b"\xfe\xed\xfa\xce", b"\xfe\xed\xfa\xcf",
         b"\xce\xfa\xed\xfe", b"\xcf\xfa\xed\xfe")


def compiled(path: Path) -> bool:
    if path.suffix.lower() in BINARY_SUFFIXES or ".so." in path.name:
        return True
    if path.is_file() and not path.is_symlink():
        with path.open("rb") as handle:
            return handle.read(8).startswith(MAGIC)
    return False


def generated_dir(name: str) -> bool:
    return (name in GENERATED_DIRS or name.startswith((".test_state", "cmake-build-"))
            or name.endswith((".egg-info", ".dist-info")))


def artifact(path: Path, relative: Path, directory: bool) -> bool:
    parts = relative.parts
    if any(relative.as_posix() == p or relative.as_posix().startswith(p + "/") for p in LEARNED_ROOTS):
        return True
    if any(generated_dir(p) for p in parts):
        return True
    if directory:
        return False
    if compiled(path) or path.name in STATE_NAMES:
        return True
    if path.name.startswith((".lock-waf", ".waf")) or path.name.endswith(("~", ".swp")):
        return True
    suffixes = {s.lower() for s in path.suffixes}
    if suffixes & DATA_SUFFIXES or path.name.endswith((".tar.gz", ".tar.xz", ".tar.bz2")):
        return True
    if path.suffix.lower() in SOURCE_SUFFIXES:
        return False
    if "data" in parts or "tests" in parts or "test-senarios" in parts:
        return True
    if "fmus" in parts or "binaries" in parts:
        return True
    return False


def load_inventory(root: Path) -> dict:
    inventory = json.loads((root / "BUNDLE_SOURCE_INVENTORY.json").read_text())
    if inventory.get("schema") != "phoenix-source-inventory-v1":
        raise ValueError("Unsupported source inventory")
    manifest = json.loads((root / "MANIFEST.json").read_text())
    if manifest.get("reset_contract") != "source-only-v1":
        raise ValueError("This directory is not a reset-enabled source bundle")
    for name in [*inventory["files"], *inventory["directories"]]:
        p = Path(name)
        if p.is_absolute() or ".." in p.parts or not p.parts:
            raise ValueError(f"Unsafe inventory path: {name}")
    return inventory


def plan_reset(root: Path, inventory: dict) -> list[Path]:
    protected = set(inventory["files"]) | {"BUNDLE_SOURCE_INVENTORY.json"}
    baseline_dirs = set(inventory["directories"])
    ancestors = set()
    for name in protected:
        ancestors.update(p.as_posix() for p in Path(name).parents if p != Path("."))
    targets = []
    exports = root / "SOURCE_EXPORTS.json"
    exported_repos = {r["path"] for r in json.loads(exports.read_text())["repositories"]} if exports.is_file() else set()
    for current, dirs, files in os.walk(root, followlinks=False):
        current = Path(current)
        for name in sorted(dirs + files):
            p = current / name
            rel = p.relative_to(root)
            key = rel.as_posix()
            if name == ".git":
                if rel.parent.as_posix() in exported_repos:
                    targets.append(p)
                if name in dirs:
                    dirs.remove(name)
                continue
            is_directory = name in dirs
            if is_directory and key in baseline_dirs and not p.is_symlink() and not any(p.iterdir()):
                continue
            if key in protected:
                if p.is_symlink() and is_directory:
                    dirs.remove(name)
                continue
            # A generated-directory symlink is removed as a link, never traversed.
            if artifact(p, rel, is_directory) and key not in ancestors:
                targets.append(p)
                if is_directory:
                    dirs.remove(name)
            elif p.is_symlink() and is_directory:
                dirs.remove(name)
    return targets


def reset(root: Path, *, dry_run: bool = False) -> dict:
    root = root.resolve()
    inventory = load_inventory(root)
    targets = plan_reset(root, inventory)
    removed = []
    for path in targets:
        # Recheck ancestors immediately before mutation; do not cross a symlink.
        if any(p.is_symlink() for p in path.parents if p != root and root in p.parents):
            raise RuntimeError(f"A reset target acquired a symlink parent: {path}")
        rel = path.relative_to(root).as_posix()
        if not dry_run:
            if path.is_symlink() or not path.is_dir():
                path.unlink(missing_ok=True)
            else:
                shutil.rmtree(path)
        removed.append(rel)
    if not dry_run:
        for name in inventory["directories"]:
            path = root / name
            if path.is_symlink() or any(p.is_symlink() for p in path.parents if p != root and root in p.parents):
                continue
            path.mkdir(parents=True, exist_ok=True)
    return {"ok": True, "schema": "phoenix-factory-reset-v1", "dry_run": dry_run,
            "root": str(root), "target_count": len(removed), "targets": removed,
            "scope": "All profiles, datasets, training, execution, compiled outputs and virtual environments; source edits and bundle-root Git metadata preserved"}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true", help="List targets without changing any file")
    args = parser.parse_args(argv)
    try:
        report = reset(Path(__file__).resolve().parents[1], dry_run=args.dry_run)
    except (OSError, ValueError, RuntimeError, KeyError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}), file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
