# ONLINE_JSBSIM orchestration correction — TDOC v20260904_2120

## Evidence that triggered the correction

The analyzed v20260904_1216 training run had live PT_LIB and Layer7 evidence on all 100 online cycles, but Layer6 consumed roughly 30.9 s/cycle. Runtime evidence showed a new PT_LIB session generation/recovery in 99 of 100 cycles, while JSBSim simulation time remained at 0.0 s. Layer4 also rejected every online candidate with `validity:MicroMetTwin`; its Layer2 packet recorded `CLIMATE_TIME_OUTSIDE_FORECAST_RANGE` because the static request time was 2026-08-24 while the active forcing covered 2026-09-04/05.

## Ownership-preserving correction

1. TDOC Layer6 now owns only episode/session reuse policy; it does not execute Docker.
2. PT_LIB still owns Docker/ArduPilot/JSBSim `prepare`, MAVLink connection, telemetry polling and simulator readiness/truth refresh.
3. Layer5 remains the external decision package and non-interactive PT_LIB adapter boundary.
4. Layer4 remains fail-closed; stale climate validity is corrected upstream in TDOC rather than relaxed in Layer4.
5. Layer7 remains evidence-gated and TDOC-managed; no persistent update is forced when its policy says `NO_CHANGE`.
