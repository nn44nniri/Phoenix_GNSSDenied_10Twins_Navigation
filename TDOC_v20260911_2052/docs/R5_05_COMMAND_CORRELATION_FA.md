# R5.05 — Command link, first send and post command example

The working basis of the 6 roadmap is row R5.05: "Add command correlation and first send time"; the connection acceptance criterion is transaction, send time, plant time, and post-command sample.

## The production path of evidence

`Layer6Client.submit → service → executor → VirtualPilotClient.state → PhoenixGUI → MavlinkLink.send_manual → socket → FCU → telemetry → gui_status`

1. Before sending, the client specifies the transaction and rejects the difference between the external identifier and the internal packet. The ACK must match the peer, transaction, and `intake_request_id` of the same request. `scope=INTAKE_ONLY` means acceptance of the packet.

2. Each executable accept has a new `command_instance_id`. The command fingerprint, instance, and internal activation of the GUI are retained until the send path. Expiry, release, reconnect, or fresh accept cannot attribute the previous first-send to the new command. Bridge compares the instance ID with the ACK.

3. `command_first_sent_monotonic` registers to the socket after the full frame is written; simply reverting the pymavlink function is not enough, as it swallows some errors. Incomplete submissions, errors, and unknown byte counts are not valid. Repeating the same generation only advances the time of the last submission and the number of submissions.

4. evidence contains the actual MANUAL_CONTROL bytes, hash, sequence, requested command, and truly encoded command. These ACK items are not FCU execution or mechanical motion proof. Mode/discrete execution is also not verified with this evidence.

## Plant time is an interval.

`command_first_sent_plant_time_s` is still `null`. The exact FCU time at the moment of the first write cannot be deduced from conventional telemetry. The previous instance, host reception time, nominal rate, or `tc1` value do not take the place of the exact timestamp.

In the actual connection **TCP ordered** and with the verified local sender contract:

- The last SCALED_IMU fresh before write gives the lower bound.
- After write, the standard TIMESYNC request is sent with non-chronological nonce.
- The actual echo of the same nonce only witnesses the processing order. `tc1` has UART correction in this version of ArduPilot and is not used to build clock points.
- The first SCALED_IMU after echo gives the upper bound; 1 is added milliseconds for quantization timestamp.

The `command_first_sent_plant_time_bounds` output contains two bounds and their provenance. The clock rate, network symmetric delay, UTC or rebase is not assumed. In UDP and transport lack an order guarantee, write identity is reportable but timing qualification is not established.

For post-command, all four channels SCALED_IMU, ATTITUDE_QUATERNION, ATTITUDE and SERVO_OUTPUT_RAW must be after the first-send received and their source time is not less than the upper bound of the send interval. The consumer checks the hash, session, monotonic domain, FCU identity, bytes, the order and novelty of the four current witnesses.

## The border of acceptance.

This step producer Establishes command temporal association; `flight_ready=False` It remains. Bridge The current is still for segment to scalar The exact need; Amount of null from gate It does not pass. Uncertainty interval consumption and closure segment/cancel in R6.03 and R8 They must be completed and tested. No cran or midpoint not placed in place of exact time.

Private correlation test is performed with intake equal to 5 Hz, sending GUI about 25 Hz and completely neutral steering, disarmed FCU and the same binaries available. 30 Hz test showed heavy status may pass the default TTL of 150 milliseconds; in this situation fresh activations are created and qualification is interrupted. R5.05 reception is not a confirmation of default cadence, lifecycle modification or flight mission. Cadence/TTL analysis remains in R6.

Offline knowledge is only prior; this evidence comes from the current submission and observation. Active reset, refresh-external, changing forcing, retraining, and FMU/native reconstruction are not performed for this Python modification.

## Reproduction

From the TDOC branch after `source configs/environment_fixed.sh`:

```bash
TMPDIR=/tmp PYTHONDONTWRITEBYTECODE=1 "$PYTHON" -B -m pytest -q -p no:cacheprovider tests/test_r5_05_command_correlation.py
TMPDIR=/tmp PYTHONDONTWRITEBYTECODE=1 "$PYTHON" -B scripts/audit_r5_05_command_correlation.py --output-dir reports/online/R5_05_20261030_command_correlation_v6/native_new_run
```

The output of the audit must be a fresh branch. The script only uses and collects its own private processes and ports. The QApplication and the full GUI window do not run; the actual handlers produce and the actual helper send it run. The existing preset is `AHRS_EKF_TYPE=10`; so this test does not prove the independent estimator or GNSS-denied flight.
