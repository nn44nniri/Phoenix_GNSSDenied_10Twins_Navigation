# Stage 2 change log / bounded acceptance

- Base: `TDDT_integrated_fix_v5.tar.gz` / `layer2_common`.
- Changed: `src/wingmpet/model.cpp` fail-closed op27/op35; `src/common/phoenix_v3_params.h` motor filter tau 0.018s; new `python/twins_fmi/native_actuator_binding.py` and `scripts/verify_stage2_native_trace.py`.
- Tests updated for actual catalogue and existing TEP manifest (22 operations, 330 Wing cells, raw trials present); new regression tests.
- Binary FMUs rebuilt; both FMUs embed existing on-disk TEP resources. `src/mesa/model.cpp` and all TEP dataset bytes remain unchanged. No FlightStack, internet datasets, TDOC, Layer5/6/7, or knowledge data shipped.
- `LOCAL_PASS`: 32 pytest tests + Python import + native binaries/TEP contents; external SITL comparison pending.
- Boundaries: native ArduPilot controller unmodeled; no motor RPM derived from PWM; no online FF certificate/FINAL/ARM authorized. Handoff old FMU hashes may be incompatible.
