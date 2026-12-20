# HOW_USAGE — TDOC Dynamic N-Twin Runtime Orchestrator

**Package:** `TDOC_v20260911_2052`  
**Python package:** `tddt_tdoc`  
**CLI:** `tddt-tdoc` or `python -m tddt_tdoc`  
**Formalism:** `docs/TDDT_Dynamic_NTwin_TDOC_details_FA_v4.md`  
**Layer-6 supplement:** `docs/LAYER6_ONLINE_ORCHESTRATION.md`

## 1. Scope

TDOC is the owner of cross-layer runtime invocation. It does not contain or vendor Layer 2, 3, 4, 5, PT_LIB, or Layer 7. The normative transition is:

```text
Ready_i -> TDOC Trigger -> Invoke(Layer i) -> VersionedRoute(output) -> Ready_(i+1)
```

The common forward chain is:

```text
Device/Input -> TDOC -> L2 -> TDOC -> L3 -> TDOC -> L4 -> TDOC -> L5
```

After Layer 5, routing is mode-dependent:

```text
OFFLINE_SE:     L5 -> TDOC -> L2
ONLINE_JSBSIM:  L5 -> TDOC -> L6 -> PT_LIB <-> ArduPilot <-> JSBSim -> TDOC -> L7
```

Layer 6 is ONLINE-only. Layer 7 is implemented externally as `layer7_v20260901_0921` and is invoked by TDOC only on the online feedback path.

## 2. External path configuration

Load the deployment environment before execution:

```bash
source configs/environment.sh
```

| Variable | Required | Role |
|---|---:|---|
| `TDDT_TWINS_ROOT` | yes | External Layer-2 MESA-NAV/WingMPET package. |
| `TDDT_CLIMATE_ROOT` | yes | External MicroMetTwin/Climate Layer-2 package. |
| `TDDT_CLIMATE_FORCING_FILE` | optional | Explicit active climate forcing file override; relative values resolve inside `TDDT_CLIMATE_ROOT/climate_dataset`. |
| `TDDT_UNIT_ADAPTER_ROOT` | yes | External ISO unit/frame/time/semantic/covariance adapter used by Layer 3.1. |
| `TDDT_BOULDER_ROOT` | yes | External map/CRP package. |
| `TDDT_SARG_PACKAGE_ROOT` | yes | External SARG package. |
| `TDDT_SARG_ROOT` | derived | Generated SARG runtime dataset. |
| `TDDT_MAP_ROOT` | derived | Map/raster root. |
| `TDDT_CRP_ROOT` | derived | CRP runtime dataset. |
| `TDDT_LAYER3_ROOT` | yes | External Layer-3 package. |
| `TDDT_LAYER4_ROOT` | yes | External Layer-4 package. |
| `TDDT_LAYER5_ROOT` | yes | External `layer5_v20260909_1144` package. |
| `TDDT_PTLIB_ROOT` | online only | External PT_LIB root for `ONLINE_JSBSIM`; must remain external-only. |
| `TDDT_LAYER6_ROOT` | no | Reserved for a future dedicated **online** Layer-6 implementation override; built-in online execution boundary is active now. |
| `TDDT_LAYER7_ROOT` | yes | Exact external root of `layer7_v20260901_0921`; used for the TDOC-managed Layer-7 side module. |
| `TDDT_LAYER7_STATE_ROOT` | derived/optional | Mutable Layer-7 commit/KStore state; defaults to TDOC `runtime/layer7/state`, never the external package root. |
| `TDDT_ORCHESTRATOR_ROOT` | automatic | Current TDOC package root. |
| `TDDT_KSTORE_ROOT` | optional | Mutable Layer-5 KStore root; TDOC defaults it to `runtime/layer5/kstore` if absent. |

### Offline climate-time alignment (v20260907_1031)

Offline mission elapsed time is mapped into the active Climate forcing window. If `Layer3.time.mission_epoch_utc` lies inside that window, the Layer-3 epoch remains authoritative. If it lies outside (for example a static 2026-08-24 Layer-3 epoch with a freshly prepared 2026-09-07 forcing file), TDOC rebases only the Offline climate-query epoch to the forcing start and records `context.offline_climate_time_alignment`. Offline never clamps at the forcing end; if elapsed mission time exceeds the available forcing horizon, execution remains fail-closed and the forcing must be refreshed/extended. Online forcing semantics are unchanged.


`TDDT_TDOC_ROOT` is not required.

### 2.1 Current Layer-5 deployment root

`configs/environment.sh` defaults `TDDT_LAYER5_ROOT` to:

```text
/media/p1/DigitalTwin/TDDT_navigation/layer5/code/layer5_v20260909_1144
```

TDOC enforces the exact package basename and expected Layer-5 API version `2026.9.9.1144`.

### 2.2 PT_LIB ownership

`TDDT_PTLIB_ROOT` has no bundled or YAML fallback. For online execution it must point to an external package containing at least:

```text
pt_lib/__init__.py
pt_lib/config.py
pt_lib/controller.py
pt_lib/lifecycle.py
config/pt_lib_sitl.yaml
```

TDOC does not add PT_LIB to its own Python dependencies and does not vendor `pymavlink` or other PT_LIB dependencies.

## 3. Installation

```bash
python -m pip install -e .
```

Direct source use:

```bash
export PYTHONPATH="$PWD/src${PYTHONPATH:+:$PYTHONPATH}"
```

## 4. CLI

### 4.1 Preflight

```bash
tddt-tdoc --config configs/tdoc.yaml preflight --output runtime/preflight.json
```

This release validates the complete installed Layers 2–7 deployment, so package preflight requires the external Layer-7 package. `OFFLINE_SE` still bypasses Layer 6 and Layer 7 at runtime; `ONLINE_JSBSIM` additionally requires PT_LIB and Layer-6 readiness. The preflight report exposes two separate capabilities:

```json
{
  "execution_modes": {
    "OFFLINE_SE": true,
    "ONLINE_JSBSIM": false
  }
}
```

`ONLINE_JSBSIM=true` requires valid external `TDDT_PTLIB_ROOT` and `TDDT_LAYER7_ROOT` contracts.

### 4.2 Run one cycle

```bash
tddt-tdoc --config configs/tdoc.yaml run-cycle \
  --request examples/runtime_request.json \
  --output runtime/cycle.json
```

Select the learning/execution route with the request field:

```json
{"learning_mode":"OFFLINE_SE"}
```

or:

```json
{"learning_mode":"ONLINE_JSBSIM"}
```

If omitted, `layers.layer5.default_learning_mode` from `configs/tdoc.yaml` is used.

### 4.3 ISO adapter check

```bash
tddt-tdoc --config configs/tdoc.yaml check-unit-adapter \
  --output runtime/unit_adapter_check.json
```

### 4.4 Status

```bash
tddt-tdoc --config configs/tdoc.yaml status
```

### 4.5 Reports

```bash
./run_reports.sh
```

Reporting is read-only and never invokes numbered layers.

## 5. Layer 2

TDOC directly invokes the external Layer-2 APIs for `MESA_NAV`, `WingMPET`, and `MicroMetTwin`. Layer 2 never owns Layer-3 invocation.

During an offline feedback pass, TDOC performs a second Layer-2 invocation and adds:

```json
{
  "context": {
    "training_mode": "OFFLINE_SE",
    "layer5_training_feedback": {"...":"versioned actuator feedback"}
  },
  "training_feedback": {"...":"same feedback packet"}
}
```

The adapter records `training_feedback_applied=true`. This is the TDOC-owned direct offline return `Layer5 -> TDOC -> Layer2`; Layer 6 is not involved.

## 6. Layer 3

TDOC imports only `Layer3Config` and `Layer3Engine` from `TDDT_LAYER3_ROOT` and invokes `Layer3Engine.step(...)` on Layer-2 packets.

`Layer3FMURuntime` is intentionally not used as the orchestration owner because that would recreate a hidden `L3 -> L2` lifecycle.

The validated ISO adapter root is explicitly bound into `Layer3Config.paths.tdoc_root`; actual normalization remains owned by `Layer3.1/TDOCAdapter`.

## 7. Layer 4

TDOC routes one atomic, version-consistent Layer-3 snapshot to `Layer4Engine.run(snapshot)`. Layer 4 does not pull current Layer-2/3 state.

The legacy internal Layer-4 verifier remains disabled because it would own `Layer3FMURuntime`. TDOC now owns the replacement verification transaction. It requires a validated Phoenix logical/physical action bridge; the shipped Layer-5 mapping/mixer gates are false, so current candidates are not relabeled as full-fidelity verified.

## 8. Layer 5 — external `layer5_v20260909_1144`

TDOC resolves Layer 5 only from `TDDT_LAYER5_ROOT` and verifies the exact configured root/API. It imports:

```python
from layer5 import Layer5Config, Layer5Engine
```

Then TDOC runs:

