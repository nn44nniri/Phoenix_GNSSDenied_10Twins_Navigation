# Stage-5 — Layer5 v20260911_1510: Native Pilot → FINAL fail-closed

**Source archive:** `TDDT_integrated_fix_v5.tar.gz`, internal root `TDDT_integrated_fix_v4`.  
**Result archive:** `05_layer5_v20260911_1510_repaired_v1_native_final_boundary.tar.gz`.  
**Scope:** Standalone `layer5_v20260911_1510` only. This is **source/control-authority safety repair**, not completion of ArduPilot predictor or full native flight integration.

## Summary: verified facts and changed code

Layer-4, repaired in Stage-4, can replay model-only Layer-3 FMUs. That replay does **not** execute ArduPilot's native pilot→controller→spool/mixer→post-mixer actuator path. The historical standalone Layer-5 `ONLINE_JSBSIM` path accepted verified model-only fixture data and a persisted SETD as sufficient to construct `Layer6ActionPackage`. It thus risked turning a *model-verification assertion* into a *native pilot authorization*.

| Location | Fix |
|---|---|
| `src/layer5/native_pilot_boundary.py` | Adds source-scope/readiness audit. Explicitly enumerates missing native model, parameter, mode, spool, first-move, forecast/commit, actual actuator trace, and prediction residual evidence. Caller boolean/certificate cannot upgrade availability. |
| `src/layer5/engine.py` | After input/lifecycle checks and read-only SETD load, all `ONLINE_JSBSIM` requests **fail closed** while the native predictor is not implemented. Also blocks laundering a native mode/online context through `OFFLINE_SE`. No FINAL, no control_action, no Layer6 package or environment execution; immutable SETD remains a guidance prior. Preflight explicitly distinguishes dependency readiness from native controller readiness. |
| `src/layer5/execution.py` | Direct `Layer6Assembler.assemble` calls now fail closed; they cannot bypass the engine guard via forged `certificate_id` or `verified` fields. It does **not** validate native evidence yet; no native provider exists in this release. |
| `src/layer5/engine.py` offline action | `ControlAction.actuator_targets` now correctly describes `aileron_domain,elevator_domain,throttle_domain,rudder_domain` (logical pilot references), not left/right motors/elevons. Constraints state `native_execution_authorized=false`; offline simulation result cannot be passed off as actuator command. |
| Tests | Three historically positive ONLINE integration assertions are **replaced by explicit negative fail-closed assertions**, not skipped. New tests cover forged native cert, wrong modes, unknown scope/zero verified, valid SETD but no controller model, storage invariance, direct assembler bypass, and preflight scope. |

**DO NOT CHANGE** `FINAL` or `nominal_control_ready` to true, inject dummy RPM, stretch timeouts, replace physical data or disable native verification gates to obtain a positive result.

**Deferred integration:** To support actual native pilot authorization, a real provider must replay/observe the *same selected candidate and snapshot* through the actual FCU controller, with matching mode, parameter/model hashes, controller/spool initial state, time origin, horizon and uncertainty, then link the evidence to Layer4 FF and Layer5 FINAL. Merely removing this guard is not an implementation. TDOC's independent adapter and control gates require their own later integration review.

## Installation on Debian 13 — preserve all runtime data

Before installing, stop active TDOC/Layer5 processes that import these modules. Copy archive and `.sha256` to the bundle ROOT and back up the **existing** Layer5 folder **with all of its runtime**, including `runtime/kstore` and any SETD manifests. Do not overwrite runtime evidence or previous FF certificates.

```bash
ROOT="/media/p1/DigitalTwin/TDDT_navigation/TDOC/code/chatgpg/reference_v4/TDDT_integrated_fix_v4"
cd "$ROOT"
sha256sum -c 05_layer5_v20260911_1510_repaired_v1_native_final_boundary.tar.gz.sha256
# Keep a complete separate backup of $ROOT/layer5_v20260911_1510 before overlay.
tar -tzf 05_layer5_v20260911_1510_repaired_v1_native_final_boundary.tar.gz | head -25
tar -xzf 05_layer5_v20260911_1510_repaired_v1_native_final_boundary.tar.gz -C "$ROOT"
```

