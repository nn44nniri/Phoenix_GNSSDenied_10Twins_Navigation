# TDDT / TDOC control-chain analysis and correction — v20260906_1534

## Scope

Baseline: `TDOC_v20260906_1234.tar.gz`, `layer5_v20260906_1234.tar.gz`, `pt_lib_v20260906_1234.tar.gz`, `layer4_v20260826_1723.tar.gz`, and `log_v20260906_1234.tar.bz`.

The correction preserves the Layer-4 full-fidelity verification boundary and the Layer-5 ERA-qLPV-MPC -> PSF -> RTA -> governance -> FINAL authority chain. Layer 6 remains an execution gateway only. ArduPilot remains the authoritative mixer and no direct-PWM path is introduced.

## Forensic conclusion for the 1234 run

The PT_LIB/ArduPilot/JSBSim transport is not the blocking component. The log contains 303,849 data-exchange records, including 285,989 `PT_LIB<-ArduPilot` RX records and 17,786 `PT_LIB<-JSBSim` RX records. The control-I/O boundary reports 10 Hz. Preparation is READY while JSBSim remains deliberately held (`holding=true`, `released=false`) with release authorization required.

No operational TDOC control latch was created. The three stream-stop events all report `send_count=0`, and there is no `tdoc_external_control_stream_latch_updated` event. Therefore the operational chain never reached the PT_LIB command stream.

The commissioning certificate reports `nominal_control_ready=true`, `ardupilot_mixer_authoritative=true`, and `direct_pwm=false`. `qlpv_nonzero_correction_ready=false` reflects unavailable servo/ESC dynamic identification; this blocks non-zero qLPV correction but does not inherently block Layer-5's verification-preserving zero-correction nominal path.

A historical first rejected Layer4/Layer5 gate cannot be recovered exactly from this log bundle because `ONLINE_TRAINING_WORKFLOW_SUMMARY.json` is still `status=RUNNING` and its `modes` object is empty. No completed per-cycle Layer4/Layer5 result is present in the supplied log archive. The new implementation removes this observability gap.

## Corrections

1. **Per-cycle gate trace** — TDOC now records `decision_gate_trace` with Layer-4 `feasible/verified/verification_reasons`, Layer-5 integrity, admissibility, Phoenix binding, policy gate, qLPV/VP, PSF, RTA, governance, FINAL, Layer-6 package presence, PT_LIB latch/send count, and release evidence. It emits `first_stop_gate` and `first_stop_reasons` without influencing selection.
2. **Explicit FINAL boundary** — Layer 6 rejects/observes any Layer-5 output unless `gates.FINAL == true`; a command-shaped object alone is not execution authority.
3. **Release-confirmed latch** — PT_LIB's TDOC stream still performs the synchronous first send, but it does not record that send as successful or start background refresh until the bridge confirms release-token consumption with `released=true` and `holding=false`.
4. **Layer-6 execution confirmation** — TDOC reports `EXECUTED` only when the PT_LIB write result contains the confirmed release evidence. Otherwise the path fails closed and invokes the existing abort/release behavior.
5. **Rate-sync preserved** — auto/manual rate resolution, PT_LIB-native refresh, TTL, stale-command dead-man release, bounded consecutive-failure release, and commissioned-session reuse remain intact. Rate sync still cannot fabricate a command when FINAL is false.
6. **CLI visibility** — each Online cycle prints `gate=<first_stop_gate>` and its reason. The same full trace is persisted in the Online record so a workflow that later terminates cannot erase the gate diagnosis.
7. **Offline isolation fix** — the rate-sync wrapper no longer probes PT_LIB when Layer 6 is called with `OFFLINE_SE`; the original Layer-6 online-only rejection occurs without touching the online transport.

## Expected gate labels

`L5_TDOC_BOUNDARY`, `L5_LIFECYCLE`, `L4_FULL_FIDELITY_VERIFICATION`, `L5_ADMISSIBILITY`, `L5_QLPV_VERIFICATION_PRESERVING`, `L5_EDGE_BUDGET`, `L5_PSF`, `L5_RTA`, `L5_GOVERNANCE`, `L5_FINAL`, or `FINAL`.

When `FINAL` is reached, the Layer-6 trace additionally exposes `latch_running`, `send_count`, `release_confirmed`, `released`, `holding`, and `release_token_consumed`.

## Validation

- TDOC regression: **122 passed, 3 skipped**.
- Layer5 regression: **104 passed, 2 skipped**.
- New PT_LIB release-confirmed-latch tests: **2 passed** (success path and fail-closed unconfirmed-release path).
- Python compile check for all modified source trees: passed.
- Full PT_LIB collection was not completed in this container: two legacy tests require the unavailable `pymavlink` dependency, and a broader runtime-dependent selection exceeded the available execution window. This is an environment/runtime limitation, not reported as a pass.
- Live Docker ArduPilot/JSBSim validation was not executed in this container. The target system should rerun the Online mission and confirm the first `FINAL=true` cycle produces `tdoc_external_control_stream_latch_updated`, `simulator_release_confirmed`, `tdoc_external_control_stream_release_confirmed`, `send_count>=1`, and non-held JSBSim physics.

## Acceptance conditions for the next Online run

A cycle is operationally accepted only if Layer 4 supplies a full-fidelity verified candidate, Layer 5 passes admissibility and qLPV verification preservation, PSF is true, RTA chooses `advanced`, governance is true, `FINAL=true`, a `layer6_package` exists, PT_LIB latches the four-element pilot-domain command, the one-shot release is confirmed, and the background stream remains alive under TTL/dead-man policy. No direct PWM or safety-gate bypass is permitted.