```python
cfg = Layer5Config.from_yaml(<TDDT_LAYER5_ROOT>/configs/configuration_phoenix.yaml)
engine = Layer5Engine(cfg)
result = engine.run(layer4_result, learning_mode=selected_mode, ...)
```

The external package remains immutable. Mutable KStore state defaults to TDOC's:

```text
runtime/layer5/kstore/**/*.gz
```

unless `TDDT_KSTORE_ROOT` is explicitly supplied.

Layer-5 safety/HOLD/fallback semantics are preserved. A Layer-5 `HOLD` is not silently converted into an actuator command.

## 9. Layer 6 — ONLINE_JSBSIM only

### 9.1 `OFFLINE_SE` bypasses Layer 6

The offline training route is:

```text
L4 -> TDOC -> L5 -> TDOC -> L2
```

TDOC derives the actuator feedback directly from the valid Layer-5 `control_action` and creates:

```text
TDOC-L5-offline-training-feedback-v1
```

The packet contains the decision/snapshot version, actuator order `[aileron, elevator, throttle, rudder]`, values, hash, source `Layer5/OFFLINE_SE`, destination `Layer2`, timestamp, and `direct_pwm=false`.

There is **no Layer-6 Invoke event** in `OFFLINE_SE`. TDOC invokes Layer 2 again and closes the loop only when Layer 2 admits the feedback. If Layer 5 produces no valid control action, the offline feedback route is held; no actuator settings are fabricated.

### 9.2 `ONLINE_JSBSIM` enters Layer 6

The online route is:

```text
L4 -> TDOC -> L5 -> TDOC -> L6/ONLINE_JSBSIM
                              |
                              v
                   PT_LIB <-> ArduPilot <-> JSBSim
                              |
                              v
                         execution evidence
                              |
                              v
                            TDOC -> L7
```

Online execution requires a valid Layer-5 `layer6_package`, a finite four-element pilot-domain command, a valid external `TDDT_PTLIB_ROOT`, and the Layer-5 `PTLibJSBSimAdapter` API. TDOC reuses `probe()`, `prepare()`, `connect()`, `safe_control_write(...)`, and `io_snapshot()`.

The evidence schema is `TDOC-L6-online-execution-evidence-v2`. No direct PWM is written by TDOC or Layer 6.

## 10. Layer 7 — external `layer7_v20260901_0921`

TDOC resolves Layer 7 only from `TDDT_LAYER7_ROOT`. The exact-root adapter verifies:

```text
package basename   = layer7_v20260901_0921
module version     = 0.3.0
contract version   = tdoc-layer7-v2
trigger_owner      = TDOC
side_module        = true
direct_actuation   = false
```

TDOC constructs the strict Layer-7 input contract:

```text
{ExecutionEvidence, PredictionEvidence, NetworkSnapshot, DecisionTrace, AdaptationHints, v}
```

from one version-consistent online transaction. For the `PT_LIB <-> ArduPilot <-> JSBSim` path, execution evidence is classified as `simulation`; it is not reinterpreted as FIELD evidence. This allows residual learning and transient feedback while preserving Layer-7's fail-closed rule for persistent operational adaptation.

Layer 7 returns typed packets:

```text
feedback_layer2  -> Layer 2
feedback_layer31 -> Layer 3.1
feedback_layer32 -> Layer 3.2
feedback_layer33 -> Layer 3.3
```

TDOC stores them as `TDOC-L7-versioned-route-v1` records under `runtime/feedback/layer7/`, injects pending feedback into the next transaction context, and applies supported `DeltaK` values to Layer 3 as transient coupling deltas. Layer 7 never directly invokes another layer.

### 10.1 Candidate validation and Safe Commit

Structural candidate validation is candidate-hash/base-version bound. Without external shadow/stability evidence, TDOC returns an explicit fail-closed validation result. If all Layer-7 validation/governance gates pass, TDOC translates the candidate into Layer-3 policy/topology changes and invokes `Layer3Engine.commit_layer7(...)` at the synchronization barrier. TDOC then synchronizes the active orchestration version.

### 10.2 Rollback

Layer-7 rollback requests are applied by TDOC through Layer 3's rollback API. TDOC verifies the restored target version and updates its active version pointer; Layer 7 itself never applies rollback directly.

## 11. Readiness and trigger rule

For each invocation TDOC evaluates:

```text
valid AND version_ok AND boundary_ok AND health_ok AND policy_route
```

Only TDOC emits the `Invoke` event.

## 12. Provenance

Events are appended to:

```text
runtime/events/invocations/chunks/chunk_*.jsonl.gz
```

Offline closure contains a second Layer-2 invocation whose source is `Layer5-offline-training-feedback`; no Layer-6 Invoke event exists, and `trigger_owner` remains `TDOC/RuntimeScheduler`.

Online execution records `Layer6 -> TDOC -> Invoke Layer7`, followed by zero or more explicit `VersionedRoute` events from Layer 7 to `Layer2/Layer3.1/Layer3.2/Layer3.3`.

## 13. Output contract

`CycleResult` preserves the legacy field `future_layers` for backward compatibility. Because Layers 5 and 6 are now active, the same mapping is also exposed as the semantically current alias:

```text
downstream_layers
```

The mapping contains runtime results for Layers 5/6/7 plus Layer-7 versioned feedback-routing evidence.

Additional conformance flags include:

```text
A_layer5_external
A_layer6_online_only
A_offline_bypasses_layer6
A_offline_loop_closure
A_online_ptlib_external
A_online_feedback_to_layer7
A_layer7_external
A_layer7_tdoc_owned
A_layer7_versioned_route
```

## 14. Failure behavior

- Missing Layer 5: both offline and online routes hold/fail-closed.
- Missing PT_LIB in offline mode: allowed; offline remains available.
- Missing PT_LIB in online mode: Layer 6 is not ready; no control is sent.
- Missing Layer-5 `layer6_package` online: `HELD`.
- Missing/invalid control action offline: direct L5→L2 feedback route is `HELD`; Layer 6 is still not invoked.
- Missing or contract-invalid Layer 7: deployment preflight fails; online Layer-7 trigger is held and no adaptation is committed.

## 15. Non-vendoring rule

The release must not contain copied Layer-2/3/4/5/7 source trees, PT_LIB source, FMUs, raster datasets, SARG/CRP datasets, or external package tarballs. Only TDOC code, adapters, configuration, documentation, tests, and selected validation/report artifacts are packaged.

## 16. 2D/3D reporting

`reports/visualization/` remains a post-processing surface. Existing reports represent the validated Layer-2/3/4 runtime baseline; future cycles containing Layers 5/6 are flattened automatically by the reporting inventory without changing orchestration ownership.

## 17. Central bootstrap and ordered preparation

Run from the TDOC root after editing or overriding `configs/environment.sh`:

```bash
source configs/environment.sh
./scripts/prepare_all.sh
```

Default ordered stages are package-first. Stages 01–13 install/validate TDOC and prepare external packages before any generated dataset work: external roots; MESA/Wing FMU build; Climate FMU build; ISO/Boulder/SARG package readiness; **Stage 08 official Layer-2 TEP rebuild/validation** using `PYTHONPATH=python python3 python/build_tddt_layer2_tep.py`; then Layer3/4/5/PT_LIB/Layer7 package readiness. Stage 14 validates the mission region; Stages 15–19 build/reuse map+CRP, build SARG, acquire climate forcing, and run route3d; Stages 20–23 perform final ISO/Layer3/Layer4+5/Layer7 preflights. Long child commands stream output and emit periodic heartbeat messages.

### 17.1 Preparation switches

| Switch | Meaning |
|---|---|
| `--no-build` | Validation-only compatibility mode; disables network download and all dataset/Twin rebuilds while still installing/checking TDOC and running preflights. |
| `--no-download` | Rebuild/reuse from persisted source data without network access. |
| `--no-install` | Skip editable TDOC installation in the active Python environment. |
| `--refresh-crp-sources` | Force refresh OSM, DEM, historical climate and magnetic sources through the canonical map builder. |
| `--historical-start YYYY-MM-DD` | Historical source interval start for CRP map construction; default `2010-05-20`. |
| `--historical-end YYYY-MM-DD` | Historical source interval end; default `2025-05-20`. |
| `--crp-clusters N` | Canonical CRP cluster count; default `32`. |
| `--climate-hours N` | Current Open-Meteo forcing horizon; default `24`. Output is `climate_dataset/openmeteo_<N>h.csv`; e.g. `72` creates `openmeteo_72h.csv`. |
| `--route-hour H` | UTC climate bin used by `route3d`; default `14`. |
| `--route-mosaics N` | Number of route-report mosaics; default `3`. |
| `--report PATH` | Preparation JSON output path. |

The default network-enabled CRP acquisition uses the map package's authoritative `build_regional_map.py`; SARG uses `python -m sarg_builder.cli`; climate forcing uses `scripts/download_openmeteo.py`; route/region inspection uses the map package's official `map_mosaic_query.py route3d` CLI. No external package is copied into TDOC.

