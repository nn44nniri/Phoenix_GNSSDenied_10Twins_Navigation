# Layer 6 online-only orchestration supplement

## 1. Conceptual boundary

Layer 6 participates in the TDDT runtime **only for online training/execution**. It is not part of the offline training loop.

## 2. OFFLINE_SE

```text
Layer 4 -> TDOC -> Layer 5 -> TDOC -> Layer 2 -> ...
```

The valid Layer-5 actuator decision is converted by the TDOC Layer-5 adapter into a versioned `TDOC-L5-offline-training-feedback-v1` packet. TDOC re-invokes Layer 2. No Layer-6 readiness gate or Invoke event is permitted.

## 3. ONLINE_JSBSIM

```text
Layer 4 -> TDOC -> Layer 5 -> TDOC -> Layer 6
                                      |
                                      v
                         PT_LIB <-> ArduPilot <-> JSBSim
                                      |
                                      v
                                    TDOC -> Layer 7
```

`TDDT_PTLIB_ROOT` is the authoritative external PT_LIB root. Layer 6 reuses the Layer-5 `PTLibJSBSimAdapter` and emits versioned execution evidence for the installed external Layer 7, after which TDOC owns adaptation routing.

## 4. Invariants

- `OFFLINE_SE => Invoke(Layer6)=0`.
- `ONLINE_JSBSIM => Layer6` is required and PT_LIB must pass exact-root validation.
- Offline feedback source is `Layer5/OFFLINE_SE`, destination `Layer2`.
- Online execution evidence source is `Layer6/PT_LIB`, destination `Layer7`.
- TDOC remains the invocation owner in both modes.
- No external package is vendored into TDOC.

## Offline knowledge prerequisite for explicit online training

`ONLINE_JSBSIM` used as **training continuation** now requires the finalized external Layer-5 SETD package produced by the preceding `OFFLINE_SE` episode. TDOC invokes the official external `finalize_offline_episode()` API, verifies `load_setd()`, records the package identity in a TDOC handoff manifest, and at online entry verifies that Layer 5 loads the same package ID. A mismatch or missing SETD fails closed before Layer 6.

The execution route remains unchanged:

```text
Layer5(valid SETD-loaded decision)
 -> TDOC
 -> Layer6
 -> external PT_LIB <-> ArduPilot <-> JSBSim
 -> TDOC ExecutionEvidence
 -> Layer7
```

Layer 5 cannot perform persistent online KStore writes through this route; persistent learning/adaptation authority remains governed by Layer 7 and TDOC safe commit.

## 5. Continuous cycles versus mission episodes

`--online-cycles N` is only the maximum count of consecutive ONLINE_JSBSIM iterations in one invocation. It does not mean `N` origin-to-destination missions. Complete mission repetition is requested by `--online-episodes N` (alias `--online-missions N`) together with `--online-max-cycles-per-episode`. TDOC opens a fresh Layer6 session boundary per episode, verifies the first live PT_LIB geographic position against the authoritative origin, and terminates the episode only on destination/touchdown evidence or the safety cap.

## 6. Session continuity and bounded recovery

Normal cycles reuse the stateful external Layer5 `PTLibJSBSimAdapter`; therefore PT_LIB `prepare/connect` are not restarted by TDOC on every cycle. When `io_snapshot` contains explicit negative runtime evidence (`ready=false`, `DISCONNECTED`, `TIMEOUT`, etc.), TDOC closes the stale adapter and permits one configured PT_LIB-owned prepare/connect recovery. TDOC never calls Docker directly. A metadata-only `READY` snapshot with no sensor/truth/event evidence is rejected and is not recovered into a false success.

## 7. Strict online success and reporting

`contract_ok=true` requires verified offline SETD reuse, live `Layer6/PT_LIB` evidence on every requested cycle, Layer7 `OK` on every requested cycle, and—when episodic mode is used—successful origin verification and terminal destination/touchdown for every requested episode. `validation_only` fixtures are reported separately and never satisfy live online-training success. Online route visualization consumes all matching online transaction files and prefers Layer6/PT_LIB geographic evidence over a two-point origin/destination line.
