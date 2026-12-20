# Attaching native Layer6 to Online Loop

Date of review: 2026-10-08. Owner of orchestration remains TDOC. `nav-online` command executes the same workflow as existing Online with the requirement to reuse knowledge Offline. Offline execution and algorithms for Twin, Layer3, Layer4 and Layer5 packages have not changed.

The route online:

```text
L2 → L3 → L4 → L5 FINAL
                 ↓
TDOC Layer6OnlineAdapter → Layer6Bridge → Layer6Client.submit
                 ↓
DigitalPilotExecutor → VirtualPilot → GUI → MAVLink → ArduPilot/JSBSim
                 ↓
telemetry → Current State / ExecutionEvidence → L7 → TDOC → cycle Then
```

## Connection Amendments

| The Case | Modified behaviour |
| --- | --- |
| TDOC Python Interface | `src/tddt_tdoc/layer6_bridge.py` handles command exchange, ACK, post-run observation, and layer7 input construction with the public Layer6Client API; the `scripts/bridge_layer5_layer6_layer7.py` script provides the same connection to the recipient for a transaction. |
| ACK and Real Execution | Execution verification is dependent on transaction, command applied, mode/ARM, fresh telemetry and segment passing on the plant clock; ACK alone is not evidence execution. |
| The HOLD Command | The service latch with `Layer6Client.cancel()` cancels and frees/zeros the throttle GUI. Targeted override does not remove the newer transaction command. |
| Digital Pilot Scale | The sensitivity of the human controller is not re-applyed to the normalized Layer5 vector. The start time of the segment is recorded only after the ARM and mode are ready. |
| The entrance to MESA | SCALED_IMU enters the TDOC interface by converting the unit to SI and BODY_FRD. For the TDOC computation interval, the actual buffer instances pass through the same operation 5 with their own time; the sample interval is still rejected. This change is only in the TDOC interface. |
| Rate of telemetry | IMU/attitude/servo are requested at an appropriate rate; the HeartBEAT freshness limit is separate from the motion data. |
| prior Offline | The model certificate is loaded from cycle corresponding to the accepted handoff and matched with hash profiles, airframe and WingMPET. Its type remains `OFFLINE_MODEL`; the corresponding commissioning certificate PT_LIB is not used for the new path. |
| evidence Layer7 | TDOC rapid projection maintains the physical prediction of the first commit; Layer7 pairs it for the selected candidate with the native execution observation. |
| Reference position and forcing | The native launcher uses the known origin of the mission/DEM and the accepted offline forcing file. The clock forcing connects to the session's plant epoch; the old independent launcher forcing does not replace accepted forcing. |

GPS remains on in FlightStack and is used for evaluation, actual execution discrepancy, and start location control. Location, ground speed, and FCU reference attitude are not MESA navigation input. The map's known origin is the initial mission value and is not extracted from GPS telemetry. GPS enabled in ArduPilot internal control does not mean FlightStack is GNSS-denied; the connection claim is limited to the TDDT/MESA navigation path.

## Manual execution

From the `TDOC_v20260911_2052` folder and with the bundle ready environment interpreter:

```bash
source configs/environment.sh
python -m tddt_tdoc.cli \
  --config configs/tdoc.yaml \
  nav-online \
  --reuse-existing-offline-knowledge \
  --online-episodes 1 \
  --online-max-cycles-per-episode-auto
```

`nav-online` itself prepares the executable binding after the handoff control and, if the GUI is not enabled, with `Layer6Client.ensure_stack_started()` opens the three native terminals ArduPilot/JSBSim, environment and GUI/service. `ensure_mavlink()` and `wait_fcu_ready()` are then executed. The preparation does not issue any ARM or flight control commands; these commands come from the Layer5 authorized decision. The active stack does not restart. In the end, TDOC only closes the stack that it has set up itself.

`prepare_native_layer6_session.py` is still usable for manually starting stack. This preparation only writes the `layer6/runtime/tdoc_environment_binding.json` executable artifact; it does not change knowledge, KStore, and forcing. An old standalone session that started without this binding should stop according to the Layer6 guide and start for the new mission. `reset`, `refresh-external` and retraining are not part of this sequence.

With `--offline-knowledge-manifest` one can select a specified handoff; give the same path to preparation and `nav-online`.