The prepared forcing horizon is persisted by the generated pointer `TDDT_CLIMATE_ROOT/climate_dataset/tdoc_active_forcing.json`. Layer2 and the mission workflow resolve the forcing in this order: explicit request input → `TDDT_CLIMATE_FORCING_FILE` → active-forcing pointer → default `openmeteo_24h.csv`. Example:

```bash
./scripts/prepare_all.sh --climate-hours 72
# downloads/builds climate_dataset/openmeteo_72h.csv and makes it active
```


## 18. Stateful offline origin-to-destination training

The default offline workflow is now a mission driver:

```bash
./scripts/run_training_workflows.sh --offline
```

It selects the best SARG route for the requested `regime_id` that fits the Phoenix usable-energy budget and uses it only as a reference/prior. The realized state is propagated until an explicit realized `touchdown` satisfies the goal tolerance; if the nominal reference ends with a wind residual, the terminal-reposition policy continues beyond the last SARG point within the configured safety horizon. For each cycle TDOC updates Wing/MESA state envelopes from the realized plant state, queries Climate at the realized location/time/AGL, records flight stage and remaining energy, then invokes Layers 2→5 before the next WingMPET propagation.

### 18.1 Mission switches

| Switch | Meaning |
|---|---|
| `--offline-driver mission` | Default stateful mission driver. |
| `--offline-driver legacy` | Previous fixed-cycle conformance harness. |
| `--offline-max-cycles N` | Hard safety cycle budget; `0` means reference length + terminal-correction budget, and successful touchdown terminates early. |
| `--goal-tolerance-m M` | Goal criterion; default `25 m`. |
| `--initial-energy-wh Wh` | Override Phoenix usable battery energy; default is read from `phoenix_drone_v3.yaml`. |
| `--offline-cycles N` | Used only by legacy mode. |
| `--offline` | Run only the stateful OFFLINE_SE mission; preferred offline-only switch. |
| `--skip-online` | Deprecated compatibility alias for `--offline`. |
| `--skip-offline` | Run online workflow only. |
| `--online-cycles N` | Maximum consecutive ONLINE_JSBSIM iterations; this is not a mission count. |
| `--online-episodes N` / `--online-missions N` | Number of complete origin-to-destination online mission episodes. |
| `--online-max-cycles-per-episode N` | Per-episode safety cap; default `320`. |
| `--online-origin-tolerance-m M` | Maximum horizontal offset from mission origin at the first live cycle; default `50 m`. |
| `--online-goal-tolerance-m M` | Destination horizontal tolerance; default `25 m`. |
| `--online-touchdown-altitude-m M` | Maximum relative/AGL altitude used with destination tolerance; default `2.5 m`. |
| `--online-validation-fixture PATH` | Explicit non-actuating Layer-6 observation fixture. |

### 18.2 Closed-loop versus teacher-forced state semantics

When Layer 5 produces a verified physical `control_action` and TDOC closes the `L5 -> TDOC -> L2` feedback transaction with `control_effect_applied=true`, the mission row is marked `L5_CLOSED_LOOP`. If Layer 5 holds because the Phoenix Layer4-to-actuator/full-fidelity bridge is not validated, TDOC **does not fabricate actuator settings and does not copy the next SARG state**. Instead the row is `L4_ADVISORY_WINGMPET_SIMULATION`, `teacher_forced=false`: SARG supplies the target/reference, MicroMetTwin supplies 3-D wind, selected Layer-4 airspeed/yaw advisory affects guidance, and external WingMPET operation 7 causally computes the next simulated state.

Layer-4 `actions` are reported as **abstract qLPV candidate actions**. Layer-5 `ControlAction.first_move` is reported as the four-element pilot-domain command only when `FINAL=true`; physical left/right elevon/motor values are emitted only when the Layer-5 package actually supplies a validated physical mapping.

### 18.3 Offline mission reports

`reports/offline/mission/` contains:

| Artifact | Contents |
|---|---|
| `MISSION_TIMELINE.csv` | Complete per-cycle state, weather, energy, loops, Layer4 and Layer5 history. |
| `LAYER4_CANDIDATES.csv` | Candidate IDs, feasibility/verification, Pareto rank, objective costs and first abstract qLPV action. |
| `ACTUATOR_HISTORY.csv` | Layer5 pilot-domain and physical actuator history when available; HOLD cycles remain empty rather than fabricated. |
| `CLIMATE_HISTORY.csv` | Wind components, temperature, humidity, pressure and density along the route. |
| `ENERGY_HISTORY.csv` | SARG reference consumption, remaining battery and Layer4 energy/time/risk costs. |
| `PHASE_HISTORY.csv` | Takeoff-transition/climb/cruise/turn/approach plus Fast/Meso/Slow markers. |
| `ROUTE_HISTORY.csv` | WGS84/projected route, goal distance, terrain/obstacle clearance and state provenance. |
| `MISSION_MANAGEMENT_DASHBOARD.html` | Expanded management dashboard. The first panel is a Layer2/3/4/5 → TDOC return-pulse raster with cycle/source/transport/behavior timing; subsequent panels keep full-mission axes plus separate 2-D figures for every scalar detail section backing the 3-D hover and an embedded Cycle Detail Explorer. |
| `MISSION_ROUTE_3D.html` | Interactive 3-D terrain/reference/realized/no-wind/wind-vector report with concise informative hover and an embedded per-cycle detail explorer that can explicitly reveal zero/false/null fields. |
| `DECISION_POINT_DETAILS.json.gz` | Complete compressed per-point detail backing the 3-D decision-point hover/report. |
| `EXTERNAL_LAYER_RETURN_PULSES.csv` / `.json.gz` | Every external Layer2/3/4/5 return event to TDOC, with mission cycle, source lane, transport status, behavior classification, library elapsed time, deadline metadata and event timestamp. |
| `LAYER4_OPTIMIZATION_2D.html` | Layer-4 candidate objective, feasibility, verification and Pareto evolution by mission point. |
| `LAYER4_OPTIMIZATION_TIMELINE.html` | Four-panel 2-D timeline of best feasible cost, candidate availability, selected objective values and feasibility ratio. |
| `LAYER4_OPTIMIZATION_3D.html` | Backward-compatible filename containing the same 2-D timeline; the dense 3-D scatter is no longer used. |
| `SARG_CRP_TREEMAP.html` | Plotly Treemap of SARG→regime→scenario→CRP relationships. |
| `DECISION_ACCURACY_EFFICIENCY_REPORT.html` | Route/forecast accuracy, energy efficiency, feasibility/verification, decision and loop metrics. |
| `MISSION_SUMMARY.json` | Route selection, elapsed flight time, energy feasibility, goal result, loop counts and closed-loop vs teacher-forced cycle counts. |

The online workflow remains distinct: Layer 6/PT_LIB is never used in `OFFLINE_SE`; Layer 7 is not part of the offline loop.

### 18.6 Closed-loop state-source semantics

`L5_CLOSED_LOOP` is emitted only when `control_action` exists, the Layer-5→TDOC→Layer-2 feedback transaction is accepted, and Layer 2 explicitly contains `control_effect_applied=true`. Otherwise the offline **simulated** plant advances through WingMPET operation 7 with MicroMet wind and Layer-4 high-level advisory, while `teacher_forced=false` and `sarg_used_as_next_state=false`. This preserves fail-closed Phoenix actuation semantics without reverting to reference replay.

### 18.7 Route/obstacle diagnostics

Mission reporting samples the external map raster at each reference point and records `map_terrain_elevation_m`, `building_mask`, `building_height_m`, `natural_obstacle_class`, `artificial_obstacle_class`, `vertical_clearance_over_building_m`, `route_turn_angle_deg`, `turn_near_obstacle_context`, and `l4_next_reference_deviation_m`. The obstacle flag is contextual/correlational only; no causal avoidance claim is made unless the upstream route/decision evidence explicitly provides one.


### 18.8 Wind-aware realized trajectory and VTOL envelope

The complete offline mission begins at terrain contact and ends only after realized touchdown/goal criteria. SARG is a reference/prior, not a state source. `OfflineWingMPETPlant` uses external WingMPET operation 7 for authoritative simulated state propagation; operations 27, 28, 30 and 31 provide 6-DOF shadow, motor dynamics, VTOL envelope and power/SOC evidence. The deterministic phase actuator values used by the shadow model are `simulation_reference_*` and are never presented as Layer-5-approved physical commands.

For every propagated step TDOC also computes a zero-wind counterfactual using the **same air command**. `wind_counterfactual_displacement_m` therefore measures direct response to MicroMet `u/v/w`; `MISSION_ROUTE_3D.html` plots both paths and sparse wind cones.

### 18.9 Library participation audit

