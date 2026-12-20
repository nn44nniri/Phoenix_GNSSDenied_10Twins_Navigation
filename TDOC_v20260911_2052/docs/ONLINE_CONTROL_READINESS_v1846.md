# ONLINE control readiness — TDOC v20260905_1846

## Problem corrected
The observed ONLINE run showed live PT_LIB/JSBSim time progression but Layer5 remained `HOLD:no_admissible_bound_candidate`, motors remained at minimum PWM, ground speed stayed zero and mission progress remained zero. The upstream evidence showed the external Layer5 Phoenix specialization reporting `layer4_to_phoenix_mapping_not_validated`; its current correction path also requires locally validated mixer, servo-dynamics and ESC-mapping gates.

## Safe correction
TDOC now distinguishes **control training** from **observation validation**. Control training fails before cycle 1 when the Phoenix bridge is known not ready. No 5D→4D mapping is guessed and no Layer5 FINAL gate is relaxed. `--online-observation-only` is the explicit opt-in path for live telemetry/Layer7 validation without actuation claims.

## Runtime defense
Even when preflight says ready, repeated `NO_ACTUATION_STATIONARY + no_admissible_bound_candidate` triggers an early `online_control_actuation_stalled` termination after `layers.online_training.no_actuation_stall_abort_cycles` consecutive cycles.
