# PT_LIB external-intelligence integration used by TDOC v20260905_1555

This note is derived from the supplied `pt_lib_doc_v1/HOW_USAGE.md` and preserves the PT_LIB ownership model.

## Runtime ownership

- PT_LIB owns ArduPilot/JSBSim lifecycle, MAVLink I/O, readiness, truth separation, logging and the physical pilot-domain write boundary.
- TDOC/Layer5 owns the external intelligence/decision path.
- Only one navigation/control owner is allowed. TDOC must not run PT_LIB `navstart`, `navigate`, `controlstart` or `AUTOPILOT_DEMO` concurrently with the Layer5 external controller.

## Per-cycle external controller path

```text
PT_LIB persistent session
  -> io_snapshot_session()
  -> TDOC Layers 2/3/4
  -> Layer5 ERA-qLPV-MPC decision
  -> FINAL/governance gate
  -> persistent_controls_step_session(...) / Layer5 PT_LIB adapter safe write
  -> SERVO_OUTPUT_RAW feedback
  -> Layer7 evidence/adaptation path
```

A Layer5 `HOLD` or missing `FINAL` remains non-actuating. TDOC never manufactures a pilot command merely to create motion or progress.

## Phoenix actuator mapping

The supplied PT_LIB documentation maps the current Phoenix profile as:

| Physical actuator | MAVLink/ArduPilot output |
|---|---|
| left elevon | SERVO1 |
| right elevon | SERVO2 |
| left motor | SERVO3 |
| right motor | SERVO4 |

`SERVO_OUTPUT_RAW` is treated as actuator **feedback**. The current supplied PT_LIB documentation does not define a direct elevon-angle sensor or direct rotor-RPM sensor. Consequently TDOC reports:

- PWM feedback as observed telemetry;
- elevon angle as `estimated_angle_*` derived from PWM plus the Layer5 Phoenix angle limit;
- motor speed as `estimated_speed_*` derived from PWM/throttle plus the Layer5 Phoenix speed limit;
- `angle_measured=false` and `speed_measured=false` unless future direct sensors provide those quantities.

This prevents an inferred value from being mislabeled as a measurement.

## Vehicle state used in every online decision record

`ATTITUDE` provides roll/pitch/yaw and body rates. `VFR_HUD`/the PT_LIB airspeed group provides airspeed, groundspeed, climb and heading. Position/velocity groups provide geographic motion evidence. `SERVO_OUTPUT_RAW` provides four physical actuator PWM outputs.

The decision vehicle-state record is attached *after* Layer6 returns live execution evidence. It is post-decision evidence and does not alter or override the external Layer5 decision.

## Progress semantics

Online `progress` and `Delta goal` are computed only from live geographic position versus the authoritative destination. If position is stationary, both values remain zero. The terminal/report additionally exposes `motion_state`, Layer5 mode/reason and Layer6 actuation so that zero progress is distinguishable from a broken distance calculation.
