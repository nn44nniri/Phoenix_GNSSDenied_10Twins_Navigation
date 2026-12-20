# Stage-7 — TDOC ISO library and semantic boundary of TDDT layers

** Installation package:** `07_TDOC_ISO_Universal_Unit_Conversion_Standard20260824_0914_repaired_v1.tar.gz`  
**Destination folder:** `TDDT_integrated_fix_v4/TDOC_ISO_Universal_Unit_Conversion_Standard20260824_0914/`  
**Source Base:** Version of the same folder in `TDDT_integrated_fix_v5.tar.gz` (internal root of `TDDT_integrated_fix_v4`).

## 1. Real domain based on problem_v1.md

The 14 clause of the document requests transformations WGS84/ECEF/ENU/NED/map CRS, Down/Up direction, grade/radian, once normalize, preservation of source/unit/frame, and `pilot throttle`'s non-equivalence with `motor norm`. The library itself already had 29 test in the field of aerospace conversions and units; Stage-7 added an optional stricter and diagnostic boundary** for consumers Layer-3 to Layer-7. This does not mean installing an adapter in TDOC orchestration or changing executable connections; the consumer must explicitly deploy the new API.

**Reforms:**

1. `src/tdoc_unit_converter/boundary.py`: `convert_boundary_envelope` with schema `TDDT-ISO-CrossLayerEnvelope-v1`; semantic compulsion, data_role, producer, transaction_id, snapshot_hash, epoch_id, source_time_s and clock_domain.
2. `pilot_throttle_reference`, `post_mixer_motor_command`, and `jsbsim_motor_position_norm` are different semantics, although unit is all `1`. Raw PWM and motor RPM/omega are also not assumed to be the same.
3. Convert NED↔ENU and FRD↔FLU together with covariance conversion; dimension control, finish, symmetry, PSD, scale^2 in unit conversion and sign fit Down/Up.
4. `normalization_history` and `frame_history` prevent the replication of a conversion. Keeping the source/transaction/snapshot is necessary, but SHA256 declared by the producer in this library does not *enhance cryptographic authenticity*.
5. Time is only comparable to `epoch_id` in explicit domain `PLANT_ELAPSED_S`. UTC/GPS/FMI should not be confused with this time; the corresponding time adapter and known epoch should be used to convert between clocks.
6. `compare_boundary_envelopes`: residual **only diagnostic** for the same semantic/unit/frame/transaction/snapshot/epoch and time tolerance; prediction role is kept as prior/reference and observation. Cannot issue Native Full Fidelity certificate.
7. `converter.py`: NaN/Inf rejection, boolean data and negative uncertainty; signatures of existing APIs (`UnitConverter.convert`, `tdoc_unit_converter.adapters`) are unchanged.
8. `src/tdoc_unit_converter/boundary_cli.py`: A read-only tool to check and record JSON. It never overwrites the report on an existing file; its execution does not send commands to MAVLink or FlightStack.
9. The metadata version in `pyproject.toml` was modified from `2.1.0` to `2.2.0` to make it identical to the existing `__version__`. The FMU model or knowledge data were not changed.

**Unchanged files:** native code ArduPilot, JSBSim, Layer-3/4/5/6/7, SARG/CRP/Climate/TEP, KStore, certificates and `runtime`. This package is source-only.

## 2. Secure installation on Debian 13

**Prerequisite:** Before Overlay, stop running processes that import the library. Backup the current folder. This archive only carries the `TDOC_ISO_Universal_Unit_Conversion_Standard20260824_0914` branch and has no runtime. Do not erase the root bundle or previous libraries.

```bash
ROOT="/media/p1/DigitalTwin/TDDT_navigation/TDOC/code/chatgpg/reference_v4/TDDT_integrated_fix_v4"
ARCHIVE="/path/to/07_TDOC_ISO_Universal_Unit_Conversion_Standard20260824_0914_repaired_v1.tar.gz"
# From the package itself before use hash Take it; Version of version checksum It comes with the package.
(cd "$(dirname "$ARCHIVE")" && sha256sum -c "$(basename "$ARCHIVE").sha256")
# Make backup before extracting from old folder.
tar -czf "$HOME/tdoc_iso_before_stage7_$(date -u +%Y%m%dT%H%M%SZ).tar.gz" \
  -C "$ROOT" TDOC_ISO_Universal_Unit_Conversion_Standard20260824_0914
# Overlay Without deleting existing folders:
tar -xzf "$ARCHIVE" -C "$ROOT"
cd "$ROOT/TDOC_ISO_Universal_Unit_Conversion_Standard20260824_0914"
export PYTHONPATH="$PWD/src:${PYTHONPATH:-}"
```

## 3. Test A: import and old API

