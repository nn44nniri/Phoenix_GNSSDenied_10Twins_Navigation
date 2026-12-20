# TDDT Layer-6 — `layer6_v20261007_0937`

The Python implementation package is the 6 layer with the definition of **Stateful Temporal Digital-Pilot Translation & Execution Gateway**.

## Main Runway

```text
Layer-5 D_exec
  -> validation (time / pilot-domain / safety / direct_pwm=false)
  -> DigitalPilotExecutor (latch + rate adaptation)
  -> localhost UDP Virtual Pilot (127.0.0.1:14660)
  -> Phoenix Layer-6 GUI (visual stick/throttle/mode/action changes)
  -> The same MAVLink link Button Connect MAVLink
  -> ArduPilot SITL -> JSBSim
```

The GUI deliberately remains the original MAVLink executable; Digital Pilot does not bypass it. When the virtual input is valid, the L5 input is displayed on the GUI stick/throttle, and the same state is sent in the ~30 Hz cycle with `MANUAL_CONTROL`. If the virtual packet expires, the GUI releases it fail-neutral, and the manual control is re-usable.

## FlightStack launcher integrated

All `run_flightstack_3term_rev1.sh` executable logic has been ported to `src/run_flightstack.py`:

```bash
python3 src/run_flightstack.py start
# or explicitly:
python3 src/run_flightstack.py start --flightstack-dir ./FlightStack
python3 src/run_flightstack.py status
python3 src/run_flightstack.py restart
python3 src/run_flightstack.py stop
```

The three terminals run in sequence:
1. ArduPilot + JSBSim (`sim_vehicle.py`, PhoenixBoulder, `14551/14552`)
2. Environment Adapter (`phoenix-env prepare` then `phoenix-env runtime` on `14551`)
3. Self-Layer-6 GUI on `14552`

### Function `restart()`

In Python, it can also be called directly:

```python
from run_flightstack import restart
restart()
```

`restart()` first closes the registered process-groups with `SIGINT` (Ctrl+C), then runs conservatively for known dependencies of ArduPilot cleanup and reopens all three terminals/GUI with the saved settings.

## Layer-5 intake endpoint

Terminal 3 also runs the `layer6.service` service on `udp://127.0.0.1:14661`. Each datagram is a JSON matching `D_exec`, and the ACK JSON response returns to the sender. Example:

```bash
python3 src/tools/send_layer5_example.py --mode QHOVER
```


## Demo end: restart or stop

There are two lifecycle options as **mutually exclusive** in Demo:

```bash
python3 src/demo_layer6.py --seed 42 --restart-at-end --terminal gnome-terminal
```

Or to completely close dependent components with the same semantics as Ctrl+C/SIGINT, without re-opening:

```bash
python3 src/demo_layer6.py --seed 42 --stop-at-end
```

`--restart-at-end` and `--stop-at-end` cannot be used at the same time. Both run only after successful sequence ends.

## Official API for external AI/TDDT

To connect an AI, TDDT, or external Python program, `demo_layer6.py` as an API is not recommended; Demo includes mission sequence, randomization, landing/disarm verification, and lifecycle management. The stable API of this version is `layer6.client.Layer6Client` and connects to the official intake endpoint, `udp://127.0.0.1:14661`. The run path still does not bypass the GUI:

```text
AI / TDDT Python
  -> Layer6Client
  -> layer6.service :14661
  -> DigitalPilotExecutor
  -> Virtual Pilot
  -> GUI
  -> MAVLink
  -> ArduPilot
```

Example of use:

```python
from layer6 import Layer6Client

with Layer6Client() as l6:
    ack = l6.submit_command(
        [0.10, -0.05, 0.55, 0.00],
        mode="QHOVER",
        safety={"psf": True, "rta": True},
        confidence=0.96,
        provenance={"source": "TDDT-L5"},
    )
    print(ack.transaction_id)
```

`l6.submit(D_exec)` can also be directly invoked for the existing canonical package. `Layer6Client` does not intentionally falsify PSF/RTA-related evidence; upstream must send its actual safety evidence.

## Connect MAVLink

Manual connection is still possible with the **Connect MAVLink** button in the GUI. In addition, the Python Demo requests connection from the same GUI; the GUI remains MAVLink executable and Demo never bypasses ArduPilot. The default endpoint is `udpin:0.0.0.0:14552`. Demo must receive the back GUI status and verify the true ArduPilot heartbeat before the sequence starts.

## Random but sequential demo

After running the stack (no need to manually press Connect; Demo will ask the GUI itself for Connect if needed):

```bash
python3 src/demo_layer6.py --seed 42
```

The order of steps is fixed and secured: Ground -> QHOVER -> ARM -> VTOL takeoff -> hover -> translation -> FBWA -> cruise -> approach -> back-transition -> QHOVER -> landing -> throttle zero -> DISARM. Only continuous commands jitter in limited domains.

To make the show faster:

```bash
python3 src/demo_layer6.py --seed 42 --time-scale 0.2
```

### Landing and DISARM Verified

Version of version 1205 Before the DISARM Just to say `THROTTLE_ZERO` It does not suffice. GUI from MAVLink The situation `EXTENDED_SYS_STATE.landed_state`, `VFR_HUD.groundspeed/climb` and `GLOBAL_POSITION_INT.relative_alt` and collect it and Demo He will return. Demo First of all `ON_GROUND` or fallback conservatively waits near the ground and then DISARM the ordinary with retry It sends limited and `armed=False` the Verification. Force-disarm Not used automatically.

Related options:

```bash
python3 src/demo_layer6.py --seed 42 --landing-timeout 20 --disarm-retries 3
```

## L5 contract

`u_cmd=[aileron,elevator,throttle,rudder]` with `[-1,1],[-1,1],[0,1],[-1,1]` domains. `direct_pwm=true` is rejected. `tau_apply/tau_deadline` and PSF/RTA are revalidated if present.

## Output of L7

`layer6/feedback.py` provides the canonical model for `x_obs`, `y_real`, `u_cmd_pilot`, `u_applied_pilot`, execution health, timing and provenance. In this integration version, the full acquisition of telemetry must be fed from the actual MAVLink stack messages; the estimated state of the actuator is not marked as measured truth.

## Installation of GUI/Dependencies

The original FlightStack is prepared according to `scripts/install_flightstack_rev1.sh`. It carries its own GUI package; therefore Terminal 3 no longer uses `FlightStack/phoenix_controller`.

```bash
python3 -m pip install -r requirements.txt
```

## Testing

```bash
pytest -q
python3 -m compileall -q src
```

## Safety tips

- ARM is not mandatory; pre-arm checks ArduPilot have been retained.
- The raw PWM/motor/elevon command from L5 is not accepted.
- QLOITER is only suitable with a valid position estimate.
- Demo is for SITL/JSBSim and envelope is not considered true flight.

## Runtime diagnostics for terminal-launch failures

`src/run_flightstack.py` now supports explicit diagnostics without changing the Layer-6 execution architecture.

Normal launch:

```bash
python3 src/run_flightstack.py start
```

Verbose launch diagnostics:

```bash
python3 src/run_flightstack.py start --verbose
```

Full debug output, including the exact terminal-emulator command lines:

```bash
python3 src/run_flightstack.py start --debug
```

To force a specific terminal emulator:

```bash
python3 src/run_flightstack.py start --debug --terminal gnome-terminal
```

The launcher records every run under:

```text
runtime/logs/run_flightstack_YYYYMMDD_HHMMSS.log
```

The diagnostics include the selected terminal executable, `DISPLAY`, `WAYLAND_DISPLAY`, `DBUS_SESSION_BUS_ADDRESS`, desktop/session variables, launch PID, startup check, return code, stdout/stderr from a terminal client that exits immediately, and the exact command in `--debug` mode. `status --verbose` also reports the detected terminal candidates and graphical-session state.

If no terminal window appears, the recommended first command is:

```bash
python3 src/run_flightstack.py start --debug --terminal gnome-terminal
```

and then inspect the log path printed by the launcher.

### GNOME/X11 terminal launch compatibility

On desktop sessions where `gnome-terminal` immediately returns status 0 after handing the request to its terminal server, Layer-6 does not use `--wait`. It uses the same launch form as the proven shell launcher and verifies each new terminal using `runtime/pids/terminalN.pid`. For diagnostics:

```bash
python3 src/run_flightstack.py start --debug --terminal gnome-terminal
```

A successful launch reports `terminal child handshake received` for Terminal 1, 2, and 3.


## v20261006_1033: src layout and direct Python demo

All Python source files in this Layer-6 package are now located under `src/`.
The runtime shell helpers/configuration remain in `scripts/` and `gui/`, but they invoke Python from `src/`.

Primary launcher:

```bash
python3 src/run_flightstack.py start --debug --terminal gnome-terminal
```

Direct Python demo (no `.sh` wrapper is required):

```bash
python3 src/demo_layer6.py --seed 42
```

Fast demo:

```bash
python3 src/demo_layer6.py --seed 42 --time-scale 0.2
```

To request a full Layer-6 restart after the successful demo sequence:

```bash
python3 src/demo_layer6.py --seed 42 --restart-at-end --terminal gnome-terminal
```

`--restart-at-end` calls the same Python `restart()` lifecycle function used by
`src/run_flightstack.py`; it sends SIGINT/Ctrl+C semantics to the dependent
ArduPilot/JSBSim/MAVProxy/environment/GUI/service processes and relaunches the stack.


## v20261006_1144: verified Demo execution path

In this version, Demo no longer deduces success from just the GUI panel movement. Virtual Pilot channel is dual-sided:

```text
demo_layer6.py
  -> GUI Virtual Pilot UDP 127.0.0.1:14660
  -> GUI requests/owns MAVLink connection
  -> ArduPilot SITL
  -> HEARTBEAT / armed / mode evidence
  -> GUI status reply
  -> demo verification gate
```

Demo at the start reads `mavlink_connected` from the GUI. If false, it sends `connect_mavlink` message to the GUI and waits until heartbeat. Then the QHOVER/FBWA and ARM/DISARM changes are verified only if the actual ArduPilot state is observed. If ARM is rejected by pre-arm checks, Demo stops and prints the last status. `COMMAND_ACK` and `STATUSTEXT` are also printed in GUI-related terminal.

Recommended implementation:

```bash
python3 src/demo_layer6.py --seed 42 --restart-at-end --terminal gnome-terminal
```

To increase waiting times on the slower system:

```bash
python3 src/demo_layer6.py --seed 42 --connect-timeout 20 --verify-timeout 15
```

## Update 2026-10-07 — unified Client/Demo lifecycle

`src/demo_layer6.py` is now only a compatibility entry point. Its complete
implementation lives in `src/layer6/client.py`, so Demo, AI and TDDT callers use
one canonical path: `Layer6Client -> Layer-6 intake -> DigitalPilotExecutor ->
Virtual Pilot -> GUI -> MAVLink -> ArduPilot`.

All previous demo switches are retained and a new `--start-if-needed` switch is
available:

```bash
python3 src/demo_layer6.py --start-if-needed --seed 42
```

It can be combined with the existing lifecycle action:

```bash
python3 src/demo_layer6.py \
  --start-if-needed \
  --restart-at-end \
  --terminal gnome-terminal
```

The same capability exists in the library API:

```python
from layer6 import Layer6Client

with Layer6Client(start_if_needed=True, terminal="gnome-terminal") as l6:
    l6.ensure_mavlink()
    l6.submit_command([0.0, 0.0, 0.5, 0.0], mode="QHOVER")
```

and in the direct client CLI:

```bash
python3 src/layer6/client.py \
  --start-if-needed \
  --terminal gnome-terminal \
  --mode QHOVER \
  --u 0 0 0.5 0
```

### Restart/stop terminal ownership

The launcher now writes a stop marker before SIGINT. The three owned terminal
shells check this marker after their primary process returns and exit instead of
entering the diagnostic `exec bash` tail. For legacy/stuck shells, `stop()` then
escalates only the recorded terminal process groups through HUP, TERM and, as a
last resort, KILL. This prevents restart from leaving the old three windows open
while new windows are launched.

## TDDT L5 → L6 → L7 interface demo

A second, independent Python demo validates the interface contract rather than a flight mission:

```bash
python3 src/demo_tddt_l5_l7.py \
  --start-if-needed \
  --layer5-file config/layer5_decision_example.json \
  --layer7-output runtime/layer7_input_demo.json \
  --terminal gnome-terminal
```

To receive one Layer-5 packet over UDP:

```bash
python3 src/demo_tddt_l5_l7.py \
  --start-if-needed \
  --layer5-listen 127.0.0.1:14662 \
  --layer7-output runtime/layer7_input_demo.json \
  --terminal gnome-terminal
```

Optionally forward the generated `Layer7Input` to a Layer-7 UDP endpoint:

```bash
python3 src/demo_tddt_l5_l7.py \
  --layer5-file config/layer5_decision_example.json \
  --layer7-endpoint 127.0.0.1:14671
```

See `docs/LAYER6_FORMALISM_COMPLIANCE_v1.md` for the formalism-to-code mapping.

## Dynamic TDDT L5 -> L6 -> L7 demo (v20261007_1032)

`src/demo_tddt_l5_l7.py` now defaults to a **dynamic full-flight Layer-5 producer**.  It uses the Layer-5 JSON supplied by `--layer5-file` as a contract/template, generates a fresh `D_exec` for every flight phase (Ground, ARM, VTOL takeoff, Hover, Transition, Cruise, Approach, Landing, DISARM), submits each transaction through `Layer6Client`, waits for ArduPilot execution verification, and only then reconstructs and emits the corresponding canonical `Layer7Input`.

Typical run:

```bash
python3 src/demo_tddt_l5_l7.py \
  --start-if-needed \
  --layer5-file config/layer5_decision_example.json \
  --layer7-output runtime/layer7_input_demo.json \
  --layer7-trace runtime/layer7_input_demo.jsonl \
  --terminal gnome-terminal
```

- `runtime/layer7_input_demo.json` is the **latest** phase output and is overwritten after each phase.
- `runtime/layer7_input_demo.jsonl` contains **one Layer7Input per Layer-5 decision** for the complete dynamic mission.
- `--layer7-endpoint HOST:PORT` sends every phase output to Layer-7 over UDP.
- `--single-decision` restores the older one-packet contract-test behavior.
- The same ARM/mode/landing/DISARM verification semantics used by `demo_layer6.py` are applied here.
