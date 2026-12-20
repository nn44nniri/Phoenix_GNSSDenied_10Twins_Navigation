# R5.02 — General and bounded history Layer6

The new `Layer6Client.telemetry_history()` public interface reads the actual history of channels received in R5.01 from the `Client → VirtualPilotClient → GUI → TelemetryReceiver` path. This path is read-only; intake does not call the 5 layer, service execution or lifecycle. `gui_status` and the `include_imu_samples` option are not changed in this microstep; their completion is R5.04.

```python
from layer6.client import Layer6Client

with Layer6Client(start_if_needed=False) as client:
    page = client.telemetry_history(limit=16)
    if page is None:
        raise RuntimeError("history timeout")
    if not page["ok"]:
        raise RuntimeError(page["reason"])
    if page["retention_gap"]:
        print("history incomplete:", page["lost_unfiltered_samples"])
    session = page["session_id"]
    through = page["through_seq"]
    while True:
        # Consume actual samples here. Do not replace unavailable fields.
        for sample in page["samples"]:
            print(sample["history_sequence"], sample["type"], sample["source_time"])
        if not page["has_more"]:
            cursor = page["next_after_seq"]
            break
        page = client.telemetry_history(
            session_id=session, after_seq=page["next_after_seq"],
            through_seq=through, limit=16,
        )
        if page is None or not page["ok"] or page["retention_gap"]:
            raise RuntimeError("history page unavailable or incomplete")
    # Later polling: omit through_seq to observe newly received samples.
    newer = client.telemetry_history(session_id=session, after_seq=cursor)
```

API signature:

```python
telemetry_history(
    *, after_seq=0, limit=16, channels=None,
    session_id=None, through_seq=None, timeout=0.8,
)
```

`channels` This is a list of message names: SCALED_IMU/2/3, RAW_IMU, HIGHRES_IMU, ATTITUDE_QUATERNION, SYS_STATUS, EKF_STATUS_REPORT, SERVO_OUTPUT_RAW and ACTUATOR_OUTPUT_STATUS. Like, for example `channels=["SCALED_IMU", "ATTITUDE_QUATERNION"]`. filter Should stay consistent across all pages of a read; for filterDifferent people cursor Keep it independent.

| Field of Response | Contract |
|---|---|
| schema / type | `Layer6-telemetry-history-v1` / `telemetry_history` |
| ok / reason | success of the read request or explicit cause of error; equivalent to readiness is not directed |
| session_id | New ID of each successful connection; previous session cursor with `session_changed` is rejected |
| samples | Real samples in the order of receipt; no repetition caused by polling or alternative sample construction |
| capacity / retained_count | General Capacity and Number of Raw Samples Remaining |
| total_received / evicted_total | Number of raw samples accepted from FCU this same session and number removed from the beginning of buffer |
| oldest_sequence / latest_sequence | Limit available at the moment of response; null for empty buffer |
| after_seq / through_seq | Read interval: `after_seq < sequence <= through_seq`; cutoff is fixed for pagination |
| next_after_seq / has_more | cursor continues and exists on the next page; after the interval ends, the cursor proceeds to through_seq, even with the empty filter |
| retention_gap / lost_unfiltered_samples | Actual deletion of requested interval samples due to buffer restriction; count before filter is |
| max_response_bytes / truncated_by_bytes | Total datagram ceiling and the cause of page shortening due to volume budget |

The default public history capacity of 4096 is the instance. The `mavlink.telemetry_history_capacity` option in the connection config can determine it between 1 and 4096; the read query does not change the capacity. The internal table of the latest and the last instance of each channel also hold a maximum of ten known channels. The old buffer displays the GUI independent, and the old `telemetry_buffer_samples` status does not state the general history capacity.

The limit of each 1 page to 64 instance, the default 16, and the total response volume is maximum 48000 compressed JSON bytes. If the requested instances do not fit this budget, the page becomes shorter and has_more=true. An over-budget instance has an explicit error; the payload is not truncate raw.

Each instance has these fields in addition to the raw contract of R5.01:

- `history_sequence`: Ordinal number in the entire raw channels of the same session; order is the reception, not the source time sorting.
- `wire_sequence`: The actual MAVLink number on the wire; unregistered and wrap messages are also affected, and the discrepancy alone is not proof of packet loss.
- `source_time` and `source_time_available`: Real-time message if any; receipt time or response time does not take over.
- `previous_channel_sequence`, `source_time_delta` and `source_time_relation`: Connect with the previous instance of the same channel, even outside the current page; forward, duplicate, reverse, first or unavailable.

SCALED_IMU and quaternion Time `time_boot_ms` in FCU_BOOT They have. Time `time_usec` Other messages to determine origin, unqualified It remains. SYS_STATUS and EKF_STATUS_REPORT source timestamp They do not; The amount of it explicitly null is. delta Only in the unit/The same channel is calculated. Big time interval is visible; Threshold Detection gap, stale or clock wrap and acceptance/Rejection of Guidance in R5.03/R5.06 It is completed. Repeated Time or Reverse Correction, Removed or not sorted. Invalid sample is also associated with cause and `valid=false` It is maintained.

For nonzero cursor or explicit through_seq, session_id is required. Switched session, cursor ahead of data, invalid limit/filter, and disconnection have explicit error. A fresh connection with empty buffer can have `ok=true, samples=[]` read response; this is not data reception or redirect permissions. `guidance_state_qualified=false` holds.

Absent data is not filled with truth/GPS, identity quaternion, requested command, or offline prior. SI/BODY_FRD, freshness, complete status, command execution correlation, and flight release are not verified in this step. Offline knowledge is still prior only, and the decision must be made from the current state and loop layers 2 to 7.

The new module bundles the wheel of the 6 layer, and the official GUI runs the same `src/gui`. Installing FlightStack does not overwrite the canonical source from the archival controller. This change does not require a reconstruction of the dataset, FMU or native binary. Reset/refresh or active retraining does not run. model_id is replaced by a source change, and the old certificate/handoff is not automatically re-verified.

To replicate tests from TDOC:

```bash
source configs/environment_fixed.sh
TMPDIR=/tmp PYTHONDONTWRITEBYTECODE=1 "$PYTHON" -B -m pytest -q -p no:cacheprovider \
  tests/test_r5_01_telemetry_receivers.py tests/test_r5_02_public_history.py \
  tests/test_r1_03_contract_audit.py
```

The native audit runs with a new output path under reports/online. It has private audit, SITL, and UDP, and calls the actual GUI handler without QApplication/window or control_tick. No pilot command is sent. A private reconnect is performed to check for session switching; this is not mission reset or plant enabled.

```bash
TMPDIR=/tmp PYTHONDONTWRITEBYTECODE=1 "$PYTHON" -B scripts/audit_r5_02_public_history.py \
  --output-dir reports/online/R5_02_native_history_repeat
```