```bash
python3 - <<'PY'
from tdoc_unit_converter import UnitConverter, convert_boundary_envelope
from tdoc_unit_converter.adapters import ned_to_enu
import tdoc_unit_converter
assert ned_to_enu((1,2,3)) == (2,1,-3)
assert abs(UnitConverter().convert(1,"ft","m").value-0.3048)<1e-12
assert callable(convert_boundary_envelope)
print("STAGE7_IMPORT_COMPAT_PASS",tdoc_unit_converter.__version__)
PY
```

Expectation: `STAGE7_IMPORT_COMPAT_PASS 2.2.0` and exit0.

## 4. Test B: All unit tests and layered boundary

```bash
./scripts/test_stage7_local.sh
echo "STAGE7_GUARD_EXIT_CODE=$?"
```

**Closed output:** `66 passed`, `STAGE7_LOCAL_BOUNDARY_PASS`, 0 exit code. Tests include NED/ENU/FRD/FLU and covariance, WGS84/ECEF references, NaN data, Truth role, comparison prior with observation, dimensionless unit with different semantics, epoch nonlinear time, and preventing double-normalize.

To run directly:

```bash
python3 -m pytest -q tests
```

In the absence of pyproj, tests that have `pytest.importorskip('pyproj')` will be `SKIPPED`; this does not mean CRS verification. On site with existing `pyproj`, expect **66 to be successful and zero skip**.

## 5. Test C: Positive CLI (unrealistic example)

```bash
mkdir -p "$ROOT/reports/stage7"
RUN=$(mktemp -d "$ROOT/reports/stage7/site_XXXXXX") || exit 1
python3 -m tdoc_unit_converter.boundary_cli \
  --input examples/stage7_ned_velocity_EXAMPLE_NOT_SITE_EVIDENCE.json \
  --output "$RUN/positive.json" \
  --target-unit m/s --target-frame ENU \
  --expected-semantic navigation_velocity --expected-role current_state \
  --expected-producer MESA_NAV --expected-epoch-id EXAMPLE_SIM_EPOCH \
  --reference-time-s 10.01
printf 'POSITIVE_EXIT_CODE=%s\n' "$?"
```

Acceptable output: `status=CONVERSION_DIAGNOSTIC_PASS_UNCERTIFIED`, `value=[2,1,3]`, diameter covariance `[0.04,0.01,0.09]`, `native_controller_certified=false`, `flight_authorized=false`, `POSITIVE_EXIT_CODE=0`. Example identifiers and hash does not produce any factual evidence.

## 6. Test D: Rejection of wrong meaning (negligible negative)

```bash
python3 -m tdoc_unit_converter.boundary_cli \
  --input examples/stage7_ned_velocity_EXAMPLE_NOT_SITE_EVIDENCE.json \
  --output "$RUN/negative.json" \
  --target-unit m/s --target-frame ENU \
  --expected-semantic post_mixer_motor_command --expected-role current_state \
  --expected-epoch-id EXAMPLE_SIM_EPOCH \
  --reference-time-s 10.01
printf 'NEGATIVE_EXIT_CODE=%s\n' "$?"
```

Expectation: `status=BLOCKED_INVALID_BOUNDARY`, `reason` with `signal_semantic_or_role_mismatch` and `NEGATIVE_EXIT_CODE=2`. Rejection of inconsistent input is *negative test success*. False data is prohibited to make this test green.

## 7. Test E: CRS reference and frame

In `test_aviation_adapters.py` tests, the WGS84 →UTM zone13 (`EPSG:32613`) path and return with explicit EPSG, WGS84 →ECEF →WGS84, ENU/NED conversion and sweep covariance are already covered. If pyproj is not installed, only CRS/UTM skips; pyproj deficiency should not be converted to approximate and undeclared conversions.

## 8. Acceptance criterion and limitation

| Exam | Acceptance condition | Status of the compilation |
|---|---|---|
| Source compatibility | Previous Healthy APIs | PASS |
| Unit/frame/covariance boundary | 66 PASS, No Failure | PASS in the editing environment |
| CLI and report | positive 0, negative 2 | PASS in the editing environment |
| Full implementation on the site | 66 PASS/exit0 | PENDING |
| Automatic connection to TDOC Orchestrator | Need to implement an opt-in adapter in TDOC | NOT CERTIFIED |
| Native Controller Verification | True ArduPilot/JSBSim trace still inadequate | NOT CERTIFIED |
| Flight Permit Online/GNSS-denied | Will not be issued | `false` |

**Objective Result:** `STAGE7_SOURCE_CONTRACT_SITE_PASS` if accepted site; but `INTEGRATED_NATIVE_FF_PASS=false` has valid predictive connection and operational evidence.**No offline training execution or FlightStack** is required for the same cross-border tests.