The distributable tar explicitly excludes `runtime/`, `reports/`, `.pytest_cache`, `__pycache__`, and all old packaged runtime certificates, datasets and prior episode state. **Do not remove/recreate the original folder and do not use `--delete`**. It is an overlay. Production `configs/environment.sh` includes historical example paths for PT_LIB; prefer the verified environment exports below, not those defaults.

## Site test environment — same terminal for all tests

```bash
ROOT="/media/p1/DigitalTwin/TDDT_navigation/TDOC/code/chatgpg/reference_v4/TDDT_integrated_fix_v4"
L5="$ROOT/layer5_v20260911_1510"
export TDDT_LAYER5_ROOT="$L5"
export TDDT_LAYER4_ROOT="$ROOT/layer4_v20260907_0608"
export TDDT_LAYER3_ROOT="$ROOT/layer3_v20260911_1131"
export TDDT_TWINS_ROOT="$ROOT/layer2_common"
export TDDT_CLIMATE_ROOT="$ROOT/climate_twin_v20260911_0922"
export TDDT_BOULDER_ROOT="$ROOT/boulder_multilayer_map_builder_v20260814_1215"
export TDDT_SARG_PACKAGE_ROOT="$ROOT/SARG_v20260821_0945"
export TDDT_SARG_ROOT="$TDDT_SARG_PACKAGE_ROOT/generated/SARG"
export TDDT_MAP_ROOT="$TDDT_BOULDER_ROOT/outputs/region_v1_map"
export TDDT_CRP_ROOT="$TDDT_MAP_ROOT/CRP"
export TDDT_UNIT_ADAPTER_ROOT="$ROOT/TDOC_ISO_Universal_Unit_Conversion_Standard20260824_0914"
export PYTHONPATH="$L5/src:$TDDT_LAYER4_ROOT/src:$TDDT_LAYER3_ROOT/src:$TDDT_UNIT_ADAPTER_ROOT/src:${PYTHONPATH:-}"
cd "$L5"
python3 -c 'import layer5,layer5.cli; print("LAYER5_IMPORT_OK")'
```

Expected: `LAYER5_IMPORT_OK`. `TDDT_PTLIB_ROOT` is **not required for the native guard**. As that old FMU adapter is removed in the currently accepted FlightStack design, leave it unset if you do not have the historical PT_LIB. Two tests may be skipped for that dependency; never treat them as executed.

### Test A — source safety regression suite

```bash
./scripts/test_stage5_local.sh
printf 'GUARD_EXIT_CODE=%s\n' "$?"
```

**Expected:** `16 passed`, `STAGE5_LOCAL_NATIVE_BOUNDARY_PASS`, `GUARD_EXIT_CODE=0`. It is normal and required that the audit internally returns exit `2` for a native request. The wrapper asserts that expected rejection and itself returns `0`.

### Test B — strict preflight (package dependencies, NOT flight readiness)

```bash
mkdir -p "$ROOT/reports/stage5"
RUN=$(mktemp -d "$ROOT/reports/stage5/site_XXXXXX") || exit 1
python3 -m layer5.cli preflight --config configs/configuration_phoenix.yaml --strict-external --output "$RUN/preflight.json"
printf 'PREFLIGHT_EXIT_CODE=%s\n' "$?"
```

**Expected with correctly installed TDOC converter:** `ok=true`, `tdoc.ok=true`, `PREFLIGHT_EXIT_CODE=0`. The output must simultaneously report `native_pilot_controller.native_controller_certified=false`, `flight_authorized=false`, `status=BLOCKED_NATIVE_PILOT_CONTROLLER`. These are compatible results: dependency preflight is **not** native flight certification.

### Test C — read-only native boundary audit

