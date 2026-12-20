# HOW_USAGE — TDDT Dynamic N-Twin Layer 4

**Package:** `layer4_v20260907_0608`  
**Python:** `>=3.10`  
**Distribution SHA-256:** `0387bd0ffa812d03a105ca7e18d17146af03987da480774bb7f3c8be5e820439`  
**Primary CLI:** `tddt-layer4` or `python -m layer4.cli`  
**Primary Python API:** `Layer4Config` + `Layer4Engine`  

This document is a complete usage reference derived from the shipped `layer4_v20260907_0608` source, configuration, examples, schemas, tests, and resources; it documents executable behavior and does not add interfaces that are absent from the package.

## 1. Architectural scope and non-commit boundary

Layer 4 consumes one atomic Layer-3 network snapshot, generates bounded what-if scenarios, predicts `W/K/G` and physical states, performs seven-objective robust chance-constrained optimization, propagates uncertainty, computes future consistency, extracts a Pareto set, screens by POD-DEIM, optionally replays top candidates through the real Layer-3/Twin runtime, and writes traceable candidate/provenance records.

- `actuator_command` is always `false`; no Layer-4 API writes a motor, servo, mixer, or autopilot command.
- `network_commit` is always `false`; predicted `W`, `K`, `G`, topology, coupling, and policy values remain hypothetical.
- `verified=true` is allowed only after an actually executed external full-fidelity replay passes all verification gates.
- The bundled qLPV, POD-DEIM, and explicit PWA artifacts are reference/test resources and must be reidentified/revalidated for aircraft deployment.

## 2. Package layout

- `src/layer4/` — Python Layer-4 library modules.
- `configs/configuration_boulder.yaml` — Default complete runtime configuration.
- `configs/environment.sh` — External-root and `PYTHONPATH` setup for the current TDDT deployment layout.
- `examples/layer3_snapshot_example.json` — Bundled atomic Layer-3 snapshot fixture for demo/testing.
- `examples/layer3_runtime_request_template.json` — Template used by external full-fidelity verification.
- `resources/state_schema.json` — Fixed qLPV state-vector schema and Layer-3 paths.
- `resources/scenario_templates.json` — Factorized action/disturbance/degradation/coupling/objective profiles.
- `resources/topology_dfa.json` — Allowed bounded topology transition classes.
- `resources/edge_model/qlpv_model.npz` — qLPV vertex arrays `A/Ba/Bd/b`.
- `resources/edge_model/qlpv_model.json` — qLPV metadata and ordering.
- `resources/rom/pod_basis.npz` — POD-DEIM screening basis.
- `resources/rom/pod_metadata.json` — POD-DEIM metadata.
- `resources/pareto/explicit_regions.json` — Validated reference explicit PWA warm-start/action proposal regions.
- `runtime/` — Generated runtime results and append-only registries; this directory is not part of the clean distribution.
- `tests/` — Regression, conformance, optimization, offline, integration, and packaging tests.

## 3. Installation and environment

### 3.1 Minimal local installation

```bash
cd layer4_v20260907_0608
python -m pip install -e .
```

Mandatory Python dependencies are `numpy>=1.24` and `PyYAML>=6.0`.

### 3.2 External TDDT roots

Environment variables override same-named values under the YAML `paths:` section.

| Variable | Expected role | Required for normal serialized-snapshot run? | Required for strict/full-fidelity path? |
|---|---|---:|---:|
| `TDDT_LAYER3_ROOT` | Layer-3 Python API and `Layer3FMURuntime` root. | No | Yes |
| `TDDT_TWINS_ROOT` | MESA_NAV/WingMPET FMUs, `twins_fmi`, Phoenix configuration, and Layer-2 TEP resources. | No | Yes |
| `TDDT_CLIMATE_ROOT` | MicroMet/Climate Twin Python and Layer-2 TEP resources. | No | Yes |
| `TDDT_TDOC_ROOT` | Strict unit/frame/semantic/time/covariance boundary used by Layer 3. | No | Yes |
| `TDDT_SARG_PACKAGE_ROOT` | SARG package root used for contract/provenance validation. | No | Strict preflight/knowledge validation |
| `TDDT_BOULDER_ROOT` | Boulder map/CRP package root used for contract/provenance validation and external VTOL/map context. | No | Strict preflight/knowledge validation |
| `TDDT_SARG_ROOT` | Generated SARG dataset root; defaults below `TDDT_SARG_PACKAGE_ROOT`. | No | Only if direct validation is required |
| `TDDT_CRP_ROOT` | Generated CRP dataset root; defaults below `TDDT_BOULDER_ROOT`. | No | Only if direct validation is required |
| `TDDT_MAP_ROOT` | Processed raster/map root; retained for deployment integration. | No | Deployment dependent |

Typical setup:

```bash
source configs/environment.sh
python -m pip install -e .
```

`Layer4Config.env_path()` resolves an external root from the environment first, then `paths.<NAME>`, expands `~` and `$VARS`, and resolves relative configured paths against the package root.

## 4. Command-line interface

### 4.1 Common invocation forms

```bash
tddt-layer4 <command> ...
# equivalent
python -m layer4.cli <command> ...
```

### 4.2 `preflight`

```bash
tddt-layer4 preflight [--config CONFIG] [--output OUTPUT] [--strict-external]
```

| Switch | Required | Default | Definition/use |
|---|---:|---|---|
| `--config` | No | `configs/configuration_boulder.yaml` | YAML configuration path loaded by `Layer4Config.from_yaml()`. |
| `--output` | No | none | Optional JSON file receiving the exact structured preflight result. |
| `--strict-external` | No | off | When set, missing external dependency roots/files make preflight fail with exit code `2`. |

Output JSON fields: `ok`, `core_resources_ok`, `external_dependencies`, `knowledge`, `strict_external`, and `note`; exit code is `0` on success and `2` when the selected preflight policy fails.

### 4.3 `run-snapshot`

```bash
tddt-layer4 run-snapshot \
  --config configs/configuration_boulder.yaml \
  --snapshot /path/to/layer3_snapshot.json \
  --output runtime/layer4_result.json
```

| Switch | Required | Default | Definition/use |
|---|---:|---|---|
| `--config` | No | `configs/configuration_boulder.yaml` | YAML configuration path for this invocation. |
| `--snapshot` | Yes | none | JSON file containing either a Layer-3 NetworkSnapshot mapping or a StepResult-like object with top-level `snapshot`. |
| `--output` | No | `runtime/layer4_result.json` | JSON destination for the serialized `Layer4Result`. |

The command prints a compact JSON summary containing `ok`, `output`, `snapshot_version`, candidate count, Pareto count, verified count, and budget; invalid input raises an error rather than silently repairing the contract.

### 4.4 `demo`

```bash
tddt-layer4 demo [--config CONFIG] [--snapshot SNAPSHOT] [--output OUTPUT]
```

| Switch | Required | Default | Definition/use |
|---|---:|---|---|
| `--config` | No | `configs/configuration_boulder.yaml` | YAML configuration path for the demo. |
| `--snapshot` | No | `examples/layer3_snapshot_example.json` | Optional replacement snapshot; when omitted the bundled test fixture is used. |
| `--output` | No | `runtime/demo_result.json` | JSON destination for the serialized demo result. |

The bundled snapshot is a test fixture and must not be treated as flight evidence or an aircraft calibration certificate.

### 4.5 `fit-rom` — offline POD-DEIM fit

```bash
tddt-layer4 fit-rom \
  --config configs/configuration_boulder.yaml \
  --snapshots /path/to/layer3/runtime/snapshots \
  --rank 8 \
  --output resources/rom/pod_basis.npz
```

| Switch | Required | Default | Definition/use |
|---|---:|---|---|
| `--config` | No | `configs/configuration_boulder.yaml` | Config used for snapshot adaptation, state encoding, rank cap, and DEIM point cap. |
| `--snapshots` | Yes | none | Directory scanned non-recursively for `*.json`; invalid snapshots are skipped and at least two valid snapshots are required. |
| `--rank` | No | `8` | Requested POD rank, capped by `edge.rom_rank_max` and the number of valid snapshots. |
| `--output` | No | `resources/rom/pod_basis.npz` | NPZ destination containing `V`, `mean`, `singular_values`, and `deim_indices`. |

The command also writes `pod_metadata.json` beside the NPZ with schema, rank, DEIM count/indices, source snapshot count, and `offline_only=true`.

### 4.6 `fit-qlpv` — offline affine qLPV identification

```bash
tddt-layer4 fit-qlpv \
  --dataset training_transitions.npz \
  --output resources/edge_model/qlpv_model.npz \
  --metadata resources/edge_model/qlpv_model.json \
  --ridge 1e-8
```

| Switch | Required | Default | Definition/use |
|---|---:|---|---|
| `--dataset` | Yes | none | Offline NPZ transition dataset containing required `X` and `X_next` plus optional `U`, `D`, and `vertex`. |
| `--output` | No | `resources/edge_model/qlpv_model.npz` | NPZ destination for fitted per-vertex `A`, `Ba`, `Bd`, and `b` arrays. |
| `--metadata` | No | `resources/edge_model/qlpv_model.json` | JSON destination for identification schema, dimensions, vertex/sample counts, ridge value, and calibration warning. |
| `--ridge` | No | `1e-8` | Nonnegative ridge regularization used in each per-vertex affine least-squares solve. |

Offline dataset shapes are `X:(N,nx)`, `X_next:(N,nx)`, optional `U:(N,na)`, optional `D:(N,nd)`, and optional integer `vertex:(N,)`; omitted `U/D/vertex` are replaced by zero-width inputs and a single vertex.

## 5. Complete YAML configuration reference

All 152 leaf values shipped in `configs/configuration_boulder.yaml` are listed below; environment variables override only the same-named `paths.*` external roots.

