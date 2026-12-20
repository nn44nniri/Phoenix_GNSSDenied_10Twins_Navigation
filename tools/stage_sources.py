#!/usr/bin/env python3
"""Stage the inventoried source, including files hidden by upstream .gitignore rules.

Run after git init in the bundle root. This does not commit, push or add outputs.
"""
import json
from pathlib import Path
import subprocess

root = Path(__file__).resolve().parents[1]
inventory = json.loads((root / "BUNDLE_SOURCE_INVENTORY.json").read_text())
paths = sorted(set(inventory["files"]) | {"BUNDLE_SOURCE_INVENTORY.json"})
payload = b"\0".join(p.encode() for p in paths) + b"\0"
subprocess.run(["git", "-C", str(root), "add", "--force", "--pathspec-from-file=-",
                "--pathspec-file-nul"], input=payload, check=True)
print(f"Staged {len(paths)} delivered source files and links; nothing committed or pushed.")
