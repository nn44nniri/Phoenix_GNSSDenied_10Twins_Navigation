# R6.05 — Integrated Native FlightStack and lifecycle implementation

Reference: Roadmap v7 with Drive ID `1XxISW3PqgjUiXiCxaAJ2Q9uDzecdDHPa`; SHA256 `d772d7fcf4e01a4318b8da43f0309fbce416d41ee1ef2ede870eeadb2308a7a2`.

## True Path and Ownership

The TDOCOrchestrator path → Layer6OnlineAdapter → Layer6Client → run_flightstack → layer6.native_session, opens three real terminals and Phoenix GUI with real QApplication:

1. ArduPilot binary available with `jsbsim:phoenix_v3`, native JSBSim and real MAVProxy;
2. Environment Adapter with accepted binding and true readback of six wind parameters;
3. Intake Service and canonical GUI from `src/gui/phoenix_f310_gui.py`.

The executable backend is not PT_LIB or FMU. The GUI uses MAVProxy arranged TCP over 14552 and the Environment Adapter over UDP 14551. The 14661 service port and the IPC GUI are 14660; the FCU is TCP over 5760.

Each `native_session_id` session has random, private `layer6/runtime/sessions/<id>/` path, exact binding, eeprom, executable model/reset files, log and independent stop result. Binaries and original XML are read; dynamic Reset is written only in private copy. Accepted data and model source are not overwritten.

The ownership is recorded before the process is created; the local mutex prevents the startup at the same time. stop targets only the processes of the same UID with the exact session UUID and checks the PID/start_ticks before the re-signal. There is no global `pkill` or clearing the process axis names. The occupied port causes startup rejection; TIME_WAIT is not confused with the live listener.

`Layer6Client.native_session_status()` gives roles, PID/birth, UUID, process_ready, and owned_by_client. This data is local and not flight release. Stop/restart from Client is allowed only for the session created by the same client. Close client only closes its socket; adapter does not send cancel(None) without active transaction. Cleanup of owner session is attempted even in case of cancel error; failure of cleanup, handle retains ownership for retry.

## Contract boot, command and GUI

In managed session, submit and cancel are connected to the UUID of the same boot. The service rejects the old/absent boot message before the admission and before the journal. The state/action/cancel/release of the Virtual Pilot path also carries the boot ID; the GUI does not execute the boot message anymore. Bridge connects the packet to the state boot before the command; Client packet with the old boot does not auto-retag. After restart, cache the old intake IDs and cancel operations are erased; the session and telemetry UUID are fresh.

Manual ARM/mode input in this mode does not bypass TDOC authority. TTL, deadline, replay fence, and real ACK condition R6.01–R6.04 accept probes are only external neutral command in disarmed mode; MPC or FINAL dummy is not made.

Full environment validation runs for each requested status in separate QThread; result is not cached. Telemetry data in thread GUI is freshly projected after validation ends. Validation queue is limited to a work in progress; busy is explicit. Full status in segment enabled has the same explicit error as R6.03. UI and watchdog do not stop during hashing; TTL and freshness have not increased. Full binding control remains in TDOC when ingested.

GUI, Qt/pygame native interpreter and GIS/science dependencies of the integrated environment consume ABI CPython from its explicit bundle paths; user-site is disabled. No downloads or pip changes of the active environment are required for this alignment. SETUP dependencies must be installed earlier in `.venv` and venv native.

## Environment and Readiness

reuse consumes exactly live binding; active session UUID/forcing is not replaced with new prepare. Version/hash/input or configuration changes continue to be rejected. Bootstrap and clock come from accepted datum/origin and epoch; unspecified UTC timezone is not assumed and hidden rebase is not present.

The wind readback is divided into two batch phases: all SETs and receive echo all six parameters, then drain and GET independent all six parameters. The source, name, value and timestamp of each response are controlled. Spending SET echo is not enough; parameter transaction remains nonatomic and witnessing horizontal parameter, not instantaneous measurement of all atmospheres. Installation overlay and hash manifest also keep the same correction.

The continuity of three new telemetry instances is separated from current forcing readiness: Unfinished wind write never releases startup, but also does not erase valid telemetry history. Final acceptance requires valid current ingress, valid forcing, channel health, and the presence of six real roles of the same session. Overall timeout, freshness ceiling, and current gates have not been reduced.

preview separates the witness archives in reports/logs from the installed binaries; if the active path configured to be inside these folders, it will still be checked. FMU/TIF/archive in code/runtime or root enabled is still a violation. This modification does not allow replacing the backend with a fixture.

The canonical command opens the transport before the control readiness judgment. The absence of a valid provider or nominal control, even if the prior is healthy, will deny the control before the cycle/ARM; the readiness of the connection is not a flight authorization.

```bash
cd TDOC_v20260911_2052
source configs/environment_fixed.sh
python -m tddt_tdoc.cli \
  --config configs/tdoc.yaml \
  nav-online \
  --reuse-existing-offline-knowledge \
  --online-episodes 1 \
  --online-max-cycles-per-episode-auto
```

In the current situation, rejecting `native_pilot_controller_prediction_unavailable` after the actual startup is the correct result of the control gate. The absence of the provider should not hide the communication startup or lead to ARM.

## Scope of Acceptance and Durability

The R6.05 accepts live transport/lifecycle and non-flying contracts. In the R6.04 re-acceptance based on v7, the cause of the hull rate error in the Euler float32 transmission was corrected and the previous criteria were accepted in each 9 DISARMED ground window; the current status found is recorded in `findings/R604_PHYSICAL_01_STATUS.json`. The initial acceptance of this document still has the same historical evidence. Airborne HOLD, first valid MPC decision, closed-loop mission and GNSS-denied do not result from ground reception. R7 provider, R8 accept decision/feedback execution and R9 mission.

Modifications to source and overlay have been recorded hash. TDOC/Layer6/Layer3/Environment wheels are built and tested in private copy; overlay twice and reset are checked in private copy only. FMU or original binary is not restored and no refresh/training/cleanup KStore is performed. The necessary derivative artifact, binding and environment preparation is each session and is re-built with current identity. Full installer acceptance R9.05 remains separate.

Evidence: `reports/online/R6_05_20261031_native_lifecycle_v7/`, contains images of just the same session windows, source patch, process/session metadata, probes, canonical CLI and build/protect results.