| Key | Shipped value | Definition/use |
|---|---|---|
| `package.version` | `2026.8.26.1723` | Package semantic build version recorded in configuration and provenance; change it only when producing a new package version. |
| `package.architecture` | `Lightweight Edge Layer 4 / DNCC-qLPV` | Human-readable architecture label used to identify the Layer-4 DNCC-qLPV realization. |
| `paths.TDDT_TWINS_ROOT` | `` | Fallback configured filesystem root for `TDDT_TWINS_ROOT`; an environment variable of the same name takes precedence. |
| `paths.TDDT_CLIMATE_ROOT` | `` | Fallback configured filesystem root for `TDDT_CLIMATE_ROOT`; an environment variable of the same name takes precedence. |
| `paths.TDDT_TDOC_ROOT` | `` | Fallback configured filesystem root for `TDDT_TDOC_ROOT`; an environment variable of the same name takes precedence. |
| `paths.TDDT_SARG_PACKAGE_ROOT` | `` | Fallback configured filesystem root for `TDDT_SARG_PACKAGE_ROOT`; an environment variable of the same name takes precedence. |
| `paths.TDDT_BOULDER_ROOT` | `` | Fallback configured filesystem root for `TDDT_BOULDER_ROOT`; an environment variable of the same name takes precedence. |
| `paths.TDDT_LAYER3_ROOT` | `` | Fallback configured filesystem root for `TDDT_LAYER3_ROOT`; an environment variable of the same name takes precedence. |
| `paths.TDDT_SARG_ROOT` | `` | Fallback configured filesystem root for `TDDT_SARG_ROOT`; an environment variable of the same name takes precedence. |
| `paths.TDDT_CRP_ROOT` | `` | Fallback configured filesystem root for `TDDT_CRP_ROOT`; an environment variable of the same name takes precedence. |
| `paths.TDDT_MAP_ROOT` | `` | Fallback configured filesystem root for `TDDT_MAP_ROOT`; an environment variable of the same name takes precedence. |
| `edge.dt_s` | `1.0` | Layer-4 prediction step in seconds; it sets the time spacing of every horizon transition. |
| `edge.horizon` | `6` | Requested online prediction horizon in steps; the effective value is clamped by `edge.horizon_max`. |
| `edge.horizon_max` | `12` | Hard upper bound on prediction steps; it prevents runtime horizon growth beyond the edge budget. |
| `edge.reduced_scenarios` | `6` | Requested number of retained scenario representatives after reduction; it is clamped by `edge.reduced_scenarios_max`. |
| `edge.reduced_scenarios_max` | `12` | Hard upper bound on reduced scenarios; it limits bounded what-if cardinality. |
| `edge.max_topology_modes` | `4` | Maximum reachable DFA topology modes evaluated per invocation; it bounds topology branching. |
| `edge.max_uq_dim` | `9` | Maximum active uncertainty dimensions propagated by cubature; it bounds `2*n_u` sigma-point work. |
| `edge.rom_rank_max` | `10` | Maximum POD rank allowed by offline ROM fitting; it bounds reduced-state dimension. |
| `edge.deim_points_max` | `10` | Maximum DEIM interpolation points used by the ROM; it bounds nonlinear interpolation work. |
| `edge.top_k_ff_max` | `3` | Hard upper bound on candidates allowed into full-fidelity replay; it caps expensive verification. |
| `edge.cpu_budget_ms` | `1800.0` | Maximum allowed Layer-4 elapsed CPU time in milliseconds used by the budget conformance check. |
| `edge.memory_budget_mb` | `192.0` | Maximum Layer-4 per-invocation incremental peak working-set in MiB; whole-process RSS is diagnostic only. |
| `edge.memory_sample_interval_ms` | `10.0` | Sampling interval for the low-overhead per-invocation RSS probe. |
| `edge.energy_budget_j` | `50.0` | Maximum estimated compute energy in joules used by the budget conformance check. |
| `edge.raw_scenarios_max` | `2048` | Maximum raw Cartesian-product scenarios generated before reduction; it prevents unbounded scenario enumeration. |
| `edge.estimated_cpu_power_w` | `8.0` | Assumed CPU power in watts used to estimate compute energy when board telemetry is unavailable. |
| `snapshot.require_atomic_kind` | `true` | When true, reject a provenance `snapshot_kind` that is neither absent nor `atomic_layer3_network_snapshot`. |
| `snapshot.require_boundary` | `true` | When true, require Fast, Meso, or Slow Layer-3.3 synchronization-boundary evidence in provenance. |
| `snapshot.allow_missing_declared_hash` | `true` | When true, accept a snapshot without a declared hash while still computing the canonical Layer-4 SHA-256 digest. |
| `snapshot.hash_algorithm` | `sha256` | Configured hash label for the snapshot contract; the implementation uses canonical SHA-256 hashing. |
| `knowledge.consume_layer3_guidance_first` | `true` | Documents that Layer-3 guidance is authoritative for TEP/CRP/SARG-derived runtime knowledge. |
| `knowledge.validate_external_sarg_crp` | `true` | Documents that direct SARG/CRP roots may be checked for contract/provenance compatibility. |
| `knowledge.use_direct_dataset_only_for_prior_and_provenance` | `true` | Documents that direct datasets must not replace Layer-3 selection and may only support priors/provenance. |
| `scenario.templates_file` | `resources/scenario_templates.json` | Relative JSON path defining action, disturbance, degradation, coupling, and objective-profile scenario factors. |
| `scenario.topology_file` | `resources/topology_dfa.json` | Relative JSON path defining the allowed bounded DFA topology transition classes. |
| `scenario.distance_weights.action` | `1.0` | Configured scenario-distance weight for the `action` feature family; it is retained as scenario-reduction policy metadata. |
| `scenario.distance_weights.disturbance` | `0.6` | Configured scenario-distance weight for the `disturbance` feature family; it is retained as scenario-reduction policy metadata. |
| `scenario.distance_weights.degradation` | `1.2` | Configured scenario-distance weight for the `degradation` feature family; it is retained as scenario-reduction policy metadata. |
| `scenario.distance_weights.topology` | `1.5` | Configured scenario-distance weight for the `topology` feature family; it is retained as scenario-reduction policy metadata. |
| `scenario.ood_probability_boost` | `1.5` | Multiplier applied to conservative/degraded cases when Layer-3 CRP evidence reports out-of-distribution context. |
| `scenario.topology_change_step` | `1` | Horizon step at which a non-nominal topology mode starts replacing the current topology. |
| `scenario.reduction_swap_iterations` | `2` | Maximum bounded local-swap passes used by the probability-weighted medoid reducer. |
| `scenario.reduction_swap_pool` | `64` | Maximum high-probability scenario pool considered for local medoid swaps. |
| `trust.forgetting_factor` | `0.96` | Discount factor applied to Beta pseudo-count history at each trust-prediction step. |
| `trust.epsilon_u` | `1e-06` | Small positive denominator guard used when converting uncertainty to trust evidence. |
| `trust.eta_reference` | `1.0` | Reference evidence scale used to clip normalized Beta evidence to `[0,1]`. |
| `trust.alpha0` | `2.0` | Initial positive Beta pseudo-count used to reconstruct trust state from current Layer-3 weights. |
| `trust.beta0` | `1.0` | Initial negative Beta pseudo-count used to reconstruct trust state from current Layer-3 weights. |
| `trust.freshness_decay_per_s.default` | `0.02` | Fallback exponential freshness-decay rate per second for `default` when the snapshot does not provide enough age/freshness evidence. |
| `trust.freshness_decay_per_s.MESA_NAV` | `0.02` | Fallback exponential freshness-decay rate per second for `MESA_NAV` when the snapshot does not provide enough age/freshness evidence. |
| `trust.freshness_decay_per_s.WingMPET` | `0.02` | Fallback exponential freshness-decay rate per second for `WingMPET` when the snapshot does not provide enough age/freshness evidence. |
| `trust.freshness_decay_per_s.MicroMetTwin` | `0.0005555555555555556` | Fallback exponential freshness-decay rate per second for `MicroMetTwin` when the snapshot does not provide enough age/freshness evidence. |
| `trust.uncertainty_growth_per_s` | `0.01` | Linear future uncertainty-growth rate used in trust evidence prediction. |
| `coupling.forgetting_factor` | `0.98` | Forgetting factor of the per-edge FF-RLS coupling estimator. |
| `coupling.initial_covariance` | `10.0` | Initial scalar FF-RLS parameter covariance for each coupling edge. |
| `coupling.default_bounds` | `[0.0,1.0]` | Fallback `[lower,upper]` projection interval for coupling strengths when Layer-3 slow policy supplies no edge-specific bound. |
| `coupling.scenario_delta_decay` | `0.95` | Per-step decay multiplier applied to scenario coupling perturbations. |
| `qlpv.model_file` | `resources/edge_model/qlpv_model.npz` | Relative NPZ path containing qLPV `A`, `Ba`, `Bd`, and `b` vertex arrays. |
| `qlpv.metadata_file` | `resources/edge_model/qlpv_model.json` | Relative JSON path describing qLPV vertices and state/action/disturbance ordering. |
| `qlpv.action_dim` | `5` | Expected hypothetical action-vector dimension; it must match the qLPV model and scenario templates. |
| `qlpv.disturbance_dim` | `6` | Expected disturbance-vector dimension; it must match the qLPV model and scenario templates. |
| `qlpv.state_schema_file` | `resources/state_schema.json` | Relative JSON path defining deterministic Layer-3 snapshot to qLPV state-vector encoding. |
| `qlpv.optimizer_iterations` | `10` | Iteration count of the legacy quadratic tube-MPC warm-start optimizer; it is not the main seven-objective solver. |
| `qlpv.optimizer_step` | `0.02` | Gradient step of the legacy quadratic tube-MPC warm-start optimizer. |
| `qlpv.action_lower` | `[-0.25,-0.25,-0.15,-0.15,-2.0]` | Base elementwise lower bounds for `[delta_thrust_norm,delta_lift_norm,delta_pitch_rad,delta_yaw_rate_rad_s,delta_airspeed_m_s]`; during `transition_forward` while current airspeed is below the terminal transition target, Layer4 raises the hypothetical `delta_airspeed_m_s` lower bound to `0` so the forward-transition acceleration corridor cannot request a negative scalar-speed change. |
| `qlpv.action_upper` | `[0.25,0.25,0.15,0.15,2.0]` | Elementwise upper bounds for `[delta_thrust_norm,delta_lift_norm,delta_pitch_rad,delta_yaw_rate_rad_s,delta_airspeed_m_s]`. |
| `qlpv.q_state` | `0.03` | State penalty of the legacy quadratic warm-start cost; it does not replace the seven-objective Layer-4 cost. |
| `qlpv.r_action` | `0.15` | Action penalty of the legacy quadratic warm-start cost; it regularizes the warm-start sequence. |
| `qlpv.q_terminal` | `0.06` | Terminal-state penalty of the legacy quadratic warm-start cost. |
| `robust.tube_radius0` | `0.02` | Initial per-state interval-tube radius used at the start of robust propagation. |
| `robust.disturbance_radius` | `0.03` | Additive box-disturbance radius used by tube propagation and periodic RPI certification. |
| `robust.feedback_gain_scale` | `0.08` | Scalar used to construct the internal tube feedback gain `L=-scale*Ba^T`. |
| `robust.tube_radius_max` | `20.0` | Elementwise cap on propagated tube radii to keep interval calculations bounded. |
| `robust.terminal_period` | `2` | Number of scheduling steps in the periodic robust-positive-invariant terminal family. |
| `robust.terminal_contraction_ratio_max` | `1.0` | Declared contraction-ratio ceiling retained for configuration compatibility; the current certificate directly checks Schur periodic box dynamics. |
| `robust.terminal_dynamic_states` | `["Vg_0","Vg_1","Vg_2","Va_0","Va_1","Va_2","airspeed_m_s","W_0","W_1","W_2"]` | State names included in the periodic terminal RPI subspace; only names present in the active codec are used. |
| `robust.require_terminal_certificate` | `true` | When true, candidates fail feasibility if the periodic RPI terminal certificate is not valid. |
| `robust.terminal_radius_max` | `25.0` | Maximum allowed terminal RPI box radius; certification fails when the fixed-point set exceeds this bound. |
| `uq.enabled` | `true` | Feature flag documenting square-root cubature UQ availability; the engine uses UQ in the normal pipeline. |
| `uq.process_noise_diag` | `0.0004` | Diagonal process/model noise variance added during square-root cubature propagation. |
| `uq.active_ordering` | `["Vg_N","Vg_E","Vg_D","Va_N","Va_E","Va_D","W_N","W_E","W_D"]` | Ordered Layer-3 uncertainty variables eligible for cubature propagation, truncated to `edge.max_uq_dim`. |
| `consistency.regularizer` | `1e-08` | Small positive WLS normal-matrix regularizer used to stabilize Center-of-Consistency solves. |
| `consistency.constraint_lambda` | `20.0` | Penalty weight for the velocity-triangle consistency relation when hard KKT enforcement is disabled. |
| `consistency.j_c_max` | `25.0` | Default maximum allowed predicted network mismatch `J_C` when no Layer-3 slow-policy override is supplied. |
| `consistency.mu_min` | `-1.0` | Default minimum allowed predicted network consistency margin `mu` when no Layer-3 slow-policy override is supplied. |
| `consistency.mu_target` | `0.25` | Desired consistency margin used by the `margin` objective and full-fidelity objective reconstruction. |
| `consistency.default_edge_tolerance` | `5.0` | Fallback cross-domain residual tolerance for active consistency-relevant topology edges. |
| `consistency.hard_velocity_triangle` | `true` | When true, solve the velocity-triangle CoC relation as an exact KKT equality rather than only a quadratic penalty. |
| `feasibility.min_twin_validity` | `0.2` | Minimum predicted Twin validity accepted by hard feasibility and full-fidelity verification. |
| `feasibility.min_airspeed_m_s` | `9.1` | Fallback/cruise lower airspeed threshold and objective proximity reference when external VTOL limits are unavailable. |
| `feasibility.max_airspeed_m_s` | `18.0` | Fallback maximum airspeed threshold and objective proximity reference when external VTOL limits are unavailable. |
| `feasibility.min_terrain_clearance_m` | `30.0` | Minimum terrain clearance required by surrogate and full-fidelity hard checks unless overridden by scenario guidance. |
| `feasibility.max_abs_wind_m_s` | `8.0` | Maximum nominal wind magnitude used by the continuous dynamic-risk objective. |
| `feasibility.alpha_risk` | `0.1` | Maximum admissible chance probability of hard constraint violation for candidate acceptance and Pareto eligibility. |
| `feasibility.min_obstacle_clearance_m` | `10.0` | Minimum clearance above the context building/obstacle height used by hard feasibility. |
| `feasibility.risk_max` | `1.0` | Fallback maximum Layer-3 mission risk signal for full-fidelity feasibility when a scenario-specific threshold is absent. |
| `objectives.discount` | `0.98` | Geometric horizon discount factor applied to uncertainty, consistency, margin, and mission-stage accumulation. |
| `objectives.normalization.mission` | `[0.0,2000.0]` | `[low,high]` normalization interval for the `mission` objective used by scalarization, Pareto preprocessing, and full-fidelity comparison. |
| `objectives.normalization.time` | `[0.0,30.0]` | `[low,high]` normalization interval for the `time` objective used by scalarization, Pareto preprocessing, and full-fidelity comparison. |
| `objectives.normalization.energy` | `[0.0,50.0]` | `[low,high]` normalization interval for the `energy` objective used by scalarization, Pareto preprocessing, and full-fidelity comparison. |
| `objectives.normalization.risk` | `[0.0,10.0]` | `[low,high]` normalization interval for the `risk` objective used by scalarization, Pareto preprocessing, and full-fidelity comparison. |
| `objectives.normalization.uncertainty` | `[0.0,5000.0]` | `[low,high]` normalization interval for the `uncertainty` objective used by scalarization, Pareto preprocessing, and full-fidelity comparison. |
| `objectives.normalization.consistency` | `[0.0,100.0]` | `[low,high]` normalization interval for the `consistency` objective used by scalarization, Pareto preprocessing, and full-fidelity comparison. |
| `objectives.normalization.margin` | `[0.0,20.0]` | `[low,high]` normalization interval for the `margin` objective used by scalarization, Pareto preprocessing, and full-fidelity comparison. |
| `objectives.degradation_risk_weight` | `1.0` | Multiplier converting Twin degradation severity into the Layer-4 `risk` objective. |
| `objectives.non_nominal_disturbance_risk` | `0.15` | Fixed risk increment assigned to each non-nominal disturbance scenario. |
| `objectives.scalarization_weights.mission` | `0.22` | Default nonnegative scalarization weight for the `mission` objective; weights are renormalized to sum to one inside the optimizer. |
| `objectives.scalarization_weights.time` | `0.1` | Default nonnegative scalarization weight for the `time` objective; weights are renormalized to sum to one inside the optimizer. |
| `objectives.scalarization_weights.energy` | `0.13` | Default nonnegative scalarization weight for the `energy` objective; weights are renormalized to sum to one inside the optimizer. |
| `objectives.scalarization_weights.risk` | `0.2` | Default nonnegative scalarization weight for the `risk` objective; weights are renormalized to sum to one inside the optimizer. |
| `objectives.scalarization_weights.uncertainty` | `0.12` | Default nonnegative scalarization weight for the `uncertainty` objective; weights are renormalized to sum to one inside the optimizer. |
| `objectives.scalarization_weights.consistency` | `0.13` | Default nonnegative scalarization weight for the `consistency` objective; weights are renormalized to sum to one inside the optimizer. |
| `objectives.scalarization_weights.margin` | `0.1` | Default nonnegative scalarization weight for the `margin` objective; weights are renormalized to sum to one inside the optimizer. |
| `objectives.mission_stage_gain` | `0.15` | Gain on discounted intermediate distance-to-target in the `mission` objective. |
| `objectives.mission_terminal_gain` | `1.0` | Gain on terminal distance-to-target in the `mission` objective. |
| `objectives.time_speed_floor_m_s` | `1.0` | Minimum horizontal speed used when computing bounded time-to-go to avoid division by zero. |
| `objectives.dynamic_risk_weight` | `0.5` | Multiplier on continuous proximity-to-airspeed/wind-boundary risk inside the optimizable `risk` objective. |
| `rom.enabled` | `true` | When true, apply POD-DEIM reconstruction/validity screening before selective full-fidelity verification. |
| `rom.basis_file` | `resources/rom/pod_basis.npz` | Relative NPZ path containing POD basis `V`, mean vector, singular values, and DEIM indices. |
| `rom.metadata_file` | `resources/rom/pod_metadata.json` | Relative JSON path describing the shipped or regenerated POD-DEIM basis. |
| `rom.error_tolerance` | `5.0` | Maximum RMS trajectory reconstruction error accepted by ROM validity screening. |
| `rom.validity_radius` | `100000.0` | Maximum distance from the POD training mean accepted as inside the ROM validity envelope. |
| `verification.enabled` | `true` | When true, attempt selective external full-fidelity replay for the shortlisted candidates. |
| `verification.mode` | `layer3_runtime_if_available` | Verification policy label; the shipped implementation uses external Layer-3 runtime when dependencies are available. |
| `verification.top_k` | `2` | Requested number of Pareto/feasible candidates replayed through full fidelity, clamped by `edge.top_k_ff_max`. |
| `verification.objective_tolerance` | `1000.0` | Legacy raw objective-tolerance field retained for compatibility; the current gate uses `verification.objective_tolerance_normalized`. |
| `verification.request_template` | `examples/layer3_runtime_request_template.json` | Relative JSON template used to build each external Layer-3 full-fidelity replay request. |
| `verification.strict_verified_label` | `true` | Policy flag documenting that only executed full-fidelity replay may set `verified=true`. |
| `verification.objective_tolerance_normalized` | `2.0` | Maximum Euclidean difference between normalized full-fidelity and surrogate seven-objective vectors. |
| `registry.path` | `runtime/candidates/candidates.jsonl` | Relative append-only JSONL path receiving complete registered candidate records. |
| `registry.provenance_path` | `runtime/provenance.jsonl` | Relative append-only JSONL path receiving Layer-4 invocation/provenance events. |
| `vtol.mode_from_context_keys` | `["flight_mode","stage","stage_id"]` | Ordered context keys documented as possible VTOL-mode sources; runtime logic accepts `flight_mode`, `stage`, then `stage_id`. |
| `vtol.min_airspeed_by_mode_m_s.hover` | `0.0` | Minimum airspeed in m/s accepted for VTOL `hover` mode when mode-aware Layer-4 fallback limits are used. |
| `vtol.min_airspeed_by_mode_m_s.takeoff` | `0.0` | Minimum airspeed in m/s accepted for VTOL `takeoff` mode when mode-aware Layer-4 fallback limits are used. |
| `vtol.min_airspeed_by_mode_m_s.transition` | `3.0` | Minimum airspeed in m/s accepted for VTOL `transition` mode when mode-aware Layer-4 fallback limits are used. |
| `vtol.min_airspeed_by_mode_m_s.cruise` | `9.1` | Minimum airspeed in m/s accepted for VTOL `cruise` mode when mode-aware Layer-4 fallback limits are used. |
| `vtol.min_airspeed_by_mode_m_s.landing` | `0.0` | Minimum airspeed in m/s accepted for VTOL `landing` mode when mode-aware Layer-4 fallback limits are used. |
| `pareto.explicit_regions_file` | `resources/pareto/explicit_regions.json` | Relative JSON path containing validated explicit multi-parametric/PWA action proposal regions. |
| `pareto.fallback_online_nd` | `true` | Policy flag documenting bounded online non-dominated sorting when no explicit region applies. |
| `optimization.enabled` | `true` | Feature flag documenting the complete online seven-objective optimizer; the current engine instantiates it in the normal path. |
| `optimization.solver` | `bounded_deterministic_spsa_augmented_lagrangian` | Human-readable solver identifier recorded in configuration/provenance. |
| `optimization.iterations` | `3` | Number of bounded deterministic SPSA iterations performed for each retained candidate seed. |
| `optimization.step` | `0.1` | Initial deterministic SPSA descent step before power-law decay. |
| `optimization.perturbation` | `0.035` | Initial simultaneous perturbation magnitude used for finite-difference cost probing. |
| `optimization.step_decay` | `0.602` | Exponent controlling iteration-wise decay of the SPSA descent step. |
| `optimization.perturbation_decay` | `0.101` | Exponent controlling iteration-wise decay of the SPSA perturbation magnitude. |
| `optimization.gradient_clip` | `3.0` | Maximum RMS gradient magnitude allowed before SPSA gradient rescaling. |
| `optimization.robust_scenarios` | `3` | Number of reduced uncertainty-only cases used inside robust/chance optimization. |
| `optimization.robust_worst_case_weight` | `0.8` | Blend weight on worst-case scalarized cost versus probability-weighted expected cost. |
| `optimization.constraint_penalty` | `40.0` | Multiplier applied to continuous hard-constraint violation score in the augmented optimization merit. |
| `optimization.chance_penalty` | `80.0` | Multiplier applied to squared chance-risk excess above `feasibility.alpha_risk`. |
| `optimization.terminal_penalty` | `100.0` | Penalty added per uncertified robust terminal case inside the augmented optimization merit. |

### 5.1 Effective bounded properties

- `config.horizon = min(edge.horizon, edge.horizon_max)`.
- `config.reduced_scenarios = min(edge.reduced_scenarios, edge.reduced_scenarios_max)`.
- `config.top_k_ff = min(verification.top_k, edge.top_k_ff_max)`.
- `config.dt`, `config.max_topology_modes`, and `config.max_uq_dim` expose the corresponding bounded numeric values.

## 6. Layer-3 → Layer-4 input contract

### 6.1 Accepted top-level forms

The adapter accepts either the NetworkSnapshot mapping itself or any mapping containing a top-level `snapshot` object; in the second form only `data["snapshot"]` is adapted.

### 6.2 Required and optional input fields

| Field | Required | Type/format | Definition/use |
|---|---:|---|---|
| `policy_version` | Yes | `string` | Layer-3 policy/snapshot version identifier; Layer 4 copies it into every candidate and registry record. |
| `reference_time_s` | Yes | `number [s]` | Snapshot reference time in seconds; it anchors all Layer-4 horizon times and full-fidelity replay timestamps. |
| `std` | Yes | `object` | Layer-3 standardized trans-domain state dictionary; Layer 4 reads canonical MESA_NAV, WingMPET, and MicroMetTwin representations from it. |
| `topology` | Yes | `object` | Current Layer-3 network topology dictionary; Layer 4 uses active edges, edge metadata, mandatory flags, relevance, and tolerance for topology/CoC prediction. |
| `weights` | Yes | `object<string,number>` | Current Twin trust-weight mapping `{TwinName: weight}`; it initializes discounted Beta future weights. |
| `couplings` | Yes | `object<string,number>` | Current edge-coupling mapping `{source->target: strength}`; it initializes bounded FF-RLS coupling prediction. |
| `center_of_consistency` | Yes | `object` | Current Layer-3 CoC dictionary; it is preserved in the atomic input and available to state/context consumers. |
| `uncertainty_td` | Yes | `object` | Trans-domain uncertainty dictionary; a covariance matrix plus ordering is embedded into the qLPV state covariance. |
| `guidance` | Yes | `object` | Layer-3.3 guidance dictionary; Layer 4 consumes risk, constraints, transient coupling, TEP/CRP/SARG, and optimization/reference hints without committing them. |
| `context` | Yes | `object` | Mission/environment/context dictionary; Layer 4 consumes target, stage/flight mode, wind, clearance, and related runtime context. |
| `provenance` | Yes | `object` | Layer-3 provenance dictionary; it supplies snapshot kind, hash, and Fast/Meso/Slow synchronization-boundary evidence. |
| `mismatch` | No | `number|null` | Optional current Layer-3 network inconsistency `J_C`; it is preserved as the starting network consistency evidence. |
| `consistency_margin` | No | `number|null` | Optional current Layer-3 network margin `mu`; it is preserved and used by full-fidelity/network-bound logic. |
| `stability` | No | `object` | Optional Layer-3 dynamic stability dictionary; `stable=false` creates a hard feasibility violation. |
| `constraints` | No | `object` | Optional Layer-3 constraint dictionary merged into generated scenario constraints. |
| `slow_policy` | No | `object` | Optional Layer-3 slow-policy dictionary containing weight, coupling, and network consistency bounds. |
| `snapshot_hash` | No | `64-char SHA-256 hex string` | Optional declared canonical Layer-3 snapshot hash; when supplied it must equal the Layer-4 canonical digest. |