Run `python scripts/audit_library_participation.py` after Offline and Online validation. The JSON/HTML audit separates `configured`, `invoked`, `causal trajectory/environment`, `reference/knowledge`, `safety/gating`, and `online-only` roles. A library is not labelled causally influential merely because its environment variable exists.

## 19. Compressed/chunked runtime storage

TDOC uses gzip for persistent knowledge/history at rest. External Layer-3/4/5/7 packages that require plaintext JSON/JSONL operate only in a transient system-temporary workspace; TDOC synchronizes changed files back to the persistent runtime tree as `.gz` and removes the transient workspace when the adapter closes.

Canonical persistent layout:

```text
runtime/
  cycles/*.json.gz
  events/invocations/chunks/chunk_*.jsonl.gz
  knowledge/ledger/<mode>/chunks/chunk_*.jsonl.gz
  layer2/records/chunks/chunk_*.jsonl.gz
  layer3/native/**/*.gz
  layer3/records/chunks/chunk_*.jsonl.gz
  layer4/native/**/*.gz
  layer4/records/chunks/chunk_*.jsonl.gz
  layer5/kstore/**/*.gz
  layer5/records/chunks/chunk_*.jsonl.gz
  layer6/records/chunks/chunk_*.jsonl.gz
  layer7/kstore/**/*.gz
  layer7/records/chunks/chunk_*.jsonl.gz
```

`runtime/layer5/records/` is created for every cycle even when Layer 5 is `HOLD`; therefore absence of a valid actuator command is distinguishable from absence of Layer-5 data. Append-only TDOC histories are bounded by `runtime.storage.chunk_records` and `runtime.storage.chunk_uncompressed_bytes` in `configs/tdoc.yaml`. Small mutable singleton snapshots such as current registry/network/version pointers remain atomic snapshots rather than append chunks.

Read compressed JSON transparently:

```bash
python -m tddt_tdoc.cli read-storage --path runtime/cycles/<transaction>.json.gz
```

Read a compressed JSONL chunk:

```bash
python -m tddt_tdoc.cli read-storage \
  --path runtime/layer5/records/chunks/chunk_000000.jsonl.gz \
  --jsonl --limit 5
```

The external package roots remain immutable and are never converted in place; compression applies only to TDOC-owned persistent runtime storage.


## Runtime gzip/chunk storage audit

Persistent knowledge/history is gzip-compressed at rest and high-volume histories are stored as bounded `*.jsonl.gz` chunks. Layer 5 is visible under `runtime/layer5/` even when the controller is HOLD; its per-cycle decision envelopes are in `runtime/layer5/records/chunks/` and its external-compatible KStore mirror is under `runtime/layer5/kstore/`.

Read compressed JSON/JSONL transparently with `tddt-tdoc read-storage --path <file> [--jsonl]`. Audit the runtime layout with:

```bash
python scripts/audit_runtime_storage.py
```

The audit writes `reports/validation/STORAGE_COMPRESSION_AUDIT.json` and fails if persistent knowledge is left as plain JSON/JSONL, if chunk storage is missing, or if Layer-5 runtime records are absent.

Per-layer knowledge views are also maintained under `runtime/layer2/knowledge/` through `runtime/layer7/knowledge/`. This makes Layer-5 knowledge independently discoverable at `runtime/layer5/knowledge/chunks/*.jsonl.gz`; rebuild these views from the authoritative global ledger with `python scripts/rebuild_layer_knowledge_views.py`.

Per-layer runtime histories are compact views rather than duplicate full snapshots: `runtime/layerN/records/chunks/*.jsonl.gz` contains a payload hash, cycle reference and layer-specific summary; Layer 5/6/7 retain their small operational payload inline. The authoritative full cycle remains at `runtime/cycles/<transaction>.json.gz`. Rebuild compact views with `python scripts/rebuild_layer_runtime_views.py`. This avoids duplicating large Layer-4 candidate payloads while keeping them available from the referenced cycle and mission optimization reports.

External packages that require a fixed native JSONL filename (for example Layer-3 SS/SETD and Layer-4 native provenance/candidate streams) see that exact file only inside a transient workspace. Persistent storage is split into bounded gzip chunks under `<native-name>.jsonl.chunks/chunks/*.jsonl.gz` with `manifest.json.gz`; TDOC reconstructs the exact byte stream before external invocation. JSON singleton files remain atomic `.json.gz` snapshots. This preserves the external API contract while preventing large append histories from becoming one monolithic file.

Mission diagnostics also include `WIND_CAUSALITY_REPORT.html` / `WIND_CAUSALITY_METRICS.json` and `VTOL_PHASE_DASHBOARD.html` / `VTOL_PHASE_METRICS.json`; regenerate them with `python scripts/postprocess_mission_diagnostics.py`.

### Terminal wind-residual handling

When the realized trajectory reaches the landing portion with a large horizontal residual, TDOC does **not** keep descending vertically while drifting away from the goal. It performs a `TDOC_TERMINAL_REPOSITION` approach at `--offline-terminal-reposition-altitude-m` (default 12 m AGL), latches horizontal capture within a tight terminal tolerance, then completes `vertical_landing` and records an explicit `touchdown` tick. `--offline-terminal-correction-cycles` is a hard safety horizon, not a replacement for goal detection.

## 20. Reset CLI

### 20.1 Execute a full reset

```bash
source configs/environment.sh
tddt-tdoc --config configs/tdoc.yaml reset
```

By default the command performs deletion only. It invokes no preparation, download, Twin build, training or report regeneration unless `--refresh-external` is explicitly supplied. The CLI prints a live line for every reset target (`inspect`, `deleting`, `DELETED/SKIP/ERROR`) so external cleanup is visible.

Persistent TDOC state removed by default: `runtime/` including compressed cycle snapshots, Layer2–7 knowledge/record chunks, Layer3/4 native runtime mirrors, Layer5/7 KStores, provenance, feedback, scheduler/version state and mutable Layer7 state. Generated report trees under `reports/` are also reset.

When external roots are configured, reset additionally removes only known preparation-generated datasets at safe contained locations: `TDDT_MAP_ROOT` (including CRP), Boulder `outputs/tdoc_route_cli_work`, `TDDT_SARG_ROOT`, Layer-2 `resources/tddt_layer2/MESA_NAV/tep` and `WingMPET/tep`, all `TDDT_CLIMATE_ROOT/climate_dataset/openmeteo_<N>h.csv` files, and the generated active-forcing pointer. External source package roots, surrounding resource contracts, unrelated climate files and library FMUs are never deleted.

### 20.2 Reset switches

| Switch | Meaning |
|---|---|
| `--dry-run` | Print the exact reset plan and delete nothing. |
| `--no-external` | Delete TDOC runtime/knowledge/reports only; leave external generated datasets untouched. |
| `--output PATH` | Write the reset audit to a custom path; default is `reports/reset/RESET_REPORT.json`. |
| `--refresh-external` | After the safe purge, run the official `prepare_all.py` pipeline to rebuild CRP/TEP/SARG/current climate forcing and rerun preparation preflights. |
| `--build-fmus` | With `--refresh-external`, force rebuilding all bundled production FMUs before any internet-dependent dataset acquisition: `MESA_NAV.fmu`, `WingMPET.fmu`, `MicroMetTwin.fmu`, `ArduPilotController.fmu`, and `JSBSimPhoenix.fmu`. |
| `--build-fmus-refresh` | Implies `--build-fmus`; after successful FMU compilation, delete only reproducible build caches/staging (`build/`, `.venv-build`) while preserving final FMUs, source, configs and scripts. |
| `--climate-hours N` | Horizon passed to refresh preparation; default `24`, e.g. `72`. |
| `--crp-clusters N` | CRP cluster count passed to refresh preparation; default `32`. |
| `--historical-start/--historical-end` | Historical CRP source window passed to refresh preparation. |
| `--refresh-crp-sources` | Force refresh of CRP source datasets during `--refresh-external`. |
| `--no-download` | With `--refresh-external`, rebuild/reuse persisted sources without network access. |
| `--refresh-timeout-s N` | Optional timeout for the entire purge+refresh preparation phase; `0` (default) disables the timeout. Live stage/deletion progress is still printed. |

After a successful non-dry reset, `runtime/` is recreated empty and the only newly generated report is the reset audit. No subsequent `prepare`/`refresh` is required merely to distribute the clean package.

Examples:

```bash
# Clean lightweight release state only
tddt-tdoc --config configs/tdoc.yaml reset

# Purge generated external datasets, then rebuild them with a 72-hour climate horizon
tddt-tdoc --config configs/tdoc.yaml reset --refresh-external --climate-hours 72

# Optional hard bound for the whole refresh while keeping live progress
tddt-tdoc --config configs/tdoc.yaml reset --refresh-external --refresh-timeout-s 3600
```

Rebuild every bundled FMU before any internet-dependent dataset acquisition and then remove reproducible build caches:

```bash
tddt-tdoc --config configs/tdoc.yaml reset \
  --refresh-external \
  --build-fmus \
  --build-fmus-refresh
```

The authoritative package roots are taken only from `configs/environment.sh`; the production execution FMUs are rebuilt by `ardupilot_JSBsim_v20260914_1308/build_production_fmus.sh`, Climate by `climate_twin_v20260911_0922/scripts/build_fmu.sh`, and Layer-2 Twins by `layer2_common/scripts/build_all.sh`.



## 18.10 Mission reporting detail explorer and complete 2-D projection

After an offline mission, `MISSION_MANAGEMENT_DASHBOARD.html` includes the core mission graphs plus separate 2-D time-series figures for the scalar sections that back the `MISSION_ROUTE_3D.html` decision hover: `time_location`, `mission`, `uav_navigation`, `flight_state`, `sensors`, `actuators` when present, `climate`, and `layer5_decision`.

Both HTML reports contain a **Cycle Detail Explorer**. Select one cycle, optionally search by field/value, and enable `show zero / false` or `show null / empty` only when those default values are needed. This prevents long runs of zero-valued diagnostic fields from obscuring useful values while preserving the complete information. The raw complete point payload remains `DECISION_POINT_DETAILS.json.gz`, and `MISSION_DETAIL_TIMESERIES.csv` contains the flattened scalar detail fields per cycle.

Layer-4 objective plots use the complete mission elapsed-time range. A missing objective sample means no selected feasible Layer-4 candidate supplied that objective at the cycle; it is intentionally left as a gap and must not be interpreted as zero cost.

## 18.11 Offline mission cycle-budget semantics

`--offline-max-cycles N` is a **hard safety upper bound**, not a requested number of cycles that must always execute. With the default value `0`, TDOC sets the upper bound to:

```text
reference_cycle_count + offline_terminal_correction_cycles
```

The mission terminates immediately when the explicit `touchdown` state satisfies goal and AGL criteria. The console therefore prints the current cycle separately from `budget<=N`, and `MISSION_SUMMARY.json` records `cycle_budget_max`, `cycles_completed`, `unused_cycle_budget`, and `termination_reason`. Continuing after successful touchdown is intentionally prohibited because it would create non-mission post-landing samples.

## 18.12 Known external terrain masked-value warning

The external Climate Twin can emit `UserWarning: converting a masked element to nan` from `python/terrain_truth.py` while it handles a masked/NoData terrain sample. TDOC does not patch or vendor that external source. The Layer-2 adapter filters only this exact warning from console output, records it under `MicroMetTwin.provenance.tdoc_external_warning_filter`, and re-emits all unrelated warnings unchanged. The Climate packet's own quality/validity remains authoritative.

# 24. MPC participation and explicit ONLINE training

## 24.1 MPC participation metrics

Mission execution writes:

```text
reports/offline/mission/MPC_PARTICIPATION.json
```

The Layer-4 section reports invocation ratio, optimizer/tube-MPC participation, feasible-candidate availability, verified-candidate availability, and advisory use. The Layer-5 section reports invocation ratio, MPC first-move participation, HOLD count, FINAL ratio, TDOC feedback acceptance, and demonstrated control-effect ratio. **MPC participation is not equivalent to physical actuation.**

The same evidence is embedded in each cycle under:

```text
provenance.mpc_participation
```

and is summarized by the generic report generator under:

```text
mpc_participation
```

## 24.2 Finalize OFFLINE_SE knowledge

At the terminal boundary of the official training workflow TDOC calls the external Layer-5 API:

```text
Layer5Engine.finalize_offline_episode(...)
```

The external Layer-5 KStore performs SS→SETD staging/verification/atomic publication. TDOC then loads/verifies the committed SETD and writes only an immutable handoff descriptor:

```text
runtime/knowledge/handoff/offline_latest.json.gz
```

The handoff contains SETD package identity/version/hash and the source offline ledger hash; it is **not** a replacement knowledge store.

## 24.3 Explicit online training from the main CLI

```bash
tddt-tdoc --config configs/tdoc.yaml train-online \
  --online-cycles 10
```

This command runs the official workflow with `--online-training`. A valid finalized offline SETD is mandatory.

Reuse an existing finalized offline episode:

```bash
tddt-tdoc --config configs/tdoc.yaml train-online \
  --reuse-existing-offline-knowledge \
  --online-cycles 10
```

Bind a specific TDOC handoff:

```bash
tddt-tdoc --config configs/tdoc.yaml train-online \
  --reuse-existing-offline-knowledge \
  --offline-knowledge-manifest runtime/knowledge/handoff/offline_latest.json.gz \
  --online-cycles 10
```

## 24.4 Explicit online training from the workflow CLI

```bash
./scripts/run_training_workflows.sh \
  --online-training \
  --online-cycles 10
```

Options:

| Switch | Meaning |
|---|---|
| `--online-training` | Marks `ONLINE_JSBSIM` as an actual training continuation and makes validated offline SETD reuse mandatory. |
| `--offline-knowledge-manifest PATH` | Selects a specific TDOC handoff manifest; default is `runtime/knowledge/handoff/offline_latest.json.gz`. |
| `--skip-offline` | Reuses a previously finalized offline knowledge package instead of running a new offline episode. |
| `--online-cycles N` | Maximum consecutive online iterations in continuous mode; not a mission count. |
| `--online-episodes N` / `--online-missions N` | Repeat complete origin-to-destination online episodes. |
| `--online-max-cycles-per-episode N` | Safety cap for each online episode. |
| `--online-origin-tolerance-m M` | Verify that each episode actually begins near the authoritative origin. |
| `--online-goal-tolerance-m M` | Horizontal destination tolerance. |
| `--online-touchdown-altitude-m M` | Relative/AGL touchdown altitude threshold. |
| `--online-validation-fixture PATH` | Uses validation-only observation evidence; it never authorizes actuation. |

The online summary records:

```text
online_training_contract.offline_knowledge_loaded_all
online_training_contract.setd_package_ids
online_training_contract.live_ptlib_cycles
online_training_contract.runtime_coverage_ratio
online_training_contract.layer7_ok_cycles
online_training_contract.layer7_coverage_ratio
online_training_contract.strict_cycle_coverage
online_training_contract.episode_contract_ok
online_training_contract.contract_ok
online_training_contract.validation_contract_ok
```

If SETD is absent, invalid, or does not match the TDOC handoff package identity, TDOC holds Layer 5 and therefore does not invoke Layer 6/PT_LIB for training.


## Online training orchestration correction — v20260904_1028

- `train-online` auto-reuses `runtime/knowledge/handoff/offline_latest.json.gz` when it already exists; use `--run-offline-first` to force a fresh offline episode or `--reuse-existing-offline-knowledge` to require reuse.
- TDOC-owned mutable KStore/state paths from an older `TDOC_vYYYYMMDD_HHMM` shell are rebased to the current release when `configs/environment.sh` is sourced; genuine custom paths are preserved.
- `reports/online/ONLINE_JSBSIM_SUMMARY.json` and `ONLINE_ORCHESTRATION_DIAGNOSTICS.json` are created even when online training is stopped before Layer6.
- Docker `Up` status or Compose `sleep infinity` is not accepted as execution readiness. Layer6 requires PT_LIB `prepare`, `connect`, and non-empty `io_snapshot` evidence and rejects explicit negative readiness. TDOC does not directly start Docker processes.
- Required Layer5 companion: `layer5_v20260909_1144` (`2026.9.9.1144`). Its valid fail-closed OFFLINE_SE HOLD decisions are recorded as non-actuating knowledge so a HOLD-dominated single episode can finalize SS/SETD.
- Layer4 remains `layer4_v20260907_0608`; its unvalidated Phoenix action bridge remains fail-closed. Layer7 remains `layer7_v20260901_0921`; no Layer7 defect was evidenced because the supplied failed online run never reached Layer7.

## 22. Online episode/session/reporting semantics — v20260904_1216

Continuous online training:

```bash
tddt-tdoc --config configs/tdoc.yaml train-online --online-cycles 100
```

Here `100` is a maximum iteration count only. Repeated complete online missions:

```bash
tddt-tdoc --config configs/tdoc.yaml train-online \
  --online-episodes 100 \
  --online-max-cycles-per-episode 320
```

`--online-missions` is an alias for `--online-episodes`. Each episode uses a fresh Layer6/PT_LIB session boundary, verifies its first live geographic position against the origin, and terminates only on destination+touchdown evidence or the safety cap. The same verified offline SETD handoff remains the knowledge prerequisite for all episodes in the invocation.

Layer6 performs a bounded one-time PT_LIB session recovery only when a snapshot explicitly reports runtime failure. It does not directly issue Docker commands. A metadata-only snapshot is held as invalid evidence.