To verify an independent transaction, the JSON file must have `transaction_id`, `layer5_output`, `layer4_result` and `network_snapshot` from the actual TDOC output:

```bash
python scripts/bridge_layer5_layer6_layer7.py \
  --config configs/tdoc.yaml --request /path/to/transaction.json
```

Without `--execute`, only the presence of input segments is checked. To send the same FINAL-licensed packet to the active stack and receive Layer7Input, add `--execute --output /path/to/result.json`. This script does not generate a new decision. At the end of the independent exchange, the latch closes the command; the full loop and residual consumption is done the next cycle in `nav-online`.

## The validity of the review

Final tests: 88 passed and 2 skipped; three available deprecation warnings related to rasterio/terrain. Tests were conducted without GUI, flight network, or ARM. `mission-offline-0280`'s actual prior and binding construction were checked in the temporary folder. 411 hash is the knowledge/KStore/forcing protected file unchanged.

This review does not prove flight completion from `on_ground` to `touchdown` or physical mixer/servo/ESC calibration; these require manual flight execution and evidence evaluation. The FCU output PWM is reported as the estimate actor, not a measurement of surface angle or RPM. The native environment process currently closes `SIM_WIND_SPD/SIM_WIND_DIR` to forcing; other climate quantifications remain input to the models.


## Fix startup after manual execution report

The `TRAINING_WORKFLOW_SUMMARY.json` report showed that the GUI was not responding on `14660` and `start_if_needed: false` was blocking automatic startup. This option was enabled for the canonical path; the startup order is identical to the API used in `demo_layer6.py`. Workflow and CLI titles and descriptions were modified from PT_LIB to Layer6/GUI/MAVLink. The exact PREP error is printed in the console.

## Fix stop takeoff after successful startup

In the recorded execution of 2026-10-08, Layer6 and FCU were ready, but `WAIT_L4_BOOTSTRAP` prevented ARM command from reaching. The first available artifact, `workflow-online_jsbsim-e0001-c0004-pre-release-vertical_takeoff`, showed the MESA position near zero, while the mission is defined in UTM map coordinates; in the 126 cycle state navigation was too far away and candidates with `surrogate_infeasible_not_full_fidelity_attempted`/`no_admissible_bound_candidate` were rejected.

Connection Cause: The mission's known initial value was sent only to `ci==1`. Failure to receive telemetry at the start could have destroyed this opportunity. TDOC now sends this initial value until MESA's successful consumption register; later, the re-anchor is not performed. Origin/DEM/quaternion known missions are used; GPS telemetry has not replaced the initial value or estimator.

in GUI Ready `MANUAL`, Amount of `landed_state=None` It was seen. Previous bet ARM and boundary Earthy only `ON_GROUND` They accepted it openly. Now both of the joint review ground-contact According to the behavior `demo_layer6.py` They use: There was no door landed-state Explicit, groundspeed, The relative height and vertical speed should be limited and finite They will be. Explicit Report `IN_AIR`, `TAKEOFF` or `LANDING` this fallback the Rejection. Application `EXTENDED_SYS_STATE` And also to telemetry It was added. This review lifecycle is; The Navigation Entry MESA It is still IMU is.

ARM issuance can only be done after current Layer4 verification and Layer5 `FINAL` permissions. No mandatory ARM, bypass pre-arm checks, or dummy bootstrap permissions have been added. The HOLD line now prints `reason` and `detail` as well so that bootstrap failure is not mistaken for undue waiting.

Check result of this modification: **121 successful test, 2 skipped**; three deprecation alerts available terrain/rasterio. New tests cover failure of prime input, one-time initialization consumption, ARM in MANUAL with ground evidence, airborne mode rejection and FINAL requirement. Flight or GUI not implemented in this review. Mission success status and actual ARM should be evaluated from subsequent manual execution and evidence of the same execution.

## Correcting full readiness and consistency after running 11:52

The 1st cycle artifact reported execution of 11:52 showed that the origin of MESA was correctly initialized, but WingMPET continued to use cruise sample input at a rate of about 13 m/s. The airspeed vector that the old PT_LIB connection provided was absent in native telemetry; as a result, sample input was left out and Layer4/Layer5 was rejected with `consistency_limit` and `no_admissible_bound_candidate`.