### 6.3 Atomicity, synchronization, and hash rules

- If `provenance.snapshot_kind` exists and `snapshot.require_atomic_kind=true`, it must be `atomic_layer3_network_snapshot`.
- If `snapshot.require_boundary=true`, either `provenance` or `provenance.time_scheduler` must contain at least one of `fast_index`, `meso_index`, or `slow_index`.
- The canonical hash covers `policy_version`, `reference_time_s`, `std`, `center_of_consistency`, `mismatch`, `weights`, `couplings`, `topology`, `consistency_margin`, `uncertainty_td`, `guidance`, `constraints`, `context`, `stability`, and `slow_policy`.
- If `snapshot_hash` or `provenance.snapshot_hash` is supplied, it must equal the canonical digest or the adapter raises `SnapshotError`.

### 6.4 `std.representations` fields directly consumed by Layer 4

Each Twin representation may also carry other Layer-3 fields, but the following canonical paths are the fixed numerical state inputs used by the shipped state codec.

| State group | Layer-3 path | Length | Default if missing | Units/frame | Definition/use |
|---|---|---:|---:|---|---|
| `mesa_position_ned_m` | `std.representations.MESA_NAV.canonical_state.position_ned_m` | 3 | `0.0` | m, NED | MESA_NAV position used for mission distance, terrain-clearance change, and full-fidelity replay position. |
| `Vg` | `std.representations.MESA_NAV.canonical_state.ground_velocity_ned_m_s` | 3 | `0.0` | m/s, NED | MESA_NAV ground-velocity vector used in dynamics, time objective, and CoC. |
| `Va` | `std.representations.WingMPET.canonical_state.air_velocity_ned_m_s` | 3 | `0.0` | m/s, NED | WingMPET air-velocity vector used in dynamics, CoC, and full-fidelity replay. |
| `airspeed_m_s` | `std.representations.WingMPET.canonical_state.airspeed_m_s` | 1 | `13.0` | m/s, scalar | WingMPET scalar physical airspeed used by qLPV state, risk, and hard VTOL feasibility; its intrinsic domain is `airspeed_m_s >= 0`, enforced inside qLPV propagation/UQ rather than by post-hoc feasibility clipping. |
| `flightpath_angle_rad` | `std.representations.WingMPET.canonical_state.flightpath_angle_rad` | 1 | `0.0` | rad, scalar | WingMPET flight-path angle retained in the qLPV dynamic state. |
| `air_heading_rad` | `std.representations.WingMPET.canonical_state.air_heading_rad` | 1 | `0.0` | rad, scalar | WingMPET air heading retained in the qLPV dynamic state. |
| `W` | `std.representations.MicroMetTwin.canonical_state.wind_ned_m_s` | 3 | `0.0` | m/s, NED | MicroMetTwin wind vector used in qLPV dynamics, CoC, risk, and hard wind feasibility. |
| `temperature_c` | `std.representations.MicroMetTwin.canonical_state.temperature_c` | 1 | `15.0` | °C, scalar | MicroMetTwin temperature retained as an environmental qLPV state. |
| `relative_humidity_percent` | `std.representations.MicroMetTwin.canonical_state.relative_humidity_percent` | 1 | `50.0` | %, scalar | MicroMetTwin relative humidity retained as an environmental qLPV state. |
| `pressure_pa` | `std.representations.MicroMetTwin.canonical_state.pressure_pa` | 1 | `101325.0` | Pa, scalar | MicroMetTwin pressure retained as an environmental qLPV state. |
| `air_density_kg_m3` | `std.representations.MicroMetTwin.canonical_state.air_density_kg_m3` | 1 | `1.225` | kg/m³, scalar | MicroMetTwin air density retained as an environmental qLPV state. |

Twin representation metadata consumed outside the state codec: `quality`, `validity`, `reliability`, `freshness`, `age_s`, and `normalized_uncertainty` drive trust/feasibility and are expected as numeric scalars where present.

### 6.5 Trans-domain uncertainty format

| Field | Type | Definition/use |
|---|---|---|
| `uncertainty_td.covariance` | `2-D square number array` | Covariance aligned with `uncertainty_td.ordering`; recognized Vg/Va/W entries are embedded into the full qLPV covariance. |
| `uncertainty_td.ordering` | `string array` | Variable names such as `Vg_N,Vg_E,Vg_D,Va_N,Va_E,Va_D,W_N,W_E,W_D` identifying covariance rows/columns. |
| `uncertainty_td.std` | `number array, optional` | Layer-3 standard-deviation evidence retained in the source snapshot but not required by the UQ embedding routine. |

### 6.6 Topology fields consumed

| Field | Type | Definition/use |
|---|---|---|
| `topology.active_edges` | `string array` | Active `source->target` edges used by qLPV coupling effects, RLS activation, and CoC residual checks. |
| `topology.edges` | `object keyed by edge` | Per-edge records used for `active_effective`/`active`, `mandatory`, `relevance`, and `tolerance`. |
| `topology.edges.<edge>.mandatory` | `boolean` | Prevents the DFA from generating a drop mode for safety/architecturally mandatory edges. |
| `topology.edges.<edge>.relevance` | `number` | Orders removable edges so the lowest-relevance nonmandatory edges are considered first. |
| `topology.edges.<edge>.tolerance` | `number` | Sets the normalized CoC residual denominator for active consistency-relevant edges. |

### 6.7 Guidance/context/slow-policy keys explicitly consumed

| Path | Type | Definition/use |
|---|---|---|
| `guidance.risk_signal` | `number` | Base mission/context risk entering the risk objective and optional `risk_max` hard gate. |
| `guidance.constraint_delta` | `object` | Non-committed Layer-3 constraint/reference changes merged into scenario feasibility limits. |
| `guidance.transient_coupling_delta` | `object<edge,number>` | Transient edge coupling offsets added to RLS targets before bounds projection. |
| `guidance.crp_match` | `object` | Authoritative Layer-3 CRP match evidence used as prior/provenance and OOD scenario weighting. |
| `guidance.sarg_reference` | `object` | Authoritative Layer-3 SARG reference passed as scenario prior/target context when admissible. |
| `guidance.sarg_deviation` | `object` | Layer-3 SARG deviation evidence retained in knowledge prior/provenance. |
| `guidance.reference_admissible` | `boolean|null` | Controls whether SARG reference content is inserted as a scenario target prior. |
| `guidance.optimizer_delta` | `object` | Layer-3 optimizer/reference hint retained in the knowledge prior. |
| `guidance.tep_reference / guidance.tep_match` | `object` | Inherited TEP evidence; Layer 4 records it but never reselects TEP. |
| `context.scenario_destination_enu_m / context.target_enu_m` | `TDOC-like envelope or 3-vector` | Mission target `[E,N,U]` converted internally to NED for the mission/time objective. |
| `context.flight_mode / context.stage / context.stage_id` | `string` | VTOL mode and qLPV scheduling regime; recognized modes are hover/takeoff/transition/cruise/landing. |
| `context.wind_speed_ms` | `number` | Wind-speed scheduling variable for qLPV/explicit PWA policy, with fallback to `context.boulder_reference_climate.wind_speed_ms`. |
| `context.altitude_agl_m` | `number` | Initial AGL used to derive horizon terrain and obstacle clearance from NED vertical position changes. |
| `context.building_height_m` | `number` | Obstacle/building height subtracted from AGL for obstacle-clearance feasibility. |
| `context.crp_assignment_id` | `string|number` | Fallback CRP identifier when `guidance.crp_match.crp_id` is absent. |
| `slow_policy.weight_bounds` | `object<Twin,[lo,hi]>` | Per-Twin future trust bounds enforced and renormalized by the Beta trust predictor. |
| `slow_policy.coupling_bounds` | `object<edge,[lo,hi]>` | Per-edge coupling bounds enforced by FF-RLS and hard network feasibility. |
| `slow_policy.consistency_bounds.maximum_mismatch` | `number` | Layer-3 policy override for maximum allowed predicted/full-fidelity `J_C`. |
| `slow_policy.consistency_bounds.minimum_margin` | `number` | Layer-3 policy override for minimum allowed predicted/full-fidelity `mu`. |
| `stability.stable` | `boolean` | Explicit `false` causes an immediate input-network stability feasibility violation. |

## 7. Numerical state, action, disturbance, and scheduling ordering

### 7.1 Fixed 19-state qLPV ordering

0. `mesa_position_ned_m_0`
1. `mesa_position_ned_m_1`
2. `mesa_position_ned_m_2`
3. `Vg_0`
4. `Vg_1`
5. `Vg_2`
6. `Va_0`
7. `Va_1`
8. `Va_2`
9. `airspeed_m_s`
10. `flightpath_angle_rad`
11. `air_heading_rad`
12. `W_0`
13. `W_1`
14. `W_2`
15. `temperature_c`
16. `relative_humidity_percent`
17. `pressure_pa`
18. `air_density_kg_m3`

The state vector has `nx=19`; every qLPV/ROM resource used at runtime must match this exact ordering or a deliberately replaced `resources/state_schema.json` plus compatible model artifacts.

### 7.2 Hypothetical action ordering

0. `delta_thrust_norm` — Normalized hypothetical thrust increment used only inside Layer-4 prediction/optimization.
1. `delta_lift_norm` — Normalized hypothetical lift-related intervention increment used only inside Layer-4 prediction/optimization.
2. `delta_pitch_rad` — Hypothetical pitch-reference/change component in radians.
3. `delta_yaw_rate_rad_s` — Hypothetical yaw-rate component in radians per second.
4. `delta_airspeed_m_s` — Hypothetical airspeed-reference/change component in metres per second.

These five values are candidate/intervention variables and are never written to actuators by this package.

### 7.3 Disturbance ordering

0. `dVg_N` — Additive scenario disturbance for ground velocity component `N` in the canonical NED convention.
1. `dVg_E` — Additive scenario disturbance for ground velocity component `E` in the canonical NED convention.
2. `dVg_D` — Additive scenario disturbance for ground velocity component `D` in the canonical NED convention.
3. `dW_N` — Additive scenario disturbance for wind component `N` in the canonical NED convention.
4. `dW_E` — Additive scenario disturbance for wind component `E` in the canonical NED convention.
5. `dW_D` — Additive scenario disturbance for wind component `D` in the canonical NED convention.

### 7.4 qLPV scheduling vector

`QLPVModel.schedule_vector()` returns `[mean_trust, mean_coupling, clip(wind_speed_ms/30,0,1), stage_code]`, where stage codes are hover=`0`, takeoff=`0.15`, transition=`0.45`, cruise=`0.75`, and landing=`1.0`.

### 7.5 `resources/state_schema.json` resource contract

| Field | Type | Definition/use |
|---|---|---|
| `schema` | `string` | State-schema identifier used to label the fixed Layer-4 numerical encoding. |
| `fields` | `array` | Ordered list of state-source specifications expanded exactly in list order. |
| `fields[].name` | `string` | Base state name used directly for scalars or suffixed `_0..` for vectors. |
| `fields[].path` | `dotted string` | Path resolved against `{std,context,coc}` when encoding an `AtomicSnapshot`. |
| `fields[].length` | `integer >=1` | Number of scalar elements appended for this field. |
| `fields[].default` | `number` | Fallback scalar repeated to the requested length when the source path is absent or invalid. |

## 8. Scenario-template JSON format

`resources/scenario_templates.json` has schema `layer4-factorized-scenarios-v1`; the generator forms a bounded Cartesian product and then probability-normalizes/reduces it.

| Variable | Type | Definition/use |
|---|---|---|
| `schema` | `string` | Scenario-template schema identifier. |
| `action_order` | `string[5]` | Canonical ordering for every action `vector`. |
| `disturbance_order` | `string[6]` | Canonical ordering for every disturbance `vector`. |
| `actions[].name` | `string` | Action seed/profile name stored in scenario and candidate provenance. |
| `actions[].vector` | `number[5]` | Constant action seed repeated over the configured horizon before warm-start/full optimization. |
| `actions[].probability` | `number >=0` | Scenario-factor mass multiplied with all other factor probabilities. |
| `actions[].parameters` | `object, optional` | Optional action-specific model parameters copied into `Scenario.parameters.model_parameters`. |
| `disturbances[].name` | `string` | Disturbance-case name stored in provenance and risk logic. |
| `disturbances[].vector` | `number[6]` | Constant additive disturbance repeated over the horizon. |
| `disturbances[].probability` | `number >=0` | Disturbance-factor probability mass. |
| `disturbances[].conservative` | `boolean, optional` | Marks a disturbance for OOD probability boosting when CRP evidence is out of distribution. |
| `disturbances[].parameters` | `object, optional` | Optional disturbance-specific model parameters copied into scenario parameters. |
| `degradations[].name` | `string` | Twin-degradation case name. |
| `degradations[].twins` | `object<Twin,number|object>` | Per-Twin quality/validity/reliability/uncertainty degradation applied by trust/feasibility logic. |
| `degradations[].severity` | `number` | Aggregate degradation severity used by OOD boosting and risk objective. |
| `degradations[].probability` | `number >=0` | Degradation-factor probability mass. |
| `degradations[].constraints` | `object, optional` | Scenario hard-limit overrides contributed by this degradation case. |
| `coupling_variations[].name` | `string` | Coupling-variation case name. |
| `coupling_variations[].delta` | `object<edge,number>` | Additive per-edge coupling offsets applied to FF-RLS scenario targets. |
| `coupling_variations[].probability` | `number >=0` | Coupling-factor probability mass. |
| `coupling_variations[].constraints` | `object, optional` | Scenario hard-limit overrides contributed by this coupling case. |
| `objective_profiles[].name` | `string` | Named multi-objective preference profile. |
| `objective_profiles[].weights` | `object<objective,number>` | Optional seven-objective weights normalized and used inside the optimizer for this seed candidate. |
| `objective_profiles[].probability` | `number >=0` | Objective-profile factor mass used during raw scenario generation. |

### 8.1 Shipped scenario-factor catalogue

#### Action seeds

| Name | Vector in `action_order` | Probability | Definition/use |
|---|---|---:|---|
| `hold` | `[0,0,0,0,0]` | 0.35 | Zero intervention seed used as the neutral baseline before warm-start and full optimization. |
| `energy_saver` | `[-0.08,0,0,0,-0.8]` | 0.18 | Negative thrust and airspeed seed used to initialize a lower-effort candidate family. |
| `airspeed_up` | `[0.1,0,0,0,1.5]` | 0.18 | Positive thrust and airspeed seed used to initialize a faster-flight candidate family. |
| `climb_bias` | `[0.06,0.1,-0.03,0,0.4]` | 0.15 | Positive thrust/lift with pitch and airspeed bias used to initialize a climb-oriented candidate family. |
| `heading_correction` | `[0.04,0,0,0.08,0.2]` | 0.14 | Yaw-rate-biased seed used to initialize a heading-correction candidate family. |

#### Disturbance cases

| Name | Vector in `disturbance_order` | Probability | Conservative | Definition/use |
|---|---|---:|---:|---|
| `nominal` | `[0,0,0,0,0,0]` | 0.55 | `false` | Zero additive disturbance representing the nominal uncertainty case. |
| `wind_plus` | `[0,0,0,1.0,0.5,0]` | 0.18 | `false` | Positive north/east wind perturbation representing a moderate wind-increase case. |
| `crosswind` | `[0,0,0,0,1.5,0]` | 0.15 | `true` | Positive east-wind perturbation marked conservative for OOD probability boosting. |
| `gust_vertical` | `[0,0,0,0,0,0.8]` | 0.12 | `true` | Positive down-axis wind perturbation marked conservative for vertical-gust stress testing. |

#### Twin-degradation cases

| Name | Twin degradation map | Severity | Probability | Definition/use |
|---|---|---:|---:|---|
| `none` | `{}` | 0.0 | 0.72 | No Twin degradation and therefore the baseline trust/validity uncertainty case. |
| `nav_quality_drop` | `{"MESA_NAV":0.25}` | 0.25 | 0.1 | Reduces MESA_NAV quality evidence to test navigation-confidence degradation. |
| `climate_quality_drop` | `{"MicroMetTwin":0.35}` | 0.35 | 0.09 | Reduces MicroMetTwin quality evidence to test environmental-confidence degradation. |
| `wing_quality_drop` | `{"WingMPET":0.3}` | 0.3 | 0.09 | Reduces WingMPET quality evidence to test flight-model-confidence degradation. |

#### Coupling-variation cases

| Name | Delta map | Probability | Definition/use |
|---|---|---:|---|
| `nominal_coupling` | `{}` | 0.72 | No coupling offset and therefore the baseline FF-RLS/network uncertainty case. |
| `climate_to_wing_plus` | `{"MicroMetTwin->WingMPET":0.03}` | 0.12 | Adds a positive MicroMetTwin-to-WingMPET coupling offset for sensitivity evaluation. |
| `nav_to_wing_minus` | `{"MESA_NAV->WingMPET":-0.02}` | 0.08 | Adds a negative MESA_NAV-to-WingMPET coupling offset for sensitivity evaluation. |
| `wing_to_nav_plus` | `{"WingMPET->MESA_NAV":0.02}` | 0.08 | Adds a positive WingMPET-to-MESA_NAV coupling offset for sensitivity evaluation. |

#### Objective profiles

| Name | Weights | Probability | Definition/use |
|---|---|---:|---|
| `balanced` | `{}` | 0.34 | Empty override selecting the configured default seven-objective scalarization weights. |
| `mission_time` | `{"mission":0.58,"time":0.22,"energy":0.05,"risk":0.05,"uncertainty":0.03,"consistency":0.04,"margin":0.03}` | 0.22 | Mission/time-dominant profile used to optimize progress and predicted completion time. |
| `energy_risk` | `{"mission":0.08,"time":0.05,"energy":0.42,"risk":0.28,"uncertainty":0.06,"consistency":0.06,"margin":0.05}` | 0.22 | Energy/risk-dominant profile used to optimize lower intervention effort and lower risk. |
| `network_confidence` | `{"mission":0.08,"time":0.04,"energy":0.05,"risk":0.14,"uncertainty":0.22,"consistency":0.28,"margin":0.19}` | 0.22 | Uncertainty/consistency/margin-dominant profile used to optimize network confidence. |