Online reports use every persisted `workflow-online_jsbsim-*` cycle rather than only the final cycle. `reports/online/visualization/3d/tdoc_route_3d.html` uses live Layer6/PT_LIB geographic positions when available and overlays the full offline reference route. `reports/online/ONLINE_CYCLE_TIMELINE.csv` records Layer6/Layer7 coverage cycle by cycle.

## Online runtime performance and dependency revision — v20260904_2120

Use `layer5_v20260909_1144` and `pt_lib_v20260914_1308` with this TDOC release. Layer 4 remains `layer4_v20260907_0608` and Layer 7 remains `layer7_v20260901_0921` because the analyzed failures were not defects in their algorithms: Layer 4 correctly rejected stale-climate candidates and Layer 7 correctly returned `NO_CHANGE` for non-improving/static evidence.

During a healthy online episode, `prepare` and `connect` are episode/session operations, **not per-cycle operations**. `io_snapshot_session()` is the per-cycle PT_LIB read boundary. Explicit stale/disconnected evidence may trigger the configured bounded recovery and a new session generation.

ONLINE_JSBSIM climate requests are automatically retimed into the active Climate Twin forcing window. If no valid forcing window is available, online training stops before Layer 6 with a `NOT_READY` report rather than running with an invalid MicroMetTwin timestamp.

## Online mission auto-cycle budget and performance report — v20260905_1056

Automatic mission safety cap:
```bash
tddt-tdoc --config configs/tdoc.yaml train-online \
  --online-missions 100 \
  --online-max-cycles-per-episode-auto
```
`--online-max-cycles-per-episode-auto` requires `--online-episodes`/`--online-missions`. It derives a bounded safety cap from the latest offline mission baseline when available, otherwise from route geometry and configured nominal speed. The automatic cap is reported at mission start and in each episode's `cycle_budget` metadata.

Online performance outputs:
- `reports/online/ONLINE_FLIGHT_PERFORMANCE.json` — mission-level distance/time/energy KPIs.
- `reports/online/ONLINE_FLIGHT_PERFORMANCE.html` — human-readable KPI dashboard.
- `reports/online/ONLINE_FLIGHT_PERFORMANCE_TIMESERIES.csv` — per-cycle live position, goal distance, path distance, simulator time, wall-cycle time, Layer-6 latency, and battery telemetry.

A mission episode is an execution repetition, not a Layer-5 retraining episode. Persistent online learning authority remains Layer 7.

## Phoenix online decision / actuator state — v20260905_1555

Every online decision now records live attitude, airspeed/groundspeed/climb, ArduPilot `SERVO_OUTPUT_RAW` for SERVO1..4, and command-based estimates of elevon angle / rotor speed when Layer5 Phoenix limits are available. Estimated angle/RPM values are explicitly marked as not measured.

`progress=0` is not overwritten when the live position remains stationary. Inspect `motion_state`, Layer5 `operational_mode/decision_reason`, Layer6 actuation and `progress_diagnostic` to distinguish `HOLD/no actuation` from actual motion.

The external-controller ownership and PT_LIB call sequence are documented in `docs/PTLIB_EXTERNAL_INTELLIGENCE_INTEGRATION_v1555.md`.

## Online control readiness — v20260905_1846

Normal control-training:
```bash
tddt-tdoc --config configs/tdoc.yaml train-online \
  --online-missions 1 \
  --online-max-cycles-per-episode-auto
```
Before cycle 1 TDOC validates the external Layer5/Phoenix actuation bridge. If it is not ready, the command returns non-zero and records the blockers in `reports/online/ONLINE_CONTROL_READINESS.json`. TDOC never fabricates the Layer4-5D → Phoenix-4D map.

Explicit observation-only validation:
```bash
tddt-tdoc --config configs/tdoc.yaml train-online \
  --online-missions 1 \
  --online-max-cycles-per-episode-auto \
  --online-observation-only
```
This mode validates PT_LIB live telemetry, Layer6 and Layer7 participation without claiming control-training success, destination progress, or authorized actuation.

## Online nominal-control commissioning — v20260905_1908

Normal `train-online` automatically attempts one bounded held-SITL commissioning when `online_control_readiness.nominal_control_ready=false` and `layers.online_training.auto_commission_if_not_ready=true`.

```bash
tddt-tdoc --config configs/tdoc.yaml train-online \
  --online-missions 1 \
  --online-max-cycles-per-episode-auto
```

`--no-online-auto-commission` disables this automatic attempt and preserves strict pre-existing-readiness behavior.

Commissioning output: `reports/online/ONLINE_CONTROL_COMMISSIONING.json`.

Runtime certificate while the run is active: `runtime/control/phoenix_control_commission.json`.

The certificate validates the nominal pilot-domain -> ArduPilot -> SERVO_OUTPUT_RAW path only. It does not authorize direct PWM or non-zero qLPV correction dynamics.

`--online-observation-only` is validation-only: it does not require mission progress or actuation and therefore does not use the no-actuation stall abort guard.


## Demo-aligned PT_LIB preparation — v20260905_2041

Normal online control training automatically runs the PT_LIB pre-control sequence used by `python3 -m pt_lib.integration_demo_cli --config config/pt_lib_sitl.yaml` before cycle 1. The preparation includes lifecycle prepare/connect, network validation, precheck, FBWA, ground-home, arm, GNSS-denied readiness, trim acquisition and a final held-physics network check. Bounded commissioning follows on the same persistent session. Startup/commissioning time is reported separately from per-cycle latency. `--online-observation-only` prepares transport only and does not require or claim actuation.

## Online PT_LIB logging and command correlation (v20260906_0810)

When `TDDT_PTLIB_ROOT/config/pt_lib_sitl.yaml` uses a relative `logging.directory` such as `logs`, TDOC resolves that path against `TDDT_PTLIB_ROOT` during PT_LIB bootstrap and pins the external logger to an absolute path. This preserves the same log location as direct execution from the PT_LIB package root.

Expected external PT_LIB evidence during `train-online`:

```text
$TDDT_PTLIB_ROOT/logs/communication.jsonl
$TDDT_PTLIB_ROOT/logs/data_exchange.jsonl
```

Every authorized Layer6 write also records `command_dispatch` in TDOC cycle evidence. The record correlates the TDOC transaction, Layer5 decision, PT_LIB actuator command, actuator feedback, and sensor observation identifiers when the PT_LIB logger exposes those identifiers.

Each `train-online` invocation writes a new atomic run-scoped summary at:

```text
reports/TRAINING_WORKFLOW_SUMMARY.json
reports/online/ONLINE_TRAINING_WORKFLOW_SUMMARY.json
```

The summary contains a unique `run_id` and invocation arguments so stale reports from previous Offline or Online invocations can be distinguished immediately.

## TDOC↔PT_LIB rate synchronization — v20260906_1234

The decision loop and actuator-transport loop are intentionally decoupled. Layer5 still owns every FINAL pilot-domain decision; PT_LIB only refreshes the latest authorized `[aileron,elevator,throttle,rudder]` command until its TTL expires.

### Automatic mode

```yaml
rate_sync:
  enabled: true
  mode: auto
```

Auto mode reads PT_LIB `control_boundary_rate_hz()` when available, bounds it by `auto.min_ptlib_hz`/`auto.max_ptlib_hz`, measures the effective TDOC cadence with EWMA, and computes a bounded `command_ttl_s`.

### Manual mode

```yaml
rate_sync:
  enabled: true
  mode: manual
  manual:
    tdoc_decision_hz: 1.0
    ptlib_control_hz: 10.0
    command_ttl_s: 8.0
```

The PT_LIB refresh rate must remain sufficiently faster than the RC-override timeout; the default safeguard requests at least six refreshes per 3-second timeout. A stale command or repeated stream fault triggers release rather than indefinite replay.


## FMI online runtime (v20260909_1144)

`ONLINE_JSBSIM` no longer requires Docker containers. `TDDT_PTLIB_ROOT` must resolve `pt_lib_v20260914_1308`, and `EXT_FMU_SIM_ROOT` must resolve the `FMU/` directory containing exactly the compatible `ArduPilotController.fmu` and `JSBSimPhoenix.fmu` artifacts. TDOC delegates the online command sequence to Layer5/PT_LIB: prepare, set initial geospatial state before connect, connect, precheck, FBWA, HOME, ARM, GNSS-denied, trim, environment, then pilot-domain streaming through `send_pilot_command`. ArduPilot remains the actuator mixer owner; direct PWM and direct JSBSim actuator injection remain prohibited. The Offline path remains `Layer5 -> TDOC -> Layer2/WingMPET` and never depends on PT_LIB or `EXT_FMU_SIM_ROOT`.

Online training reuses the finalized Offline SETD through TDOC's compact handoff manifest and Layer5 KStore identity; it does not bulk-load raw Offline mission records into the real-time loop.


## TDOC-owned Online guidance sequence (2026-09-10)

