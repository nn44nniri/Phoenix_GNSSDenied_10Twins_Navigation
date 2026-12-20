# R5.01 — Get Real Layer6 Channels

Based on this change, row R5.01 is the 6 editing roadmap. MAVLink's reception from the GUI is moved to `layer6.mavlink_link.MavlinkLink` and the GUI imports the same class. The receiver is independent of Qt, `layer6.telemetry.TelemetryReceiver`. The manual, mode, and ARM/DISARM paths are preserved; the audit tool only requests telemetry reception.

In successful connection, the system/component identity is taken from ArduPilot's actual HEARTBEAT. Five `MAV_CMD_SET_MESSAGE_INTERVAL=511` requests are sent to `SCALED_IMU`, `ATTITUDE_QUATERNION`, `SYS_STATUS`, `EKF_STATUS_REPORT` and `SERVO_OUTPUT_RAW`. The request and ACK are not data samples, and the success of the request does not guarantee channel reception.

| Family | Received messages | Limitation of interpretation |
|---|---|---|
| IMU | SCALED_IMU, SCALED_IMU2, SCALED_IMU3, RAW_IMU, HIGHRES_IMU | The values are retained in the main unit of the message; SI and BODY_FRD will be checked in R5.03. |
| quaternion | ATTITUDE_QUATERNION | q1 to true q4; no reconstruction of Euler or identity; VTOL body frame/view separation remains in R5.03. |
| health | SYS_STATUS, EKF_STATUS_REPORT | True masks, flags and variations are retained; these messages do not have a source timestamp. Receiving messages alone is not health-ready. |
| actuator | SERVO_OUTPUT_RAW, ACTUATOR_OUTPUT_STATUS | The reported PWM/output is FCU; it is not a direct measurement of surface angle, RPM or mechanical execution. |

Each instance includes message type, sender ID, monotonic reception time, source time if any, fields/units, validity status, non-existent fields and actual wire bytes along with SHA-256. `time_boot_ms` is maintained in the FCU_BOOT domain; `time_usec` origin is `message_native_origin_unqualified` until explicit determination. SYS_STATUS and EKF times are not replaced by IMU time or response build time.

Key key `telemetry_channels` in payload The situation GUI, The last real example of each channel and received/available/count the Presenter. On disconnection or before receiving, sample Equal null and received/available Equal false is. the Invalid Sample, available=false and the cause is recorded. Field extension In which the MAVLink1 Or in the payload Not observed, null It will stay; For example, servo9 to servo16 They do not convert to zero. Amount of unknown Battery voltage 65535 Also in the previous show null It transforms; The original raw amount is retained.

The existence of valid raw frame, source time and finite value, does not imply validity for redirection. `guidance_state_qualified=false` is explicit. It does not complete the general R5.02 history change, the SI/frame/freshness transformation in R5.03, the `gui_status(include_imu_samples=...)` signature and the full R5.04 status, correlation in R5.05, or stale/gap acceptance in R5.06. GUI response status may be enlarged; the history transition and volume limits should be checked in the next steps.

Private Examination native From the current stool and the available binaries ArduPilot/JSBSim It uses. None at all reset, refresh, Training or Rewriting binding Active does not do and only five requests telemetry It sends it on its own connection. Existence of existence GNSS In the default SITL and received telemetry In this test, Proof of flight GNSS-denied is not. Values GPS/truth, prior Offline, Euler Or the requested command, They do not fill the absent channel. Offline knowledge continues to be just prior Guidance and guidance must be made state Current and Ring Layers 2 to 7 They will come.

The new Python files are packaged with the wheel of the 6 layer; the official `gui/scripts/run_gui.sh` launcher runs the same GUI in `src/gui`. Installation of FlightStack does not overwrite `src/layer6` and `src/gui` from the controller archive. There is no need to re-build FMU or native binary for this Python reception change.

Re-run of flightless tests from TDOC root:

```bash
source configs/environment_fixed.sh
TMPDIR=/tmp PYTHONDONTWRITEBYTECODE=1 "$PYTHON" -B -m pytest -q -p no:cacheprovider \
  tests/test_r5_01_telemetry_receivers.py tests/test_r1_03_contract_audit.py
```

For the native audit, a new output path under `reports/online` is selected. This command opens a local socket and ends only its own private processes:

```bash
TMPDIR=/tmp PYTHONDONTWRITEBYTECODE=1 "$PYTHON" -B scripts/audit_r5_01_native_telemetry.py \
  --output-dir reports/online/R5_01_native_receiver_repeat
```