### 8.2 `resources/topology_dfa.json` resource contract

| Field | Shipped value/type | Definition/use |
|---|---|---|
| `schema` | `layer4-topology-dfa-v1` | Topology-DFA schema identifier. |
| `policy` | `reachable bounded enumeration` | Human-readable policy label declaring bounded reachable enumeration. |
| `events` | `["nominal","drop_nonmandatory_edge"]` | Allowed event classes consumed by `DFATopologyManager`. |
| `commit` | `false` | Must remain false because Layer 4 predicts topology but never commits it. |
| `note` | `Runtime modes are instantiated from the current Layer-3 topology; this file documents the allowed transition class.` | Human-readable statement that runtime modes are instantiated from the current Layer-3 topology. |
| `nominal_probability` | `0.7` | Initial probability mass assigned to the nominal topology before normalization. |
| `transition_policy` | `G_nominal --drop_nonmandatory_edge--> G_drop_edge; mandatory edges are unreachable by drop event` | Human-readable transition summary; executable authorization is the `events` array plus mandatory-edge checks. |

## 9. Python public API — recommended entry points

The package exports the following names from `layer4`: `Layer4Config`, `Layer4Engine`, `AtomicSnapshot`, `Scenario`, `Candidate`, `Layer4Result`, `Layer3SnapshotAdapter`, and `Layer4MultiObjectiveOptimizer`.

### 9.1 Minimal programmatic run

```python
import json
from layer4 import Layer4Config, Layer4Engine

cfg = Layer4Config.from_yaml("configs/configuration_boulder.yaml")
engine = Layer4Engine(cfg)
with open("examples/layer3_snapshot_example.json", "r", encoding="utf-8") as f:
    layer3_snapshot = json.load(f)
result = engine.run(layer3_snapshot)
payload = result.to_dict()
print(payload["snapshot_hash"], len(payload["candidates"]))
```

### 9.2 Class construction reference

| Class | Constructor arguments | Definition/use |
|---|---|---|
| `Layer4Config` | `dataclass fields `data`, `config_path`, `package_root` or use `from_yaml(path)`` | Holds the loaded YAML mapping and resolves bounded/effective settings and external paths. |
| `Layer4Engine` | ``config`` | Builds the complete online Layer-4 pipeline and exposes `run(data)`. |
| `Layer3SnapshotAdapter` | ``config`` | Validates/adapts raw Layer-3 mappings into `AtomicSnapshot`. |
| `StateCodec` | ``schema_path`` | Loads the ordered state schema and provides encode/decode/slice operations. |
| `DFATopologyManager` | ``config`` | Loads the topology DFA resource and enumerates bounded reachable modes. |
| `ScenarioManager` | ``config, topology_manager, knowledge, explicit_policy=None`` | Loads factorized scenario templates and performs bounded generation/reduction/uncertainty pooling. |
| `BetaTrustPredictor` | ``config`` | Initializes and propagates discounted Beta trust evidence. |
| `FFRLSCouplingPredictor` | ``config`` | Initializes and propagates forgetting-factor RLS coupling estimates. |
| `QLPVModel` | ``config, codec`` | Loads qLPV model/metadata and propagates network-aware physical state. |
| `PeriodicTubeMPC` | ``config, model`` | Provides tube bounds, robust intersection, warm start, and periodic RPI terminal certification. |
| `Layer4MultiObjectiveOptimizer` | ``config`` | Runs deterministic SPSA augmented robust/chance-constrained seven-objective optimization. |
| `SquareRootCubatureUQ` | ``config, codec, model`` | Propagates mean and covariance by square-root spherical-radial cubature. |
| `WLSConsistency` | ``config, codec`` | Computes future WLS center of consistency, mismatch, residuals, and margin. |
| `FeasibilityEngine` | ``config, codec`` | Evaluates hard physical/mission/Twin/network/tube/terminal constraints and continuous violation. |
| `ObjectiveEngine` | ``config, codec`` | Computes, normalizes, and scalarizes the seven Layer-4 objectives. |
| `ParetoEngine` | ``config`` | Normalizes and ranks chance-safe feasible candidates by non-dominance. |
| `PODDEIMSurrogate` | ``config`` | Loads/fits/screens the POD-DEIM surrogate and validity envelope. |
| `ExplicitParetoPolicy` | ``config`` | Loads validated PWA regions and proposes bounded explicit action seeds. |
| `FullFidelityVerifier` | ``config, codec`` | Selectively replays candidates through external Layer 3 and applies strict verification gates. |
| `CandidateRegistry` | ``config`` | Writes append-only candidate/event provenance and chained signatures. |
| `RobustScenarioAggregator` | ``config`` | Summarizes robust evaluation already produced inside candidate optimization. |
| `KnowledgeContext` | ``config`` | Validates direct SARG/CRP evidence and extracts Layer-3-owned knowledge priors. |
| `VTOLProfile` | ``config`` | Loads external Phoenix limits when available and returns mode-specific VTOL feasibility limits. |
| `AtomicSnapshot` | `dataclass fields documented in Section 9.5` | Immutable-by-contract adapted Layer-3 input container used throughout one invocation. |
| `Scenario` | `dataclass fields documented in Section 9.5` | One retained decision/uncertainty/topology/objective what-if scenario container. |
| `Candidate` | `dataclass fields documented in Section 9.5` | One fully evaluated Layer-4 optimization candidate and its evidence. |
| `Layer4Result` | `dataclass fields documented in Section 9.5` | Top-level result container returned by `Layer4Engine.run()`. |
| `StateField` | ``name, path, length=1, default=0.0`` | One state-schema element consumed by `StateCodec`. |
| `TopologyMode` | ``mode_id, topology, event, probability, predecessor="G_nominal", transition_valid=true`` | One bounded DFA topology-mode candidate. |
| `DependencyCheck` | ``name, root, ok, required, missing, note="", used_by=None`` | One preflight external-dependency check record. |
| `SnapshotError` | `standard `ValueError` arguments` | Raised when the Layer-3 snapshot violates required fields, atomicity, boundary, or hash policy. |

### 9.3 Public method/function reference

The table lists every non-private function, class method/property, serialization helper, and CLI implementation callable defined by the Layer-4 modules; constructor details are represented by the class/dataclass/configuration sections rather than private `__init__` methods.

| Module | Callable | Signature arguments | Return/use |
|---|---|---|---|
| `layer4.budget` | `peak_rss_mb` | `` | Return process peak resident memory in MiB with Linux/macOS unit handling. |
| `layer4.budget` | `evaluate_budget` | `config, elapsed_s: float` | Evaluate elapsed CPU, peak memory, and estimated compute energy against configured budgets. |
| `layer4.cli` | `cmd_preflight` | `args` | CLI handler for dependency/configuration preflight; returns process code `0` on success or `2` on failure after optionally writing JSON. |
| `layer4.cli` | `cmd_run` | `args` | CLI handler that loads one snapshot JSON, executes `Layer4Engine.run()`, writes the serialized result JSON, and returns `0`. |
| `layer4.cli` | `cmd_demo` | `args` | CLI handler that executes the shipped or supplied snapshot through the normal engine path and writes demo result JSON. |
| `layer4.cli` | `cmd_fit_rom` | `args` | CLI handler that adapts valid `*.json` snapshots, fits bounded POD/DEIM artifacts, writes NPZ plus metadata, and returns `0`. |
| `layer4.cli` | `cmd_fit_qlpv` | `args` | CLI handler that fits the offline qLPV transition dataset into NPZ/JSON model artifacts and returns `0`. |
| `layer4.cli` | `build_parser` | `` | Build and return the complete `argparse` parser containing the five Layer-4 subcommands and their switches. |
| `layer4.cli` | `main` | `argv=None` | Parse the optional argv sequence and dispatch the selected CLI handler, returning its integer process status. |
| `layer4.config` | `Layer4Config.from_yaml` | `path: str &#124; Path` | Load a Layer-4 YAML file and derive the package root from the config location. |
| `layer4.config` | `Layer4Config.get` | `dotted: str, default: Any=None` | Return a dotted configuration value or the supplied default when any key is absent. |
| `layer4.config` | `Layer4Config.env_path` | `key: str, *, allow_missing: bool=True` | Resolve an external root from environment first and YAML `paths` second, expanding user/environment variables. |
| `layer4.config` | `Layer4Config.horizon` | `` | Return the effective horizon `min(edge.horizon, edge.horizon_max)` as an integer. |
| `layer4.config` | `Layer4Config.dt` | `` | Return configured `edge.dt` in seconds as a float. |
| `layer4.config` | `Layer4Config.reduced_scenarios` | `` | Return the effective reduced-scenario count bounded by `edge.reduced_scenarios_max`. |
| `layer4.config` | `Layer4Config.max_topology_modes` | `` | Return the configured maximum number of topology modes evaluated per invocation. |
| `layer4.config` | `Layer4Config.max_uq_dim` | `` | Return the configured maximum active uncertainty dimension used by cubature propagation. |
| `layer4.config` | `Layer4Config.top_k_ff` | `` | Return the effective full-fidelity shortlist size bounded by `edge.top_k_ff_max`. |
| `layer4.consistency` | `WLSConsistency.evaluate` | `x, C, trust, topology` | Reconcile Vg/Va/W by WLS/KKT and return `C*`, `J_C`, residuals, and consistency margin. |
| `layer4.dependency` | `DependencyCheck.to_dict` | `` | Serialize one dependency-check record into a JSON-compatible dictionary for preflight output. |
| `layer4.dependency` | `check_dependencies` | `config` | Check expected external package roots/files and return structured availability evidence. |
| `layer4.engine` | `Layer4Engine.run` | `data` | Execute the complete bounded Layer-4 prediction/optimization/verification pipeline for one Layer-3 snapshot mapping. |
| `layer4.explicit` | `ExplicitParetoPolicy.theta` | `snapshot` | Build the explicit-region parameter vector `[risk_signal,wind_speed,mean_trust,mean_coupling,stage_code]`. |
| `layer4.explicit` | `ExplicitParetoPolicy.proposals` | `snapshot` | Return validated PWA action proposals for all regions containing the current parameter vector. |
| `layer4.explicit` | `ExplicitParetoPolicy.status` | `` | Report explicit-policy file path, validation status, region count, and online fallback. |
| `layer4.feasibility` | `FeasibilityEngine.evaluate_trajectory` | `trajectory, network, snapshot, degradation=None, *, actions=None, scenario=None, tube=None, terminal=None` | Evaluate hard feasibility and continuous normalized violation for a predicted trajectory. |
| `layer4.feasibility` | `FeasibilityEngine.chance_probability` | `candidates` | Return aggregate chance risk while preserving optimizer-computed per-candidate violation probabilities when available. |
| `layer4.hashing` | `canonical_bytes` | `value: Any` | Serialize a JSON-compatible value deterministically for hashing. |
| `layer4.hashing` | `sha256_obj` | `value: Any` | Return canonical SHA-256 hex digest for a JSON-compatible object. |
| `layer4.hashing` | `chain_hash` | `*parts: Any` | Return SHA-256 over the canonical concatenation of supplied provenance parts. |
| `layer4.knowledge` | `KnowledgeContext.validate` | `` | Check direct SARG/CRP contract files without performing selection. |
| `layer4.knowledge` | `KnowledgeContext.snapshot_prior` | `snapshot` | Extract TEP/CRP/SARG/risk/constraint prior evidence from the authoritative Layer-3 snapshot/guidance. |
| `layer4.models` | `AtomicSnapshot.snapshot_time` | `` | Return `reference_time_s` as the compatibility snapshot-time property. |
| `layer4.models` | `AtomicSnapshot.to_dict` | `` | Serialize canonical snapshot fields and compatibility aliases while excluding the retained raw source mapping. |
| `layer4.models` | `Scenario.to_dict` | `` | Serialize all scenario decision, uncertainty, topology, constraint, objective, degradation, and provenance fields. |
| `layer4.models` | `Candidate.to_dict` | `` | Serialize all candidate fields and add the public result aliases defined by the Layer-4 output contract. |
| `layer4.models` | `Layer4Result.to_dict` | `` | Serialize the invocation result and add candidate-indexed trajectory, risk, uncertainty, and network prediction views. |
| `layer4.objectives` | `ObjectiveEngine.target_ned` | `snapshot` | Convert a Layer-3 ENU mission target envelope into the internal NED target vector. |
| `layer4.objectives` | `ObjectiveEngine.compute` | `trajectory, covariances, network, actions, snapshot, scenario` | Compute all seven Layer-4 objective values for one predicted candidate. |
| `layer4.objectives` | `ObjectiveEngine.normalize` | `obj` | Normalize the seven objectives using configured low/high ranges. |
| `layer4.objectives` | `ObjectiveEngine.scalarize` | `obj, weights=None` | Normalize and weighted-sum the seven objectives, renormalizing nonnegative weights to one. |
| `layer4.offline` | `fit_qlpv_npz` | `dataset_path, output_npz, output_json, ridge=1e-08` | Fit per-vertex affine qLPV matrices from an offline NPZ transition dataset and write NPZ/JSON artifacts. |
| `layer4.offline` | `deim_indices` | `U, m` | Return greedy DEIM interpolation indices for a supplied basis matrix. |
| `layer4.optimizer` | `Layer4MultiObjectiveOptimizer.optimize` | `U0, project, evaluate` | Optimize a projected action sequence using deterministic SPSA and an evaluator that returns robust/chance/constraint augmented cost. |
| `layer4.pareto` | `ParetoEngine.normalize` | `obj` | Normalize an objective dictionary using configured ranges. |
| `layer4.pareto` | `ParetoEngine.dominates` | `a, b, keys` | Test whether one normalized objective vector weakly dominates another and is strictly better in at least one component. |
| `layer4.pareto` | `ParetoEngine.rank` | `candidates` | Assign Pareto ranks to feasible, chance-safe candidates and return fronts in rank order. |
| `layer4.qlpv` | `QLPVModel.set_context` | `context` | Store the current Layer-3 context used by scheduling-variable construction. |
| `layer4.qlpv` | `QLPVModel.schedule_vector` | `trust, couplings` | Return `[mean_trust,mean_coupling,normalized_wind,stage_code]` for qLPV scheduling. |
| `layer4.qlpv` | `QLPVModel.weights` | `trust: dict[str, float], couplings: dict[str, float]` | Return the two qLPV vertex barycentric weights for current trust/coupling/context. |
| `layer4.qlpv` | `QLPVModel.matrices` | `trust: dict[str, float], couplings: dict[str, float], topology: dict` | Interpolate qLPV matrices and apply active-network coupling adjustment. |
| `layer4.qlpv` | `QLPVModel.step` | `x, a, d, trust, couplings, topology` | Propagate one qLPV state step and return the next state plus vertex-weight metadata. |
| `layer4.qlpv` | `QLPVModel.rollout` | `x0, actions, disturbances, trust_seq, coupling_seq, topology` | Propagate a complete horizon using action/disturbance, trust, coupling, and topology sequences. |
| `layer4.registry` | `CandidateRegistry.register` | `candidate, model_hash, param_hash, solver_hash, *, snapshot_time=None` | Hash, sign, append, and enrich one candidate with model/parameter/solver/result provenance. |
| `layer4.registry` | `CandidateRegistry.event` | `event` | Append a generic invocation/provenance event to the configured JSONL event registry. |
| `layer4.rls` | `FFRLSCouplingPredictor.initial` | `snapshot` | Initialize one scalar RLS state per Layer-3 coupling edge. |
| `layer4.rls` | `FFRLSCouplingPredictor.step` | `state: dict, snapshot, trust: dict[str, float], topology: dict, *, scenario=None, step_index: int=0, return_details: bool=False` | Advance edge coupling estimates under trust, topology, guidance, scenario perturbation, and slow-policy bounds. |
| `layer4.robust` | `RobustScenarioAggregator.evaluate` | `candidates` | Summarize per-candidate in-loop robust scores, case feasibility, chance risk, and worst-case identity. |
| `layer4.rom` | `PODDEIMSurrogate.deim_indices` | `U, m` | Select interpolation indices greedily from a POD/nonlinear basis. |
| `layer4.rom` | `PODDEIMSurrogate.reconstruct` | `X` | Reconstruct trajectories through POD-DEIM interpolation and report whether DEIM interpolation was used. |
| `layer4.rom` | `PODDEIMSurrogate.screen` | `trajectory` | Return ROM validity, RMS reconstruction error, radius, and interpolation diagnostics for a trajectory. |
| `layer4.rom` | `PODDEIMSurrogate.fit` | `snapshot_matrix, rank, deim_points=None` | Fit a mean-centered POD basis and DEIM indices from an offline snapshot matrix. |
| `layer4.scenario` | `ScenarioManager.generate` | `snapshot` | Build the bounded Cartesian product of topology, action, disturbance, degradation, coupling, and objective profiles. |
| `layer4.scenario` | `ScenarioManager.uncertainty_pool` | `scenarios: list[Scenario], n: int &#124; None=None` | Remove decision alternatives from probability sampling and reduce uncertainty-only disturbance/degradation/coupling/topology cases. |
| `layer4.scenario` | `ScenarioManager.reduce` | `scenarios: list[Scenario], n: int &#124; None=None` | Reduce scenarios with probability-weighted bounded medoid selection while reassigning probability mass. |
| `layer4.snapshot` | `Layer3SnapshotAdapter.canonical_hash` | `snap: Mapping[str, Any]` | Compute the canonical SHA-256 digest over the immutable Layer-4 snapshot view. |
| `layer4.snapshot` | `Layer3SnapshotAdapter.adapt` | `data: Mapping[str, Any]` | Validate and convert a Layer-3 NetworkSnapshot or StepResult mapping into `AtomicSnapshot`. |
| `layer4.state` | `StateCodec.dim` | `` | Return the fixed numerical state dimension implied by the loaded state-schema field expansion. |
| `layer4.state` | `StateCodec.encode` | `snapshot` | Encode the configured canonical Layer-3 fields into the fixed-order qLPV state vector. |
| `layer4.state` | `StateCodec.decode` | `x` | Decode a fixed-order numerical state vector to named state groups. |
| `layer4.state` | `StateCodec.slice` | `prefix: str` | Return integer indices whose state name equals or begins with the requested prefix. |
| `layer4.topology` | `TopologyMode.to_dict` | `` | Serialize one reachable topology mode and its activation/transition provenance to a dictionary. |
| `layer4.topology` | `DFATopologyManager.modes` | `snapshot, max_modes: int &#124; None=None` | Enumerate bounded reachable nominal/drop-nonmandatory topology modes from the current snapshot. |
| `layer4.topology` | `DFATopologyManager.transition` | `current_mode: str, event: str, topology: dict[str, Any]` | Apply one explicit allowed DFA event to a supplied topology for tests/offline tooling. |
| `layer4.trust` | `BetaTrustPredictor.initial` | `snapshot` | Initialize Beta pseudo-count state from current normalized Layer-3 Twin weights. |
| `layer4.trust` | `BetaTrustPredictor.step` | `state: dict, snapshot, degradation: dict &#124; None=None, *, step_index: int=0, dt_s: float=1.0, return_details: bool=False` | Advance trust evidence one horizon step and return predicted normalized Twin weights. |
| `layer4.tube` | `PeriodicTubeMPC.sequence_bounds` | `tube, trust_seq, coupling_seq, topology` | Compute per-step tube-tightened input intervals, feedback gains, and tightening magnitudes. |
| `layer4.tube` | `PeriodicTubeMPC.robust_intersection_bounds` | `cases, H` | Intersect tube-tightened action sets across robust uncertainty cases. |
| `layer4.tube` | `PeriodicTubeMPC.project` | `U, lo, hi` | Clip an action sequence elementwise to supplied lower/upper robust bounds. |
| `layer4.tube` | `PeriodicTubeMPC.optimize` | `x0, U0, D, trust_seq, coupling_seq, topology, *, return_meta: bool=False` | Generate a bounded quadratic dynamic warm-start only; the full Layer-4 objective is optimized by `Layer4MultiObjectiveOptimizer`. |
| `layer4.tube` | `PeriodicTubeMPC.propagate_tube` | `trust_seq, coupling_seq, topology, H` | Propagate interval tube radii over a horizon under qLPV closed-loop matrices. |
| `layer4.tube` | `PeriodicTubeMPC.terminal_certificate` | `trust_seq, coupling_seq, topology` | Construct and validate the periodic box robust-positive-invariant terminal family. |
| `layer4.tube` | `PeriodicTubeMPC.terminal_diagnostic` | `tube, trust_seq, coupling_seq, topology` | Compatibility alias returning the same periodic RPI terminal certificate. |
| `layer4.uq` | `SquareRootCubatureUQ.initial_covariance` | `snapshot` | Embed the Layer-3 trans-domain covariance into the configured full qLPV state covariance. |
| `layer4.uq` | `SquareRootCubatureUQ.initial_sqrt` | `snapshot` | Return a numerically stable square-root factor of the initial qLPV covariance. |
| `layer4.uq` | `SquareRootCubatureUQ.propagate_step_sqrt` | `m, S, a, d, trust, couplings, topology` | Propagate one mean/square-root covariance step with spherical-radial cubature. |
| `layer4.uq` | `SquareRootCubatureUQ.propagate_step` | `m, C, a, d, trust, couplings, topology` | Propagate one mean/full covariance step using square-root cubature internally. |
| `layer4.uq` | `SquareRootCubatureUQ.rollout` | `m0, C0, actions, disturbances, trust_seq, coupling_seq, topology, *, return_roots: bool=False` | Propagate state mean and covariance over the complete horizon and optionally return square-root factors. |
| `layer4.utils` | `read_json` | `path: str &#124; Path` | Read a UTF-8 JSON file into Python objects. |
| `layer4.utils` | `write_json` | `path: str &#124; Path, value: Any` | Write a Python object as deterministic UTF-8 JSON, creating parent directories. |
| `layer4.utils` | `json_default` | `x: Any` | Convert NumPy/scalar-like objects to JSON-compatible values for serialization. |
| `layer4.utils` | `finite_float` | `x: Any, default: float=0.0` | Convert a value to finite float or return the supplied default for invalid/non-finite input. |
| `layer4.utils` | `get_path` | `obj: Any, path: str, default: Any=None` | Read a dotted nested path from a mapping/object and return a default when unavailable. |
| `layer4.utils` | `set_path` | `obj: dict[str, Any], path: str, value: Any` | Create/update a dotted nested path inside a dictionary. |
| `layer4.utils` | `as_vector` | `x: Any, length: int &#124; None=None, default: float=0.0` | Convert a value to a float vector of optional fixed length using default fill. |
| `layer4.utils` | `normalize_probabilities` | `p: Iterable[float]` | Normalize an iterable of nonnegative probability-like values to sum to one. |
| `layer4.utils` | `clip01` | `x: float` | Clamp a scalar to the closed interval `[0,1]`. |
| `layer4.verification` | `FullFidelityVerifier.verify` | `candidate, snapshot, scenario=None` | Replay a candidate through external Layer-3/Twin runtime and set verified only when all strict full-fidelity gates pass. |
| `layer4.vtol` | `VTOLProfile.limits` | `mode: str` | Return mode-aware min/max airspeed, wind, and gust limits from external Phoenix YAML or Layer-4 fallbacks. |