`configs/online_guidance_sequence.yaml` is the authoritative TDOC orchestration policy for Online PT_LIB lifecycle ordering. TDOC/RuntimeScheduler enforces `prepare -> set_initial_geospatial_state -> connect -> precheck -> set_mode(FBWA) -> set_home -> arm -> enable_gnss_denied -> acquire_trim -> set_environment -> control_loop -> release_control -> close`. The sequence is derived from `pt_lib_v20260914_1308/scripts/random_flight_demo.py`, but TDOC uses strict fail-closed precheck/trim for control training. Layer5 remains the FINAL decision owner; PT_LIB remains the FMI master; `ArduPilotController.fmu` remains the sole mixer/actuator authority; commands are sent only through `PTLibFmiClient.send_pilot_command()` and direct PWM/direct JSBSim actuator injection are prohibited.

## RTMO Layer4 fast-path isolation (problem 15)

When `tdoc.rtmo.enabled=true` and `learning_mode=ONLINE_JSBSIM`, full Layer4 prediction/full-fidelity verification is not recomputed synchronously in the >=10 Hz fast control transaction. `RTMOL4ArtifactGate` either reuses a previously completed verified Layer4 artifact that passes phase/version/freshness/state-envelope gates, or returns fail-closed `RTMO_L4_ARTIFACT_PENDING` while a refresh runs on the separate RTMO refresh lane. No synthetic candidate, `FINAL`, PWM, motor, or elevon command is generated by this mechanism. Offline single-episode training is unchanged and continues to invoke full Layer4 on each Offline cycle.

## RTMO Layer-4 certificate guard (Problem 17)

When `tdoc.rtmo.l4_artifacts.require_live_certificate_guard: true`, Online 11-phase readiness requires the live Layer4 FF certificate bank in addition to Offline CSV evidence. New `Layer4-FF-certificate-v4` rows must carry mission-reference freshness, model/parameter/context/scenario integrity hashes and state/action envelopes. Legacy certificate rows are not automatically upgraded. A phase without a reusable v4 certificate remains fail-closed and must obtain a new FF verification/certificate before fast-path reuse.

## Full-fidelity verification workspace isolation

TDOC full-fidelity Layer-3 replay evidence is persisted under `runtime/layer4_verification/runs/<run>/episodes/<episode>/cycle_<N>/phase_<phase>/candidate_<id>/native/`; candidate IDs alone are not persistent workspace keys. Each namespace contains compressed `workspace_identity.json.gz` provenance and cannot restore SS-KStore/provenance/snapshots from another run, episode, cycle or phase.


### Problem-19 qLPV actuator identification

Online auto-commissioning now requests `PTLIB-Phoenix-control-commission-v2`. The certificate performs bounded held-SITL effective actuator identification before Layer5 binds a simulation-only actuator-local qLPV model. The path remains Layer5 pilot-domain → PT_LIB → ArduPilot mixer → JSBSim; direct PWM/motor/elevon injection is forbidden. If dynamic identification or exact qLPV binding fails, `qlpv_nonzero_correction_ready=false` remains fail-closed while nominal commissioned control can remain available.

## RTMO live capability registry
During Offline mission execution TDOC writes `runtime/rtmo/capability_registry.json.gz` directly from transaction results. Online RTMO consumes this registry with the live Layer4 certificate bank; `reports/offline/mission/*` is not a release authority. Do not delete/reset runtime between the finalized Offline handoff and Online execution.

## Problem 22 — hover Full-Fidelity verification bridge

`Layer5-Phoenix-offline-model-certificate-v3` adds `phase_throttle_paths.hover` for the simulation-only Layer4→WingMPET Full-Fidelity bridge. Hover uses a bounded pilot-request interval `[0.0, 0.15]`; this qualifies command mapping only and never substitutes for Full-Fidelity physical feasibility. Forward-flight phases continue to use the generic throttle neighborhood around the model trim. The mission phase is supplied by TDOC and is not inferred from throttle value.

### Transition-back Full-Fidelity verification bridge (Problem 23)

The offline WingMPET verification-model certificate contains a phase-scoped `phase_throttle_paths.transition_back` command-mapping envelope `[0.20, 0.42]`; passing this bridge only authorizes Full-Fidelity replay and never claims physical feasibility, Online readiness, or direct actuation.

### Solution 1 — Offline mission completion versus control readiness

`mission_complete` reports geometric/terminal mission completion, while `offline_control_ready` reports reusable control knowledge and is true only when every required controlled phase contains at least one same-cycle `L4 verified + L5 FINAL + Layer2 control-effect` proof; HOLD/state-propagation never counts as control learning.

### Solution 2: vertical_takeoff / hover joint-proof seed

During OFFLINE_SE Full-Fidelity verification, `vertical_takeoff` and `hover` use a Layer5-owned simulation-only nominal collective derived from the Phoenix analytic hover equilibrium plus the bounded margins in `layer5_v20260911_1510/configs/configuration_phoenix.yaml`; the seed has no authority unless the same cycle passes Layer4 FF verification, Layer5 FINAL, and Layer2 physical control-effect.

### Solution 3: vertical_takeoff Full-Fidelity bridge

`vertical_takeoff` uses a phase-specific simulation-only command-mapping certificate whose operating point must carry Phoenix source-motor-law force-balance provenance.  Missing provenance, an out-of-envelope request, or invalid mapping fails closed before Full-Fidelity replay.  Passing the bridge never implies physical feasibility, Online readiness, or actuator authority.

### Solution 4 — Hover Full-Fidelity physical mapping

For `tdoc_phase=hover`, the OFFLINE verification certificate requires a Phoenix source-motor-law hover force-balance operating point and uses a phase-specific neutral elevon trim `[0,0] rad`; the bridge authorizes only WingMPET Full-Fidelity replay and never Online actuation or direct PWM.

## Solution 5 hover operating-point contract
For `hover`, TDOC passes same-cycle air-density, battery-SOC, and climate-fingerprint context to the Layer-5 Phoenix specialization. The hover operating point is force-balance-derived and the effective-action normalization is explicitly `pilot_throttle_norm -> motor_norm -> omega_cmd -> thrust`; invalid environment/battery context fails closed and does not fall back to the forward-flight nominal tracker.

## Solution 6 — Regime-aware Layer5 bridge
TDOC propagates same-cycle Phoenix operating context for `vertical_takeoff`, `hover`, `transition_forward`, `transition_back`, and `vertical_landing`.
Phase-specific Full-Fidelity command-mapping certificates cover those VTOL regimes while keeping WingMPET Full-Fidelity as the physical feasibility authority.
No direct PWM, synthetic FINAL, or TDOC-owned flight controller is introduced.

## Solution 7 hover certificate contract
Hover Full-Fidelity command mapping requires `Layer5-Phoenix-hover-command-map-v2` inside the OFFLINE model certificate v4. Reuse is allowed only when phase, Phoenix profile hash, airframe-binding hash, WingMPET FMU hash, effective climate fingerprint, current hover state envelope, and action envelope match. Legacy hover certificates (including the obsolete 0.05 operating point) fail closed and are not upgraded in place.

## Solution 8 — Authoritative WingMPET physical verdict
During TDOC-owned Layer4 Full-Fidelity verification, WingMPET op27 is the non-bypassable physical authority. Mapping certificates only authorize replay; they never establish physical feasibility. Every replay row, final op27 output, and recorded op27 substep must remain VTOL-feasible and must consume the requested physical action. Any failure keeps the candidate unverified.

## Solution 9 — PT_LIB demo authority boundary

`pt_lib_v20260914_1308/scripts/random_flight_demo.py` is a SITL diagnostic/sanity experiment and a lifecycle reference only; its randomized throttle/aileron/elevator/rudder ranges are not operational control envelopes and must never be imported into Layer5 or TDOC control policy. Online operational pilot-domain commands originate only from a `Layer5 FINAL` decision and are dispatched through `PTLibFmiClient.send_pilot_command()`. PT_LIB remains the FMI master and `ArduPilotController.fmu` remains the mixer/actuator authority; direct PWM and direct JSBSim actuator injection remain prohibited.

## Solution 10: native startup diagnostics
`Loaded defaults from ...`, `validate_structures:...: Validating structures`, and `Skipping port (null)` are classified as diagnostic-only native startup information. Read `reports/online/ONLINE_STARTUP_DIAGNOSTICS.json`, `ONLINE_PTLIB_PREPARATION.json`, `ONLINE_CONTROL_COMMISSIONING.json`, and `ONLINE_CONTROL_READINESS.json` for structured readiness. Console text is never a readiness authority.

## Solution 11 — RTMO same-cycle joint-control proof authority

Production RTMO phase capability no longer combines Layer-4 verification and Layer-5 FINAL evidence from different cycles.  For every controlled mission phase, the live capability registry must contain at least one same-cycle joint proof:

```text
Layer4 Full-Fidelity verified
AND Layer5 FINAL
AND accepted Layer2 control effect
```

