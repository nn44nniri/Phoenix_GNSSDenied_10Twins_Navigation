# Changes in v3

## Runtime fixes retained from v2

- valid unified-diff patches;
- Phoenix-only runscript without stock single-engine start;
- Phoenix-only runscript without fixed-wing simple trim;
- independent left/right elevon and left/right motor command properties;
- stock behavior preserved for non-Phoenix JSBSim aircraft.

## New v3 fixes

- Phoenix runtime reset no longer contains `gamma=0`.
- Initial zero speed is expressed as `ubody=vbody=wbody=0`.
- Phoenix local pitch remains explicitly `theta=89 deg` at initialization.
- `ARSPD_USE=1`, `ARSPD_SKIP_CAL=1`, `ARSPD_AUTOCAL=0` are part of the default SITL profile.
- Added `preinstall.sh` to automate backup, aircraft/model copy, parameter installation, connector integration, validation and optional compilation.
- Added upgrade path from the exact v2 connector to v3.
- Runtime verifier now rejects stale v2 reset semantics and can inspect an ArduPlane runtime log.

## Safety / model boundary

The aerodynamic derivatives and reduced ground-contact representation are integration models, not experimentally validated Phoenix flight/landing dynamics.
