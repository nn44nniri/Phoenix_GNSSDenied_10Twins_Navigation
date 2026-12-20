# Step 11 — TDOC Cross-Layer Integration Boundary (1 version)

## Purpose and scope

This Overlay is installed on `TDOC_v20260911_2052` from the TDDT bundle. The base version is the `TDDT_integrated_fix_v5.tar.gz` archive with `TDDT_integrated_fix_v4` internal root. This step is done after limited acceptance of independent tests of the 1 to 10 steps. There are no changes in the runtime, KStore, FMU, SARG, CRP, pressing or maps in the package.

**This package does not guarantee that the TDDT is ready to fly.** The prediction model of the same internal control rule ArduPilot has not yet been provided/approved. Also, the AGL vertical reference and independent wind, temperature and humidity actions are not certified in JSBSim. So any valid reference result remains `flight_authorized=false`.

## The original amendments

1. In `src/tddt_tdoc/adapters/layer6.py`, `online_control_readiness().ok`, and `Layer5 FINAL` are no longer sufficient to send commands on their own. A standalone `verify_native_execution_evidence` method in Layer5 adapter should evaluate the *native* model of the controller and corresponding execution and return `native_execution_model_matched=true`. **This verifier is not available in the current version; so the Native path is still fail-closed.** The presence of flag in the input or readiness alone does not bypass it.
2. `layer6_package.transaction_id` will not be turned off if it conflicts with the original ID. The `candidate_id` difference is rejected depending on the decision candidate, if both are present.
3. In `src/tddt_tdoc/layer6_bridge.py`, timeout and infinite/invalid deadline are rejected before submit; the plant timestamp starting command action should not be further behind the snapshot before the command.
4. Reading only `src/tddt_tdoc/integration_audit.py` And the command `tddt-tdoc audit-integration`, Outlets **Real real** Stage-8, Stage-9 and Stage-10 They connect them together: hash File file forcing and FMU, Dimensions/CRS/affine/hash rasterHa ha, region Joint Joint Joint Boulder and SARG, The number of records and index, SHA256 FMUthe High MESA_NAV/WingMPET, Declaring no data change, And the lack of executive authorization in this evidence. Existence of Source Guard Modified Stages 5 to 10 And the origins of ten libraries are examined.
5. The point CLI path does not intentionally enable `TDOCOrchestrator`, `diagnostic_session`, SITL, GUI, reset, offline training and KStore; only the optional `--output` output file is written.
6. The historical `test_ack_without_execution_correlation_fails_closed` test was updated in line with the stricter policy of Stage-11: Without the Native model certificate even intake does not occur.

## Package and Installation

In this guide, `ROOT` is the root of the site installation:

```bash
ROOT="/media/p1/DigitalTwin/TDDT_navigation/TDOC/code/chatgpg/reference_v4/TDDT_integrated_fix_v4"
cd "$ROOT"

# Before the installation, TDOC And consumers stop it and back up the changeable sources.
sha256sum -c 11_TDOC_v20260911_2052_repaired_v1_cross_layer_integration_boundary.tar.gz.sha256

tar -xzf 11_TDOC_v20260911_2052_repaired_v1_cross_layer_integration_boundary.tar.gz -C "$ROOT"

TDOC="$ROOT/TDOC_v20260911_2052"
source "$TDOC/configs/environment.sh"
cd "$TDOC"
export PYTHONPATH="$TDOC/src:${PYTHONPATH:-}"
```

**NOTE:** This TAR is an Overlay, not the full TDOC bundle. Do not delete the previous folder. Before each Overlay, back up the previous changeable source files for rollback; do not erase any runtime/knowledge/dataset.

## Test A — Native Gate and Limit Regressions

```bash
cd "$TDOC"
./scripts/test_stage11_local.sh
echo "STAGE11_LOCAL_EXIT_CODE=$?"
```

Waiting in an environment where previous steps have been installed:

```text
38 passed
STAGE11_LOCAL_CROSS_LAYER_GUARDS_PASS
STAGE11_LOCAL_EXIT_CODE=0
```

These 38 tests include the new 23 test and the selected 15 regression test. Positive/negative tests all use non-operational fixtures; their victory does not create site evidence or actual implementation of the controller.

## Prepare 8, 9 and 10 stages reports

The point needs the *real JSON files* that you have already generated on the site.

- `forcing_binding.json` from Stage-8; `FORCING_EPOCH_BOUND_DIAGNOSTIC_ONLY` status and exit 0
- `site_map_audit.json` from Stage-9; `MAP_CRP_SPATIAL_DIAGNOSTIC_PASS_UNCERTIFIED` status and exit 0
- `sarg_source_hashes.json` from Stage-10 **With `--twins-root` implementation**; `SARG_REFERENCE_CONTRACT_DIAGNOSTIC_PASS_UNCERTIFIED` and `source_fmu_hash_binding_checked=true` status

To find files without reproducing them:

```bash
find "$ROOT/reports/stage8" -name forcing_binding.json -type f -print
find "$ROOT/reports/stage9" -name site_map_audit.json -type f -print
find "$ROOT/reports/stage10" -name sarg_source_hashes.json -type f -print
```

