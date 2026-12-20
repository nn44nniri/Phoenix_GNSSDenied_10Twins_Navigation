# TDOC compatibility with new Layer6 — 2026-10-08

Active Executive Path:

```text
TDOC → Layer6Client.submit(D_exec)
     → Layer6 intake / validation / command latch
     → GUI → MAVLink → ArduPilot SITL → JSBSim
     → GUI telemetry → ExecutionEvidence → TDOC → Layer7
```

Seven Layer Architecture, Ownership of Orchestration in TDOC, Final Layer5, Contract
Offline `Layer5 → TDOC → Layer2` and MAVLink ownership have been retained in the GUI.

## Adjustments and Preparation

- `configs/environment.sh` just introduced `TDDT_LAYER6_ROOT` for backend run
  and removes the old variables `TDDT_PTLIB_ROOT` and `EXT_FMU_SIM_ROOT` from the shell
  Clears so that previous run settings don't leak to this run.
- `configs/tdoc.yaml` refers to `layer6_v20261007_1032`. The API version corresponds to
  The actual value of `pyproject.toml` is `2026.10.7.0937`; folder name and version
  Metadata is not necessarily the same.
- `scripts/prepare_all.py` other builder two FMU executables, PT_LIB preparation,
  sync does not have the PT_LIB resources or cleanup build that backend.
- The following command has the same interface:

```bash
source configs/environment.sh
tddt-tdoc --config configs/tdoc.yaml reset \
  --refresh-external \
  --build-fmus \
  --build-fmus-refresh
```

Only `MESA_NAV.fmu`, `WingMPET.fmu` and `MicroMetTwin.fmu` are built.
After the success of both build twins and climate, only the `build/` have the same two packages.
Final FMUs are retained. Preparation, source and assets of FlightStack
Checks inside Layer6; does not install, rebuild or run native ArduPilot/JSBSim.

Still should not run reset/refresh after accepting the offline handoff.

## Border Enforcement Online

`src/tddt_tdoc/adapters/layer6.py` is now connected to the public Layer6 API;
It does not import `PTLibJSBSimAdapter` or `tddt_layer6.Layer6Contract`.

- preflight only checks package, version, import origin and API; READY
  Stage does not mean flight readiness.
- Start session only checks stack/connect/readiness and ARM or flight mode
  does not generate. mode and action must arrive from Layer5 valid `execution_intent`.
- `start_if_needed: false` is the default; for manual check, stack with lifecycle
  General Layer6 and set up according to its own guide.
  It explicitly enabled this option.
- Fresh, FINAL, Layer5 current control readiness, Timing, Command domain, PSF/RTA,
  Direct PWM inhibition and adaptation of the aliases are controlled before submission.
- ACK alone is not EXECUTED. Transaction ID applied in the GUI, send
  MAVLink and the new ATTITUDE/SERVO_OUTPUT_RAW telemetry are required after sending.
  The requested mode/ARM/DISARM must also be verified in status.
  The meaning is not direct measure of the actuator or proof of completion of the mission.
- The timeout or feedback error does not cause automatic replay of the command.
- The latch execution rate is independent of the TDOC decision and of
  `layers.layer6.online.execution_rate_hz` moves to service; deadline
  The Layer5 command is not renewed.
- GUI only metadata command ID/time, freshness, NED speed and clock observed
  Added MAVLink. Manual/Digital Pilot route remains subscribed.
- Layer7 feedback convention uses the pilot-domain applied. state residual
  Only with corresponding prediction and consistent temporal segment is made. No wind,
  Sensor Truth or Commissioning Evidence is not fabricated.
- provenance is connected to the source running Layer6 and the other hash will remove the two deleted FMUs
  Some old report field names with the word `ptlib` for
  Consistency of report readers have remained; these names are not executive affiliations.

## Items to be verified in manual review

This patch does not issue full mission guidance permissions.
Flight not executed. old commissioning certificate PT_LIB/FMI for new backend
is rejected; old auto-commissioning is disabled and API commissioning in this
adapter goes to NOT_READY without generating a certificate. until Layer5 has control jurisdiction
Not valid, the control path remains fail-closed.

The current Layer6 API is the direct equivalent of FMI for set initial geospatial state, forcing
binding, enable GNSS-denied, held-physics commissioning and servo/ESC identification
does not provide. these capabilities have not been inferred from successful GUI connection. replace and
Confirm them, mission origin, active climate/forcing, and generate mode/ARM intents
Layer5 must be completed separately before accepting online guidance.

In the current launcher Layer6, environment adapter still has constant sample time
`2025-05-20T12:00:00Z`; this patch does not convert it to TDOC offline forcing
And the forcing match needs to be checked later.

## Validation done

- 47 Selected TDOC Testing: native migration, preparation, reset, maintaining the final FMU,
  failure to submit in HOLD, invalid command rejection, ACK rejection without telemetry closed,
  7 layer trigger and handoff contract.
- 49 Tests Existing Layer6/GUI Successful; Localhost UDP Tests Outside Sandbox Limited
  These tests did not launch FlightStack or flight.
- shell syntax, Python syntax, CLI help and real preflight package/API Layer6
  Successful, without reset, download, build, train or run flights.

Historical TDOC tests that intentionally construct PT_LIB/FMI fixtures, acceptance criteria
The backend are not new and the full suite historically has not been implemented in this change.
