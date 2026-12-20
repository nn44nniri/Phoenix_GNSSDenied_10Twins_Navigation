# Step 4 — Restore Native Pilot Controller border in Layer-4

## Delivery Scope and Definitive Limit

The `04_layer4_v20260907_0608_repaired_v1_native_boundary.tar.gz` package carries the entire **source/configuration/test/resource Layer-4** folder without runtime, certificate files, registry, or old reports. Overlay it on the existing folder, not instead of runtime. No FMU, SARG, CRP, forcing or FlightStack has been changed.

In the previous version `FullFidelityVerifier` ran the hypothetical `Layer3FMURuntime` for candidate; this replay does not replay the ArduPilot controller, spool state and the Pilot → post-mixer* mapping. As a result, model-only verification could be misinterpreted as native controller prediction.

**Executive reform:** In the presence of contextthe High Online/RTMO, command-domain Pilot or modethe High native Including QHOVER/QSTABILIZE/FBWA, The Positive Path Full-Fidelity and reuse/issuance Certificate of Certificate model-only Blocked. `reason=native_pilot_controller_prediction_unavailable`, `native_controller_certified=false` and `flight_authorized=false` They remain. Fake claim in input fields does not open this gate. for commit segment Invalid, Reason `invalid_commit_forecast_horizon` It will be registered. Certificate of Certificate model-only For the tests **Non-Native** It is still applicable in the historical range, But with scope Explicit `MODEL_ONLY_LAYER3_FMU_REPLAY`.

*Uncompleted:** Valid ArduPilot Predictor and spool and native replay have simultaneous viewings not yet built/verified. `C_FF_verified_count>0` for Native Pilot is not yet claimable. Its completion is dependent on valid trace on site and TDOC/Layer-5 integration. This package does not issue a flight license, Executive Full-Fidelity Certificate or NAV without GNSS**. TDOC owns FF on some routes; this modification is a standalone Layer-4 modification, and full TDOC validation must be done separately later.

## Installation Order at Site Location

Before changing, stop Layer-4 and TDOC consumers. Make a separate backup of the entire folder with the runtime (enough space is required for a large `ff_certificates.jsonl`). Copy the TAR file into ROOT and extract from the bundle root:

```bash
ROOT="/media/p1/DigitalTwin/TDDT_navigation/TDOC/code/chatgpg/reference_v4/TDDT_integrated_fix_v4"
cd "$ROOT"
sha256sum -c 04_layer4_v20260907_0608_repaired_v1_native_boundary.tar.gz.sha256
# Backing up the source and runtime Pre-installation maintenance according to your local policy.
tar -tzf 04_layer4_v20260907_0608_repaired_v1_native_boundary.tar.gz | head -15
tar -xzf 04_layer4_v20260907_0608_repaired_v1_native_boundary.tar.gz -C "$ROOT"
```

Do not use `--delete` or `--overwrite` on runtime/certificates.The archive lacks `/runtime/`; `runtime/verification/ff_certificates.jsonl` remains intact.

## Preparation of site test environment

**Instead of** `source configs/environment.sh`, which still exemplifies old deployment paths, set valid site roots:

```bash
ROOT="/media/p1/DigitalTwin/TDDT_navigation/TDOC/code/chatgpg/reference_v4/TDDT_integrated_fix_v4"
L4="$ROOT/layer4_v20260907_0608"
export TDDT_LAYER3_ROOT="$ROOT/layer3_v20260911_1131"
export TDDT_TWINS_ROOT="$ROOT/layer2_common"
export TDDT_CLIMATE_ROOT="$ROOT/climate_twin_v20260911_0922"
export TDDT_TDOC_ROOT="$ROOT/TDOC_ISO_Universal_Unit_Conversion_Standard20260824_0914"
export TDDT_UNIT_ADAPTER_ROOT="$TDDT_TDOC_ROOT"
export TDDT_SARG_PACKAGE_ROOT="$ROOT/SARG_v20260821_0945"
export TDDT_SARG_ROOT="$TDDT_SARG_PACKAGE_ROOT/generated/SARG"
export TDDT_BOULDER_ROOT="$ROOT/boulder_multilayer_map_builder_v20260814_1215"
export TDDT_MAP_ROOT="$TDDT_BOULDER_ROOT/outputs/region_v1_map"
export TDDT_CRP_ROOT="$TDDT_MAP_ROOT/CRP"
export PYTHONPATH="$L4/src:$TDDT_LAYER3_ROOT/src:$TDDT_TDOC_ROOT/src:${PYTHONPATH:-}"
cd "$L4"
```