In the TDOC interface, for the native path and operation 4, the WingMPET input is now made from **state of the same MESA cycle** and MicroMet current wind: `V_air = V_ground(MESA) - W(MicroMet)`, with the existing NED/ENU conversion. The position also comes from the same MESA. The GPS speed value, the FCU execution state, or the cruise default have not been replaced. The Twin and Layer3–5 algorithms have not been changed; this modification is the connection of the Online input in the TDOC adapter.

`require_live_channels: true` is enabled in the canonical config. After the startup and initial readiness of the FCU, TDOC checks the presence and novelty of motion telemetry, BODY_FRD six-channel IMU, operator feedback, battery, plant clock, and forcing connected to the session. For READY, three instances with the plant clock forward are required.

In the short telemetry stop, `_status` receives status again for a limited time; the freshness limit has not changed and stale data is not accepted. The error now shows the channel age and the forcing status/cause. Offline certificates and the forcing file have not changed; reset/refresh is not required.

Incomplete readiness tests, waiting for IMU/battery/servo, live clock, short telemetry retrieval, and MESA/WingMPET alignment were added. The execution of tests is without GUI, ARM, or flight; mission success should be checked with subsequent manual execution. Historical reports containing the name PT_LIB are not rewritten; active redirect path and new tags use native Layer6.

### Fix deadlock observed in running 2026-10-08, clock 12:08

Replay snapshot Registered in the `workflow-online_jsbsim-e0001-c0001-pre-release-vertical_takeoff` Showed Calibration Contract ONLINE_SITL the Old Executive Route with prior Type of type OFFLINE_MODEL It is not compatible. Submit the rejected contract to Layer4, intersection He deliberately emptied the entrance: Each 6 candidate infeasible They would have been. Connection native Now after validation prior Accepted, Main Ranges of the Model Layer4 It keeps the; Calibration Contract FMI The old is not imposed on it. Replay the same snapshot With this connection, 6 candidate feasible And zero intersection It produced a blank. This Review Enforcement Full-Fidelity Or confirm FINAL and ARM is not; These gates are still necessary in the real way. the Core Layer4/Layer5 It has not changed.

The Environment Adapter now matches the PARAM_VALUE to the SIM_WIND couple sent, not the target of the next request variable. Until both echos are received, a new confirmation is not issued. The previous confirmation stays valid for a maximum of one second; the binding change clears it and the unanswered request is repeated with the same values. The climate file and the offline forcing identity are intact.

In startup with binding TDOC, MAVProxy runs with `--streamrate=-1` so that the default ALL request with 4 Hz rates does not overwrite GUI-specific telemetry rates. The GUI also re-requests its intervals after the FCU leaves INITIALISING. Console and map remain active. Full readiness, telemetry novelty, verified forcing and FINAL condition for ARM have been maintained; no mandatory ARM or disabling arming checks have been added.

The next manual run must be performed with the new native session to apply the new MAVProxy option; if the old session is still open, first close it from the usual Layer6 stop path.

### Modify startup and detailed log of online execution (12:22, 2026-10-08)

The old `pkill -f '[m]avproxy'` erasure command after the `--mavproxy-args` option was added to the shell text of the same terminal, so the shell could be closed before it reached `sim_vehicle.py`. The erasure pattern is now limited to the actual `mavproxy.py` executable. The flightStack no-run test checks for matching the previous pattern to the registered actual command and not matching the new pattern to the shell.

The output of all three components, simultaneously with the display in the terminal, is recorded in `layer6_v20261007_1032/runtime/logs/terminal{1,2,3}_<timestamp>.log`. The startup handshake only shows the liveness of the shell; the redirect initiation permission continues to depend on the MAVLink connection, FCU readiness, verified forcing, and full and fresh telemetry.

To activate the detailed log:

```bash
python -m tddt_tdoc.cli --config configs/tdoc.yaml nav-online \
  --reuse-existing-offline-knowledge \
  --online-episodes 1 \
  --online-max-cycles-per-episode-auto \
  --debug-log
```

The log path is printed at the start: `TDOC/runtime/logs/nav-online_<timestamp>.log`. The desired path can also be determined by `--debug-log /absolute/path/online.log`. The file contains the output stdout/stderr workflow, preparation steps, readiness result, exception traceback, and workflow exit code. Internal terminal errors are in the three component files above; all four files can be used together with `run_flightstack_<timestamp>.log` for startup checking. Without this switch, the usual CLI behavior is maintained, but the native log components are still recorded.