The joint proof is recorded in `runtime/rtmo/capability_registry.json.gz` as `joint_control_proof_cycles`.  In `RTMO_PHASE_CAPABILITY.json`, controlled phases expose `same_cycle_joint_control_proof` and `joint_control_proof_cycles`.  Missing proof adds blocker `no_same_cycle_joint_control_proof_for_phase`.  Passive boundary phases (`on_ground`, `touchdown`) retain their boundary-evidence semantics.

This is fail-closed and does not authorize synthetic FINAL, bypass Full-Fidelity verification, or relax certificate/execution guards.

## Solution 12 — Vertical Full-Fidelity certificate issuance

For `vertical_takeoff` and `hover`, a reusable Layer4 certificate is issued only after a current successful WingMPET Full-Fidelity replay. The certificate must use schema `Layer4-FF-certificate-v4`, issuance contract `Layer4-FF-vertical-certificate-issuance-v1`, contain model/parameter/climate/scenario integrity hashes plus state/action envelopes, and be durably committed/read back from the configured certificate bank. A mapping certificate or a boolean `verified` claim alone cannot create a takeoff/hover FF certificate. If persistence fails, TDOC marks the candidate `UNVERIFIED` with `ff_certificate_issuance_failed`. No direct PWM or synthetic FINAL is introduced.

## Solution 13 — Offline handoff consistency

The Offline→Online handoff enforces `control_knowledge_valid => phase_control_coverage_complete` and `valid_setd => control_knowledge_valid && phase_control_coverage_complete`. `source_control_knowledge_valid_claim` is audit-only; Online reuse must use the normalized `control_knowledge_valid` and `valid_setd` fields. `OfflineKnowledgeHandoff.resolve()` fails closed with `offline_knowledge_manifest_internal_inconsistency` for contradictory historical manifests, even when their handoff hash is valid.


## Solution 14 — Layer5 finalization monotonic control-validity input

TDOC must pass `knowledge_quality.control_knowledge_valid` and `knowledge_quality.phase_control_coverage.all_required_control_phases` explicitly when finalizing OFFLINE knowledge. Layer5 treats missing values as false and cannot infer reusable control knowledge from aggregate counters alone. This preserves fail-closed Offline→Online semantics.

## Solution 15 — OnlineStart reusable Offline-knowledge gate

Before Online training can initialize climate/PT_LIB/RTMO, TDOC validates the reusable Offline handoff with `OfflineKnowledgeHandoff.validate_online_start()`. Reuse requires `valid_setd`, successful and committed finalization, valid control knowledge, and consistent complete phase coverage. TDOC then verifies that the currently loaded Layer5 SETD package has the same package id and complete phase-level control quality. Any failure stops Online startup with `VALID_FINALIZED_SETD_CONTROL_KNOWLEDGE_REQUIRED`; incomplete knowledge never becomes RTMO authority.

The structured result is written to `reports/online/ONLINE_START_KNOWLEDGE_GATE.json` during Online training. This gate is admission-only: it does not synthesize Layer4 verification, Layer5 FINAL, Layer2 control effect, certificates, or RTMO capability.

## Solution 16 — RTMO mission certification vs runtime phase release

`RTMO_MISSION_CERTIFICATION.json` reports whether all 11 phases are currently certified; a missing distant phase is a non-blocking mission-certification warning.

`TDOC-RTMO-runtime-release-v1` is the Online actuation/transition contract: the current phase must have capability before any cycle actuation, while the next phase capability is enforced when the phase transition is attempted.

`WAIT_CAPABILITY` means the current phase is not released; TDOC holds without invoking Layer6 actuation.

`next_phase_capability_blocked` means the current phase may continue but transition into the next phase is prohibited until its capability becomes available.

## Solution 2 v2 — takeoff trim consistency across FF and Offline control effect

TDOC's OFFLINE model certificate uses `Layer5-Phoenix-takeoff-command-map-v2` for `vertical_takeoff`. The certificate surface trim must match the Layer5 physics basis; mismatches fail closed with `wingmpet_verification_vertical_takeoff_physics_basis_missing`. The same phase-specific trim is passed through the Offline Layer5 physical mixer before `L5 -> TDOC -> Layer2` control-effect application, while Online ArduPilot mixer authority is unchanged.

## Solution 3 v2 — Vertical landing certificate contract

The OFFLINE model certificate must carry `phase_throttle_paths.vertical_landing.physics_basis.vertical_landing_physics_basis` using schema `Phoenix-vertical-landing-physics-basis-v1` and certificate schema `Layer5-Phoenix-vertical-landing-command-map-v1`. TDOC rejects landing FF admission with `wingmpet_verification_vertical_landing_physics_basis_missing` if the phase-specific force reference, density/SOC validity, descent/braking bounds, terminal AGL corridor authority, or pilot-to-motor mapping is absent. The certificate is mapping-only and never replaces WingMPET FF.

## Solution 4 v2 — Offline prior and phase-local Online authority

`setd_integrity_valid` is the OnlineStart authority for the finalized immutable Offline SETD package; it is independent of mission-wide phase coverage.

`offline_control_coverage_complete` reports whether every required controlled phase has phase-level proof and is used for MissionCertification/audit, not for global Online admission.

`valid_setd` is retained as a backward-compatible strict all-phase diagnostic and is not used as the canonical OnlineStart authority.

`control_knowledge_valid_by_phase` exposes the phase-scoped Offline control prior. A false value never blocks unrelated phases from starting Online, but RTMO must still block actuation/transition when the current or imminent phase lacks capability.

Climate/forcing identity remains fail-closed through the existing Offline→Online climate-alignment contract before PT_LIB commissioning.

## Online readiness taxonomy — v1.15 / P1-8

`ONLINE_CONTROL_READINESS.json` is **infrastructure-only** readiness. Its legacy `status=READY|NOT_READY` field is retained for compatibility, but `mission_executability_authority=false` and `infrastructure_status=INFRASTRUCTURE_READY|INFRASTRUCTURE_NOT_READY` make the scope explicit.

TDOC writes `reports/online/ONLINE_READINESS_TAXONOMY.json` with three independent axes:

- `INFRASTRUCTURE_READY` / `INFRASTRUCTURE_NOT_READY`: Layer5/Phoenix mapping, commissioning and control-path infrastructure only.
- `CURRENT_PHASE_RELEASE_READY` / `CURRENT_PHASE_RELEASE_NOT_READY`: current Online phase release from RTMO current-state evidence; durable/offline capability alone is insufficient.
- `MISSION_FULLY_CERTIFIED` / `MISSION_NOT_FULLY_CERTIFIED`: mission-wide certification across required phases; it does not override phase-local RuntimeRelease.

Never infer current mission executability from `ONLINE_CONTROL_READINESS.json` alone. Use the current-phase axis in `ONLINE_READINESS_TAXONOMY.json` for actuation/release decisions and the mission-certification axis for mission-wide claims.


## P1-9 First-stop attribution precedence

`provenance.decision_gate_trace.first_stop_gate` uses earliest-upstream-stop semantics. For an Online main cycle where Layer4 admission is ready but no current/reusable Layer4 artifact exists and Layer5 is HELD/not invoked, the trace reports `L4_ARTIFACT_UNAVAILABLE` with reason `no_valid_l4_artifact`; it must not report the downstream generic `L5_FINAL`. PRE_RELEASE verification and actual Layer5 gate failures retain their own attribution. This trace is diagnostic only and does not authorize control.


## P2-3 current Online observation contract

Online distinguishes visibility of the current PT_LIB/FMI plant observation from control/navigation freshness. `current_online_observation` may be present in PRE_RELEASE/HOLD and is `DIAGNOSTIC_EXECUTION_STATE` unless it can be correlated to the immediately preceding realized Layer6 execution. Only `Layer6=EXECUTED` with `actuation_executed=true` creates a `post_execution_observation`; the next cycle becomes `execution_correlated=true` only when episode/cycle adjacency holds and plant-time is present and non-regressing. Simulator/PT_LIB state is never injected into MESA: `navigation_authority=MESA_STD`, `truth_injection_to_mesa=false`.

## P2-4 — Phoenix / Layer6 claim-scope contract

`ONLINE_CONTROL_READINESS.status=READY` is an infrastructure/SITL readiness result; it is **not** a broader validation claim. TDOC writes `reports/online/ONLINE_CLAIM_SCOPE.json` independently from readiness.

For the current Phoenix profile the scope ceiling remains `SITL_SIMULATION_ONLY` while any of the source-bound claims below are false:

- `vtol_autopilot_controller_validated`
- `aerodynamics_full_envelope_validated`
- `real_aircraft_flight_validated`

A successful held-SITL commissioning may validate the external Layer5 → PT_LIB → authoritative ArduPilot mixer → JSBSim command path, but it must not change those source/evidence claims. Consumers must check `claim_scope.beyond_sitl_claims_allowed` before making any HIL/field/real-aircraft or full-envelope validation claim.
