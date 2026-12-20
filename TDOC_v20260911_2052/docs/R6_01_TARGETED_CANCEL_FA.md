# R6.01 — Cancel Targeted Command in Service and GUI

End condition of 6 version roadmap: Cancelling the same transaction should stop the service latch and sending its command repeatedly.

```python
ack = client.cancel(transaction_id=tx, reason="TDOC_HOLD")
if not (ack.ok and ack.raw.get("cancelled") is True):
    # Target absent or cancellation not established; do not claim segment closure.
    ...
```

## Contract

The client sends the request to the official intake and matches the peer, nonce, and transaction of the request in the response. If the previous acceptance instance is present in the same client, it will also bind to override. The response timeout is not considered a success and the service/GUI error is explicit. `ok=True, cancelled=False` means that the target latch or the current command is different.

`transaction_id=None` takes a snapshot of the service's current target, or its yet unconfirmed override target; the global release is not a GUI. When there is no latch or pending override, `cancelled=False` returns. The explicit transaction uses the current instance or the last cancellation of the same service; this response does not claim unlimited cancellation records.

executor First of all latch and instance It clears the active; After that tick Does not repeat the old command, Even if ACK GUI Get lost. and then Virtual Pilot For the same transaction/instance Sends a cancellation request. `cancelled=True` Only with ACK It's a real match GUI And the installation replay fence It will come back. List of domains schema Equal `Layer6-targeted-cancel-v1` is.

The GUI binds each control session to its local peer. The sequence number of the control packets and the set of canceled instances prevent the old queued state/action from being reactivated or the late refresh of the same instance. Storage is bounded with no eviction of the licensor: on reaching the revocation capacity, the same session is closed and the old packet is not allowed again. This control is not identity signing or non-local network security.

If the target is the current state or the last expired state of the GUI, the state and its deadline are erased and the MANUAL_CONTROL submission of the fallback inhibited. The remaining throttle is not allowed to be retransmitted under the name manual fallback. A newly accepted state can reactivate the output; override A does not erase a different state B. Client, service, and the modified GUI must be deployed together; old control packets lacking session/instance do not supply the new contract.

## The physical boundary

ACK Just stop latch and replay Affirms the purpose. Output MANUAL_CONTROL harnesses and zero compensatory steering, DISARM, Change mode or PWM It is not sent to create an apparently secure result. Maintain the latest entry in FCU, Behavior failsafe and HOLD Affiliated with mode It should be in R6.04 They will be checked. `physical_stabilization_verified=False` and `flight_ready=False` There are others. release Old, Expiration deadline and shutdown All the All stack have not been accepted as targeted cancellation routes; lifecycle in R6.05 It is followed.

R6.02 performs full acceptance of duplicate cancellation, missing ACK and newer command; R6.03 completes the interval consumption of plant time and segment close. `command_first_sent_plant_time_s` continues null and interval send time evidence.

## Reproduction

From TDOC after sourcing `configs/environment_fixed.sh`:

```bash
TMPDIR=/tmp PYTHONDONTWRITEBYTECODE=1 "$PYTHON" -B -m pytest -q -p no:cacheprovider tests/test_r6_01_targeted_cancel.py
TMPDIR=/tmp PYTHONDONTWRITEBYTECODE=1 "$PYTHON" -B scripts/audit_r6_01_targeted_cancel.py --output-dir reports/online/R6_01_20261031_targeted_cancel_v6/native_new_run
```

The audit runs on the disarmed private SITL and only two neutral commands without mode/discrete and no dummy safety/FINAL. It uses the actual client and service and the generated GUI handler/helper; the QApplication and full window do not run. The experimental intake rate is 5 Hz and the helper target is sending 25 Hz; this setting is not a confirmation of 30 Hz production rate or R8.04 control budget.

The code for the Layer6 library is in the wheel; the current GUI is the bundled resource in `src/gui`, and the launcher uses the same. The durability of the library is checked with wheel/bytecode and the GUI with a private compile/import and running the same override methods. Full native installer execution, active reset, retraining, and changing the dataset/forcing are not included in this step.