### 9.4 Serialization helpers and properties

| Callable/property | Definition/use |
|---|---|
| `AtomicSnapshot.snapshot_time` | Read-only alias returning `reference_time_s` for synchronization-compatible consumers. |
| `AtomicSnapshot.to_dict()` | Serialize the validated atomic snapshot into canonical Layer-4 field names plus compatibility aliases while omitting the retained raw `source_snapshot`. |
| `Scenario.to_dict()` | Serialize all scenario decision, uncertainty, topology, constraint, objective, degradation, and provenance fields to a JSON-compatible dictionary. |
| `Candidate.to_dict()` | Serialize the complete candidate and add the executable-contract aliases documented in Section 14.2. |
| `Layer4Result.to_dict()` | Serialize invocation results and add derived trajectory, risk, uncertainty, and network prediction dictionaries keyed by candidate identifier. |
| `TopologyMode.to_dict()` | Serialize a reachable DFA topology mode including mode id, topology payload, transition provenance, and activation timing. |
| `DependencyCheck.to_dict()` | Serialize one external-dependency availability check for preflight/reporting. |

### 9.5 Dataclass variables

#### `AtomicSnapshot`

| Variable | Type | Definition/use |
|---|---|---|
| `version` | `str` | Layer-3 policy/snapshot version identifier; Layer 4 copies it into every candidate and registry record. |
| `reference_time_s` | `float` | Snapshot reference time in seconds; it anchors all Layer-4 horizon times and full-fidelity replay timestamps. |
| `hash` | `str` | Canonical Layer-4 SHA-256 digest of the immutable snapshot view. |
| `std` | `dict` | Layer-3 standardized trans-domain state dictionary; Layer 4 reads canonical MESA_NAV, WingMPET, and MicroMetTwin representations from it. |
| `center_of_consistency` | `dict` | Current Layer-3 CoC dictionary; it is preserved in the atomic input and available to state/context consumers. |
| `mismatch` | `float|null` | Optional current Layer-3 network inconsistency `J_C`; it is preserved as the starting network consistency evidence. |
| `weights` | `dict[str,float]` | Current Twin trust-weight mapping `{TwinName: weight}`; it initializes discounted Beta future weights. |
| `couplings` | `dict[str,float]` | Current edge-coupling mapping `{source->target: strength}`; it initializes bounded FF-RLS coupling prediction. |
| `topology` | `dict` | Current Layer-3 network topology dictionary; Layer 4 uses active edges, edge metadata, mandatory flags, relevance, and tolerance for topology/CoC prediction. |
| `consistency_margin` | `float|null` | Optional current Layer-3 network margin `mu`; it is preserved and used by full-fidelity/network-bound logic. |
| `uncertainty_td` | `dict` | Trans-domain uncertainty dictionary; a covariance matrix plus ordering is embedded into the qLPV state covariance. |
| `guidance` | `dict` | Layer-3.3 guidance dictionary; Layer 4 consumes risk, constraints, transient coupling, TEP/CRP/SARG, and optimization/reference hints without committing them. |
| `constraints` | `dict` | Optional Layer-3 constraint dictionary merged into generated scenario constraints. |
| `context` | `dict` | Mission/environment/context dictionary; Layer 4 consumes target, stage/flight mode, wind, clearance, and related runtime context. |
| `stability` | `dict` | Optional Layer-3 dynamic stability dictionary; `stable=false` creates a hard feasibility violation. |
| `provenance` | `dict` | Layer-3 provenance dictionary; it supplies snapshot kind, hash, and Fast/Meso/Slow synchronization-boundary evidence. |
| `slow_policy` | `dict` | Optional Layer-3 slow-policy dictionary containing weight, coupling, and network consistency bounds. |
| `source_snapshot` | `dict` | Original unwrapped source mapping retained internally and omitted from `to_dict()`. |

#### `Scenario`

| Variable | Type | Definition/use |
|---|---|---|
| `scenario_id` | `str` | Deterministic raw/reduced scenario identifier such as `S00001`. |
| `probability` | `float` | Normalized scenario probability mass after generation/reduction. |
| `topology_mode` | `str` | DFA topology-mode identifier used for this scenario. |
| `topology` | `dict` | Scenario topology instance associated with the mode. |
| `action_sequence` | `list[list[float]]` | Initial horizon action seed before tube warm start and seven-objective optimization. |
| `disturbance_sequence` | `list[list[float]]` | Horizon additive disturbance sequence. |
| `topology_sequence` | `list[dict]` | Per-step topology sequence supporting delayed topology-mode activation. |
| `parameters` | `dict` | Action/disturbance/degradation/coupling/objective/knowledge scenario metadata. |
| `constraints` | `dict` | Merged Layer-3, guidance, degradation, and coupling hard-limit overrides. |
| `objectives` | `dict[str,float]` | Scenario-specific seven-objective scalarization weights; empty means configured defaults. |
| `degradation` | `dict` | Per-Twin degradation parameters for trust and feasibility prediction. |
| `provenance` | `dict` | Generator/mode/objective/non-commit provenance for the scenario. |

#### `Candidate`

| Variable | Type | Definition/use |
|---|---|---|
| `candidate_id` | `str` | Deterministic Layer-4 candidate identifier such as `C0001`. |
| `scenario_id` | `str` | Identifier of the retained seed scenario from which this candidate was optimized. |
| `snapshot_version` | `str` | Layer-3 policy/snapshot version inherited by the candidate. |
| `snapshot_hash` | `str` | Canonical SHA-256 digest of the atomic Layer-4 input view. |
| `probability` | `float` | Probability mass of the retained seed scenario after reduction. |
| `trajectory` | `list[list[float]]` | Predicted qLPV/UQ mean state sequence with shape `(H+1,nx)` in `resources/state_schema.json` order. |
| `uncertainty` | `list[list[list[float]]]` | Predicted covariance sequence with shape `(H+1,nx,nx)`. |
| `network_trajectory` | `list[dict]` | Per-step future network records containing `W,K,G,C_star,J_C,mu`, residuals, tube, and estimator evidence. |
| `actions` | `list[list[float]]` | Optimized hypothetical action sequence with shape `(H,5)` in `action_order`; it is never an actuator command. |
| `objective_vector` | `dict[str,float]` | Raw seven-objective mapping `{mission,time,energy,risk,uncertainty,consistency,margin}`. |
| `normalized_objectives` | `dict[str,float]` | Objective mapping normalized with configured low/high intervals. |
| `feasible` | `bool` | Final seed-case hard-feasibility flag additionally requiring chance safety, terminal certification, and nonempty robust action intersection. |
| `violation_probability` | `float in [0,1]` | Optimizer-computed probability of hard violation across the reduced uncertainty-only pool; producer-side clamped to the closed probability domain. |
| `pareto_rank` | `int|null` | Non-dominated front index where `0` is the first Pareto front; ineligible candidates may remain `null`. |
| `rom_valid` | `bool|null` | ROM-screen result where `true` is inside the configured validity envelope, `false` is outside, and `null` means disabled/unavailable. |
| `rom_error` | `float|null` | RMS POD-DEIM trajectory reconstruction error or `null` when ROM screening is unavailable. |
| `verified` | `bool` | Strict final verification flag that is true only after successful external full-fidelity replay and all gates. |
| `verification` | `dict` | Full-fidelity verification evidence dictionary or an unavailable/disabled reason. |
| `provenance` | `dict` | Candidate generation, optimization, feasibility, tube, ROM, hash, and registry evidence. |
| `signature` | `str|null` | Chained SHA-256 execution signature covering snapshot, candidate, model, parameter, solver, and result hashes. |
| `scalar_cost` | `float|null` | Weighted normalized seven-objective cost for the candidate seed objective profile. |
| `robust_score` | `float|null` | Worst-case scalarized cost returned by the in-loop uncertainty evaluator. |
| `robust_feasible` | `bool|null` | Robust hard/chance/terminal/action-intersection feasibility flag across the uncertainty pool. |
| `worst_case_scenario_id` | `str|null` | Identifier of the uncertainty case producing the maximum scalarized cost. |
| `worst_case_disturbance` | `str|null` | Disturbance name associated with the worst-case uncertainty scenario. |

#### `Layer4Result`

| Variable | Type | Definition/use |
|---|---|---|
| `snapshot_version` | `str` | Version of the atomic Layer-3 snapshot processed by this invocation. |
| `snapshot_hash` | `str` | Canonical hash of the atomic Layer-3 snapshot processed by this invocation. |
| `pareto_front` | `list[dict]` | Serialized candidate records in Pareto rank 0 after feasibility/chance filtering. |
| `verified_candidates` | `list[dict]` | Subset of candidates whose external full-fidelity replay set `verified=true`. |
| `candidates` | `list[dict]` | All bounded retained/optimized candidate records. |
| `budget` | `dict` | Elapsed CPU, memory, energy, cardinality, and budget-compliance evidence. |
| `conformance` | `dict[str,bool]` | Boolean implementation/runtime conformance checks `C_atomic...C_terminal` for the invocation. |
| `provenance` | `dict` | Layer/formalism/model/parameter/solver/knowledge/explicit-policy/optimization provenance for the invocation. |
| `robust_summary` | `dict` | Cross-candidate summary of in-loop robust scores, chance risk, uncertainty cases, and worst-case identity. |
| `actuator_command` | `bool` | Always `false`; Layer 4 does not write actuator commands. |
| `network_commit` | `bool` | Always `false`; Layer 4 does not commit `W`, `K`, `G`, topology, or policy changes. |

#### `StateField`, `TopologyMode`, and `DependencyCheck`

| Class.field | Type | Definition/use |
|---|---|---|
| `StateField.name` | `str` | Base field name used by the state codec. |
| `StateField.path` | `str` | Dotted source path resolved during snapshot encoding. |
| `StateField.length` | `int` | Number of scalar state elements represented by the field. |
| `StateField.default` | `float` | Fallback scalar used when source data are unavailable. |
| `TopologyMode.mode_id` | `str` | Unique mode identifier such as `G_nominal` or a dropped-edge mode. |
| `TopologyMode.topology` | `dict` | Complete topology mapping for the mode. |
| `TopologyMode.event` | `str` | DFA event that generated the mode. |
| `TopologyMode.probability` | `float` | Normalized mode probability used during scenario-factor generation. |
| `TopologyMode.predecessor` | `str` | Predecessor mode id recorded for transition provenance. |
| `TopologyMode.transition_valid` | `bool` | Whether the represented transition is authorized by the DFA policy. |
| `DependencyCheck.name` | `str` | External-root environment/configuration key being checked. |
| `DependencyCheck.root` | `str or null` | Resolved filesystem root or null when unavailable. |
| `DependencyCheck.ok` | `bool` | True when all required paths for the dependency exist. |
| `DependencyCheck.required` | `list[str]` | Required relative paths checked below the root. |
| `DependencyCheck.missing` | `list[str]` | Required relative paths not found. |
| `DependencyCheck.note` | `str` | Human-readable vendor/dependency note. |
| `DependencyCheck.used_by` | `list[str] or null` | Layer-4 components that depend on this external root. |

## 10. Internal online pipeline and callable library components

The normal `Layer4Engine.run()` chain is: snapshot adapter → knowledge/topology/scenario generation/reduction → Beta trust + FF-RLS coupling → qLPV/tube/RPI → robust uncertainty pool → seven-objective optimizer → exact final square-root cubature UQ → WLS CoC → hard feasibility/chance → Pareto → POD-DEIM screen → selective full fidelity → append-only registry.

### 10.1 `layer4.snapshot`

Layer-3 NetworkSnapshot/StepResult unwrapping, validation, canonical hashing, and AtomicSnapshot creation.

| Callable | Arguments | Output/behavior |
|---|---|---|
| `Layer3SnapshotAdapter.canonical_hash` | `snap: Mapping[str, Any]` | Compute the canonical SHA-256 digest over the immutable Layer-4 snapshot view. |
| `Layer3SnapshotAdapter.adapt` | `data: Mapping[str, Any]` | Validate and convert a Layer-3 NetworkSnapshot or StepResult mapping into `AtomicSnapshot`. |

### 10.2 `layer4.topology`

Bounded DFA enumeration and transition of reachable topology modes.

| Callable | Arguments | Output/behavior |
|---|---|---|
| `TopologyMode.to_dict` | `` | Serialize one reachable topology mode and its activation/transition provenance to a dictionary. |
| `DFATopologyManager.modes` | `snapshot, max_modes: int | None=None` | Enumerate bounded reachable nominal/drop-nonmandatory topology modes from the current snapshot. |
| `DFATopologyManager.transition` | `current_mode: str, event: str, topology: dict[str, Any]` | Apply one explicit allowed DFA event to a supplied topology for tests/offline tooling. |

### 10.3 `layer4.scenario`

Bounded factorized what-if generation, uncertainty-only pooling, and probability-preserving scenario reduction.

