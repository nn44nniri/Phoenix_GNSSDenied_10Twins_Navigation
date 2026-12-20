# R5.03 — SI convention, frame and freshness of Layer6 channels

The raw data R5.01 and the sequence/history of the step R5.02 are preserved. This change adds the separate projection `normalized` and the `freshness` convention. In `received_channels()`, each channel received has an `contract` field; in `Layer6Client.telemetry_history()`, the `sample_contracts` array is placed in the same order as the `samples` array.

`sample.available`/old receiving status means "readable raw". For new consumption, `contract.normalized.available` and `contract.freshness.fresh` should be checked separately. Neither flight authorization or replacement TDOC/Layer5 gates; `guidance_state_qualified=false` and `navigation_observation_authorized=false` remain.

```python
page = client.telemetry_history(channels=["SCALED_IMU", "ATTITUDE_QUATERNION"])
if page is None or not page["ok"] or page["retention_gap"]:
    raise RuntimeError("history unavailable or incomplete")
for sample, contract in zip(page["samples"], page["sample_contracts"]):
    normalized = contract["normalized"]
    freshness = contract["freshness"]
    if not normalized["available"] or not freshness["fresh"]:
        continue  # An unavailable observation is never replaced with prior/truth.
    print(sample["type"], normalized["frame"], normalized["fields"])
```

## Unit and Frame

| Message | Conversion / Meaning |
|---|---|
| SCALED_IMU/2/3 and RAW_IMU | mG × 9.80665/1000 → m/s2; mrad/s × 0.001 → rad/s; mGauss × 10−7 → Tesla; cdegC temperature → Kelvin |
| HIGHRES_IMU | Acceleration and gyro in SI; Gauss × 10−4 → Tesla; hPa × 100 → Pa; degC + 273.15 → K; fields_updated are observed |
| ATTITUDE_QUATERNION | Hamilton, wxyz, `BODY_FRD_TO_NED`, vector relation `v_NED = R(q) * v_BODY_FRD`; gyro in rad/s |
| SYS_STATUS | Voltage V, current A, battery/load/drop percentage dimensionless; masks and counters do not have spatial conversion |
| EKF_STATUS_REPORT | dimensionless innovation test flags and ratios; covariance is not made with m2 or rad2 units |
| SERVO_OUTPUT_RAW | pulse width from μs to s; frame type ACTUATOR_CHANNELS, without angle/RPM estimation |
| ACTUATOR_OUTPUT_STATUS | Dimensionless values only for active bits; inactive output is not present |

The IMU fields include `accel_x_m_s2` to `accel_z_m_s2`, `gyro_x_rad_s` to `gyro_z_rad_s` and `magnetic_x_t` to `magnetic_z_t`. Acceleration, specific force is reported; gravity is not removed from it and the transfer of the lever-arm to the CG is not assumed.

Standard pricey 9.80665 constant is unit conversion, Not the alternative measured value. zero may be the actual value of an axis; They were from zero, The presence or absence of the sensor is not guessed. `sensor_presence_verified=false` and `source_time_is_sensor_capture_verified=false` They are explicit. Check the accuracy/Presence of sensor and readiness It remains independent.

sentinel voltage 65535, invalid negative current, unknown battery percentage, zero PWM/65535, absent extension and non-finite field are not converted to fake physical value. Sentinel zero temperature in the scaled/RAW message is not converted to Kelvin zero. The pressure_alt field does not have an explicit unit in the current XML; its projection is kept to the non-existent meter.

For quaternion, the norm must be within the distance 0.001 of one; only the small numerical error normalizes and the original norm is also recorded. Quaternion zero, NaN or large norm remains invalid. Euler or identity does not take its place. repr_offset_q is just the offset of the display; it does not apply to the quaternion of the body and the absent offset is not filled with identity.

In the current native source, `GCS_MAVLINK_Plane::send_attitude()` can use the AHRS view of the VTOL view, but `send_attitude_quaternion()` reads from the original AHRS. `AP_AHRS_View` has a separate rotation. The native test in QHOVER shows a difference of approximately 90 degree without sending a mode command on MAVLink.

## Reference of Sender

`telemetry_source.native_source_contract()`, hash of the sender source, AHRS/INS, XML, preset, and the existing ArduPilot binary matches the explicit values of the version of this deployment. If the file is absent/different, raw is received, but the body sensitive frame and the meaning of the sender remain unqualified. The frame is not verified with the message name, file name, or HEARTBEAT alone.

