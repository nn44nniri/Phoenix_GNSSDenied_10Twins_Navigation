# Layer-6 Implementation Compliance Report with `Layer6_formalism.md`

The basis of this audit is the reference files in the same package that are identical to the user attachments:

- `docs/Layer6_formalism.md`
- `docs/Layer5_output_v1.md`
- `docs/Layer7_input_v1.md`

## Summing up

The current implementation covers the seven main operators of formalism as follows:

| The operator of formalism | Role | Implementation |
|---|---|---|
| `T6` | TDDT decision → Pilot command | `src/layer6/contracts.py`, `executor.py` |
| `V6` | execution validation | `src/layer6/validation.py` |
| `H6` | command latching / rate adaptation | `src/layer6/executor.py`, `service.py` |
| `M6` | Pilot command → MAVLink | `src/layer6/virtual_pilot.py` → GUI → `MavlinkLink` |
| `B6` | continuous telemetry buffering | bounded telemetry buffer in `src/gui/phoenix_f310_gui.py` |
| `R6` | telemetry → reconstructed current state | GUI status reconstruction + `src/layer6/feedback.py` |
| `E6` | current execution → Layer-7 evidence | `src/layer6/feedback.py`, `Layer6Client.build_layer7_input()` |

## 1. Layer-5 official input

`DecisionEnvelope.from_dict()` defines the pilot-domain four-dimensional vector by ordering:

```text
[aileron, elevator, throttle, rudder]
```

It also receives timing, constraints, safety, confidence, proof, version, mode, and discrete action. `direct_pwm` is still not authorized by validation.

## 2. Semantic translation of TDDT → Pilot

`PilotCommand` is the canonical representation of the pilot command, and the executor performs mode/action mapping to the vocabulary GUI/F310. The main mapping includes QHOVER, FBWA, QSTABILIZE, QLOITER, ARM, DISARM, THROTTLE_ZERO and NEUTRAL_ATTITUDE.

## 3. Validation of transaction execution

`validation.py` checks the pilot, deadline/apply-time range, constraints, prohibition of direct PWM, and safety flags available before the command is activated.

## 4. Separation of decision and execution rates

`service.py` latches the received decision and `DigitalPilotExecutor.tick()` sends it to the GUI with independent executable cadence. `execution_rate_hz` is also determinable in the controlled interval. Therefore, the decision rate is not assumed to be the same with execution rate.

## 5. GUI/F310 as Pilot Reference Language

The auto command passes through the same state/action pipeline GUI and does not bypass the GUI. The GUI uses the same MAVLink path for manual input and Digital Pilot. So the GUI representation and the actual flight controller command come from the same common path.

## 6. MAVLink execution

The GUI is the sole owner of the MAVLink implementation. `VirtualPilotClient` is just the internal Layer-6 IPC. `MANUAL_CONTROL` is sent in pilot-domain, and mode/ARM/DISARM are also implemented from the API of the same GUI.

## 7. Reverse path and time buffer

In the current version `MavlinkLink` keeps an `deque(maxlen=4096)` of asynchronous telemetry and the latest sample records each message type as well. This is the internal history of Layer-6 and is not delivered directly to Layer-7.

The restored key messages include:

- HEARTBEAT
- ATTITUDE
- VFR_HUD
- GLOBAL_POSITION_INT
- EXTENDED_SYS_STATE
- SYS_STATUS
- SERVO_OUTPUT_RAW
- COMMAND_ACK
- STATUSTEXT

## 8. Current State

GUI snapshot and `feedback.py` recreate current state including attitude, body rates, airspeed/groundspeed/vertical speed/heading, position, battery, mode, armed/landed state, quality/freshness summary, active command, and transaction correlation.

The raw buffer data is not sent to Layer-7; only the reconstructed current state is exported, in accordance with the `R6(Bk)=S_current` principle.

## 9. Output Layer-6 → Layer-7

`feedback.py` produces the `ExecutionEvidence` structure comprising:

```text
y_real
u_cmd / u_cmd_pilot
u_applied / u_applied_pilot
x_obs
d_real
actuator_observed
actuator_status
timestamp
provenance
version
correlation_ids
output_semantics
current_state
```

It is.

`u_cmd_pilot` and `u_applied_pilot` are maintained in the same domain to be dimensionally consistent executable residual. `SERVO_OUTPUT_RAW` is placed separately in `actuator_observed` and explicitly marked as flight-controller output telemetry, not direct physical measurement of the actuator.

## 10. Items that Layer-6 does not spoof

Layer-7 formalism has `PredictionEvidence` from Layer-4 and `NetworkSnapshot` from Layer-3. Layer-6 does not own the two. So the builder passes them through only if they are supplied and puts `null` in the independent demo; dummy data is not generated.

Also, the disturbance/wind in MAVLink’s current status is not provided directly; `d_real.wind` is characterized by unavailability metadata, rather than a fake value being made.

## 11. Independent Demo TDDT

`src/demo_tddt_l5_l7.py` is built for interface convention testing and is independent of `demo_layer6.py`:

```text
Layer-5 JSON/file or UDP
        ↓
Layer6Client.submit()
        ↓
Layer-6 service / GUI / MAVLink
        ↓
Current State reconstruction
        ↓
Layer6Client.build_layer7_input()
        ↓
Layer7Input JSON/file and optional UDP
```

This demo does not generate random flight missions and only tests the interface contract.

## 12. shell environment policy

No packet script allows write/edit to `~/.bashrc` or `~/.profile`. PATH/PYTHONPATH/venv paths are set only in live process. Third-party prerequisite also runs with temporary Isolated HOME to keep the user's actual shell profile intact.

## Result

With the revisions of this version, the Forward and Reverse paths defined in formalism are connected in practical form. The remaining constraints (such as direct wind or full estimateor uncertainty) are marked as unavailable/unknown, and no artificial data is created to fill the contract.
