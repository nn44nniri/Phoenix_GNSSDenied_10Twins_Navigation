# R5.06 — Negative telemetry reception and Current State consumption

6 version roadmap condition: Absent data, stale, gap and reverse time must not find valid readiness or consumption; the source timestamp is not overwritten.

## Productive behavior

The `layer6.status.validate_observation_status` versioned contract controls the session/FCU/monotonic domain identity, validity of each channel, freshness and body SI data at the time of consumption. The actual age for this local contract is `reported_age + now - evaluated_monotonic`. Apparently low age does not validate `fresh=False` or invalid source clock. The limit for each channel does not exceed `MAX_AGE`.

core channels include HEARTBEAT, ATTITUDE, VFR_HUD, GLOBAL_POSITION_INT, SCALED_IMU, and ATTITUDE_QUATERNION. ingress additionally wants SERVO_OUTPUT_RAW and SYS_STATUS; the gate health estimator also controls the metadata of both SYS_STATUS and EKF_STATUS_REPORT.

This control is used in client readiness, TDOC, state/snapshot build, canonical IMU consumption, and ExecutionEvidence build. The incomplete status continues to be readable for detection; `ok=True` does not mean navigation-ready or flight-ready in the view response. ExecutionEvidence generation rejects invalid observation.

The GUI first checks the validity of the environment, then drains and projects the actual received messages; the time spent on the hash does not count as the novelty of the old snapshot. The TDOC re-evaluates the freshness after examining the environment. If the extended check causes expiration, the snapshot is not consumed. Hash guard, environment requirement, and timeouts are not weakened to pass this control.

## History and replay

The published IMU instance has its own session and monotonic domain. replay retains the actual order of the list and controls the source time, frame, session/domain, six measured values, and grant each interval. Sort, deduplication, interpolation, fill the gap and overwrite the endpoint are excluded. Timestamp equal to inconsistent values is also rejected.

Current State novelty is not the same as historical coverage. Old history can be used to replay a truly covered interval; the condition is that all permitted interval from the consumer cursor to the current instance. Fresh current after a gap does not compensate for the past gap. Retention gap is reported and uncapped cursor cannot continue with a large step or dummy timestamp.

The reverse/rollover source clock remains invalid from the R5.03 contract to the receiver build and fresh session. reconnect sees the same as the actual boot clock of the FCU and does not rebase it. raw packet, hash, timestamp and order ratio remain in the history.

## Scope of the live test

`scripts/audit_r5_06_telemetry_acceptance.py` script uses only private SITL/JSBSim and actual GUI handler; QApplication or full window is not executed. No MANUAL_CONTROL, ARM/DISARM, SET_MODE or PWM is sent. Only parameter interval and readback requests are allowed.

Errors are generated in the receiver input test proxy: deleting SCALED_IMU, terminating private processes, and replaying intact bytes of an old real packet. These errors are not called a normal flight event or fresh sensor evidence. The sensor and source timestamp do not change. The current path of production forcing is not manipulated; the unpublished environment must still be rejected.

After sourcing the environment from TDOC:

```bash
TMPDIR=/tmp PYTHONDONTWRITEBYTECODE=1 "$PYTHON" -B -m pytest -q -p no:cacheprovider tests/test_r5_06_telemetry_acceptance.py
TMPDIR=/tmp PYTHONDONTWRITEBYTECODE=1 "$PYTHON" -B scripts/audit_r5_06_telemetry_acceptance.py --output-dir reports/online/R5_06_20261030_telemetry_acceptance_v6/native_new_run
```

The output branch of the audit must be fresh. The audit only cleans its processes. Active reset, retraining, refresh, forcing, and recreating the FMU/native are not part of this step. The durability of the code is checked by installing the wheel and running bytecode in the private copy.

## The border of acceptance.

The absolute age of the source or capture time of the sensor is not deduced from the local receiver. The 30 Hz rate, allowable segment, cancel, provider, mission feedback, and GNSS-denied flight must be completed according to R6 to R9. The hash/environment fee if it exceeds the budget will now result in rejection of the expired data; this is not a place to modify the cadence in R8.04.

Offline prior knowledge is the guide. Absent or invalid data is not replaced by prior, truth, GNSS or initialization value; current gates L2 to L7 remain the decision reference.
