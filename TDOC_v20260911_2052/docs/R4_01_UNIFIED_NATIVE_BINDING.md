# R4.01 — native environment preparation unit contract

The canonical native path, from `prepare_binding` in `native_environment.py`, generates `TDOC-native-environment-binding-v2` convention with revision equal to `native-unified-binding-r4.01-v1`. The output is an immutable record with `binding_id` preparation unique, `binding_hash` complete, and `context_sha256` semantic. Changing each member of the model, knowledge, forcing, origin, or epoch changes the identity of the context. Two context-independent preparations of the same have independent propagation identifiers; this does not allow the combination of runtime sessions.

The `identity_hashes` groups are `model_dependencies`, `knowledge`, `forcing`, `origin`, `time_contract`, and `ground_contact_policy`. Hashes are constructed from the UTF-8 focal JSON with nonfinite keys. Physical and logical handoff SHAs, manifest/header/components of the SETD package, its forcing file and metadata, region, DEM, and source reference are read and checked directly. KStore does not materialize to plaintext. The `read_binding` function controls hash and compatibility of projections; `verify_binding_inputs` re-evaluates the identity of current and model files. None of them are verification of actual environment actions or flight freshness.

## Time and Origin

`effective_climate_epoch` comes from exactly the accepted handoff. The dataset clock without timezone is registered with `ACCEPTED_DATASET_NAIVE`; it is not implied to UTC or the host clock. The offset available at the time of the download request is not the answer timezone reference. If the timestamps themselves have valid offset pressing, the domain will be equal to `UTC_OFFSET_AWARE`. Sample count, coverage of each point and the shared interval of the file are checked with the interval and the epoch handoff. Duplicate timestamp, reverse or combination of clock domains are rejected.

`plant_epoch_s` is anchor **declared for preparation**; default zero is not proof of zero-time observation in plant.

```text
elapsed_s = plant_time_s - plant_epoch_s
forcing_time = effective_climate_epoch + elapsed_s
```

Clamp, replication forcing, and online rebase are not allowed. `observed_monotonic_s=null` and `runtime_clock_synchronization_verified=false` remain until the runtime mapping is proven in R4.04. The UTC time of preparation is simply audit time and does not take the place of the mission epoch.

the Origin of the start in region and DEM The Current Comes; heading from bearing the Mission and CG/AGL It is made of the geometry of the stool. `CG_MSL=terrain_MSL+CG_AGL`, Role initialization-only and the lack of use GNSS telemetry They are explicit. datum No new geoid is claimed and this data is state Fresh MESA It does not take. Acts of this origin launcher The subject R4.02 and evidence Subject area environment R4.03 is.

## Preparation and Review

From TDOC root and after source environment:

```bash
source configs/environment_fixed.sh
"$PYTHON" -B scripts/prepare_native_layer6_session.py \
  --plant-epoch-s 0 \
  --output reports/online/R4_01_NEW_BINDING.json
```

Without `--output` the release path is `TDDT_LAYER6_ROOT/runtime/tdoc_environment_binding.json`. The native output is published only in the runtime of the 6 layer, reports or temporary folder; overwriting the accepted entry is rejected. The release is done with the independent temporary file, fsync, replace atomization, and readback.

Real and unexecuted audit:

```bash
"$PYTHON" -B scripts/audit_r4_01_unified_binding.py \
  --output-dir reports/online/R4_01_NEW_AUDIT
```

The audit output must be new. The actual CLI is also tested with the isolated output. Handoff, SETD, KStore, pressing and the active model are not rewritten; the historical model/certificate is not upgraded either. Offline knowledge is only prior, and the lack of peer-to-peer samples for future decision does not preclude new prediction.

The R4.01 domain is just a binding identity construct: full consumption in the launcher/environment adapter, readback forcing, clock runtime mapping, and freshness reception are R4.02 to R4.05 are required. `execution_environment_verified=false` and `actuation_authority=false` are required. The old non-native independent path remains for v1 library compatibility; the native v2 validator does not accept it.
