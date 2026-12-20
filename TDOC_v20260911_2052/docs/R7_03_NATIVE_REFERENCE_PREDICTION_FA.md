# R7.03 — Predict first move and horizon from Native Reference

This AI-assisted implementation provides conditional prediction provider on the independent branch R7.02. `NativeReferenceProvider.predict(request)` returns the existing schema R7.01. The first move evidence and horizon policy are placed in `last_evidence` with the independent schema `TDDT-native-forecast-evidence-v1`. `prediction_sha256` and `request_sha256` connect this evidence to the response and request of the same candidate.

## Scope of implementation

Current Reference, cold boot Private private private ArduPlane/JSBSim Accepted in state DISARMED is. Each branch produces only an accepted predictive. throttle Zero zero, action the Empty and mode Pre-approved fixtures are required. `prediction_dt_s` the Open Door 0.2 to 1 Seconds, `commit_segment_s` from 0.1 to dt, And the horizon at most 3 Seconds/10 Command is supported. Rate 30 Hz One target Send is and qualification It's not the timing.

This mission checkpoint reference is not active. Requests for arbitrary current state, mission phase, or snapshot are no longer declared equivalent to this reference. Initial navigation of MESA in the present experiment is unavailable; it is not filled with FCU/truth. Internal state controller, mixer, spool, actuator, override, and motor speed are also not invented from zero or PWM. Uncertainty Responses and outputs are unlimited.

Generating this prediction does not yet validate the candidate in the Layer4 production path. Existing Layer4/Layer5 readiness and flight rejection are maintained without qualified provider. Independent tolerance validation remains in R7.04, certificate in R7.05, Layer4 connection in R7.06, and FINAL in R7.07.

## Maintain initial state and time

`layer6.native_forecast.NativeForecastRunner` uses the same private launcher R7.02. Before the reference registers, mode and neutral input are verified in the same FCU. Then only the process pair belonging to the same branch are temporarily SIGSTOP with UUID/UID/PID-birth control. The actual state of the stop in `/proc` is checked and the pre-written data is drained.

The stamped reference contains complete parameters, native hash, binding, observed state, clock mapping, origin, executable sources and process identity. Before forecasting, all dependencies are controlled again. Resume outside the provider, changing the reference, parameter or context causes rejection. `SIGCONT` is only done for the same ownership and cleanup releases private stops and aggregates processes even when errors occur.

MAVLink source times are maintained. An 20 Hz period for uncertain acquisition is pre-announced; this tolerance interval is not model validation, actual segment duration, or exact time assertion of command execution. Grace watchdog after resume is a variable separate from the telemetry receipt timestamp and does not refresh the old data.

## First move and policy

The output of the horizon contains the N+1 sample in the `0, dt, ..., N*dt` offsets. The first move has a separate instance in `commit_segment_s`; it does not have to be placed on the main grid. For example, dt=0.2, commit=0.1, and the three commands, grid is 0, 0.2, 0.4, 0.6, and the first move is 0.1.

The policy is explicit:

`COUNTERFACTUAL_ZOH_PLAN; COMMIT_FIRST_MOVE_ONLY; NO_EXECUTION_AUTHORITY`

On the hypothetical branch, each entry is held to its own endpoint of the grid, and once that point is registered, the next entry is sent. The zero grid represents the state and the previous command of the reference; the sample at the end of each interval belongs to the command of the same interval. The continuation of the horizon assumes the execution of the entire plan in the prediction branch; the permission to execute it is not on the mission plant. This step does not execute the segment itself producing Layer6 or the actual cancellation of the mission.

## Physical and semantic output

The pilot command with projection R7.01 and the actual `MavlinkLink.send_manual` goes to the private FCU. RC mapping includes reverse pitch with min/max and RCMAP parameters checked in readback. PWM comes from `SERVO_OUTPUT_RAW` and is not assumed equal with pilot command or RPM.

For the plant vector, the position/velocity of `LOCAL_POSITION_NED` and the quaternion/rate of `ATTITUDE_QUATERNION` must have exactly the same millisecond timestamp. The inconsequential, stale, missing, or nonconfined instance is not filled with interpolation, relabel, or zeroing. PWM and RC have their own original independent timestamps and must be within the stated interval of the same point.

The NED origin of `GPS_GLOBAL_ORIGIN` is recorded the same as the FCU: `LOCAL_POSITION_NED` comes from `get_relative_position_NED_origin_float` at the native source. These evaluation coordinates are not substitutes for the origin or state navigation MESA. `repr_offset_q` is merely a representation of the VTOL and does not apply to the hull quaternion.

## Error and Data Protection

A malformed request is rejected before calling the runner. A structurally valid request, but with identity, state, candidate, clock, deadline or unsupported domain, `UNAVAILABLE` response with empty samples and does not thaw the branch. A clock stop or native error during rollout also gives only `UNAVAILABLE`; partial data does not convert to successful prediction.

binding and all outputs are created only in the private report folder. SETD/KStore, handoff, pressing, epoch/timezone and binaries are not changed. The persistence tool does not call a reset/refresh step; wheel and bytecode are only built from separate copy in `/tmp` and installed in the same path without dependency/network.

## Enforcement of admissions

From the root of the bundle:

```bash
source TDOC_v20260911_2052/configs/environment_fixed.sh
.venv/bin/python -B TDOC_v20260911_2052/scripts/audit_r7_03_native_prediction.py \
  --config TDOC_v20260911_2052/configs/tdoc.yaml \
  --output-dir TDOC_v20260911_2052/reports/online/R7_03_NEW_RUN \
  --include-clock-fault
```

The output must be fresh. The map opens by default on the same one-sided feed R7.02; `--no-map` just deletes the view. Each branch stops at the end. This command is diagnostic independent and does not take the place of the canonical command of the mission or the Layer5 decision.
