#!/usr/bin/env python3
"""Compile first-party Python components into build/ before any dataset download."""
import importlib
import json
import os
from pathlib import Path
import py_compile

root = Path(__file__).resolve().parents[1]
if os.environ.get("TDDT_COMPILATION_ALLOWED") == "0":
    raise RuntimeError("Python compilation is closed after the build phase")
packages = json.loads((root / "MANIFEST.json").read_text())["packages"]
packages += ["tools", "presentation"]
packages += ["layer6_v20261007_1032/FlightStack/phoenix_environment_adapter_v2",
             "layer6_v20261007_1032/FlightStack/phoenix_controller",
             "layer6_v20261007_1032/FlightStack/models/phoenix_v3"]
skip = {"build", "runtime", "reports", "results", "outputs", "generated", "cache",
        "__pycache__", ".venv", "venv-ardupilot-debian13", ".git", "FlightStack"}
compiled = []
for name in packages:
    base = root / name
    for directory, dirs, files in os.walk(base, followlinks=False):
        dirs[:] = [d for d in dirs if d not in skip]
        for filename in files:
            source = Path(directory) / filename
            if source.suffix != ".py" or source.is_symlink():
                continue
            relative = source.relative_to(root)
            target = root / "build/python_layers" / relative.with_suffix(".pyc")
            target.parent.mkdir(parents=True, exist_ok=True)
            py_compile.compile(str(source), cfile=str(target), doraise=True)
            compiled.append(relative.as_posix())
modules = ["tddt_tdoc", "layer3", "layer4", "layer5", "layer6", "tddt_layer7",
           "twins_fmi", "tdoc_unit_converter"]
imports = {}
for name in modules:
    module = importlib.import_module(name)
    path = Path(module.__file__).resolve()
    if not path.is_relative_to(root):
        raise RuntimeError(f"Module resolved outside this bundle: {name}: {path}")
    imports[name] = str(path.relative_to(root))
report = {"status": "PASS", "compiled_python_files": len(compiled), "imports": imports,
          "scope": "Python bytecode compilation and local source imports; dataset-dependent readiness is checked later"}
(root / "build/python_layers/COMPILE_REPORT.json").write_text(json.dumps(report, indent=2) + "\n")
print(json.dumps(report, indent=2))
