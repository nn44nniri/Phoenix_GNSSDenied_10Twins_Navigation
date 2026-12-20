# R2.04 — Predicting the current snapshot with optional guide

The basis for this modification is step R2.04 file `TDDT_Online_Guidance_Repair_Roadmap_FA_v3.md` in Drive with the identifier `1mOjJ5N-t_S5Hk91aKyaWbNnuTnWvLWMt`. Acceptance condition: "A valid current snapshot can enter the prediction; current safety gates are established."

## Behavior

In `TDOCOrchestrator.run_cycle`, the raw result of `phase_policy` is no longer a direct condition of the 4 layer trigger. `l4_prior_admission` uses the explicit R2.03 interpreter; accepts the healthy loss of the guide and rejects crashes, inconsistencies, and ambiguous result. The current data condition continues to be the success of L3, non-depleted snapshot with the existing atomic convention, 4 layer preview health, and path activation.

| The situation | result in trigger boundary |
|---|---|
| Healthy handoff, absent policy | Prediction is allowed with the current snapshot; guide is not injected. |
| Valid policy, phase lacking support | Prediction is allowed; another phase is not substituted. |
| Valid and proportional policy | The guide is added to the context of this cycle only as prior. |
| Invalid handoff or corrupt/incompatible policy | The prediction is rejected. |
| snapshot, health or invalid path | The current gate continues to reject prediction. |

Before selecting the cycle guide, the previous `context.knowledge_policy` is removed from the internal copy of the request; only the checked result of the same phase re-enters the context of the 4 layer. The request does not change the caller's input. Absent policy does not generate any reference, command, offline trajectory replacing the state, or artificial FINAL.

Diagnostics captures two facts separately: `evidence.knowledge_policy_gate` is the raw and honest result of the guide; `evidence.prior_admission` shows the competence to pass the prior review. The guide may be equal to `UNAVAILABLE`, but the admission is successful. Admission with explicit scope, `flight_ready=false` and `actuation_authority=false` are not certified to be verified or executed.

## Borders of safety

Offline knowledge is just previous experience; Offline counterpart is not required for any current decision. state Fresh L2/L3 The basis of prediction is. feasibility and verification List of layers 4, the Current Decision and FINAL List of layers 5, Model/provider Native, freshness, deadline, binding the Implementation of the Layer 6 and layer feedback 7 Remain in their contracts.

In the RTMO path, the `PRE_RELEASE_VERIFY` non-trigger check continues to execute the fresh prediction. The fast path continues to HOLD without the valid artifact; the new or verified artifact is not made from prior. Phase, version, freshness, and envelope control has not changed in `RTMOL4ArtifactGate`. `on_ground` and `touchdown` in fast path continue to be borderline non-triggered observation.

Even `status=OK` is a non-triggered pre-release transaction, it is not FINAL or execution on its own. The execution permission must come from the current evidence and the associated gates. Accepting this step does not mean accepting the native R7 provider or full flight.

## Testing and Sustainability

From TDOC root after loading `configs/environment_fixed.sh`:

```bash
TMPDIR=/tmp PYTHONDONTWRITEBYTECODE=1 "$PYTHON" -B -m pytest -q -p no:cacheprovider tests/test_r2_04_prediction_trigger.py
```

Tests run the actual method `run_cycle`, `InvocationGate`, `_invoke` path, deadline, handoff, policy check, and gate artifact. The L2/L3/L4/L5 adapters in this test are contractual, double and have an explicit artificial state; they do not result in flight evidence or physical verification of WingMPET. Layer6/Layer7 do not execute.

`scripts/audit_r2_04_prediction.py` with the new `--output-dir` following `reports/online` and `--before-orchestrator` connected to the backup ahead of R2.04 compares the pre/post behavior with the actual read-only prior. `--check-rebuild` builds the source copy in `/tmp` reset, wheel with the local backend, installs in the temporary target, and executes the same tests from the reproduced wheel and bytecode.

Data-modification This step is the reproduction of the diagnostics and the experimental prediction input; the schema or content of the dataset, FMU, KStore, handoff, forcing, and native binaries are not changed and require active reconstruction. After this step, R2.05 remains incomplete/rubbish/incompatible for the prior acceptance matrix.
