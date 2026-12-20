# TDOC Offline Training Time Contract

## Purpose and scope

This time contract document defines the `L2 → L3 → L4 → L5 → TDOC → L2` offline training path. The owner of measurement, gate application, and evidence record is `TDOC/RuntimeScheduler`. Layer6 and Layer7 are not called in the offline path; so their deadline is "not applicable" in this case, not automatically successful.

## Two Types of Time

1. **simulation logic time:** The `reference_time_s` value is preceded by the base cadence of `fast_dt_s=1.0` seconds. The meso and slow boundaries are made to each 3 fast-step and each 2 meso window, respectively. This is the time for data arrangement, snapshot, and aggregation and should not be confused with the CPU run duration.
2. **Uniform wall time:** TDOC measures the duration of each invocation by the monotonic clock. These deadlines are late to discover hang, regression, and output; offline training does not require one-second real-time.

## Budgets

| Stage | Valid entry | Valid outlet | Deadline Wall |
|---|---|---|---:|
| Layer2 | previous request and feedback | Three TwinPacket | 5 seconds |
| Layer3 | Three packets and metadata | Atomic snapshot | 5 seconds |
| Layer4 | Atomic snapshot | Envelope Candidates and Evidence FF | 2 seconds |
| Layer5 | Envelope Layer4 and Snapshot | Decision, FINAL gates and experience event | 5 seconds |
| Return of Layer2 | Valid Layer5 feedback | `control_effect_applied=true` | 5 seconds |
| The entire loop until feedback closes. | Output L2 prime to confirm return L2 | loop closure | 50 seconds |

Layer6 and Layer7 budgets for online execution are 15 and 5 seconds, respectively, but `OFFLINE_SE` must be explicitly registered `NOT_IN_OFFLINE_PATH`.

## Gate and Fail-closed Rules

- Each deadline must be positive and bound number; `null` is not considered a valid contract.
- Elapsed is measured with `time.perf_counter()`.
- If the invocation returns after the deadline, its output is **late and unusable**: `ok=false`, `DEADLINE_EXCEEDED` status and downstream stops/HELD.
- Passing the entire loop time of 50 seconds stops the returned feedback and does not declare the cycle successful.
- `FINAL=false`, fallback, `experience.recorded=false`, or `control_effect_applied=false` are not control/learning successes; they are just fail-closed behavior or HOLD evidence.
- The success of persistence is independent of the success of the control. In OFFLINE, the episode must be accepted prior to the decision being selected and each teachable cycle must record the durable event in KStore.
- Full Layer4 candidate archive is performed in `Layer4Adapter.close()` and is not an invocation critical path; certificates with authority are still stable at the same time with `fsync+readback`.

## Evidence of each cycle.

TDOC must register these fields for each invocation: `elapsed_s`, `deadline_s`, `deadline_ok` and `clock=monotonic`. For the entire loop, `offline_timing_contract` includes deadline, elapsed, result and cause of violation. Zero exit code without loop closure, valid deadlines and verifiable persistence is not a sign of training success.

## Full implementation acceptance criteria

Offline execution is acceptable only when all expected cycles are in a valid chronological order, no late outputs have been consumed, controllable loops have actually returned to Layer2, episode without critical loss is finalized, and manifest/SETD is persisted with verifiable record count and hash.
