# Step 6 — `layer7_v20260901_0921`: state-pair and residual validation boundary

**Base of modification:** `problem_v1.md`, section "11. Layer7" and existing contracts `ExecutionEvidence`, `PredictionEvidence`, `NetworkSnapshot`, `output_semantics`, `state_transaction_match`.  
**Package:** `06_layer7_v20260901_0921_repaired_v1_native_pair_boundary.tar.gz`, internal folder of `layer7_v20260901_0921/`.  
**Status:** Modification of diagnostic source/gate; **NO** Implement native controller provider, not flight authorization.

## 1. Cause and Actual Corrections

The base code only measures quantity/unit/frame matching for `y_real/y_hat_td`; the name parity of state and command keys alone is not physically sufficient. `pilot_control_effort`, post-mixer motor command, PWM and RPM are not the same. `state_transaction_match=true` claimed in metadata, without actual matching of identifiers and times, is not a valid certificate.

New version:

- **L7-01**: `src/tddt_layer7/native_pair.py` has been added. Whenever evidence of Native Pilot/QHOVER/QSTABILIZE/FBWA implementation, metadata Online or fallback of `pilot_control_effort`, the matching gate is *strictly* enabled.
- **L7-02**: Matching `transaction_id`, `candidate_id`, `snapshot_hash`, `command_id`, `flight_mode`, `execution.command_id`, `NetworkSnapshot.content_hash`, `actuator_feedback_id`, source type state and plant time with explicit tolerances is necessary; `target_plant_timestamp` and the actual sample must be contemporaneous.
- **L7-03**: The state itself (`x_obs/x_hat_td`) must be **both existing and have exactly the same set of keys**. Unit/frame/quantity matching is mandatory for each signal state; GPS validation truth does not take the place of current navigation. RPM is comparable only to the independent sensor/native source claim; this claim does not exist in this authentication tool.
- *L7-04*: All physical outputs compared require the same meaning of quantity/frame/unit and positive/finite variance; the quantity of `pilot_control_effort` is never accepted in place of physical state.
- **L7-05**: Legacy login gate also rejects NaN/Inf and `sigma_pred <= 0`. Non-finite or out-of-freshness timestamps are rejected.
- **L7-06**: Even state-pair with all compatible fields** is only `PAIR_COMPARABLE_DIAGNOSTIC_ONLY`**; its source is not available in this independent module, native-controller replay/certificate. `native_controller_certified=false`, `dynamic_validation_certified=false` and `flight_authorized=false` are maintained constant.
- **L7-07**: The `Layer7Pipeline.process()` path sends any native unlicensed external input to `REJECT`, without invalid residual calculation, GP/drift update, add to KStore or generate typed feedback/commit. The old model-driven path remains offline for compatible computing, but `evidence_scope=LEGACY_MODEL_OR_DIAGNOSTIC_ONLY`, and never native physical validation.
- **L7-08**: `scripts/validate_stage6_native_pair.py` is a standalone read-only tool for the declared state-pair comparison. It is not possible to send MAVLink commands, runtime changes or commits. The output is diagnostic only.

### Important limitation

**This package is not supposed to make a native-dynamics-pass claim.** The tool only measures the compatibility of the incoming metadata; the actual source validity and identity/provider must be verified in TDOC and the Layer-6/ArduPilot/JSBSim chain. The accompanying example is not site data. When the source-bound native trace is not available, the diagnostic status will not enable command, FINAL, executable feedback, or stable adapt. Model-only signals in Legacy mode can still exist to recognize the model.

## 2. Installation without damage to runtime/knowledge

The TAR file only carries the new source, test, example, documentation, schema, and manifest; **`runtime/`, `.layer7_state/`, historical KStores, report, and certificate content is not in the archive.** Do not use `--delete`. Stop Layer7/TDOC users before extracting, back up the existing folder, then:

```bash
ROOT="/media/p1/DigitalTwin/TDDT_navigation/TDOC/code/chatgpg/reference_v4/TDDT_integrated_fix_v4"
cd "$ROOT"
sha256sum -c 06_layer7_v20260901_0921_repaired_v1_native_pair_boundary.tar.gz.sha256
tar -tf 06_layer7_v20260901_0921_repaired_v1_native_pair_boundary.tar.gz | head -20
tar -xzf 06_layer7_v20260901_0921_repaired_v1_native_pair_boundary.tar.gz -C "$ROOT"
```

## 3. Validation on the Debian 13 site

First **In the same terminal**:

```bash
ROOT="/media/p1/DigitalTwin/TDDT_navigation/TDOC/code/chatgpg/reference_v4/TDDT_integrated_fix_v4"
L7="$ROOT/layer7_v20260901_0921"
export TDDT_TDOC_ROOT="$ROOT/TDOC_v20260911_2052"
export TDDT_LAYER3_ROOT="$ROOT/layer3_v20260911_1131"
export TDDT_LAYER4_ROOT="$ROOT/layer4_v20260907_0608"
export TDDT_LAYER5_ROOT="$ROOT/layer5_v20260911_1510"
export PYTHONPATH="$L7/src:${PYTHONPATH:-}"
cd "$L7"
python3 -c "import tddt_layer7, tddt_layer7.native_pair; print('LAYER7_IMPORT_OK')"
```