No reset/refresh, retraining, knowledge change or forcing, mandatory ARM, re-structure of 2 to 5 layers or GPS role change has been performed. The actual GUI/FlightStack test and online guidance has been delegated to manual execution.

### Check the 12:30 log and fix old gate in Full-Fidelity

In the implementation `nav-online_20261008_123042_084235.log`, startup and MAVLink and forcing They were successful. Cycles 1 to 11 Without actuation in bootstrap They stayed. evidence Saved show candidateHa ha feasible They were, But Full-Fidelity with `wingmpet_verification_vertical_takeoff_online_execution_mapping_missing` It had never even begun. Cause, Incorrect label `PT_LIB/FMI` Roy state native And the request mapping It was the old track calibration.

The adapter now registers provenance as `Layer6/GUI/MAVLink`; in the transport native, WingMPET replay uses the accepted Offline model certificate and about the same model. This execution mapping certificate is not measured and adds no executable authority. FMI gate is retained on the old backend. Replay of all six candidates registered with the original Phoenix and the stored certificate, bridge accepted the model for all six stages of each candidate; this result does not imply full-fidelity dynamic, FINAL, or ARM verification.

The GUI now provides `EKF_STATUS_REPORT` and `SYS_STATUS` structural health. Setting `require_fcu_estimator_ready: true` in TDOC, fresh report and valid flags attitude, velocity and position estimator, and pre-arm health if announced by the FCU before the guidance begins.

To apply the new GUI, perform manual execution with the new Layer6 session and the same `nav-online ... --debug-log` command; reset/refresh training is not required. Knowledge files, KStore and climate forcing have not been changed.

### Fix exception registered in log 12:46

In `nav-online_20261008_124633_790913.log`, PREP became READY after 21.435 seconds. Bootstrap then stopped in context extraction and before ARM decision with `NameError: self is not defined`. `_phoenix_hover_operating_context` function is static; it was wrong to use the instance config for the provenance tag. Now the tag is taken from `kinematics_source` the same state; `Layer6Client.GUI.telemetry` is converted to native provenance and old source to FMI provenance. The static signature and data contract have not been changed. The recorded snapshot passed this function and independent test for native and old state was added. Full readiness, FF, FINAL and execution verification requirement are intact. This modification is not ARM verification or actual flight.

### Physical barrier recorded in running 12:52 — not fixed yet

In `nav-online_20261008_125245_147491.log`, PREP was READY seconds after 18.896, and five cycles remained unactuated in bootstrap. This time the exception was the Full-Fidelity calculation. Replay of candidates with the actual FMU in the temporary workspace showed an internal cause of `vertical_trajectory_collective_outside_physical_bounds`; the callback previously reduced these details to the general reason of `vertical_takeoff_trajectory_collective_unavailable`.

In replay, the descending speed of the model reached 4.700855 m/s. Returning a one-second step to reference about 0.003234 m/s, according to the source engine rule, the collective wants about 0.9678; the controller limit is 0.95. The WingMPET source check shows that the op35 with ground_supported only changes the capability condition of the spool and does not add the ground reaction/contact constraint to the free 6DOF equations.

The provider error is now stored in `action_policy_failure` with the step index and the internal binding/tracker; the --debug-log switch also records the `layer4.full_fidelity.policy_rejected` event. FF/FINAL/ARM permission has not been added. The detailed report is located in `reports/NATIVE_ONLINE_ARM_BLOCKER.json`. The guidance barrier still remains, and manual re-run alone will not solve it; the prediction model must be adapted and re-validated with the native path controller/actuator contact and response.

### Log output of ArduPlane/JSBSim

In the 13:11 and 13:14, MAVProxy and Environment Adapter did not receive heartbeat. The Terminal1 log only showed `run_in_terminal_window.sh` execution and the internal output of the FCU was not recorded. The Layer6 setup now uses the official `SITL_RITW_TERMINAL` hook with the local `src/launch_fcu_terminal.py` script; ArduPilot's own source has not been changed. The window opens with the usual visible terminal path, and the default minimize has been removed. ArduPlane and JSBSim stdout/stderr and the exit code are recorded in `runtime/logs/arduplane_<timestamp>.log`. The shell parent of the process is retained; its PID handshake is also recorded and collected in the usual stop lifecycle. The FCU failure is not responded to with readiness verification.

