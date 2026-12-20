# R7.01 — Phoenix native provider contract

Reference: Roadmap v7, Microstep R7.01. The schema of the contract is `TDDT-native-provider-contract-v1` and its revision is `phoenix-native-provider-r7.01-v1`. The implementation is independent and installable of the contract in `layer4/native_provider_contract.py`. `contract()` issues the description of the machine reader; `NativeControllerProvider.predict(request)` is the signature of the future provider. No provider, replay, certificate or FINAL is generated in this step.

## The entrance

The call requires `TDDT-native-provider-request-v1`. Unknown key or ambiguous alias is rejected. `validate_request` measures only the structure; checking the actual independence of the process, hashed file accuracy, current freshness, model competence, and safety are still independent consumer bets.

| the Division | Contract |
|---|---|
| `request_id` | Non-empty identifier; retry must not change mutable input under the same digest |
| `context` | snapshot ID/version/hash, candidate ID/hash, phase, model ID, binding hash, handoff hash, forcing hash, and native/telemetry session identifiers |
| `backend` | SHA256 binary ArduPlane, JSBSim, XML, defaults, actual GUI config, route code execution and snapshot FCU parameters; full map parameters, gain GUI, initial mode and observed armed |
| `pilot_plan` | List N commands; each command is exactly `domain,u_cmd,mode,discrete`; each row for an `prediction_dt_s` in independent horizon |
| `timing` | FCU_BOOT domain, hash explicit clock mapping, start time interval, dt, commit, close guard, service/GUI rate, TTL, deadline admission and monotonic domain identifier |
| `initial_state` | All of the following groups; absence of observation is expressed with `unknown` and group is not deleted |
| `isolation` | Only `ISOLATED_REPLAY_ONLY` and hash primary reference; normal status alone checkpoint not restore controller |

Hash parameters are computed from the canonical JSON of the same map; filename defaults do not take the place of the actual snapshot FCU. Minimum channel/function, min/trim/max/reversed, RCMAP, override timeout, failsafe, EKF and tailsitter setting are necessary; full snapshot control and matching of branch parameters are dependent on reference to R7.02 and qualification. Changing the parameter value under the old hash is rejected. `digest` JSON function sorts UTF-8, without NaN and with constant separator.

## Command and Mode

`u_cmd=[aileron,elevator,throttle,rudder]` is equal to `LAYER6_PILOT_NORMALIZED` with domain. The signed axes are in [-1,1] and throttle in [0,1]. The five-dimensional actuator row, PWM, RPM or thrust is not the place of this vector and will not automatically convert to it. Connecting the current Layer4 candidates to this convention is the work of R7.06.

On the actual R6.05 track:

```text
u_cmd → PilotCommand.as_gui_state()
      → roll=a, pitch=e, throttle=t, yaw=r
      → GUI gains/clamp/Python-round
      → MANUAL_CONTROL(x=pitch, y=roll, z=throttle, r=yaw, buttons=0)
      → ArduPlane manual_override (pitch with reversed=true)
      → Controller mode Current → mixer → SERVO_OUTPUT_RAW → JSBSim
```

The exact projection wire in `pilot_to_manual` only calculates this mapping and is not a predictor of the actuator or plant. For virtual, expo, deadzone and keyboard/gamepad input are not reapplied. The actual source GUI is loaded from `layer6/gui/config/f310_phoenix.yaml`; spending the same config in FlightStack reference is not enough. Gains and hash are the same config as part of the input.

In the current executor, the requested modes QSTABILIZE, QHOVER, QLOITER, and FBWA are supported; the initial mode can also be MANUAL. Mode=null means maintaining mode, not the default choice. The changed mode is patched before the disk, and then continuous tick is started. ARM, DISARM, THROTTLE_ZERO, and NEUTRAL_ATTITUDE are separate events; ARM and DISARM are rejected at the same time.

SERVO1/2 are related to the elevon and SERVO3/4 are related to the engine. Phoenix functions are 77,78,73,74, respectively; the reverse and min/trim/max are read from the snapshot. This mapping does not account for the instantaneous response of the control level, RPM, spool, or thrust.

## State and Observation

Each group has exactly these keys:

```text
status: observed | estimated | unknown
value: vector | null
components: ordered names
units: ordered units
frame: explicit frame
source: kind, artifact_sha256, source_time_s, clock_domain
uncertainty: bounded(lower,upper,evidence_sha256) | unbounded(reason)
```

| the Group | Meaning of state |
|---|---|
| `navigation` | `[pn,pe,pd,vn,ve,vd,qw,qx,qy,qz,p,q,r]`; origin CG, NED and BODY_FRD; only estimate MESA/L3, not FCU/GNSS/truth |
| `attitude_body` | quaternion Hamilton wxyz for BODY_FRD → NED and rad/s body rates; display-offset VTOL does not enter it |
| `previous_pilot` | The previous quadrilateral vector with the same domain; its absence does not mean zero |
| `controller` | Integrators, filters, estimator/controller state, and effective mode/transition timers; each observed component has a name and unit |
| `mixer` | Internal state affecting mixing and saturation; mere mixer parameter, its dynamic state is not |
| `spool` | Desired/current spool, ramp and effective timers; heartbeat disarmed or PWM does not equal viewing spool |
| `actuator_dynamics` | state servo/ESC, effective rate, filtering and delay; command is not equal to mechanical angle |
| `rc_override` | RC enabled, override remaining and timing/failsafe associated; stopping GUI does not mean zero FCU input |
| `motor_speed` | Two shaft speeds with rad/s unit; only native/internal/replay or measurement has provenance, never inference from PWM |

