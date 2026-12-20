#!/usr/bin/env python3
# AP_FLAKE8_CLEAN
"""AI-assisted, hash-guarded Phoenix SITL electrical overlay; no certificate reuse."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / 'resources/phoenix_electric_v2'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None


def apply(ap_root, restore_base=False):
    manifest = json.loads((ROOT / 'MANIFEST.json').read_text())
    ap_root = Path(ap_root)
    for rel, hashes in manifest['files'].items():
        if sha(ap_root / rel) not in hashes.values():
            raise ValueError('Unknown source; refusing electrical overlay: ' + rel)
        if sha(ROOT / 'after' / Path(rel).name) != hashes['after_sha256']:
            raise ValueError('Electrical overlay source integrity mismatch')
    for rel, hashes in manifest['files'].items():
        target = ap_root / rel
        if restore_base:
            base = Path(__file__).resolve().parents[1] / 'resources/r6_04_body_rates_v1/after' / Path(rel).name
            if sha(base) != hashes['before_sha256']:
                raise ValueError('Unknown original body-rate source')
            target.write_bytes(base.read_bytes())
        else:
            target.write_bytes((ROOT / 'after' / Path(rel).name).read_bytes())
    return {'status': 'PASS', 'revision': manifest['revision'], 'native_rebuild_required': True}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--ardupilot-root', type=Path, required=True)
    parser.add_argument('--restore-base', action='store_true')
    args = parser.parse_args()
    print(json.dumps(apply(args.ardupilot_root, args.restore_base)))
