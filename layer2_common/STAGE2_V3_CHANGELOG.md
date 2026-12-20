# Stage-2 v3 update

- Base: stage2 repaired v2 (`02_layer2_common_repaired.tar.gz`), already passed 32 tests at user site.
- Added a **passive, receive-only** raw UDP MAVLink collector on a dedicated port (`capture_stage2_mavlink_udp.py`). Raw packet capture is not native motor/actuator evidence and cannot itself become a paired trace.
- Added `stage2_native_event_assembler.py` + CLI (`collect_stage2_native_trace.py`): paired assembler of independent native source exports with exact sample/observation matching, source paths+SHA256, units/frame/source mapping, timestamps, strict no substitution of PWM/stick/prediction for measured omega.
- Hardened `verify_stage2_native_trace.py` CLI to require native capture provenance and to report a missing file before missing tolerance.
- Added 10 contract tests with synthetic fixtures, not site evidence. Total now 42 local tests.
- Unchanged: `src/*` C++ sources, both FMU bytes, embedded TEP files, previous Stage-2 physical model tau, all external datasets, runtime, TDOC, SARG, FlightStack and knowledge.
- Readiness: `LOCAL_PASS`; `SITE_NATIVE_DYNAMICS_PENDING`. No controller-native prediction certificate or Online release.