If the group is not visible, `value=null`, the source is completely `UNAVAILABLE` and uncertainty of type `unbounded` with reason. Zero, prior offline or nominal spool does not replace the observed state. If a valid observer or interval is created in the future, it must be introduced with the appropriate estimated state and evidence and validated in R7.04/05; the known claim is not made from type validation.

The known value must be finite and have source artifact/time; corrupted quaternion is rejected without hidden normalization; bounded interval must include value and hash has a witness; validator does not issue physical validity of that witness; internal state or RPM with source type PWM_DERIVED/telemetry is rejected.

## Time and duration of command.

- Horizon is the prediction `N*prediction_dt_s`; offset of examples is 0,dt,...,Ndt.
- Only the first move with `0 < close_guard_s < commit_segment_s <= prediction_dt_s` is commitable. The whole Horizon execution does not result from this contract.
- `plant_start_bounds_s=[lower,upper]` is open; exact forwarding time is not falsified. Known outgoing channels must have time in the same interval plus corresponding offset.
- FCU_BOOT is distinguished for plant time, HOST_MONOTONIC for freshness/TTL, and UNIX_WALL for admission deadline. Native/JSBSim clock conversion to FCU is allowed only with explicit hashed mapping.
- `gui_ttl_s=max(0.15,3/execution_rate_hz)` is the same as the current executor. The GUI/service rate is not the same as the proven control cadence or p99. No TTL or freshness ceiling has been increased for PASS.
- The segment/cancel end only inhibits latch and send. RC override retention, failsafe, and mode continue to work; physical HOLD behavior is not inferred from zero throttle or ACK override.
- The original timezone forcing and accepted epoch are maintained; implicit UTC/rebase is not allowed.

## Comparable output

The schema is the answer `TDDT-native-provider-prediction-v1`. The answer contains the digest of all the request, status, reason, isolation, samples and uncertainty. The complete digest reveals the candidate change, snapshot, state, timing, mode, parameter or forcing following the previous identity; the actual provenance must still be independently verified.

For `PREDICTED`, the branch session must be separate from the mission's native session, the initial reference hash and trace are available, and the `active_mission_advanced=false`. Each instance has offset, mode, and these channels:

| Channel channel | domain / unit |
|---|---|
| `manual_control` | x,y,z,r in domain wire; integers signed/throttle with correct range |
| `post_mixer_pwm` | SERVO1..4 in ACTUATOR_CHANNELS, raw pulse μs; in conversion to SI coefficient 1e-6 explicit be applied |
| `plant_state` | Same physical order 13D, SI, BODY_FRD/NED; truth This branch is for evaluation only |
| `controller` and `spool` | Internal state with explicit provenance or unknown |
| `motor_speed` | rad/s has a valid or unknown source; PWM is not accepted as measured RPM |

The first three channels must have a known comparability value; not all instances can be unknown and are called PREDICTED. Each unbounded initial state or output channel keeps the overall uncertainty unbounded. Determining tolerance, residual, confidence and envelope validity is the work of R7.04/05; there is no artificial tolerance value for PASS in this step.

`UNAVAILABLE` has a clear reason, `samples=[]` and unlimited uncertainty. If branch is not built at all, branch ID and trace hash are both null; trace or dummy nominal response is not made.

## Border of authority and dependencies

`validate_request` and `validate_prediction` always give `provider_available=false`, `native_controller_certified=false`, `flight_authorized=false` and `qualification_required=true`. Even a PREDICTED document is not structurally correct, certified or physically executed. The previous readiness of the 4 layer is retained by reason `native_pilot_controller_prediction_unavailable` and displays only the contract schema/revision.

R7.02 independent replay, R7.03 prediction, R7.04 uncertainty/tolerance validation, R7.05 certificate, R7.06 layer4 connection and R7.07 complete the FINAL decision. The active mission state does not advance to test the contract. The offline prior is merely a guide; the health or absence of the offline counterpart does not replace the current state and the safety gate.

In the re-adoption of R6.04 based on v7, the `R604-PHYSICAL-01` finding was closed by modifying the body rate transfer and 9 acceptance of 9 DISARMED ground window; the current status is recorded in `findings/R604_PHYSICAL_01_STATUS.json`. The airborne HOLD and flight release are still not accepted. The identity of the backend has changed after the rebuild and the future provider should be bound to the new version; the R7.01 historical report and audit retain the dependencies of the previous version and have not been quietly upgraded. The R7.01 contract does not claim the GNSS-denied independent estimator or the completion of the entire R7 stage.

The contract JSON file is exported from `contract()` and is located in `docs/contracts/NATIVE_CONTROLLER_PROVIDER_CONTRACT_v1.json`. The executable source is the descriptor inside the wheel; it does not rely on temporary runtime files or documents outside the package. The model hash is changed after the source is changed; the old binding should not be manually validated or retag. In future consumption, the derivative preparation is built with the current identity and the version/forcing guards are re-executed; the dataset, FMU, or offline knowledge does not need to be restored for this contract.