### Test A: Guards

```bash
./scripts/test_stage6_local.sh
echo "GUARD_EXIT_CODE=$?"
```

* Expected and confirmed local exit:**

```text
22 passed
STAGE6_NATIVE_PAIR_GUARD_PASS
GUARD_EXIT_CODE=0
```

### Test B: Diagnostic Sample Pack

```bash
mkdir -p "$ROOT/reports/stage6"
RUN=$(mktemp -d "$ROOT/reports/stage6/site_XXXXXX") || exit 1
python3 scripts/validate_stage6_native_pair.py \
  --input examples/stage6_native_pair_EXAMPLE_NOT_SITE_EVIDENCE.json \
  --output "$RUN/native_pair_positive.json"
echo "POSITIVE_DIAGNOSTIC_EXIT_CODE=$?"
```

**Expected output:**

```text
status = PAIR_COMPARABLE_DIAGNOSTIC_ONLY
comparable = true
state_residual.x ≈ 0.7
normalized_output_residual ≈ 2.0
native_controller_certified = false
operational_commit_allowed = false
flight_authorized = false
POSITIVE_DIAGNOSTIC_EXIT_CODE=0
```

`comparable=true` just means *pairs training data with metadata*, not that the physical sensor is actually verified.

### Test C: Negative mismatched candidate

```bash
python3 - "$L7/examples/stage6_native_pair_EXAMPLE_NOT_SITE_EVIDENCE.json" "$RUN/input_bad.json" <<'PYTEST'
import json,sys
obj=json.load(open(sys.argv[1],encoding='utf-8'))
obj['PredictionEvidence']['provenance']['candidate_id']='OTHER_CANDIDATE'
with open(sys.argv[2],'x',encoding='utf-8') as f:json.dump(obj,f)
PYTEST
python3 scripts/validate_stage6_native_pair.py \
  --input "$RUN/input_bad.json" \
  --output "$RUN/native_pair_negative.json"
negative_rc=$?
echo "NEGATIVE_DIAGNOSTIC_EXIT_CODE=$negative_rc"
```

**Acceptable Output:** `BLOCKED_UNPAIRED_NATIVE_EVIDENCE`, `binding_mismatch:candidate_id`, `NEGATIVE_DIAGNOSTIC_EXIT_CODE=2`, License/Certificate of `false`. **This rejection, PASS test is negative.**

### Exam D: Preflight and Full Pytest

```bash
python3 -m tddt_layer7.cli preflight
set -o pipefail
python3 -m pytest -q -rs tests | tee "$RUN/full_pytest.txt"
echo "FULL_PYTEST_EXIT_CODE=${PIPESTATUS[0]}"
```

**Verified Local Output:** `ok=true` (pre-check the packaging capability and role of TDOC; this CLI is not an external comprehensive preflight), and `69 passed, 0 failed`, exit 0. The same is expected for a site with the same source and dependencies; the result of the site must be recorded separately.

### Test E: Only with Future True Evidence Native

For the actual state pair, two producers must be linked and verified independently of this module: Layer-4 selected prediction for the same candidate, and Layer-6/FCU/JSBSim actual telemetry for the same transaction and plant time. Replace the B/C script with the actual evidence file, but the value of `PAIR_COMPARABLE_DIAGNOSTIC_ONLY` **not dynamic certificate** and do not convert any skip/fallback to PASS. Once TDOC completes the source attestation and native controller provider, downstream layers can evaluate their own separate gate; the current stage6 gate does not issue any executable permissions.

## 4. Acceptance matrix

| Benchmarking | Acceptable criterion |
|---|---|
| Log in source/metadata | Quantity/unit/frame is not enough; identity and time must also match |
| Native evidence mismatch | `REJECT`, `feedback_layer*= {}`, lack of mutation/commit |
| Native evidence matched | `PAIR_COMPARABLE_DIAGNOSTIC_ONLY` only, no certificate |
| Legacy simulations | The only `LEGACY_MODEL_OR_DIAGNOSTIC_ONLY` |
| Local Tests | `22 passed` and `GUARD_EXIT_CODE=0` |
| General Test | `69 passed` and `FULL_PYTEST_EXIT_CODE=0` |
| KStore and `.layer7_state` | Past data preserve; new web has no runtime |
| Native controller replay | **NOT IMPLEMENTED / NOT CERTIFIED** |
| GNSS-denied / flight release | **NOT AUTHORIZED** |

## 5. Decision Stage-6

Once the site has been successfully implemented, it is possible to accept the source and Layer7 protections within the above test range and move on to the next step of the roadmap (checking TDOC ISO/Unit, then Climate). No `FINAL` verification, flight or native controller is extracted from these steps.