## Test A — Native Pilot Protector (mandatory)

```bash
./scripts/test_stage4_local.sh
echo "GUARD_EXIT_CODE=$?"
```

Pass: `9 passed` and `STAGE4_LOCAL_GUARD_PASS` and `GUARD_EXIT_CODE=0`.

Negative tests include QHOVER/QSTABILIZE/FBWA modes, Online request, old certificate, fake verified report, invalid commit interval, model-only retention for non-native case, failure to generate new certificates, and end-to-end optimization testing under pilot context.

## Test B — Independent Diagnostic Input/Report

```bash
mkdir -p "$ROOT/reports/stage4"
RUN=$(mktemp -d "$ROOT/reports/stage4/site_XXXXXX") || exit 1
python3 scripts/check_stage4_native_readiness.py \
  --snapshot examples/stage4_native_controller_EXAMPLE_NOT_SITE_EVIDENCE.json \
  --output "$RUN/native_readiness.json"
rc=$?
echo "NATIVE_DIAGNOSTIC_EXIT_CODE=$rc"
```

**Expected and correct result:** `status=BLOCKED_NATIVE_CONTROLLER`, `NATIVE_DIAGNOSTIC_EXIT_CODE=2`, `native_controller_certified=false`, `flight_authorized=false`. The 2 number in this test is negative **Accept**. The example file is not site evidence. You can replace the input path for the actual snapshot; not having permission is still the correct result.

## Test C — Preflight and full set on real data

```bash
python3 -m layer4.cli preflight --config configs/configuration_boulder.yaml --strict-external \
  --output "$RUN/preflight.json"
echo "PREFLIGHT_EXIT_CODE=$?"
set -o pipefail
python3 -m pytest -q tests | tee "$RUN/full_pytest.txt"
echo "FULL_PYTEST_EXIT_CODE=${PIPESTATUS[0]}"
```

**Accepted Site:** `ok=true` and `PREFLIGHT_EXIT_CODE=0`, then `133 passed` and `FULL_PYTEST_EXIT_CODE=0`. In the closed build environment due to **lack of DEM/terrain_obstacles.tif operating files, only 131 successful test and two DEM dependent AGL tests failed; **those two PASS are not declared** and must be tested on the site where the actual map is available.

## Test D — Rejecting the use of the old certificate on the Online application

`test_old_model_only_cert_cannot_be_mistaken_for_online_native` internal test builds temporary certificate in tmp first for model-only and then with same state but `online_episode_id` rejects it. Expect: `9 passed`. This test **does not add anything to site certificate runtime**.

## Final criteria

| The Case | Waiting | Meaning |
|---|---|---|
| Full source/integration test | `133 passed`, exit 0 | Source acceptance and Layer-4 independent contracts |
| Native-controller certificate | `false` | Native controller credentials are not yet proven. |
| `verified_candidates` on Native Pilot Request | `[]` | Fail-closed successful |
| `C_FF_verified_count` on Native Pilot | `0` | No fake positives |
| Certificate Reuse with Online Context | Rejected | Old Offline Prior Authority |
| Runtime bank/forcing/SARG/CRP | No change | Originality of evidence preserved. |

*Stage-5:** You can start modifying Layer-5 after passing the site source tests, but `INTEGRATED_NATIVE_FF_PASS` acceptance must be suspended until the actual ArduPilot controller, spool, mode, initial state, plant time, candidate, parameter/model hashes, and residual uncertainty.
