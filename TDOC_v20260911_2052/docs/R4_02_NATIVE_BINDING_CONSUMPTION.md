# R4.02 — Consume a binding in the native path

**Updated R4.03:** The following is the state of the end of R4.02. In the current version, the actions and readback of the wind parameters are added and the cause of the previous pending is replaced by the actual result; the details and range of the verification are set out in [R4_03_NATIVE_FORCING_READBACK.md](R4_03_NATIVE_FORCING_READBACK.md). The dry-run still lacks the verification of the application.

The native launcher and Environment Adapter now consume only the same TDOC-released v2 record. TDOC builds it once in startup; after connecting FCU binding with the new epoch, it is not generated. ID and hash remain the same in launcher, environment preparation, queries and GUI status projection.

revision is the new `native-unified-binding-r4.02-v1` contract. The previous R4.01 policy is retained, but the record is rejected with the old revision in the new path. binding must be re-created from the same protected entries; handoff, forcing and the historical certificate are not rewritten or upgraded to the new version.

`layer6.binding.load_context` checks the binding file, current inputs, and the actual root of the TDOC. Lack of valid binding is denied before the terminal opens. The `run_flightstack.py` file launcher, the actual GUI, its settings, and the Environment Adapter code are also registered in the R3.06 model identity. MicroMet preprocessing code is added to the same identity; the old model certificate is not upgraded.

In the ArduPilot command, `--custom-location` is built from lat/lon, **terrain MSL** and heading binding; CG offset is not added to home again. Two Environment Adapter commands run with the same `--binding`. The Online path no longer selects fixed `--time`, independent dataset archive, instance region or old meteorological cache. The old standalone can only be called with explicit inputs and no `--binding`; the binding combination with independent overrides is rejected.

The new consumer uses the same `MicroMetTwin.fmu` and the 2 layer estimator with forcing and bounded DEM. In the actual test, nearest-cell inconsistency at ground height was revealed with the origin of the bilinear TDOC; `TerrainTruth` was aligned to `BILINEAR_PIXEL_CENTRE` for the original ground height. DEM, CG, origin and forcing have not changed.

## Time contract and status

For the accepted dataset, `timezone_status=unspecified` and `clock_domain=ACCEPTED_DATASET_NAIVE` are registered. The query is generated from `effective_climate_epoch + (plant_time_s-plant_epoch_s)`; the extension Z, assuming host timezone, rebase, and clamp do not exist. Live runtime only takes time from the actual MAVLink message `time_boot_ms`; the monotonic clock merely times the cadence/status. The absence of the clock does not convert to wall time. This implementation is not a complete proof of the synchronization of R4.04 clocks.

The CLI in dry-run only accepts queries with explicit `--plant-time-s`. This timestamp is the isolated test input and is not called observed execution. The prepare path also registers the declarative anchor with explicit provenance.

The `binding_consumed=true` shows the success of input consumption; `ok=false`, `readback_verified=false` and `environment_application_acceptance_pending_R4.03` cause keep the verification of the environment application stopped. The model output is not the actual telemetry of the aircraft. Absent semantic data is also recorded unavailable. The current bound runtime does not send a pilot command or PARAM_SET. The actual apply and readback forcing is the subject of R4.03.

## Reproduction without execution

```bash
source configs/environment_fixed.sh
"$PYTHON" -B scripts/audit_r4_02_binding_consumers.py \
  --output-dir reports/online/R4_02_NEW_AUDIT
```

The audit builds new binding only in reports, registers the plan launcher without execution, and measures the actual CLI of the preparation and three actual FMU queries in dry-run. GUI, FCU, and MAVLink do not open; handoff, KStore, forcing, and active binding remain intact.

The stability of the Environment Adapter installation is supplied with `layer6/resources/r4_02_v1` versioned overlay and `apply_r4_02_environment_binding.py` helper. After extraction and in the repair path, `install_flightstack_rev1.sh` first applies the R3.02 alignment and then the overlay. The unknown file is not overwritten. The helper alone does not run/rebuild the model, dataset, or FCU.

Offline is only prior. This new state change of Layer2/Layer3, evidence Layer4, does not replace Layer5 decision and Layer7 feedback with offline experience. ARM and FINAL, environment actions and flight readiness are not inferred from the success of this audit.
