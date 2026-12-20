# DEC-TDDT-10 Implementation Guide

The active version consists of independent training of the model scenario from start to finish, versioned knowledge transfer, and new SITL guidance. [Independent Training Manuals and Reports] (DEC_TDDT_REPORTS_FA.md) and [Final Report] (../../integration_dec_tddt_10/FINAL_REPORT_FA.md) explain the scope and actual outcome of the implementation.

## Environment and Construction

```bash
export PROJECT_ROOT="/media/p1/DigitalTwin/TDDT_navigation/TDOC/code/chatgpg/reference_v4/TDDT_integrated_fix_v4"
cd "$PROJECT_ROOT/TDOC_v20260911_2052"
source configs/environment_fixed.sh
"$PYTHON" -m pip check

# Only in case of change/It was not build Validated:
"$PYTHON" -m tddt_tdoc.cli --config configs/tdoc.yaml --profile baseline_3twin dec-build
"$PYTHON" -m tddt_tdoc.cli --config configs/tdoc.yaml --profile dec_tddt_10twin dec-build
```

The build uses CMake of existing packages. FMUs are buildable from source; there is no reliance on the FMU pre-built each package for production. CTest, FMI XML/XSD and host independent FMPy run. The three base packages are not defined and are checked by host/contract test; seven new packages have 43 CTest.

Profile and build FMUs are in `layer2_common/build/dec_profiles/<profile>/` and pointer are in `runtime/profiles/<profile>/dec_build_latest.json`. The three original FMUs have not been replaced. Use the built-in profile for the current source; combining legacy with changed source and old FMU may be rejected by identity control. A full return to original source is at the end of the guide.

ArduPilot/JSBSim, the controller and Phoenix geometry have not been overwritten or recompiled. `.venv` environment and available data are used; a public installation or upgrade is not required. Running an installation on a clean machine is not a claim to this test.

## Available data

```bash
"$PYTHON" -m tddt_tdoc.cli --config configs/tdoc.yaml --profile dec_tddt_10twin dec-datasets
./scripts/prepare_all.sh --profile dec_tddt_10twin --no-build --no-install --reuse-downloaded-datasets
"$PYTHON" -m tddt_tdoc.cli --config configs/tdoc.yaml --profile dec_tddt_10twin preflight
```

Minimal preparation, ground grid from DEM and horizontal steady field low order FFD from MicroMet builds; base CRP/SARG/TEP are maintained. Lack of optional calibration is recorded with PARTIAL/null, not Phoenix sample data. Common refresh of data and production of all fresh TEPs in independent profiles remains limited; the `prepare_all` profile path in this version is cached validation.

The actual reset has not been executed. Check the uninstall domain without deleting:

```bash
"$PYTHON" -m tddt_tdoc.cli --config configs/tdoc.yaml --profile dec_tddt_10twin reset --no-external --dry-run
```

## Complete training and fresh guidance

```bash
./scripts/prepare_dec_prototype.sh --refresh-assets --new-prior
"$PYTHON" scripts/run_online_with_reports.py --profile dec_tddt_10twin
```

The first command executes the model scenario from the existing start/destination area, DEM and forcing from scratch; no online sessions or sensor recordings are read. The newly generated SS and SETD are retained and the previous runtime/reports/KStore; the training is reduced and model-driven; the alignment of MESA in offline does not attest to the accuracy of the estimator. Online uses fresh, prior stage handoff and executes an independent mission in ArduPilot/JSBSim.

```bash
# Previous Direct Entry Point:
"$PYTHON" -m tddt_tdoc.cli --config configs/tdoc.yaml --profile dec_tddt_10twin nav-online \
  --reuse-existing-offline-knowledge --online-episodes 1 --online-max-cycles-per-episode-auto
```

To record all evidence and post-run reports, the wrapper above is recommended. Online does not require an Internet connection; a local emulator connection is required. Do not modify source/model/forcing/asset/handoff during execution. GNSS turned off and SIM_STATE are independent solely for physical environment, display and evaluation. MESA does not use it as observation. Hardware operation functionality has not been added.

## Tests and Outputs

```bash
"$PYTHON" scripts/validate_dec_fmi_lifecycle.py
"$PYTHON" scripts/validate_dec_energy_replay.py
"$PYTHON" scripts/validate_dec_field_parity.py
"$PYTHON" -m pytest -q tests/test_dec_prototype.py tests/test_dec_evidence.py \
  tests/test_realtime_sensor_contract.py tests/test_r3_06_model_compatibility.py tests/test_online_reporting.py
TDDT_PROFILE=dec_tddt_10twin "$PYTHON" -m pytest -q tests/test_reporting.py
```

Packet fixtures are SYNTHETIC_INTERFACE_TEST and are not the place for Phoenix calibration. Previous independent FMI networkless tests have also been preserved in evidence.

Reports are generated from actual data recorded in `reports/profiles/<profile>/offline` and `online`. `INDEX.html`, `mission`, and `latest` point to appropriate output, and previous report runs and versions are retained. Units, frames NED/NEU/ENU, clock, origin, and unknown values can be checked in CSV/JSON. Complete CoC/LCI and not all doc_v3 relations are claimed.

## Return

Project Root lacked Git. Primary sources in `integration_dec_tddt_10/before` and pre-reform independence/network status in `integration_dec_tddt_10/fidelity_update/<snapshot>`, as well as pre-update training/report status in `integration_dec_tddt_10/report_training_update/<snapshot>` have been maintained.

```bash
cd "$PROJECT_ROOT"
"$PROJECT_ROOT/.venv/bin/python" integration_dec_tddt_10/rollback.py
# After reviewing the detailed list:
"$PROJECT_ROOT/.venv/bin/python" integration_dec_tddt_10/rollback.py --apply
```

The hash script checks the delivered files; the next change of the user causes a halt. The fresh code is first retrieved from the archive and the original source. Data, results, research packages and the original FMUs are not deleted. Then open the fresh shell, unset `TDDT_PROFILE` and source the legacy environment; the validity of each prior must be checked by gate the same version. Changes have not been sent to GitHub.
