# R5.04 — Real and versioned status for TDOC

Official Liaison:

```python
Layer6Client.gui_status(timeout=0.8, *, include_imu_samples=False)
```

The include_imu_samples parameter must be bool. The default value reads False, current observation without the history array; True adds the maximum 64 true instance SCALED_IMU. The timeout returns with None; the error response, ok=false, and explicit cause. ok=true is just the build/read status success, not flight readiness. The unconnected response also has a valid schema, but mavlink_connected=false and nonexistent observations are null.

```python
from layer6.client import Layer6Client

with Layer6Client(start_if_needed=False) as client:
    status = client.gui_status(timeout=0.8, include_imu_samples=True)
    if status is None:
        raise RuntimeError("GUI status timeout")
    if not status["ok"]:
        raise RuntimeError(status["reason"])
    print(status["schema"], status["mavlink_connected"])
    print(status["imu"], status["attitude"])
    print(status["imu_history"])
```

## Version and the actual track

schema equals `Layer6-GUI-status-v1` and schema_version equals 1. Client → VirtualPilotClient → UDP → handler GUI → receiver, same as previous actual path. request_id and peer are matched to the same read request; old/unrelated or unsolicited response does not take its place. Incompatible schema is reported with expected/actual. Constructing status or polling does not refresh the view timestamp.

The GUI and Client must use the same bundle version. The unscripted response is not downgraded. The external consumer is better to use Layer6Client; the manual request must have valid request_id, status_schema, and include_imu_samples.

## Data released

| Field | Meaning / Source |
|---|---|
| attitude | Actual quaternion ATTITUDE_QUATERNION in BODY_FRD_TO_NED; Euler and rates from the same quaternion/message, rad and rad/s |
| display_attitude | True ATTITUDE FCU/VTOL view; does not replace body attitude |
| imu | Six SI/BODY_FRD axes from SCALED_IMU; plant_time_s from actual time_boot_ms |
| imu_samples / imu_history | bound history and bounds/count/source sequence; only include_imu_samples=True |
| velocity_n_m_s / velocity_e_m_s / velocity_d_m_s | GLOBAL_POSITION_INT.vx/vy/vz divided by 100; NED, D axis facing downward |
| latitude_deg / longitude_deg / altitude_msl_m | FCU reported reference; for validation/reference, not injection into MESA |
| relative_altitude_m | relative_alt/1000; relative to origin FCU, not hypothetical AGL |
| airspeed_m_s / groundspeed_m_s / vertical_speed_m_s | True VFR_HUD; positive climb upward |
| fcu_health / ekf_status | masks, flags and actual values SYS_STATUS/EKF_STATUS_REPORT; independent health/flight does not result from their existence |
| battery | V, A and remaining_percent valid; unknown sentinel stays null |
| servo_output_raw | FCU reported output in μs for consumer compatibility; direct PWM command or mechanical measurement is not |
| telemetry_age_s | Local life of each message; stale value is maintained; invalid raw/clock does not have expendable life |
| telemetry_metadata / telemetry_received_monotonic | source, system/component, source time if any, receipt, hash wire and freshness status of each channel |
| plant_time_s / plant_time_source | FCU_BOOT second of IMU; in its absence timed GPI, with explicit source name; no null source data |
| environment_contract | True result of binding/state check R4 environment; error or absence does not convert to ok=true |

The attitude of the demonstrative Euler is not recreated and the offset of the display does not apply to the quaternion of the hull. In the absence/invalidation of the quaternion, the body attitude is null. The absent IMU is not filled from quaternion, initialization, truth or prior. Absence/NaN in position or velocity is also not covered by the previous value or zero.

The telemetry_channels key in the new schema summarizes the source/hash/availability of each channel; to prevent bulk repetition of raw and contracts in status, the full wire array inside it is not repeated. Full raw and sample_contracts remain in the public telemetry_history API and received_channels. This change of structure is recorded in the versioned schema and the active 1.0.3 contract.

## History and Time

In True, the last maximum 64 window of the primary SCALED_IMU instance returns with the actual order of receipt, SI, BODY_FRD, original timestamp, history sequence, wire hash, and delta/relation of the source. Old valid history is allowed for replay; freshness of the last state is checked separately. Invalid sample or clock returned, does not convert to valid replay; original raw for audit is not deleted.

imu_history contains capacity, number retained/total primary, oldest/newest available, number returned, oldest/newest returned, session_id and truncation. This API does not return the entire buffer; for larger windows use R5.02 screen telemetry_history. Changing the limit or volume budget does not fill the missing time interval. The consumer must control its own interval coverage.

The total JSON response is maximum 48000 bytes. If necessary, the oldest window instances are left out of the response and truncated_by_bytes and true bounds are declared. If the base status itself is larger than the budget, the explicit error comes; the muted forced fields are not deleted.

timestamp_monotonic is the time to construct the response; the time of each observation remains in its metadata. The monotonic domain is registered as host/boot R5.03. SYS_STATUS, EKF_STATUS_REPORT, HEARTBEAT, and VFR_HUD do not have a timestamp source; only the receipt is known. The absolute capture and latency of the network are still not verified; UTC or clock rate is not guessed.

For compatibility with the existing TDOC limits, at the connection, interval channels ATTITUDE, VFR_HUD, GLOBAL_POSITION_INT and EXTENDED_SYS_STATE are also requested. The plural of telemetry requests is 9. The requested rates do not prove the realization of control cadence or latency/p99. No mode/ARM/pilot command is sent along with status.

## The frontier of discretion and next steps.

applied_transaction_id, manual_sent_monotonic, command_first_sent_monotonic and command_first_sent_plant_time_s up to R5.05 are explicitly null. applied_pilot_command is a legacy field of the last requested state of the GUI; it is not a measure of plant execution or transaction verification. request_id reading status is also not command execution correlation.

flight_ready=false and execution_correlation_available=false remain. Missing cancel is still reported in explicit preflight; signature matching does not hide it. Environment gate, provider, safety, and actual FINAL are still required. R5.06 will complete the unified acceptance of invalid data consumption.

backend Current preset with AHRS_EKF_TYPE=10, I mean, I mean, AP_AHRS_SIM is. frame True and True Data FCU, Proof of proof estimator Independent or GNSS-denied is not. quaternion/position/health FCU for reference/control evidence are; Pathway navigation MESA The contract must be IMU And observe its own limits. prior Offline is just the guide and the place state Current or Ring Decision 2 to 7 It does not sit.

## Testing and Sustainability

```bash
source configs/environment_fixed.sh
TMPDIR=/tmp PYTHONDONTWRITEBYTECODE=1 "$PYTHON" -B -m pytest -q -p no:cacheprovider \
  tests/test_r5_04_gui_status.py tests/test_r1_03_contract_audit.py \
  tests/test_r1_04_layer6_diagnostics.py
```

The native audit is executed with the new output path. The SITL and GUI handler are private disarmed; QApplication/window and control_tick are not executed. Only the telemetry request and parameter readback are sent. A short pause only checks native processes belonging to the probe, stale. The unpublished probe environment must not intentionally pass through the production gate:

```bash
TMPDIR=/tmp PYTHONDONTWRITEBYTECODE=1 "$PYTHON" -B scripts/audit_r5_04_gui_status.py \
  --output-dir reports/online/R5_04_native_status_repeat
```

Modules are packed into the wheel of the 6 layer, and the installer does not overwrite the canonical source. The change is Python; dataset, FMU or native binary does not need to be restored. Active reset/refresh/retraining is not performed. New model_id does not mean automatic re-validation of the previous handoff/certificate.
