#!/usr/bin/env python3
"""Preserve shared generated inputs before the existing central preparation runs."""
import argparse, hashlib, json, shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
INPUTS = (
    "layer2_common/resources/tddt_layer2",
    "DT3_MicroMet/resources/tddt_layer2",
    "boulder_multilayer_map_builder_v20260814_1215/outputs/region_v1_map",
    "SARG_v20260821_0945/generated/SARG",
    "internet_datasets/climate_twin",
    "DT3_MicroMet/climate_dataset",
)


def input_files(folder, ancestors=frozenset()):
    # TEP owners are directory symlinks under the shared Layer-2 package.
    # Follow those aliases, while refusing a recursive directory cycle.
    real=folder.resolve()
    if real in ancestors:
        return
    for path in sorted(folder.iterdir()):
        if path.is_dir():
            yield from input_files(path,ancestors|{real})
        elif path.is_file():
            yield path


def preserve(destination):
    destination = destination.resolve()
    destination.mkdir(parents=True, exist_ok=False)
    manifest = []
    for name in INPUTS:
        source = ROOT / name
        if not source.exists():
            continue
        for path in input_files(source):
            if not path.is_file():
                continue
            relative = path.relative_to(ROOT)
            target = destination / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            # Materialize file bytes so a later source refresh cannot change the snapshot.
            shutil.copy2(path, target, follow_symlinks=True)
            original = hashlib.file_digest(path.open("rb"), "sha256").hexdigest()
            copied = hashlib.file_digest(target.open("rb"), "sha256").hexdigest()
            if original != copied:
                raise RuntimeError("Input changed during snapshot: " + str(relative))
            manifest.append({"original": str(relative), "snapshot": str(target),
                             "sha256": copied, "original_symlink": str(path.readlink()) if path.is_symlink() else None})
    (destination / "INPUT_MANIFEST.json").write_text(json.dumps(manifest, indent=2))
    print("Preserved shared input files:", len(manifest), destination, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    preserve(parser.parse_args().destination)
