# R7.02 — native independent reference replay and viewing map

The implementation was built with the help of AI for the condition R7.02 roadmap v8. The output is the reference trace from the actual ArduPlane/JSBSim in the independent branch. The prediction construction, fault tolerance validation, certificate provider, Layer4 and FINAL connection belong to R7.03 to R7.07.

## the Reference Domain

`layer6.native_replay.NativeReferenceReplay` creates a private cold boot for each candidate from the same accepted binaries, stool model, reset, and reference parameters. The branch uses independent instance ports 20 to 80; instance zero and mission ports are not selectable. Each branch accepts only one candidate and must then be stopped. Execution is only possible in the DISARMED observed state, with zero throttle and contractual modes. ARM and added or invalid entries are rejected.

The internal state of the controller, mixer, spool, and actuator is not reconstructed from the GUI or PWM; its uncertainty remains unlimited and explicit. Traces of this step alone are not valid provider answers for the desired mission state. The test domain includes the elevon/RC answer and the ground plant; engine response in ARM mode and flight prediction are not accepted.

## Parameters and Forcing

Historical parameters are taken from the accepted R6.04 session. At each boot, the full map of parameters with full numbers and indexes is received, stored and hashed from the FCU. Tuning, mapping, and settings outside the restricted list below must be matched to the float32 representation in MAVLink; the missing, added, or undeclared difference parameter prevents execution.

The five boot parameters are recorded separately: `STAT_BOOTCNT`, `ARSPD_DEVID`, `BARO1_GND_PRESS`, `BARO2_GND_PRESS`, and `COMPASS_DEC`. Their change originates in the native source of the record. The new observed values are part of the reference of the same branch; they are not declared with an equivalent historical value or mission checkpoint. These differences and the unobservable state must be taken into account in subsequent validations.

The new binding is written only in the private report. Accepted knowledge, handoff, forcing, and epoch/timezone are not changed. The environment instance is calculated from accepted forcing and the observed position/time of the same branch; the six supported wind parameters are verified with independent SET and GET.

## Steering track and evidence

The pilot command is converted to MANUAL_CONTROL with the projection function R7.01 and sent to the actual ArduPlane with the generated `MavlinkLink.send_manual`. There is no direct conversion to PWM. The actual RC readback is controlled with min/max and RCMAP, including pitch reversal in ArduPlane. `SERVO_OUTPUT_RAW`, attitude/quaternion, rates, position and other channels are recorded in trace.

Trace holds the raw bytes of each message in addition to the source-system/component, monotonic receive time, and MAVLink original times. NaN is recorded in the optional channel as explicitly unavailable; zeroing is not performed. A non-confinitive value is rejected in the essential attitude/rate. The post-command instance must have been received really after sending. The register window is measured from FCU_BOOT; the exact command time, valid MPC segment, or generated loop cadence are not inferred from it.

## Map and Control Separation

`layer6.replay_map`, runs real MAVProxy with `--map`, wx, and OpenCV. FCU does not have a direct connection to the MAVProxy map. branch, only sends telemetry bytes to a private UDP input; all map return messages are discarded in the independent socket. The test uses fail-safe PING to check the actual path back. Map menus do not have access to the FCU connection.

The position on the map comes from `GLOBAL_POSITION_INT` of the same branch and is labeled `FCU evaluation only (not MESA navigation)`. The position, source time, coordinate matching are recorded in MapModule, graphical child live, and the image of the same window. The Internet basemap is only the view image and its cache is in the branch's private folder; loading all tiles is not a condition of the navigation qualification. The map does not import any data into MESA or the decision path.

The startup, stop, and restart are tested with fresh UUID and the same private ports. Stop targets only the same UID, UUID, and PID-birth processes; JSBSim and graphical child are subject to the same ownership. The mission registry does not change. The reception execution reports the presence of the active mission separately; the absence of the active mission is not introduced as the freeze test of a live mission.

## Repeatable execution

From the root of the bundle:

```bash
source TDOC_v20260911_2052/configs/environment_fixed.sh
.venv/bin/python -B TDOC_v20260911_2052/scripts/audit_r7_02_native_replay.py \
  --config TDOC_v20260911_2052/configs/tdoc.yaml \
  --output-dir TDOC_v20260911_2052/reports/online/R7_02_NEW_RUN
```

The output folder must be fresh. Desktop and local sockets permission are required. The test result, map window, source trace, parameters, binding, invalid input rejection and cleanup result are stored in the same output.

Check graphical dependencies, without launch or installation:

```bash
bash layer6_v20261007_1032/scripts/install_flightstack_rev1.sh \
  --base-dir layer6_v20261007_1032 --check-replay-map
```

The new modules are packed into the wheel of the 6 layer and are not dependent on the runtime manual patch. The installer script keeps the map dependencies check on the installation and repair path. This change does not require a native binary rebuild or FMU; their sources have not been changed. The full installation test of the network clone and the final release acceptance still belongs to R9.05.
