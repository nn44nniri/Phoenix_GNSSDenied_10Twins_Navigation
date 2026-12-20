# R6.02 — Duplicate Cancellation, Missing ACK and Newer Command

6 version roadmap condition: Old override does not remove new command and cancellation success does not come from dummy ACK.

## Operation Immutable

The general override protocol has `operation_schema=Layer6-cancel-operation-v2`, client session ID, operation sequence, and nonce. The service records each operation with the full request peer and fingerprint. The transaction/instance target is resolved only on the first processing of the same operation; retry or duplicate never selects another current target.

The client keeps the same request after an unconfirmed timeout or ACK. A call again for the same known target and instance sends the same nonce, sequence and reason; changing the reason text when retrying does not change the target. After receiving a definitive result, the new call is a new operation. Accepting the new instance of the same transaction also has a new intent with a new identity. Automated network retry is not added; each call still has its own limited timeout.

`cancel(None)` takes a snapshot of the current target or the allowable pending override in the first service processing. After binding, missing ACK does not allow resolve to a newer command again. Before the first service processing, the target is unclear; this contract does not make a timestamp or target unobserved.

## Result and Proof

- If the operation has already been completed with the actual GUI ACK, duplicate can get the same proof with `idempotent_replay=True` and `completion_semantics=original_operation_completed`. This result is the completion of the previous operation and the new latch view is not current.
- If the previous GUI ACK is unknown and a newer command is activated, the old retry gives `cancelled=False` and unconfirmed; it does not clear the new latch and does not wait for the old GUI.
- If a newer command is not enabled, the fixed target retry can be verified with a fresh GUI request and a fresh nonce. The old GUI ACK cannot take the place of a fresh response.
- The absent target in the first processing with the next duplicate is not converted to the new target. Incomplete proof, inconsistent identity and different payload are rejected under the same operation ID.

Journal is bounded. Removing the old record from the cache does not remove the client's accepted order number; the old operation outside the cache is rejected and not retargeted. The number of client sessions maintained is also bounded and without the licensee's eviction. The client does not forget the unknown operation silently and keeps the unknown result/error in filling the capacity.

## Lifecycle and Physics

This journal is in memory and service/GUI lifetime. Restart acceptance, fresh session and persistence are override operations between processes related to R6.05 and are not guaranteed in this step. The override scope remains command latch and replay; `physical_stabilization_verified=False` and `flight_ready=False` remain. Physical HOLD, mode-dependent timeout and segment closure are checked separately in R6.03/R6.04.

The active version of the API/status contract is 1.2.0. Client and service must have the new operation protocol together; fallback is not added to the old request without an operation identity.

## The Real Test of Error

`scripts/audit_r6_02_cancel_fault_acceptance.py` on the disarmed private SITL passes ten completely neutral and no dummy mode/discrete/FINAL command receptions from the actual client/service/GUI path. Private proxies only delete, hold or replay the actual bytes; they do not generate a dummy successful response. Three ACK GUI and a public ACK are intentionally deleted, a hold GUI request and then replay in the presence of the newer free command and the old ACK.

Acceptables: duplicate/duplicate RPC cancellation, lack of GUI ACK and old ACK rejection, lack of public ACK in `cancel(None)`, old suspended cancellation in the presence of newer command, delay of GUI/ACK request, and duplicate transaction with new instance. Proof of each success is matched to the actual ACK generated in the GUI. QApplication and full window are not created; actual handler/helper production is executed.

After sourcing the environment, from TDOC:

```bash
TMPDIR=/tmp PYTHONDONTWRITEBYTECODE=1 "$PYTHON" -B -m pytest -q -p no:cacheprovider tests/test_r6_02_cancel_fault_acceptance.py
TMPDIR=/tmp PYTHONDONTWRITEBYTECODE=1 "$PYTHON" -B scripts/audit_r6_02_cancel_fault_acceptance.py --output-dir reports/online/R6_02_20261031_cancel_fault_acceptance_v6/native_new_run
```

The output of the audit must be fresh branch. The test intake rate is 5 Hz and the helper target is sending 25 Hz; reaching the production cadence or control target R8.04 is not claimed. No ARM/DISARM, SET_MODE, PWM or RC override is sent.

Offline knowledge, handoff, and forcing remain constant. Active reset/refresh, retraining, and rebuild native/FMU are not part of this step; wheel and bytecode in private copy check the durability of the correction. The replay result does not replace the current state of loop L2 through L7 or the new prediction/decision.