The test with a dummy shell process (7 exit) confirmed the output and error log and exit code; the actual GUI/FCU test has not been executed. The cause of the heartbeat not being received is not yet known, and the hook correction alone is not proof of fixing it. A subsequent manual run with the new session and `--debug-log` makes the output of the FCU checkable; reset/refresh training is not required.

### 13:19 session review and failed Connect

The `arduplane_20261008_131939_019093.log` log proved that ArduPlane was executed, JSBSim loaded the model, and control socket opened; however, the original heartbeat session did not have. JSBSim isolation test produced FDM output with 408 size bytes and simulated timestamp. ArduPlane isolation test with temporary assets without GUI/ARM/missions was run on both the isolated instance and the free instance; in the second 7762 serial byte and 10 the heartbeat message was received. This test is not a proof of the success of the full TDOC session and does not determine the cause of the loss of heartbeat in the original session alone.

The Connect order then wait_fcu_ready matches the demos in TDOC. However, the GUI showed connection failure only in QMessageBox, and the client expects the same unconnected state after the first request until the deadline. The status now has `mavlink_connecting` and `mavlink_connection_error`; the failure is printed in component log. For the Digital Pilot request, the modal window is not created. The client repeats the Connect request only after explicitly reporting the failure and the end of the current connection, with at least one second interval and within the same deadline.

To apply the new GUI/client, a new Layer6 session is required; the same `nav-online ... --debug-log` is executed without reset/refresh. This modification does not mean that the independent Full-Fidelity/ground contact barrier is fixed or ARM verification.


## Autonomous ARM on the ground in SITL

List of options `layers.layer6.online.ground_arm_bootstrap: true` After the readiness Perfect, sequence the Public Public demo He will perform: QHOVER and THROTTLE_ZERO, Then the limited decision Layer5 for ARM Normal with zero control vector. Decision Needed prior Accepted, telemetry Fresh, forcing Confirmed, Health FCU, The state QHOVER, The situation disarmed And the call is the earth. ACK It's not success alone; FCU must armed=True the U S throttle Zero Report. Disapproval, preparation  NOT_READY And the ring of guidance does not begin. None at all force-arm Or change arming checks It does not apply. Events `layer5.ground_arm.decision` and `layer6.ground_arm.confirmed/failed` in debug-log They are registered.

This step does not permit flight release; the ground call model error in the Forecast Layer4 may still keep takeoff in HOLD. The change is only in TDOC and config Online adapters and does not change Twin/Layer4/Layer5 algorithms and Offline knowledge. To return to the previous behavior, false the ground_arm_bootstrap option.


## Modify Phoenix native attitude framework

The source of the same ArduPilot in `ArduPlane/GCS_MAVLink_Plane.cpp::send_attitude` when `show_vtol_view` sends Euler angles from `quadplane.ahrs_view` and rates from the body gyro. `AP_AHRS_View.cpp` for tailsitter converts BODY-to-NED to view by transpose pitch rotation 90 degrees. Thus the raw ATTITUDE is not the body contract and the mode/transition can change the view.

GUI Now now ATTITUDE_QUATERNION at the rate of 50Hz Asks. the Transmitter `GCS_Common.cpp::send_attitude_quaternion` Directly directly quaternion and gyro AHRS Exporting the body. quaternion Valid normalized and to BODY_FRD_TO_NED It transforms; Sample ATTITUDE Raw is still in history It remains but quaternion Does not overwrite the body. List of options `require_body_attitude_quaternion: true` in Online It requires that this data be new. Preparation and ingress They will decide accordingly; None at all GPS to MESA It has not been added.

This modification resolves the actual inconsistency of the attitude transmission, but does not imply confirmation of takeoff. Old replays that consumed ATTITUDE view VTOL rather than body are insufficient evidence to conclude the actual ground state. Contact dynamics and predictive compatibility with the controller still require evaluation based on correct telemetry.


## Fix HOLD takeoff barrier with SITL ideal fulcrum

In the `nav-online_20261008_141312_836887.log` log, ARM was done; the next obstacle was in Full-Fidelity. The free WingMPET model on the ground also continued 6DOF movement, and the take-off pose in JSBSim was not stable before the readiness was completed. Thus, the command required to compensate for the predicted crash would be out of range of the source engine. Increasing the command limit or removing the FF gate is not the solution.

