# R6.04 — timeout, lack of replay and HOLD meaning

The reference is the v6 roadmap with the Drive ID `1tR-sWaTqvieevcZkJGjI7RsK3HFmnHwb`. The end condition of this step: the unverified command is not replayed and the secure behavior is not deduced from the zero throttle.

## Modified behaviour

- TTL expiration or admission deadline in the GUI will revoke the corresponding generation with the same `GuiControlGate` targeted override, clear the latch and inhibit the inherited MANUAL_CONTROL fallback. This control runs before processing the input refresh, in the watcher and before sending; the same late packet cannot live the latch. The new state/action with the fresh instance continues to depend on the normal rules of acceptance.
- TTL and NaN/Inf/Invalid times are not accepted. The deadline of all packets with deadline, including the nonsegment probe, reaches the GUI. The previous time will not be overwritten by sending a refresh.
- The service for expired/invalid packet uses `cancel_bound` with fixed transaction/instance; release without purpose is not the place. The target and unknown result cancel are retained for retry R6.02 and the next tick does not send the previous command.
- A typical Virtual Pilot release also carries the identity of the last truly sent state of the same sender. A release without an identity or from another peer does not erase another owner's command. Use `Layer6Client.cancel` for general cancellation.
- Notice to service merely announces local stop; ACK does not make a successful or physical guarantee. Missing notice does not remove local revocation of the GUI. Official cancellation success still requires the actual R6.02 ACK.
- `status_quality.last_timeout_stop` contains the cause, transaction/instance, monotonic clock, and actual fence. `manual_output_inhibited` tells the state of the sending path; `physical_HOLD_verified` remains false. This stop data is the historical result of the same event and is not a new FCU observation.
- TDOC output with route=`HOLD` has `hold_outcome.status=HOLD_UNVERIFIED`, actual cancel result/error, and `safe_to_continue=false`. Cancel ACK and zero throttle do not convert it to the verified HOLD. If submit attempted but execution is not verified, `actuation_executed=null` and `execution_confirmation=UNCONFIRMED` are reported; non-execution is not falsified.

## Meaning of FCU and Plant

In the current version, MANUAL_CONTROL is converted from `manual_override` path to RC input; the maintenance time of the function is `RC_OVERRIDE_TIME`. The actual value must be readback; the default data or constant value is not accommodated. In the native matrix R6.04 the value of 3 seconds was observed and RC_CHANELS showed the lateral input staying after GUI cut and then back to baseline. `FS_GCS_ENABL=0` was also really read; from this setting, automatic failsafe GCS/HOLD is not claimed. No active or binary parameters were changed to pass.

Validation is done on the stool, disarmed and in QHOVER, QSTABILIZE and FBWA modes. The small side input with zero throttle is just the API external probe; ARM, PWM, RC override write, mode change from MAVLink and dummy FINAL/PSF/RTA are not used. Mode defaults belong to any private session only.

Physical thresholds are recorded prior to the test. Body rate, quaternion, NED speed, altitude and engine output are checked alongside disarmed and on_ground states. Condensed raw rates are also evaluated; a few quiet or fixed-position samples do not hide invalid samples among them. The window opposite the threshold is REJECTED; the threshold does not change for PASSization. All results are in the ground observation domain, not the aerial HOLD certificate.

In the tests, mutations in the angular rate associated with the pose were found to be almost constant; this inconsistency is recorded as limiting evidence, zero or truth is not placed in the place of the observed rate. The correct behavior of this step is to reject the unproven secure result. Air stability certificates, immediate release of the FCU input, or permission to continue flying from this step are not issued. Model/provider qualification and flight acceptance continue to depend on R7–R9; R6.05 is the lifecycle.

## Scope and durability

Software modification of timeout/non-replay and HOLD interpretation in tests is PASS, but the final acceptance of R6.04 is FAIL/open for now: 8 has failed the 9 mode/plant window due to body rate. Fixing the observed body rate jump or air HOLD guarantee has not been verified.

TDOC owns the orchestration, Layer5 current decision reference and offline knowledge only prior. No emergency pilot command, mode change or ARM is made from the lack of FINAL. Lack of evidence becomes `HOLD_UNVERIFIED` and non-continuance.

New module `layer6.timeout_hold` Inside wheel It will be packed; GUI canonical in `src/gui` Separately compile/import It will be. persistence with wheel/bytecode and reset Checked in private copy. reset/refresh, Change forcing/KStore/handoff, rebuild FMU Or changing the active binary is not part of this step. the Evidence Pack `reports/online/R6_04_20261031_timeout_hold_v6/` is.