| Callable | Arguments | Output/behavior |
|---|---|---|
| `ScenarioManager.generate` | `snapshot` | Build the bounded Cartesian product of topology, action, disturbance, degradation, coupling, and objective profiles. |
| `ScenarioManager.uncertainty_pool` | `scenarios: list[Scenario], n: int | None=None` | Remove decision alternatives from probability sampling and reduce uncertainty-only disturbance/degradation/coupling/topology cases. |
| `ScenarioManager.reduce` | `scenarios: list[Scenario], n: int | None=None` | Reduce scenarios with probability-weighted bounded medoid selection while reassigning probability mass. |

### 10.4 `layer4.trust`

Discounted Beta evidence prediction for future Twin weights.

| Callable | Arguments | Output/behavior |
|---|---|---|
| `BetaTrustPredictor.initial` | `snapshot` | Initialize Beta pseudo-count state from current normalized Layer-3 Twin weights. |
| `BetaTrustPredictor.step` | `state: dict, snapshot, degradation: dict | None=None, *, step_index: int=0, dt_s: float=1.0, return_details: bool=False` | Advance trust evidence one horizon step and return predicted normalized Twin weights. |

### 10.5 `layer4.rls`

Forgetting-factor RLS prediction of active coupling strengths.

| Callable | Arguments | Output/behavior |
|---|---|---|
| `FFRLSCouplingPredictor.initial` | `snapshot` | Initialize one scalar RLS state per Layer-3 coupling edge. |
| `FFRLSCouplingPredictor.step` | `state: dict, snapshot, trust: dict[str, float], topology: dict, *, scenario=None, step_index: int=0, return_details: bool=False` | Advance edge coupling estimates under trust, topology, guidance, scenario perturbation, and slow-policy bounds. |

### 10.6 `layer4.qlpv`

Polytopic qLPV network-aware state predictor and rollout.

| Callable | Arguments | Output/behavior |
|---|---|---|
| `QLPVModel.set_context` | `context` | Store the current Layer-3 context used by scheduling-variable construction. |
| `QLPVModel.schedule_vector` | `trust, couplings` | Return `[mean_trust,mean_coupling,normalized_wind,stage_code]` for qLPV scheduling. |
| `QLPVModel.weights` | `trust: dict[str, float], couplings: dict[str, float]` | Return the two qLPV vertex barycentric weights for current trust/coupling/context. |
| `QLPVModel.matrices` | `trust: dict[str, float], couplings: dict[str, float], topology: dict` | Interpolate qLPV matrices and apply active-network coupling adjustment. |
| `QLPVModel.step` | `x, a, d, trust, couplings, topology` | Propagate one qLPV state step and return the next state plus vertex-weight metadata. |
| `QLPVModel.rollout` | `x0, actions, disturbances, trust_seq, coupling_seq, topology` | Propagate a complete horizon using action/disturbance, trust, coupling, and topology sequences. |

### 10.7 `layer4.tube`

Robust interval-tube propagation, input tightening, warm-start MPC, and periodic RPI terminal certification.

| Callable | Arguments | Output/behavior |
|---|---|---|
| `PeriodicTubeMPC.sequence_bounds` | `tube, trust_seq, coupling_seq, topology` | Compute per-step tube-tightened input intervals, feedback gains, and tightening magnitudes. |
| `PeriodicTubeMPC.robust_intersection_bounds` | `cases, H` | Intersect tube-tightened action sets across robust uncertainty cases. |
| `PeriodicTubeMPC.project` | `U, lo, hi` | Clip an action sequence elementwise to supplied lower/upper robust bounds. |
| `PeriodicTubeMPC.optimize` | `x0, U0, D, trust_seq, coupling_seq, topology, *, return_meta: bool=False` | Generate a bounded quadratic dynamic warm-start only; the full Layer-4 objective is optimized by `Layer4MultiObjectiveOptimizer`. |
| `PeriodicTubeMPC.propagate_tube` | `trust_seq, coupling_seq, topology, H` | Propagate interval tube radii over a horizon under qLPV closed-loop matrices. |
| `PeriodicTubeMPC.terminal_certificate` | `trust_seq, coupling_seq, topology` | Construct and validate the periodic box robust-positive-invariant terminal family. |
| `PeriodicTubeMPC.terminal_diagnostic` | `tube, trust_seq, coupling_seq, topology` | Compatibility alias returning the same periodic RPI terminal certificate. |

### 10.8 `layer4.optimizer`

Bounded deterministic SPSA augmented-Lagrangian optimizer for the full Layer-4 objective/gates.

| Callable | Arguments | Output/behavior |
|---|---|---|
| `Layer4MultiObjectiveOptimizer.optimize` | `U0, project, evaluate` | Optimize a projected action sequence using deterministic SPSA and an evaluator that returns robust/chance/constraint augmented cost. |

### 10.9 `layer4.uq`

Square-root spherical-radial cubature uncertainty propagation.

| Callable | Arguments | Output/behavior |
|---|---|---|
| `SquareRootCubatureUQ.initial_covariance` | `snapshot` | Embed the Layer-3 trans-domain covariance into the configured full qLPV state covariance. |
| `SquareRootCubatureUQ.initial_sqrt` | `snapshot` | Return a numerically stable square-root factor of the initial qLPV covariance. |
| `SquareRootCubatureUQ.propagate_step_sqrt` | `m, S, a, d, trust, couplings, topology` | Propagate one mean/square-root covariance step with spherical-radial cubature. |
| `SquareRootCubatureUQ.propagate_step` | `m, C, a, d, trust, couplings, topology` | Propagate one mean/full covariance step using square-root cubature internally. |
| `SquareRootCubatureUQ.rollout` | `m0, C0, actions, disturbances, trust_seq, coupling_seq, topology, *, return_roots: bool=False` | Propagate state mean and covariance over the complete horizon and optionally return square-root factors. |

### 10.10 `layer4.consistency`

Weighted least-squares Center-of-Consistency and cross-domain residual/margin computation.

| Callable | Arguments | Output/behavior |
|---|---|---|
| `WLSConsistency.evaluate` | `x, C, trust, topology` | Reconcile Vg/Va/W by WLS/KKT and return `C*`, `J_C`, residuals, and consistency margin. |

### 10.11 `layer4.feasibility`

Hard physical/Twin/network/mission feasibility and continuous optimizer violation scoring.

| Callable | Arguments | Output/behavior |
|---|---|---|
| `FeasibilityEngine.evaluate_trajectory` | `trajectory, network, snapshot, degradation=None, *, actions=None, scenario=None, tube=None, terminal=None` | Evaluate hard feasibility and continuous normalized violation for a predicted trajectory. |
| `FeasibilityEngine.chance_probability` | `candidates` | Return aggregate chance risk while preserving optimizer-computed per-candidate violation probabilities when available. |

### 10.12 `layer4.objectives`

Seven-objective computation, normalization, and weighted scalarization.

| Callable | Arguments | Output/behavior |
|---|---|---|
| `ObjectiveEngine.target_ned` | `snapshot` | Convert a Layer-3 ENU mission target envelope into the internal NED target vector. |
| `ObjectiveEngine.compute` | `trajectory, covariances, network, actions, snapshot, scenario` | Compute all seven Layer-4 objective values for one predicted candidate. |
| `ObjectiveEngine.normalize` | `obj` | Normalize the seven objectives using configured low/high ranges. |
| `ObjectiveEngine.scalarize` | `obj, weights=None` | Normalize and weighted-sum the seven objectives, renormalizing nonnegative weights to one. |

### 10.13 `layer4.pareto`

Feasible/chance-safe non-dominated ranking in the seven-objective space.

| Callable | Arguments | Output/behavior |
|---|---|---|
| `ParetoEngine.normalize` | `obj` | Normalize an objective dictionary using configured ranges. |
| `ParetoEngine.dominates` | `a, b, keys` | Test whether one normalized objective vector weakly dominates another and is strictly better in at least one component. |
| `ParetoEngine.rank` | `candidates` | Assign Pareto ranks to feasible, chance-safe candidates and return fronts in rank order. |

### 10.14 `layer4.rom`

POD-DEIM reconstruction, validity screening, and offline basis fitting.

| Callable | Arguments | Output/behavior |
|---|---|---|
| `PODDEIMSurrogate.deim_indices` | `U, m` | Select interpolation indices greedily from a POD/nonlinear basis. |
| `PODDEIMSurrogate.reconstruct` | `X` | Reconstruct trajectories through POD-DEIM interpolation and report whether DEIM interpolation was used. |
| `PODDEIMSurrogate.screen` | `trajectory` | Return ROM validity, RMS reconstruction error, radius, and interpolation diagnostics for a trajectory. |
| `PODDEIMSurrogate.fit` | `snapshot_matrix, rank, deim_points=None` | Fit a mean-centered POD basis and DEIM indices from an offline snapshot matrix. |

### 10.15 `layer4.explicit`

Validated explicit PWA action proposal lookup for E4-72 warm-start/candidate generation.

| Callable | Arguments | Output/behavior |
|---|---|---|
| `ExplicitParetoPolicy.theta` | `snapshot` | Build the explicit-region parameter vector `[risk_signal,wind_speed,mean_trust,mean_coupling,stage_code]`. |
| `ExplicitParetoPolicy.proposals` | `snapshot` | Return validated PWA action proposals for all regions containing the current parameter vector. |
| `ExplicitParetoPolicy.status` | `` | Report explicit-policy file path, validation status, region count, and online fallback. |

### 10.16 `layer4.verification`

Selective full-fidelity Layer-3/Twin replay and strict verified-label gates.

| Callable | Arguments | Output/behavior |
|---|---|---|
| `FullFidelityVerifier.verify` | `candidate, snapshot, scenario=None` | Replay a candidate through external Layer-3/Twin runtime and set verified only when all strict full-fidelity gates pass. |

### 10.17 `layer4.registry`

Append-only candidate/result hashing and invocation provenance JSONL registry.

| Callable | Arguments | Output/behavior |
|---|---|---|
| `CandidateRegistry.register` | `candidate, model_hash, param_hash, solver_hash, *, snapshot_time=None` | Hash, sign, append, and enrich one candidate with model/parameter/solver/result provenance. |
| `CandidateRegistry.event` | `event` | Append a generic invocation/provenance event to the configured JSONL event registry. |

### 10.18 `layer4.robust`

Summary of robust min-max/chance evidence produced inside the optimizer.

| Callable | Arguments | Output/behavior |
|---|---|---|
| `RobustScenarioAggregator.evaluate` | `candidates` | Summarize per-candidate in-loop robust scores, case feasibility, chance risk, and worst-case identity. |

### 10.19 `layer4.knowledge`

Read-only TEP/CRP/SARG prior and external contract/provenance adapter.

| Callable | Arguments | Output/behavior |
|---|---|---|
| `KnowledgeContext.validate` | `` | Check direct SARG/CRP contract files without performing selection. |
| `KnowledgeContext.snapshot_prior` | `snapshot` | Extract TEP/CRP/SARG/risk/constraint prior evidence from the authoritative Layer-3 snapshot/guidance. |

### 10.20 `layer4.dependency`

External TDDT dependency presence and contract-file checks.

| Callable | Arguments | Output/behavior |
|---|---|---|
| `DependencyCheck.to_dict` | `` | Serialize one dependency-check record into a JSON-compatible dictionary for preflight output. |
| `check_dependencies` | `config` | Check expected external package roots/files and return structured availability evidence. |

### 10.21 `layer4.vtol`

Read-only Phoenix VTOL mode-aware limit adapter with Layer-4 fallbacks.

| Callable | Arguments | Output/behavior |
|---|---|---|
| `VTOLProfile.limits` | `mode: str` | Return mode-aware min/max airspeed, wind, and gust limits from external Phoenix YAML or Layer-4 fallbacks. |

### 10.22 `layer4.budget`

Edge CPU/memory/energy measurement and hard budget evaluation.

| Callable | Arguments | Output/behavior |
|---|---|---|
| `peak_rss_mb` | `` | Return process peak resident memory in MiB with Linux/macOS unit handling. |
| `evaluate_budget` | `config, elapsed_s: float` | Evaluate elapsed CPU, peak memory, and estimated compute energy against configured budgets. |

### 10.23 `layer4.hashing`

Canonical JSON-compatible SHA-256 hashing and chained execution signatures.

| Callable | Arguments | Output/behavior |
|---|---|---|
| `canonical_bytes` | `value: Any` | Serialize a JSON-compatible value deterministically for hashing. |
| `sha256_obj` | `value: Any` | Return canonical SHA-256 hex digest for a JSON-compatible object. |
| `chain_hash` | `*parts: Any` | Return SHA-256 over the canonical concatenation of supplied provenance parts. |

### 10.24 `layer4.utils`

JSON, numeric sanitization, nested-path, vector, probability, and clipping helpers.

| Callable | Arguments | Output/behavior |
|---|---|---|
| `read_json` | `path: str | Path` | Read a UTF-8 JSON file into Python objects. |
| `write_json` | `path: str | Path, value: Any` | Write a Python object as deterministic UTF-8 JSON, creating parent directories. |
| `json_default` | `x: Any` | Convert NumPy/scalar-like objects to JSON-compatible values for serialization. |
| `finite_float` | `x: Any, default: float=0.0` | Convert a value to finite float or return the supplied default for invalid/non-finite input. |
| `get_path` | `obj: Any, path: str, default: Any=None` | Read a dotted nested path from a mapping/object and return a default when unavailable. |
| `set_path` | `obj: dict[str, Any], path: str, value: Any` | Create/update a dotted nested path inside a dictionary. |
| `as_vector` | `x: Any, length: int | None=None, default: float=0.0` | Convert a value to a float vector of optional fixed length using default fill. |
| `normalize_probabilities` | `p: Iterable[float]` | Normalize an iterable of nonnegative probability-like values to sum to one. |
| `clip01` | `x: float` | Clamp a scalar to the closed interval `[0,1]`. |

### 10.25 `layer4.offline`

Offline qLPV least-squares identification and DEIM index utility.

| Callable | Arguments | Output/behavior |
|---|---|---|
| `fit_qlpv_npz` | `dataset_path, output_npz, output_json, ridge=1e-08` | Fit per-vertex affine qLPV matrices from an offline NPZ transition dataset and write NPZ/JSON artifacts. |
| `deim_indices` | `U, m` | Return greedy DEIM interpolation indices for a supplied basis matrix. |

## 11. Seven-objective optimization semantics

| Objective | Raw definition/use |
|---|---|
| `mission` | Discounted stage distance plus terminal distance to the ENU target converted to NED; if no target exists it falls back to accumulated traveled distance. |
| `time` | Fixed horizon duration plus distance-to-go divided by mean horizontal ground speed with a configured speed floor. |
| `energy` | Sum of squared hypothetical action components times `dt`; this is compute-side candidate energy proxy, not a calibrated battery model. |
| `risk` | Layer-3 risk signal plus degradation/non-nominal-disturbance penalties plus continuous airspeed/wind boundary proximity. |
| `uncertainty` | Discounted sum of covariance traces over the predicted horizon. |
| `consistency` | Discounted sum of predicted WLS network mismatch `J_C`. |
| `margin` | Discounted squared deficit below configured `mu_target`. |

`Layer4MultiObjectiveOptimizer` receives a projection operator and an evaluator; it minimizes a deterministic SPSA augmented merit containing the robust weighted blend of worst/expected scalarized objective, continuous constraint violation, squared chance excess, and terminal-certificate failures.

The candidate objective-profile weights come from `Scenario.objectives`; an empty profile uses `objectives.scalarization_weights`, all negative weights are clipped to zero, and the final weight vector is normalized to sum to one.

## 12. Robust, chance, tube, and terminal semantics

- Action/objective alternatives are decisions, not random samples; `ScenarioManager.uncertainty_pool()` deduplicates uncertainty by topology, disturbance, degradation, and coupling mode.
- The same candidate action sequence is evaluated across every reduced uncertainty case; per-case probabilities are renormalized before expected/chance calculations.
- Robust scalar cost is `mix*max(case_costs) + (1-mix)*probability_weighted_expected_cost`, with `mix=optimization.robust_worst_case_weight`.
- Chance probability is the probability-weighted fraction of uncertainty cases whose hard feasibility result is false; acceptance requires `P_viol <= feasibility.alpha_risk`.
- `PeriodicTubeMPC.robust_intersection_bounds()` intersects all case-wise tube-tightened action intervals before every optimizer probe; an empty intersection is retained as hard infeasibility metadata.
- The terminal gate uses a periodic box-RPI fixed point on configured dynamic states and certifies only Schur periodic dynamics, containment, cycle closure, and radius bound.

## 13. Feasibility variables and scenario override names

Scenario constraints and `guidance.constraint_delta` may override only recognized names; unrecognized keys remain in scenario metadata but are ignored by `FeasibilityEngine._merge_limits()`.

| Name | Definition/use |
|---|---|
| `reference_min_clearance_m` | Alias mapped to `min_terrain_clearance_m` for Layer-3 guidance compatibility. |
| `min_terrain_clearance_m` | Minimum AGL after conservative vertical tube tightening. |
| `min_obstacle_clearance_m` | Minimum AGL minus building height after conservative vertical tube tightening. |
| `min_airspeed_m_s` | Minimum airspeed after subtracting airspeed tube radius. |
| `max_airspeed_m_s` | Maximum airspeed after adding airspeed tube radius. |
| `max_wind_m_s` | Maximum wind norm after conservative wind-radius addition. |
| `risk_max` | Maximum accepted Layer-3 guidance risk signal when provided. |
| `consistency_margin_guard` | Additional minimum `mu` guard combined with slow-policy/configured minimum margin. |

Final feasibility also enforces Twin validity, `J_C`, `mu`, optional slow-policy weight/coupling bounds, action bounds, explicit input stability, and required terminal certification.

## 14. Output JSON contract

### 14.1 Top-level `Layer4Result.to_dict()`