To ensure the novelty and identity of the version, select the exact path of valid files corresponding to the same accepted freeze execution; using the newest file alone does not document its validity.

```bash
S8="/PATH/TO/reports/stage8/binding_XXXXXX/forcing_binding.json"
S9="/PATH/TO/reports/stage9/site_XXXXXX/site_map_audit.json"
S10="/PATH/TO/reports/stage10/site_XXXXXX/sarg_source_hashes.json"
```

## Test B — Real Site Interlayer Audit

```bash
mkdir -p "$ROOT/reports/stage11"
RUN=$(mktemp -d "$ROOT/reports/stage11/audit_XXXXXX") || exit 1

./scripts/audit_stage11_cross_layer.sh "$S8" "$S9" "$S10" "$RUN/integration.json" \
  > "$RUN/audit_stdout.json"
RC=$?
echo "STAGE11_AUDIT_EXIT_CODE=$RC"
python3 - "$RUN/integration.json" <<'PY'
import json,sys
r=json.load(open(sys.argv[1]))
print('status:',r['status'])
print('checks:',len(r['checks']),'blockers:',r['blockers'])
print('flight_authorized:',r['flight_authorized'])
PY
```

Output **acceptable with consistent data**:

```text
status = CROSS_LAYER_REFERENCE_BINDING_PASS_UNCERTIFIED
diagnostic_binding_comparable = true
blockers = []
flight_authorized = false
native_controller_certified = false
native_environment_confirmed = false
native_agl_verified = false
STAGE11_AUDIT_EXIT_CODE=0
```

**Credibility difference:** `CROSS_LAYER_REFERENCE_BINDING_PASS_UNCERTIFIED` only means hash/metadata/interface matching; not proof of command execution, controller dynamics, GNSS-denied flight, or physical environment certificate.

If the status equals `BLOCKED_CROSS_LAYER_CONTRACT` and exit 2, check the output JSON file; the `blockers` and `checks` keys show the exact location of the mismatch. Avoid changing the hash in the manifest or unauthorised reconstruction of the dataset just to pass the test.

## Test C – Correct Rejection of Native Application

```bash
./scripts/audit_stage11_cross_layer.sh "$S8" "$S9" "$S10" "$RUN/native_required.json" --require-native \
  > "$RUN/native_stdout.json"
RC=$?
echo "STAGE11_NATIVE_EXIT_CODE=$RC"
```

In case of successful audit B:

```text
status = BLOCKED_NATIVE_CONTROLLER_AND_ENVIRONMENT_CERTIFICATION_UNAVAILABLE
STAGE11_NATIVE_EXIT_CODE=2
flight_authorized = false
```

Code 2 **Test success is negative**, not software failure; valid Native prediction is not yet available.

## Test D — Intentional error without changing the datasets

Just corrupt a JSON copy of the Stage-9 report; no original TIFF, CRP, or SARG changes:

```bash
python3 - "$S9" "$RUN/bad_stage9.json" <<'PY'
import json,sys
r=json.load(open(sys.argv[1]))
r['region_sha256']='0'*64
json.dump(r,open(sys.argv[2],'w'),indent=2)
PY

# Intentionally Outreach Reports $ROOT/reports He also rejects it.
./scripts/audit_stage11_cross_layer.sh "$S8" "$RUN/bad_stage9.json" "$S10" "$RUN/wrong_region.json" \
  > "$RUN/wrong_region_stdout.json"
RC=$?
echo "STAGE11_NEGATIVE_EXIT_CODE=$RC"
```

Expected result: `BLOCKED_CROSS_LAYER_CONTRACT` and `STAGE11_NEGATIVE_EXIT_CODE=2` with blocker corresponding to `stage9_region_sha256` or `stage9_stage10_region_binding`.

## Full TDOC Exam Status and Limitations

In our extracted environment (without runtime, knowledge, original DEMs and all integrated versions of the site), the entire TDOC historical set is not green.

- Original Baseline: `110 failed, 469 passed, 3 skipped`.
- After Stage-11: `110 failed, 492 passed, 3 skipped`.
- No new failures have been created in comparing the identifiers of the two sets; 23 has become the new PASS test.

This statistic does not constitute complete acceptance of TDOC tests**; many older tests require real runtime/knowledge/DEM/SITL or old architectural assumptions. To accept operational integration, the same full implementation must be analyzed separately on a site environment with the right dependencies. Old failures should not be turned off by skip or expected change.

## Acceptance and Open Dependency Conditions

- Acceptance *Stage-11 corrections*: Test A Exit 0, Count 38 PASS.
- Accept *binding reference of steps 8 to 10 on site*: Test B Exit 0, all PASS checks.
- Accept *fail-closed Native*: Test C Exit 2, `flight_authorized=false`.
- Accept *identity change protection*: Test D Exit 2.
- *Full acceptance of TDOC/FlightStack: Not yet possible*, as the controller's native model prediction, independent evidence of actuation/spool, continuous authorized timing, environmental readback, and vertical datum/AGL have not been verified.

Offline training is not necessary for A to D tests. For real Online, valid offline knowledge and operational evidence is necessary; do not infer it from reference reports or fixtures.