This convention checks local deployment artifacts; attestation is not network counterpart (`peer_attested=false`). Using arbitrary endpoints no longer means verifying the version of that FCU. Version changes must be made by reviewing the contract and new evidence; automatic hashs from different versions are not accepted.

The current preset has `AHRS_EKF_TYPE=10`; the corresponding backend is `AP_AHRS_SIM`, and its quaternion can come from the simulated FDM. The audit reads the 10 value from the actual FCU of the same session. This step does not introduce it as an independent EKF or GNSS-denied and does not change the active configuration. quaternion/health/actuator are FCU references; injecting them into the allowed navigation has not been declared. The MESA path must continue to consume its current IMU and independent contract.

## Freshness and hours

| Family | Local Contract Life Roof |
|---|---:|
| IMUs | 0.15 s |
| quaternion and actuator | 0.2 s |
| SYS_STATUS and EKF_STATUS_REPORT | 0.5 s |

These limits have been matched to existing TDOC gates and have not been increased for PASS. The monotonic, hash domain identifier is the host/boot identity; the raw machine identifier is not published. The receipt time and the evaluation time are checked in the same domain. Negative timestamp, future, nonfinite, other domain, and return local clock are not considered fresh.

For a message with source time, the last actual advance of the anchor source clock is the local life. Re-receiving the same source timestamp does not zero the life. Back, restart or wrap the silent source is not unwrap/rebase and the channel remains invalid until the new receiver/seat is built; reading the previous history also does not hide this error. The original R5.02 raw and source_time_delta order are preserved.

SYS_STATUS and EKF_STATUS_REPORT do not have a source time; their freshness is only the received life with the explicit label source_time_not_supplied. The last IMU time or response time is not attributed to them.

Time_boot_ms is converted to FCU_BOOT seconds. For RAW/HIGHRES and SERVO, only if native sender matches, the origin of AP_HAL::micros64/micros is recorded as FCU_BOOT in the projection. The previous raw remains origin_unqualified.

`receipt_age_s` is the same sample reception life and `age_s` is the forward anchor life of the source. These are not the absolute capture life of the sensor or network latency: `source_age_s=null`, `source_latency_verified=false` and `clock_rate_assumed=false`. The mere freshness of the message on the host does not prove the absolute freshness of the capture in the other clock. R5.04/R5.06 must observe this scope and uncertainty in status and consumers.

The history associated with the projection is also paginated in the same ceiling as 48000 bytes; the data or contract for placement is not truncate incompletely. The life is calculated when responding, so polling on an old sample does not refresh it.

## Repetition Review and Sustainability

```bash
source configs/environment_fixed.sh
TMPDIR=/tmp PYTHONDONTWRITEBYTECODE=1 "$PYTHON" -B -m pytest -q -p no:cacheprovider \
  tests/test_r5_03_channel_contracts.py tests/test_r5_02_public_history.py \
  tests/test_r5_01_telemetry_receivers.py tests/test_r1_03_contract_audit.py
```

The following audit builds a private disarmed SITL with QHOVER private defaults, reads the backend only, and to check stale, pauses/continues only native processes owned by it for a short time. It does not send any ARM/DISARM, SET_MODE, MANUAL_CONTROL or PWM. The output path must be new:

```bash
TMPDIR=/tmp PYTHONDONTWRITEBYTECODE=1 "$PYTHON" -B scripts/audit_r5_03_channel_contracts.py \
  --output-dir reports/online/R5_03_native_contract_repeat
```

Modules are packed with the wheel of the 6 layer; the canonical GUI and installer maintain the same path as before. This Python change does not require a dataset, FMU or native binary reconstruction. Active reset/refresh/retraining is not performed. Current model_id is changed with source change and old handoff/certificate are not automatically re-validated.

If the native, hash, or binary, or source-sender remake or upgrade changes, the contract for the previous version of the auto will not remain valid; it must be validated with the new version's review and evidence. The stability test of this step recreates the Python wheel and bytecode and does not claim to have a full ArduPilot/JSBSim rebuild.

R5.04, R5.05 and R5.06 are open: status and full gui_status signature, command execution correlation and unified acceptance of absent/stale/gap/reverse data. offline prior is only guide; no absent channel or fresh decision has been replaced by truth or offline experience.