The `layers.layer6.online.ideal_launch_fixture: true` option enables an ideal simulation support. The derivative model is built only in `Layer6/runtime/launch_fixture/autotest`; the source aircraft, FMUs, ArduPilot, and Offline knowledge are intact. The startup uses the `--autotest-dir` public option to load this model. The support uses the official `forces/hold-down` property in JSBSim and holds the pose during preparation and spool.

The support in the Layer3 adapter replay is also explicitly added to the actual WingMPET output. The RPM and SOC of the model are maintained, the free FMU output remains in evidence, and the same condition is the force determining release. No fixed takeoff command or flight permissions are added outside of Layer5. The support state must be received from the actual JSBSim CSV, with freshness and revision of the valid model; the preparation is not READY without it.

The identity of the FF model includes the derived model hash, support implementation, predictor, and held/released status. The `WingMPET+ideal-SITL-launch-fixture` combinatorial source is certified only with the valid evidence of all previous gates; the certificate of the previous model is not accepted instead. The raw features of the engine, command limits, mission conditions, readiness, and FINAL are still required. The structure and route of the Offline have not changed; GPS remains solely on FlightStack for validation.

Replays with real FMUs and temporary copy of SETD/KStore generated valid FF certificate and Layer5 decision with `FINAL=True` and non-zero command. These tests are not complete execution of the GUI/FCU loop or destination reach. The report is stored in `reports/NATIVE_LAUNCH_FIXTURE_VALIDATION.json`. Manual execution is performed with the same `nav-online ... --reuse-existing-offline-knowledge ... --debug-log` command; reset/refresh is not required.


## Fix terminal closures in 14:57 session

In `nav-online_20261008_145741_933563.log`, GUI, MAVLink, and forcing were in place; but readiness was rejected due to pre-arm health and TDOC stopped the processes and terminals belonging to the session according to the lifecycle after timeout. Terminal 3 recorded the cause of the FCU: `PreArm: AHRS: DCM Roll/Pitch inconsistent 126 deg`. So this was not a startup crash.

The cause was fulcrum in the previous correction: `FGAccelerations::CalculateUVWdot` in JSBSim At the time hold-down, In addition to stopping motion, specific force It made the body zero. The stationary object on the support must exert the counter-gravity holding force in accelerometer See if he sees. the same branch hold-down in `FlightStack/jsbsim/src/models/FGAccelerations.cpp` Modification and local binary with `cmake --build FlightStack/jsbsim/build --target JSBSim -j2` the Root Layer6 It was rebuilt. The motion derivative remains zero; The Free Branch/trim It has not changed. source And the settings ArduPilot And the conditions pre-arm They are intact. hash Binary and source Dynamics are also in revision The derivative model is registered to sit with its previous version reuse It will not be.

JSBSim actual binary test, specific force of about 1g in takeoff pose, stability on the support then release and elevation gain confirmed. Separate ArduPlane/JSBSim test on temporary instance, no GUI, ARM or mission command, `prearm_healthy=true`, EKF flags equal to 895 and `[1000, 0, -17]` accelerometer millig; alignment of both IMUs was completed. 27 passed the associated test and generated FMU replay with accepted knowledge copy again FF valid and FINAL=True. 413 The knowledge protected file and forcing have not been changed. Report is in `reports/NATIVE_HOLD_DOWN_PREARM_VALIDATION.json`.

The same `nav-online ... --reuse-existing-offline-knowledge ... --debug-log` command to be used for manual execution; reset/refresh is not required. The success of the full Online mission has not yet been verified in these isolation tests. The cleanup has been maintained after NOT_READY and the readiness has not been bypassed to prevent windows from closing.


## Fix the post-ARM pause on 15:05 session

The `nav-online_20261008_150543_553390.log` log and terminal component 3 confirm full readiness and usual ARM. PRE_RELEASE_VERIFY also generated FF and FINAL=True. Then the first cycle had `artifact_phase_mismatch`, because the passive on_ground boundary required the vertical_takeoff phase artifact. The second cycle in Layer2 passed the five-second deadline with 5.134 seconds; Layer3/4/5/6 went on to be HELD.

TDOC in on_ground/touchdown now merely observes the call and plant clock; neither acquires the controlled phase artifact nor permits actuation. The next phase bootstrap and the current entry conditions are preserved. In the IMU replay, all measured steps are checked with the same dt and values and the same TEP/validity/quality; only the complete copy of the two transport buffers is removed from the context of the intermediate steps evidence. Each step has its own values and timestamp, and the last packet retains the full buffer.

