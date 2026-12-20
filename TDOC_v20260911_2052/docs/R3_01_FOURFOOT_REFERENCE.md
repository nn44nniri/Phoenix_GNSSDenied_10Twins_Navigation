# R3.01 — Reference Edition Phoenix stool

The R3.01 end condition in the 4 edit roadmap: XML stool and the exact reset reference, identified with four `TAIL_FOOT` and stabilized with hash. This step only stabilizes the source reference; it is not installation, model alignment or load proof.

## Location and identity of reference

```text
src/tddt_tdoc/resources/phoenix_fourfoot/r3_01_v1/
  Phoenix_FourFoot_JSBSim_Original_v1.xml
  Phoenix_FourFoot_Reset_Original_v1.xml
  REFERENCE_MANIFEST.json
```

package revision: `phoenix-fourfoot-r3.01-v1`. `Original_v1` is preserved in the filename and internal XML version of the same source. Files were received from Google Drive's approved raw link and copied without XML overwriting. manifest includes file ID, stable URL, edit time viewed, number of bytes and SHA-256; temporary download link is not saved.

| Member | bytes | SHA-256 |
|---|---:|---|
| XML | 12259 | `9118bfac6cb1bbaa05142f1c0f419fe570414be8b1dbdeffb591e7b898f64da9` |
| Reset | 445 | `a03dad713d4f3c1f72093c6db01e6fefab2bb144b600b223f81009cc7dd8a78d` |
| manifest | According to the file. | `7f174eb475785c164b9e693b93d52e71c2b40c2bd34fb5a236b42048815f59b1` |

XML source: [Phoenix_FourFoot_JSBSim_Original_v1.xml](https://drive.google.com/file/d/1OtJLki8_zWGEYzdSjkGCWoZe8O5uIw6-/view). Reset source: [Phoenix_FourFoot_Reset_Original_v1.xml](https://drive.google.com/file/d/1jwkxJ6GLdFp-CFV-NoZgDNKZMqk5UW6_/view).

## Raw XML Inventory

| contact | type | x, y, z with unit M in XML location |
|---|---|---|
| `TAIL_FOOT_L1` | STRUCTURE | 0.140, -0.280, 0.060 |
| `TAIL_FOOT_L2` | STRUCTURE | 0.140, -0.280, -0.060 |
| `TAIL_FOOT_R1` | STRUCTURE | 0.140, 0.280, 0.060 |
| `TAIL_FOOT_R2` | STRUCTURE | 0.140, 0.280, -0.060 |

For each contact, spring equals `12.0 LBS/FT` and damping equals `2.0 LBS/FT/SEC`. Units have not been converted or reinterpreted. `0.65 KG` mass and CG location equals `[0,0,0] M` are recorded at the source. Structural/body frame, CG, and datum alignments are checked at R3.02.

The reference reset includes latitude equal to 40.01 degrees of geodetic type, longitude equal to -105.3 degrees, altitude equal to `0.08 M`, phi/theta/psi angles equal to `0/89/53 DEG` and zero body speeds with `FT/SEC` units. The altitude tag alone in this report is not AGL or pitch compatibility certificate; datum/AGL is checked in R3.02.

The source identifies the call geometry as candidate and lacks a measured landing gear certificate. The aerodynamic estimate and `tddt_stage2_native_normalized.csv` output logger are retained at 200's inserted rate; no logger or simulation is executed in this step.

## Read-only and packaging use

```python
from tddt_tdoc.phoenix_reference import inspect_reference, reference_root
result = inspect_reference()
assert result["ok"]
```

This hash function adapts the manifest itself and both members to pin code; excludes file deletion, content change, even swap, or file replacement with symlink. The result is `REFERENCE_PINNED_ONLY` only; `active_installation`, `ground_load_bearing_verified`, `flight_ready` and `actuation_authority` are all false. The function does not automatically add a new gate in startup or decision loop.

Resources enter wheel with `tool.setuptools.package-data`. Removing runtime or build again, this does not destroy source reference. Reference change must be done with revision and new manifest; silent rehash of this revision is not allowed.

After `source configs/environment_fixed.sh` from TDOC root:

```bash
TMPDIR=/tmp PYTHONDONTWRITEBYTECODE=1 "$PYTHON" -B -m pytest -q -p no:cacheprovider tests/test_r3_01_reference.py
```

The raw `scripts/audit_r3_01_reference.py --output-dir <the New Undercover reports/online> --check-rebuild` inventory records a read-only comparison with deployment and stability paths. The actual reset is performed only on copy `/tmp`, build/install wheel only in temporary target and run bytecode reproduced. Hashes and inventory must be equal after each step.

## Border of later stages.

The model in `FlightStack/models/...` and the version in `ardupilot/Tools/autotest/aircraft/...` currently have BELLY_GUARD and are not equal to the reference XML. Their resets are hashed with the reference reset.

`install_flightstack_rev1.sh` installs the model from the archive and rebuilds the `FlightStack/models/phoenix_v3` path. R3.03 must bind the installation source and the actual load path with the aligned version so that the reinstall does not return the old version. The present reference is kept outside FlightStack and inside the package data; the installer did not run or change in this step.

R3.02 alignment frame/CG/datum/AGL, R3.03 install and verify load, R3.04 isolated ground contact without ARM, R3.05 fixture decision and R3.06 compatibility accept certificates. Knowledge, forcing and handoff prior are retained; old model certificate is not transferred to new reference.