```bash
python3 scripts/check_stage5_native_boundary.py \
  --input examples/layer4_result_verified_TEST_FIXTURE.json \
  --learning-mode ONLINE_JSBSIM \
  --output "$RUN/native_boundary.json"
NATIVE_RC=$?
echo "NATIVE_BOUNDARY_EXIT_CODE=$NATIVE_RC"
```

**Expected:** `status=BLOCKED_NATIVE_PILOT_CONTROLLER`, `reason=native_pilot_controller_prediction_unavailable`, `native_controller_certified=false`, `flight_authorized=false`, `NATIVE_BOUNDARY_EXIT_CODE=2`. This example contains test fixture certificates and is **never actual flight evidence**.

Negative test: repeating the command using the **same output filename** must fail with `BLOCKED_INVALID_INPUT`, exit `3`, preserving the original report. Do not confuse a native block with an internal exception.

### Test D — full package tests on real site

```bash
set -o pipefail
python3 -m pytest -q -rs tests 2>&1 | tee "$RUN/full_pytest.txt"
FULL_RC=${PIPESTATUS[0]}
echo "FULL_PYTEST_EXIT_CODE=$FULL_RC"
```

**Locally confirmed with TDOC converter from integrated v5 archive:** `210 passed, 2 skipped` in ~5 s. The two skipped tests are for an external **legacy PT_LIB** and have not been falsely counted as PASS. With TDOC and without PT_LIB on your site, accept `210 passed, 2 skipped` and `FULL_PYTEST_EXIT_CODE=0`; if historical PT_LIB is present the count/status may differ and **the additional enabled tests must genuinely pass**. Without TDOC in this packaging environment: `209 passed, 3 skipped`. Do not treat omitted external integration tests as full native certification.

### Test E — model-only offline run must remain diagnostic, not native authorization

The suite verifies OFFLINE_SE model-fixture acceptance yields an offline `ControlAction` whose `actuator_targets` are logical `[aileron_domain,elevator_domain,throttle_domain,rudder_domain]` and `native_execution_authorized=false`, and **no `layer6_package`**. The existing KStore tests verify preservation of the offline single-episode storage lifecycle. The positive offline `FINAL` remains a **model-scope** decision indicator, not authorization for ArduPilot.

### Test F — storage and source fingerprint

```bash
sha256sum -c 05_layer5_v20260911_1510_repaired_v1_native_final_boundary.tar.gz.sha256
# Source-only archive must not show any saved site runtime state:
tar -tzf 05_layer5_v20260911_1510_repaired_v1_native_final_boundary.tar.gz | grep '/runtime/' && echo 'UNEXPECTED_RUNTIME_IN_ARCHIVE' || echo 'SOURCE_ONLY_ARCHIVE_PASS'
```

Expected: `OK` and `SOURCE_ONLY_ARCHIVE_PASS`. Source identity is also enumerated in `MANIFEST.json` inside the package. This does **not** validate site-specific KStore contents—verify them independently if necessary.

## Acceptance summary (bounded)

| Requirement | Expected |
|---|---|
| Layer5 local guards | `16 passed`, exit0 |
| Full tests | `210 passed, 2 skipped` with TDOC and PT_LIB unset, exit0 |
| Preflight | `ok=true`, exit0 (dependencies) |
| Native pilot request without independently verified predictor | `BLOCKED_NATIVE_PILOT_CONTROLLER`, exit2 (correct negative) |
| Online FINAL | `false` |
| Online `layer6_package` and `control_action` | both null |
| Offline model prior | available for model-only workflows, not native execution |
| KStore/SS/SETD | site data preserved; no archive payload |
| Native predictor/certification | `false` / pending independent physical validation |

Suggested freeze: `STAGE5_SOURCE_CONTRACT_LOCAL_PASS`, once site full tests pass `STAGE5_SOURCE_SITE_ACCEPTED`, but **`INTEGRATED_NATIVE_FF_CERTIFIED=false`** and **`FLIGHT_AUTHORIZED=false`**. Next is Stage-6 (Layer7), while controller identification and actual pilot-domain FF remain separately blocked for final TDOC integration.
