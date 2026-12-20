# R4.03 — native wind parameter application and readback

TDOC owns the immutable native binding. The bound Environment Adapter executes
MicroMet against that exact forcing/DEM and observed FCU boot time, then writes
and independently reads the supported ArduPilot wind parameters. It neither
changes the accepted dataset clock nor injects simulator truth into navigation.

Live application waits for FCU GLOBAL_POSITION_INT from the heartbeat source.
The binding origin is for preparation only; it is not a live-position fallback.
Position must be at most 0.25 s old when starting application, reserving the
remaining one-second freshness budget for parameter readback. Both source-time
and monotonic age are checked; missing/stale position cannot release readiness.

MicroMet uses eastward `wind_u_3dw` and northward `wind_v_3dw` in m/s. Horizontal
speed is `hypot(u,v)`; the true meteorological direction FROM is
`degrees(atan2(-u,-v)) % 360`. At zero speed direction is conventionally zero.

| Parameter | Source / policy |
| --- | --- |
| SIM_WIND_SPD | Current MicroMet horizontal speed, m/s |
| SIM_WIND_DIR | Current MicroMet direction FROM, true degrees |
| SIM_WIND_T | 1: no second altitude scaling after MicroMet |
| SIM_WIND_TURB | 0: no extra independently generated turbulence |
| SIM_WIND_TC | 0.1 s: pinned ArduPilot's minimum supported smoothing constant |
| SIM_WIND_DIR_Z | 0: neutralize vertical setting; backend does not apply vertical forcing |

The current `SIM_JSBSim.cpp` forwards horizontal wind magnitude/direction and
its turbulence setting. It does not implement MicroMet temperature, humidity,
pressure, density, precipitation or vertical wind application. These fields have
`value: null`, `applied: false`, `verified: false`, and an explicit reason.
Raw model predictions remain in `model_outputs` and are never physical readback.

Each parameter requires SET followed by an explicit independent GET. Queued
PARAM_VALUE packets and SET echoes are drained; name, FCU source system/component,
finite value, tolerance (0.002), and monotonic request/receive times are checked.
Missing/mismatched replies invalidate the state. The PARAM protocol has no
transaction identifier or atomic multi-parameter update: this limitation is
recorded, and the prior ready state is invalidated before each update. No command
ACK is treated as parameter readback.

The GUI and TDOC validate the same binding identity, wind plan, evidence and
freshness (sample and publication at most one second old). Startup before 5.5 s
does not pass the wind gate because ArduPilot initially suppresses wind for 5 s.
Readback proves parameter storage, not the instantaneous atmosphere: ArduPilot
retains its low-pass filter. No flight or actuation authority is granted here.
Unknown dataset timezone stays unknown; UTC and clock synchronization are not
claimed. R4.04/R4.05 and subsequent runtime/controller gates still apply.

`scripts/install_flightstack_rev1.sh` applies the hash-pinned R4.02 overlay after
archive extraction, including the R4.03 native_forcing module. Repeat application
is idempotent and unknown modified inputs reject before writes. Rebuild wheels
from these sources when deploying; no FMU, native C++ or model rebuild is needed
for this microstep. The integrated Python must install Layer6 requirements,
including pymavlink; the FlightStack venv alone is not the bound adapter runtime.

The disarmed audit is `scripts/audit_r4_03_native_forcing.py --output-dir ...`.
It uses private autotest/reset/EEPROM/log files and dedicated ports, the existing
ArduPlane/JSBSim binaries and four-foot model, and production `run_bound_runtime`.
Its transparent packet instrumentation forwards real MAVLink messages unchanged.
Only stream requests and PARAM_SET/PARAM_REQUEST_READ are permitted; no pilot,
mode or ARM/DISARM commands are sent. Only its own processes are terminated.

Offline SETD/KStore remains a prior; current Layer2/Layer3 state, Layer4 prediction,
Layer5 decisions, Layer6 execution and Layer7 residuals retain online authority.
