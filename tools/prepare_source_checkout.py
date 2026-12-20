#!/usr/bin/env python3
"""Give an exported FlightStack source tree a local build identity, without downloads.

ArduPilot's Waf requires a Git HEAD even when submodule updates are disabled.
The local snapshot commit is explicitly distinct from the upstream revision in
SOURCE_EXPORTS.json. Full reset removes this reproducible nested Git metadata.
"""
import argparse
import json
from pathlib import Path
import subprocess


def prepare(path: Path) -> None:
    root = Path(__file__).resolve().parents[1]
    path = path.resolve()
    relative = path.relative_to(root).as_posix()
    exports = json.loads((root / "SOURCE_EXPORTS.json").read_text())
    entry = next((x for x in exports["repositories"] if x["path"] == relative), None)
    if entry is None:
        raise ValueError("Directory is not a declared source export")
    if (path / ".git").exists():
        return
    subprocess.run(["git", "init", "--", str(path)], check=True)
    subprocess.run(["git", "-C", str(path), "add", "--all", "--", "."], check=True)
    message = ("Build snapshot of exported Phoenix sources\n\n"
               f"Original upstream revision: {entry['revision']}\n"
               "Local source modifications are included; this is not the upstream commit.")
    subprocess.run(["git", "-C", str(path), "-c", "user.name=Phoenix source build",
                    "-c", "user.email=source-build@localhost", "-c", "commit.gpgsign=false",
                    "-c", "core.hooksPath=/dev/null", "commit", "--quiet", "-m", message], check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    prepare(parser.parse_args().path)