| Field | Definition/use |
|---|---|
| `snapshot_version` | Version of the atomic Layer-3 snapshot processed by this invocation. |
| `snapshot_hash` | Canonical hash of the atomic Layer-3 snapshot processed by this invocation. |
| `pareto_front` | Serialized candidate records in Pareto rank 0 after feasibility/chance filtering. |
| `verified_candidates` | Subset of candidates whose external full-fidelity replay set `verified=true`. |
| `candidates` | All bounded retained/optimized candidate records. |
| `budget` | Elapsed CPU, memory, energy, cardinality, and budget-compliance evidence. |
| `conformance` | Boolean implementation/runtime conformance checks `C_atomic...C_terminal` for the invocation. |
| `provenance` | Layer/formalism/model/parameter/solver/knowledge/explicit-policy/optimization provenance for the invocation. |
| `robust_summary` | Cross-candidate summary of in-loop robust scores, chance risk, uncertainty cases, and worst-case identity. |
| `actuator_command` | Always `false`; Layer 4 does not write actuator commands. |
| `network_commit` | Always `false`; Layer 4 does not commit `W`, `K`, `G`, topology, or policy changes. |
| `predicted_trajectories` | Dictionary `{candidate_id: trajectory}` derived from all candidates. |
| `risk_profiles` | Dictionary `{candidate_id: {chance_constraint_risk,risk_cost}}` derived from all candidates. |
| `uncertainty_profiles` | Dictionary `{candidate_id: covariance_sequence}` derived from all candidates. |
| `network_predictions` | Dictionary `{candidate_id: network_trajectory}` derived from all candidates. |

### 14.2 Serialized candidate fields

`Candidate.to_dict()` includes the dataclass fields plus executable-contract aliases listed below.

| Field | Definition/use |
|---|---|
| `candidate_id` | Deterministic Layer-4 candidate identifier such as `C0001`. |
| `scenario_id` | Identifier of the retained seed scenario from which this candidate was optimized. |
| `snapshot_version` | Layer-3 policy/snapshot version inherited by the candidate. |
| `snapshot_hash` | Canonical SHA-256 digest of the atomic Layer-4 input view. |
| `probability` | Probability mass of the retained seed scenario after reduction. |
| `trajectory` | Predicted qLPV/UQ mean state sequence with shape `(H+1,nx)` in `resources/state_schema.json` order. |
| `uncertainty` | Predicted covariance sequence with shape `(H+1,nx,nx)`. |
| `network_trajectory` | Per-step future network records containing `W,K,G,C_star,J_C,mu`, residuals, tube, and estimator evidence. |
| `actions` | Optimized hypothetical action sequence with shape `(H,5)` in `action_order`; it is never an actuator command. |
| `objective_vector` | Raw seven-objective mapping `{mission,time,energy,risk,uncertainty,consistency,margin}`. |
| `normalized_objectives` | Objective mapping normalized with configured low/high intervals. |
| `feasible` | Final seed-case hard-feasibility flag additionally requiring chance safety, terminal certification, and nonempty robust action intersection. |
| `violation_probability` | Optimizer-computed probability of hard violation across the reduced uncertainty-only pool; always finite and clamped to `[0,1]` at the producer/model boundary. |
| `pareto_rank` | Non-dominated front index where `0` is the first Pareto front; ineligible candidates may remain `null`. |
| `rom_valid` | ROM-screen result where `true` is inside the configured validity envelope, `false` is outside, and `null` means disabled/unavailable. |
| `rom_error` | RMS POD-DEIM trajectory reconstruction error or `null` when ROM screening is unavailable. |
| `verified` | Strict final verification flag that is true only after successful external full-fidelity replay and all gates. |
| `verification` | Full-fidelity verification evidence dictionary or an unavailable/disabled reason. |
| `provenance` | Candidate generation, optimization, feasibility, tube, ROM, hash, and registry evidence. |
| `signature` | Chained SHA-256 execution signature covering snapshot, candidate, model, parameter, solver, and result hashes. |
| `scalar_cost` | Weighted normalized seven-objective cost for the candidate seed objective profile. |
| `robust_score` | Worst-case scalarized cost returned by the in-loop uncertainty evaluator. |
| `robust_feasible` | Robust hard/chance/terminal/action-intersection feasibility flag across the uncertainty pool. |
| `worst_case_scenario_id` | Identifier of the uncertainty case producing the maximum scalarized cost. |
| `worst_case_disturbance` | Disturbance name associated with the worst-case uncertainty scenario. |
| `predicted_trajectory` | Alias of `trajectory` for the executable Layer-4 contract. |
| `predicted_uncertainty` | Alias of `uncertainty` for the executable Layer-4 contract. |
| `predicted_twin_weights` | Per-step projection of `W` extracted from `network_trajectory`. |
| `predicted_couplings` | Per-step projection of `K` extracted from `network_trajectory`. |
| `predicted_consistency` | Per-step projection of `J_C` extracted from `network_trajectory`. |
| `predicted_network_margin` | Per-step projection of `mu` extracted from `network_trajectory`. |
| `mission_cost` | Alias of `objective_vector.mission`. |
| `time_cost` | Alias of `objective_vector.time`. |
| `energy_cost` | Alias of `objective_vector.energy`. |
| `risk_cost` | Alias of `objective_vector.risk`. |
| `uncertainty_cost` | Alias of `objective_vector.uncertainty`. |
| `consistency_cost` | Alias of `objective_vector.consistency`. |
| `chance_constraint_risk` | Alias of `violation_probability`; therefore always within `[0,1]`. |
| `candidate_verified` | Alias of `verified`. |

### 14.3 `network_trajectory[]` fields

| Field | Definition/use |
|---|---|
| `step` | Horizon index of this network prediction record. |
| `W` | Predicted normalized Twin trust-weight mapping at this step. |
| `K` | Predicted active coupling-strength mapping at this step. |
| `G` | Predicted topology dictionary used at this step. |
| `G_mode` | Scenario topology-mode identifier associated with the network record. |
| `C_star` | Reconciled CoC dimensions containing WLS `Vg`, `Va`, and `W` vectors. |
| `J_C` | Predicted WLS network mismatch cost at this step. |
| `mu` | Predicted normalized consistency margin `1-max(rho_edge)`. |
| `residual` | Reconciled velocity-triangle residual vector. |
| `edge_residuals` | Per-active-edge residual, raw diagnostic residual, tolerance, and normalized `rho` records. |
| `tube_radius` | Per-state interval tube radius used for robust state tightening. |
| `trust_evidence` | Per-Twin Beta evidence details `Q,V,R,F,U,eta,evidence` from trust prediction. |
| `coupling_estimation` | Per-edge RLS target, estimate, bounds, and active-state details. |
| `sqrt_covariance` | Square-root covariance factor for this predicted state, serialized as an `(nx,nx)` matrix. |

### 14.4 Seven-objective fields

- `objective_vector.mission` — Raw `mission` objective before configured normalization.
- `objective_vector.time` — Raw `time` objective before configured normalization.
- `objective_vector.energy` — Raw `energy` objective before configured normalization.
- `objective_vector.risk` — Raw `risk` objective before configured normalization.
- `objective_vector.uncertainty` — Raw `uncertainty` objective before configured normalization.
- `objective_vector.consistency` — Raw `consistency` objective before configured normalization.
- `objective_vector.margin` — Raw `margin` objective before configured normalization.

### 14.5 Budget fields

| Field | Definition/use |
|---|---|
| `elapsed_s` | Measured wall/CPU elapsed duration of the invocation in seconds using `time.perf_counter()`. |
| `cpu_ms` | Elapsed duration converted to milliseconds. |
| `cpu_budget_ms` | Configured CPU budget. |
| `within_cpu_budget` | True when measured `cpu_ms <= cpu_budget_ms`. |
| `peak_rss_mb` | Backward-compatible field containing the Layer-4 invocation incremental peak working-set in MiB. |
| `peak_process_rss_mb` | Absolute process RSS peak observed during the invocation, diagnostic only and not charged to the Layer-4 budget. |
| `baseline_process_rss_mb` | Process RSS at Layer-4 invocation entry. |
| `invocation_retained_delta_mb` | Positive RSS retained at invocation exit relative to entry, diagnostic for leak detection. |
| `memory_budget_mb` | Configured memory budget. |
| `within_memory_budget` | True when peak RSS is within the configured budget. |
| `energy_estimated_j` | Estimated compute energy `elapsed_s*estimated_cpu_power_w`. |
| `estimated_cpu_power_w` | Configured CPU power used for the estimate. |
| `energy_budget_j` | Configured compute-energy budget. |
| `within_energy_budget` | True when estimated energy is within budget. |
| `energy_measurement` | Text explaining that power telemetry should replace the configured estimate when available. |
| `all_within_budget` | Conjunction of CPU, memory, and energy budget checks. |
| `raw_scenarios` | Number of factorized raw scenarios generated before reduction. |
| `reduced_scenarios` | Number of retained decision-seed scenarios. |
| `robust_uncertainty_scenarios` | Number of uncertainty-only cases used inside the optimizer. |
| `horizon` | Effective prediction horizon. |
| `top_k_ff` | Effective full-fidelity verification shortlist size. |
| `chance_violation_probability` | Aggregate candidate chance-risk summary produced after optimization and clamped to `[0,1]`. |

### 14.6 Conformance flags

| Flag | Definition/use |
|---|---|
| `C_atomic` | All candidates retain the exact adapted snapshot version/hash. |
| `C_bounded` | CPU, memory, and estimated energy are all within configured budgets. |
| `C_coupled` | Every candidate network step contains coupling/topology and edge-residual evidence. |
| `C_UQ` | Every candidate has `H+1` covariances and `(nx,nx)` square-root covariance evidence. |
| `C_network` | Every future network record contains `W,K,G,C_star,J_C,mu`. |
| `C_chance` | Every candidate has bounded `[0,1]` chance probability and optimizer chance provenance. |
| `C_Pareto` | A front exists when feasible candidates exist, or no candidate is feasible. |
| `C_ROM_valid` | ROM validity labels/bypass behavior obeys the screening policy. |
| `C_FF` | Every `verified=true` candidate was actually executed and passed the strict candidate verification gate. |
| `C_trace` | Every candidate has a chained registry signature. |
| `C_no_commit` | Always true because the package exposes no network/actuator commit path. |
| `C_robust` | Every candidate provenance reports in-loop robust min-max evaluation. |
| `C_tube` | Every candidate feasibility record reports robust state tightening. |
| `C_optimizer` | Every candidate reports objective, chance, and robust evaluation inside the main optimizer. |
| `C_terminal` | Every candidate retains a certified terminal RPI record. |

## 15. Full-fidelity verification contract

Verification is attempted only for the sorted top pool limited by `config.top_k_ff`; missing external roots, import failure, runtime failure, or any failed gate keeps `verified=false`.

| Verification field | Definition/use |
|---|---|
| `verified / candidate_verified` | Final strict boolean; both are true only when all full-fidelity gates pass. |
| `executed` | True only when external replay was actually attempted after dependency/import setup. |
| `reason` | Machine-readable status such as `verified`, `verification_disabled`, `external_full_fidelity_dependencies_unavailable`, `layer3_import_failed`, `full_fidelity_runtime_failed`, or a gate-failure reason. |
| `F_full` | Full-fidelity conjunction of consistency, Twin validity, stability, and physical/mission feasibility. |
| `chance_safe` | True when replay-derived `P_viol_full <= feasibility.alpha_risk`. |
| `objective_safe` | True when normalized seven-objective delta is within configured tolerance. |
| `objective_delta_normalized` | Euclidean distance between normalized full-fidelity and surrogate objective vectors. |
| `objective_tolerance_normalized` | Configured maximum normalized objective delta. |
| `full_objectives` | Seven objectives reconstructed from external Layer-3 replay rows. |
| `surrogate_objectives` | Candidate qLPV/UQ objective vector used for comparison. |
| `consistency_safe` | True when every replay step has assessed `mismatch <= J_C_max` and `margin >= mu_min`. |
| `twin_validity_safe` | True when all replay Twin validities are at least `feasibility.min_twin_validity`. |
| `stability_safe` | True when no replay step explicitly reports `stability.stable=false`. |
| `physical_mission_safe` | True when replay airspeed/wind/clearance/risk/action gates are satisfied. |
| `P_viol_full` | Replay-derived chance indicator, currently `0.0` when full replay feasibility is safe and `1.0` otherwise. |
| `surrogate_chance_risk` | Original optimizer/qLPV chance probability retained only as diagnostic comparison. |
| `steps` | Per-replay-step assessed metadata with heavy snapshot bodies removed from the final verification result. |
| `elapsed_s` | Measured external replay duration. |
| `adapter` | Text identifier for the Layer3FMURuntime + MESA_NAV/WingMPET/MicroMetTwin + TDOC path. |

### 15.1 Full-fidelity request-template fields

The bundled `examples/layer3_runtime_request_template.json` is passed to Layer 3, then Layer 4 overwrites per-step reference time, Wing air velocity and position, candidate/scenario IDs, hypothetical action, scenario parameters, and scenario constraints.

TDOC-like scalar/vector envelopes in the template use `value`, `unit`, `frame`, `semantic`, `uncertainty`, `source`, and `provenance`, with `time_reference` additionally used for time values.

#### Envelope fields

| Field | Definition/use |
|---|---|
| `value` | Typed scalar/vector/time payload delivered to Layer 3. |
| `unit` | Declared physical or serialization unit. |
| `frame` | Declared coordinate/reference frame such as ENU, WGS84, AGL, NED, MAP, or SCALAR. |
| `semantic` | Semantic variable identifier used by the TDOC boundary. |
| `uncertainty` | Optional uncertainty payload; the shipped template uses null where no explicit request uncertainty is supplied. |
| `source` | Source identifier retained for traceability. |
| `provenance` | Nested origin/contract evidence retained for traceability. |
| `time_reference` | Time-scale/reference label used for time envelopes such as UTC. |

#### Request-template variables

| Path | Definition/use |
|---|---|
| `reference_time_s` | Layer-3 step reference time; verifier overwrites it for each predicted horizon step. |
| `regime_id` | Layer-3 regime identifier retained from the template unless an external deployment template replaces it. |
| `stage` | Layer-3 stage label retained from the template. |
| `mesa_operation` | MESA_NAV operation selector forwarded to Layer 3. |
| `mesa_inputs.dt` | TDOC envelope carrying MESA_NAV integration time step. |
| `wing_operation` | WingMPET operation selector forwarded to Layer 3. |
| `wing_inputs.state_x` | ENU x-position envelope overwritten from candidate NED position. |
| `wing_inputs.state_y` | ENU y-position envelope overwritten from candidate NED position. |
| `wing_inputs.state_h` | ENU height envelope overwritten from candidate NED down position. |
| `wing_inputs.air_velocity_x` | ENU x air-velocity envelope overwritten from candidate NED air velocity. |
| `wing_inputs.air_velocity_y` | ENU y air-velocity envelope overwritten from candidate NED air velocity. |
| `wing_inputs.air_velocity_h` | ENU vertical air-velocity envelope overwritten from candidate NED down velocity. |
| `climate.time` | UTC ISO-8601 climate query time envelope retained by the external request template. |
| `climate.latitude` | WGS84 latitude envelope for the climate Twin query. |
| `climate.longitude` | WGS84 longitude envelope for the climate Twin query. |
| `climate.elevation_ground_level` | AGL ground-level/elevation envelope used by the climate request. |
| `context.context_id` | Context identifier forwarded to Layer 3. |
| `context.target_enu_m` | ENU target-position envelope used by the Layer-3 request context. |
| `context.local_relief_m` | Local relief scalar forwarded as contextual terrain evidence. |
| `context.building_height_m` | Building-height scalar forwarded as obstacle context. |
| `context.magnetic_anomaly_nt` | Magnetic anomaly scalar forwarded as navigation context. |
| `context.magnetic_gradient_nt_per_m` | Magnetic-gradient scalar forwarded as navigation context. |
| `context.layer4_candidate_id` | Verifier-injected Layer-4 candidate identifier for replay traceability. |
| `context.layer4_scenario_id` | Verifier-injected retained scenario identifier for replay traceability. |
| `mesa_anchor.wind.terrain_flow_anchor_residual` | TDOC envelope for terrain-flow anchor residual supplied to MESA_NAV. |
| `mesa_anchor.wind.jacobian_n` | TDOC envelope for north-axis wind-anchor Jacobian supplied to MESA_NAV. |
| `mesa_anchor.wind.jacobian_e` | TDOC envelope for east-axis wind-anchor Jacobian supplied to MESA_NAV. |
| `mesa_anchor.pressure.enabled` | Boolean pressure-anchor enable flag supplied to MESA_NAV. |
| `action.layer4_hypothetical_action` | Verifier-injected optimized Layer-4 action vector retained as hypothetical replay evidence. |
| `prediction.layer4_scenario_parameters` | Verifier-injected scenario parameter dictionary. |
| `constraints` | Verifier-injected/merged scenario constraint dictionary. |

## 16. Explicit Pareto/PWA resource format

`resources/pareto/explicit_regions.json` currently uses schema `layer4-explicit-mo-mpc-regions-v2` and parameter ordering `risk_signal, wind_speed_ms, mean_trust, mean_coupling, stage_code`.

| Field | Definition/use |
|---|---|
| `schema` | Explicit-region resource schema identifier. |
| `theta_order` | Ordering of the five region-lookup parameters. |
| `validated` | Global switch enabling lookup; false causes zero explicit proposals. |
| `regions[].id` | Unique explicit policy region/action name. |
| `regions[].lower` | Inclusive lower bound of the five-dimensional `theta` box. |
| `regions[].upper` | Inclusive upper bound of the five-dimensional `theta` box. |
| `regions[].F` | Affine policy matrix in `a = F@theta + g`. |
| `regions[].g` | Affine action offset vector in canonical five-action order. |
| `regions[].probability` | Scenario-factor probability assigned to the explicit action proposal. |
| `regions[].validation` | Reference-only validation scope and error metadata; it is not a deployment certificate. |
| `status` | Human-readable resource status. |
| `scope` | Declared calibration/validation scope and deployment warning. |

Outside validated boxes the full bounded online optimizer remains normative; replacing the aircraft model requires regenerating deployment-specific explicit regions.

## 17. ROM resource and screening format

The shipped POD NPZ contains `V`, `mean`, and `deim_indices` and may also contain `singular_values`; `PODDEIMSurrogate.screen()` reports `valid`, `error`, `radius`, `reason`, `deim_used`, and `deim_indices`.