There was another inconsistency in the known initial state: JSBSim at source for Phoenix, pitch sets 89 degrees, but MESA starts from the ideal Offline pose with 90 degrees. This difference in stationary samples leads to horizontal drift. Only the initial mission native seed is synchronized with the defined pitch of 89 degrees; the GPS data or current attitude of the FCU is not imported into MESA, and the estimator is not re-anchor in later cycles.

In replay the same 572 Recorded sample with two FMU Isolated, hash state the Gate of Heaven TEP It was the same in every step. Time to record/The processing of 13.276 to 0.468 Second and Second evidence From about 504 to 17.7 Megabytes dropped. This measurement is isolated and does not guarantee a complete loop runtime. 47 The related test was successful and 413 Knowledge file/forcing They did not change. Report on the `reports/NATIVE_ONLINE_150543_VALIDATION.json` Saved. To confirm the full ring, The same order Online with --debug-log By hand, Without reset/refresh Run.


## Fixing the clock stop after executing the first command in session 15:19

In `nav-online_20261008_151936_190930.log` the second cycle had FINAL, actual execution of Layer6 and Layer7=OK. The mission stop occurred with `rtmo_clock_desynchronization_fail_stop`: clock the distance of two cyclic observation, 32.327 to 42.326 seconds counted as a single jump with the limit of 0.15 seconds. The slow cadence of the decision is not the same as the actual telemetry cadence.

`RTClock.observe_measured_samples` now passes the actual BODY_FRD/SCALED_IMU history through the same observation_sim_time gate in timestamp order. All distances between instances and the distance from the last instance to the final actual observation must be within the same grant. Validation is performed first on the temporary clock; the gap or invalid source/nonconfinite value does not forward any part of the authoritative timestamp.

Layer6 takes the IMU history from the public GUI API after receiving the actual execution verification, and keeps only the actual instances until timestamp the same ACK observation in ExecutionEvidence. The history receipt failure is recorded in evidence; the clock permission is still denied if no coverage. Passive boundaries use the actual ingress buffer of the same cycle. Real-time control and deadline misses continue to be reported; telemetry continuity is not 10Hz decision proof or p99≤100ms realization.

The recorded buffer replay of this session confirmed the 353 instance and the actual 7.059 coverage seconds up to ingress with the last 0.02 second gap. The post-ACK coverage is taken from the actual history on the next run and is not built into this replay. 24 related test, containing the gap rejection and invalid source without going forward clock, passed. 413 knowledge/forcing file did not change. The `reports/NATIVE_ONLINE_151936_CLOCK_VALIDATION.json` report specifies the scope of this validation. The full mission has not been executed after modification; the same --debug-log command without reset/refresh is used for manual execution.


## Limit latch to verified segment — Session 15:27

In `nav-online_20261008_152738_513382.log`, the second cycle had FINAL and Layer6=EXECUTED and Layer7=OK. The `[0.000016, -0.321265, 0.797121, 0]` command measured seconds for the actual segment 0.1, but the closed deadline was five seconds and the bridge did not close the latch after the segment was registered. As a result, a first move would continue to deadline; the remaining portion of the horizon was not allowed to run.

The bridge now uses the public `Layer6Client.cancel(transaction_id=...)` API to close the latch of the same transaction after viewing the same actual segment and building the evidence. The ACK must be ok and cancelled=True; failure to verify is error. The actual timestamp, state, and prediction/evidence are not overwritten before canceling. The deadline does not convert to the first move hold permission, and continued control requires a newly valid Layer5 decision.

The driver now consumes this timestamp solely to observe the clock and does not call it post-execution or actuation evidence. All phase advance conditions, including L4, FINAL, runtime release, L6 execution, and ACK, are preserved. The gap buffer continues to be rejected. This separates the structural missing-clock from the actual prediction rejection.

24 related test, including transaction cancel match and failed cancel rejection, passed. 413 knowledge file and forcing were not changed. No synthetic runtime data was created and full flight was executed after modification; persistence and mission continuation still require actual manual execution. The `reports/NATIVE_ONLINE_152738_SEGMENT_VALIDATION.json` report contains the recorded data and the conclusion range. Manual execution is performed with the same --debug-log and without reset/refresh.
