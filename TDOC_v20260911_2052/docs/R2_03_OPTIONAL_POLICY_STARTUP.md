# R2.03 — Optional policy in startup and binding

The basis for this change is `TDDT_Online_Guidance_Repair_Roadmap_FA_v3.md` file with Drive ID equal to `1mOjJ5N-t_S5Hk91aKyaWbNnuTnWvLWMt`. Accepting R2.03 means OnlineStart and preparing binding should not be stopped with a healthy prior due to lack of learned policy. This is not accepting flight authorization or full loop acceptance.

## Contract

`knowledge_startup.optional_policy_admission` interprets only explicit R2.02 states:

| The result of policy | Result of startup review |
|---|---|
| Valid `AVAILABLE` with hash and no actuation authority | `READY`, Help Available |
| `UNAVAILABLE` with cause `knowledge_policy_artifact_missing`, `no_joint_closed_loop_policy_rows` or `phase_policy_support_missing` and no payload | `READY`, Help Absent |
| `REJECTED`, `FAILED`, unknown result or unknown cause | `NOT_READY` |

`READY` in this function refers only to the scope of knowledge examination. `policy_available=false`, `UNAVAILABLE`'s internal state and the root cause are preserved in diagnostics. No artifact, command or FINAL is made.

`TDOCOrchestrator.ensure_online_knowledge_policy` first checks the handoff with the existing contract; then reads the policy only. OnlineStart neither compiles nor repairs the corrupted cache. The workflow still requires the SETD to load and match its ID to the handoff, and records the policy failure with `KNOWLEDGE_POLICY_REJECTED`.

Offline finalization still makes SETD and actual handoff and can run the guide compiler; explicit lack of guide will no longer make healthy finalization unsuccessful. Pipeline readiness is not upgraded to control readiness: `OFFLINE_CONTROL_READY` requires explicit proof of control and phase coverage in handoff, in addition to the previous result.

## Binding of the environment

`native_environment.prepare_binding` does not use learned policy. Valid handoff hash, identity forcing, source and destination region, mission bootstrap reference and DEM are still required. Initial reference and height of DEM are not the current state of the Online loop or control command. Optional policy health is checked in OnlineStart and before consuming it; binding alone is not a certificate of control readiness.

Offline knowledge is prior. The current decision must come from the new state L2/L3, the prediction and feasibility in L4, the L5 safe decision, the L6 implementation, and the L7 feedback under TDOC. The trigger of the 4 layer in R2.03 has not changed and the modification is subject to R2.04.

## Reproduction of Acceptance

From TDOC root, after `source configs/environment_fixed.sh`:

```bash
PYTHONDONTWRITEBYTECODE=1 "$PYTHON" -B -m pytest -q -p no:cacheprovider tests/test_r2_03_optional_startup.py
```

The `scripts/audit_r2_03_startup.py` script is provided for read-only probe on the existing prior and optional reset/build check in the temporary copy. Its output must be a new subfolder in `reports/online`; `--before-native` refers to the pre-R2.03 version of `native_environment.py`. `--check-rebuild` copies the code in `/tmp`, executes the actual reset bound to the same copy, builds the wheel with the local Debian backend, and installs it in the temporary target; then runs the tests on the reproduced wheel and bytecode.

The probe binding with the origin, DEM and actual forcing writes only the temporary target. The `ideal_launch_fixture` option is only turned off in the memory of the same probe to separate the independent dependency R3 from the R2.03 test; this is not accepting the fixture or Phoenix physics. The configuration file and binding are not changed.

The data change necessary in this step is to reproduce the diagnostic outputs of startup/binding in the isolated environment. The existing dataset, FMU, binary Layer6, KStore and handoff are not input to this modification and do not need to be reconstructed. Fixture/template incompatibility and Layer6 native API is done in the related steps.