| `pod_metadata.json` field | Definition/use |
|---|---|
| `schema` | ROM metadata schema identifier. |
| `rank` | Number of retained POD basis vectors. |
| `deim_points` | Number of DEIM interpolation indices. |
| `status` | Human-readable calibration/deployment status. |
| `validated_max_error` | Optional validated screening-error bound; shipped reference metadata leaves it null. |
| `not_full_fidelity` | True to state explicitly that ROM screening is not full-fidelity verification. |
| `deim_indices` | Selected state indices used by runtime DEIM interpolation. |
| `runtime_deim_interpolation` | Whether runtime reconstruction uses the DEIM interpolation path. |

| `PODDEIMSurrogate.screen()` output | Definition/use |
|---|---|
| `valid` | True only when RMS reconstruction error and trajectory radius are both inside configured ROM limits. |
| `error` | RMS reconstruction error over the supplied trajectory. |
| `radius` | Maximum Euclidean distance of a trajectory state from the ROM mean. |
| `reason` | `inside`, `outside_rom_validity`, or `ROM disabled/unavailable` status. |
| `deim_used` | Whether DEIM interpolation rather than ordinary POD projection reconstructed the trajectory. |
| `deim_indices` | Interpolation-state indices used for reconstruction. |

A ROM-invalid candidate is not automatically called unsafe or verified; it is removed from the preferred surrogate shortlist, and fallback logic may bypass it to full fidelity without allowing ROM alone to set `verified=true`.

## 18. qLPV model resource and offline replacement

Runtime NPZ arrays are `A:(Nv,nx,nx)`, `Ba:(Nv,nx,na)`, `Bd:(Nv,nx,nd)`, and `b:(Nv,nx)`; the shipped model has two vertices named `nominal` and `degraded`.

| `qlpv_model.json` field | Definition/use |
|---|---|
| `schema` | qLPV metadata schema identifier. |
| `vertices` | Vertex labels in the same first-axis order as NPZ matrices. |
| `state_names` | Exact numerical state ordering expected by every `A` matrix. |
| `action_order` | Exact five-action ordering expected by every `Ba` matrix. |
| `disturbance_order` | Exact six-disturbance ordering expected by every `Bd` matrix. |
| `calibration_status` | Human-readable statement of reference/deployment calibration status. |
| `source` | Formalism/state-contract origin statement for the packaged model. |
| `not_actuator_command` | True to state that qLPV actions are hypothetical Layer-4 decision variables. |

`fit-qlpv` writes metadata schema `layer4-fitted-qlpv-v1` with the following fields.

| Fitted metadata field | Definition/use |
|---|---|
| `schema` | Offline-fitted qLPV metadata schema identifier. |
| `vertices` | Sorted integer vertex labels present in the training dataset. |
| `samples` | Number of transition rows used for identification. |
| `ridge` | Ridge regularization applied to each affine least-squares normal system. |
| `source_dataset` | Input NPZ dataset path recorded for provenance. |
| `offline_only` | True because identification is never called by the online Layer-4 engine. |

The model metadata must remain consistent with the 19-state, 5-action, and 6-disturbance ordering documented above; aircraft-specific replacement requires refitting qLPV, regenerating/revalidating ROM and explicit PWA artifacts, rechecking periodic RPI terminal certification, and rerunning timing/regression evidence.

## 19. Runtime registry/provenance files

| File | Format | Definition/use |
|---|---|---|
| `runtime/candidates/candidates.jsonl` | `one complete JSON candidate per line` | Append-only candidate registry written after each invocation; records include candidate signature and hashes. |
| `runtime/provenance.jsonl` | `one JSON event per line` | Append-only invocation events such as `layer4_run` with snapshot, timing, counts, conformance, and robust summary. |
| `runtime/layer4_result.json` | `JSON object` | Default `run-snapshot` result bundle. |
| `runtime/demo_result.json` | `JSON object` | Default demo result bundle. |

`CandidateRegistry.register()` computes `result_hash`, adds `snapshot_version`, `snapshot_hash`, `snapshot_time`, `candidate_id`, `scenario_id`, `model_hash`, `parameter_hash`, `solver_hash`, `result_hash`, and `registry_time_unix_s`, then computes the chained candidate `signature`.

## 20. Preflight dependency contract

The external dependency checker expects the following files/directories under resolved roots; these resources are never vendored into Layer 4.

| Root | Required relative paths | Used by |
|---|---|---|
| `TDDT_LAYER3_ROOT` | `src/layer3`, `HOW_USAGE.md` | FullFidelityVerifier and Layer3FMURuntime adapter |
| `TDDT_TWINS_ROOT` | `fmus/MESA_NAV.fmu`, `fmus/WingMPET.fmu`, `python/twins_fmi`, `config/phoenix_drone_v3.yaml`, `resources/tddt_layer2/MESA_NAV/tep/{tep.csv,manifest.json}`, `resources/tddt_layer2/WingMPET/tep/{tep.csv,manifest.json}` | VTOL limits, navigation/flight replay, and inherited TEP contract/provenance |
| `TDDT_CLIMATE_ROOT` | `python`, `resources/tddt_layer2/tep` | MicroMetTwin replay and climate TEP contract/provenance |
| `TDDT_TDOC_ROOT` | `docs` | Strict TDOC boundary during external Layer-3 replay |
| `TDDT_SARG_PACKAGE_ROOT` | `generated/SARG/sarg_records.csv`, `generated/SARG/sarg_lookup_index.csv`, `generated/SARG/metadata.json` | KnowledgeContext contract/provenance validation only |
| `TDDT_BOULDER_ROOT` | `outputs/region_v1_map/CRP/crp_cluster_catalog.csv`, `outputs/region_v1_map/CRP/crp_runtime_statistics.json`, `outputs/region_v1_map/terrain_obstacles.tif` | CRP/map contract validation; processed runtime context remains Layer-3-owned |

### 20.1 Preflight JSON output schema

| Path | Definition/use |
|---|---|
| `ok` | Overall selected preflight result; strict external mode additionally requires all external roots. |
| `core_resources_ok` | True when required packaged Layer-4 resources are present and loadable. |
| `external_dependencies` | Structured result returned by `check_dependencies(config)`. |
| `external_dependencies.ok` | True when every expected external dependency path is available. |
| `external_dependencies.dependencies` | Array of serialized `DependencyCheck` records. |
| `external_dependencies.dependencies[].name` | External environment/configuration root key. |
| `external_dependencies.dependencies[].root` | Resolved root path or null. |
| `external_dependencies.dependencies[].ok` | True when all required relative paths exist under that root. |
| `external_dependencies.dependencies[].required` | Required relative paths checked for the root. |
| `external_dependencies.dependencies[].missing` | Required relative paths currently absent. |
| `external_dependencies.dependencies[].note` | Human-readable vendor/dependency policy note. |
| `external_dependencies.dependencies[].used_by` | Layer-4 components that need the dependency. |
| `external_dependencies.vendor_policy` | Policy label declaring that external packages are not vendored. |
| `external_dependencies.runtime_policy` | Human-readable statement of Layer-3-mediated runtime ownership. |
| `knowledge` | SARG/CRP direct contract/provenance validation result. |
| `knowledge.sarg / knowledge.crp` | Per-dataset root, availability, missing files, metadata, and usage record. |
| `knowledge.sarg.root / knowledge.crp.root` | Resolved generated dataset root or null. |
| `knowledge.sarg.ok / knowledge.crp.ok` | True when the direct validation files for that dataset exist. |
| `knowledge.sarg.missing / knowledge.crp.missing` | Missing direct validation files. |
| `knowledge.sarg.contract_metadata / knowledge.crp.contract_metadata` | Parsed dataset metadata retained for contract/provenance checks. |
| `knowledge.sarg.usage / knowledge.crp.usage` | Text emphasizing validation/provenance-only direct use and Layer-3 authoritative selection. |
| `knowledge.ok` | True only when both SARG and CRP direct validation checks pass. |
| `strict_external` | Echo of the selected strict-external CLI policy. |
| `note` | Human-readable explanation of core-only versus full-fidelity availability. |

## 21. Errors, rejection behavior, and safe fallbacks

- Missing required Layer-3 fields cause `SnapshotError` with the list of missing fields.
- A mismatched declared snapshot hash causes `SnapshotError`; Layer 4 does not silently recompute and accept a contradictory declaration.
- Missing synchronization-boundary evidence causes `SnapshotError` when `snapshot.require_boundary=true`.
- An empty robust action-bound intersection is recorded as infeasible; numerical midpoints are used only to keep evaluation finite and never to claim feasibility.
- An uncertified terminal set causes hard infeasibility when `robust.require_terminal_certificate=true`.
- Missing external full-fidelity dependencies return a non-verified verification record instead of silently substituting the ROM/qLPV result.
- A ROM outside its validity envelope never generates `verified=true`; it may be bypassed to full fidelity by the fallback shortlist logic.
- Runtime adaptation may reduce horizon/scenario/UQ/full-fidelity workload, but safety/network/risk/snapshot gates must not be weakened to meet compute budget.

## 22. Recommended operational workflows

### 22.1 Core snapshot-only edge run

```bash
python -m pip install -e .
python -m layer4.cli preflight --config configs/configuration_boulder.yaml
python -m layer4.cli run-snapshot \
  --config configs/configuration_boulder.yaml \
  --snapshot /path/to/atomic_layer3_snapshot.json \
  --output runtime/layer4_result.json
```

Use this path when Layer 3 has already harmonized the snapshot and external replay is optional; candidates may remain `verified=false` if external dependencies are absent.

### 22.2 Launch/deployment preflight requiring full-fidelity availability

```bash
source configs/environment.sh
python -m pip install -e .
python -m layer4.cli preflight \
  --config configs/configuration_boulder.yaml \
  --strict-external \
  --output runtime/preflight.json
```

A nonzero exit here means the strict external verification environment is not complete and should be repaired before relying on verified-candidate output.

### 22.3 Aircraft-specific recalibration workflow

```bash
# 1. Fit aircraft-specific qLPV vertices offline
tddt-layer4 fit-qlpv --dataset training_transitions.npz \
  --output resources/edge_model/qlpv_model.npz \
  --metadata resources/edge_model/qlpv_model.json

# 2. Regenerate POD-DEIM from valid Layer-3 trajectories
tddt-layer4 fit-rom --config configs/configuration_boulder.yaml \
  --snapshots /path/to/validated/layer3/snapshots \
  --rank 8 --output resources/rom/pod_basis.npz

# 3. Refit/replace explicit PWA regions for the calibrated model.
# 4. Re-run regression, strict preflight, terminal-certificate checks, and target-board timing/WCET evidence.
```

## 23. Complete output-reading example

```python
import json
from layer4 import Layer4Config, Layer4Engine

cfg = Layer4Config.from_yaml("configs/configuration_boulder.yaml")
engine = Layer4Engine(cfg)
snapshot = json.load(open("examples/layer3_snapshot_example.json", encoding="utf-8"))
result = engine.run(snapshot).to_dict()

print("snapshot", result["snapshot_version"], result["snapshot_hash"])
print("bounded", result["conformance"]["C_bounded"])
print("pareto", len(result["pareto_front"]))
print("verified", len(result["verified_candidates"]))

for c in result["pareto_front"]:
    print(c["candidate_id"], c["objective_vector"], c["violation_probability"], c["verified"])
```

## 24. Direct component examples

### 24.1 Validate/adapt a snapshot without running the optimizer

```python
import json
from layer4 import Layer4Config, Layer3SnapshotAdapter
cfg = Layer4Config.from_yaml("configs/configuration_boulder.yaml")
adapter = Layer3SnapshotAdapter(cfg)
snap = adapter.adapt(json.load(open("examples/layer3_snapshot_example.json", encoding="utf-8")))
print(snap.hash, snap.version, snap.reference_time_s)
```

### 24.2 Encode/decode the qLPV state

```python
from layer4.state import StateCodec
codec = StateCodec(cfg.package_root / cfg.get("qlpv.state_schema_file"))
x0 = codec.encode(snap)
named = codec.decode(x0)
print(codec.dim, named["airspeed_m_s"])
```

### 24.3 Inspect reachable topology modes and scenarios

```python
from layer4.knowledge import KnowledgeContext
from layer4.topology import DFATopologyManager
from layer4.scenario import ScenarioManager
from layer4.explicit import ExplicitParetoPolicy
knowledge = KnowledgeContext(cfg)
topology = DFATopologyManager(cfg)
explicit = ExplicitParetoPolicy(cfg)
manager = ScenarioManager(cfg, topology, knowledge, explicit)
print([m.to_dict() for m in topology.modes(snap)])
raw = manager.generate(snap)
reduced = manager.reduce(raw)
uncertainty = manager.uncertainty_pool(raw, n=cfg.get("optimization.robust_scenarios"))
print(len(raw), len(reduced), len(uncertainty))
```

## 25. Units and coordinate conventions

- Layer-4 qLPV state position and velocity fields are encoded in the canonical NED representation declared by Layer 3.
- The mission target accepted by `ObjectiveEngine.target_ned()` is read from an ENU `[E,N,U]` envelope and converted to NED `[N,E,D]`.
- Full-fidelity WingMPET replay converts predicted NED position/air velocity to the request template’s ENU-style `state_x/state_y/state_h` and `air_velocity_x/air_velocity_y/air_velocity_h`.
- Airspeed/wind are in m/s, position/clearance in m, pressure in Pa, density in kg/m³, temperature in °C, relative humidity in %, and angles in radians unless the external Layer-3/TDOC contract states otherwise.
- Layer 4 assumes the incoming Layer-3 snapshot is already semantically/unit/frame harmonized; it does not replace TDOC conversion at the Layer-3 boundary.

## 26. Production checklist

1. Replace the reference qLPV matrices with aircraft-specific identified/validated matrices using the exact state/action/disturbance order.
2. Refit and validate POD-DEIM on deployment trajectories and select a justified `rom.error_tolerance`/`rom.validity_radius`.
3. Regenerate explicit PWA regions for the calibrated model or rely on the bounded online optimizer outside validated regions.
4. Confirm every default and slow-policy safety/network bound for the target VTOL mission and flight modes.
5. Run `preflight --strict-external` with the exact external Layer-2/3/Twins/Climate/TDOC/SARG/CRP roots used on the target system.
6. Run the full regression suite and confirm terminal RPI certification under deployment scheduling/topology cases.
7. Measure target-board runtime/WCET, peak memory, and preferably real power telemetry rather than relying only on configured CPU-power estimation.
8. Preserve the no-actuation/no-network-commit boundary and require a higher decision/execution layer to select/commit any action.

## 27. Important implementation notes for v20260826_1723

- Fast, Meso, or Slow synchronization-boundary evidence is accepted by the snapshot gate.
- Robust feasibility uses conservative tube tightening for airspeed, wind, terrain, and obstacle clearance where the state representation supports the variable.
- Full-fidelity `P_viol_full` is computed from replay feasibility and never copied from surrogate chance risk.
- Objective-profile weights and mission destination are inside the online optimizer, so they can alter the optimized action sequence.
- Chance probability is evaluated over an uncertainty-only pool so alternative actions/objective profiles are not misinterpreted as stochastic samples.
- Robust input intervals are intersected across uncertainty cases before every optimizer probe.
- The required terminal gate is a periodic box-RPI fixed-point certificate for the packaged qLPV model/scheduling sequence.
- Pareto ranking is applied after candidate trajectories have already been optimized under their own objective profile and robust/chance constraints.
- TEP/CRP/SARG remain upstream knowledge: Layer 4 consumes inherited Layer-2/3 evidence/guidance and performs no independent reselection.

---

End of complete usage reference for `layer4_v20260907_0608`.


### Bounded scenario-reduction cache
`scenario.reduction_cache_entries` limits the LRU scenario-reduction codebook cache (default `8`) so repeated mission invocations cannot grow Layer-4 resident cache without bound.

### TDOC mission-phase normalization (Problem 23)

`vertical_takeoff` is evaluated with the `takeoff` constraint family and `transition_back` is evaluated with the `transition` constraint family; the original mission-phase name remains in diagnostics, and fixed-wing phases retain the configured cruise stall floor.

## Solution 12 — Durable vertical-phase FF certificates

`CertifiedMultiFidelityManager.build(..., require_physical_verdict=True)` is used by TDOC for `vertical_takeoff` and `hover`. It requires authoritative non-bypassable WingMPET/op27 physical evidence and writes a `Layer4-FF-certificate-v4` with `Layer4-FF-vertical-certificate-issuance-v1` provenance. Issuance is accepted only after flush/fsync and exact-ID readback from the JSONL bank. The certificate stores state/action envelopes and integrity hashes; it never replaces Full-Fidelity verification.

## Solution1-v2 — phase-aware takeoff/hover terrain semantics

Layer4 now distinguishes terrain semantics by `tdoc_phase`/VTOL constraint mode. `vertical_takeoff` uses a ground-referenced takeoff corridor, `hover` uses a target-AGL corridor, en-route phases retain `feasibility.min_terrain_clearance_m`, and `vertical_landing` retains its terminal ground corridor. Zero-airspeed VTOL lower bounds are not tightened below the physical 0 m/s boundary by symmetric tube uncertainty; positive aerodynamic minimum-airspeed bounds remain robustly tightened. Obstacle, WingMPET physical, risk, action, and Full-Fidelity gates are unchanged.


## P0-6 physical scalar-airspeed invariant (v1.6 integration fix)

`airspeed_m_s` is a scalar physical speed and is therefore never signed.  The qLPV predictor projects this state to `[0,+inf)` immediately after each affine propagation; the same mean-state projection is used by square-root UQ and the quadratic warm-start path.  This means objectives and constraints never optimize over a negative scalar airspeed.

For `transition_forward`, if the current scalar airspeed is still below the existing terminal transition target, the hypothetical Layer4 action `delta_airspeed_m_s` is constrained to be nonnegative.  This is a planning/what-if constraint only and is **not** an actuator command.  Once the terminal transition floor has already been reached, the base negative action authority is retained so valid deceleration remains possible.

The packaged qLPV matrices remain a reference implementation requiring aircraft-specific offline fit/validation.  This invariant does not relax WingMPET Full-Fidelity verification and does not claim to solve later AGL/Full-Fidelity evidence gaps.

