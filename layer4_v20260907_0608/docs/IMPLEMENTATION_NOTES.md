# Layer 4 implementation notes

## Source contracts inspected

The implementation was built against the supplied Layer-4 formalism, Layer-3 usage contract, Layer-2/3 summary, and the supplied external packages for Twins, Climate, SARG, CRP/Map and Layer 3.

The Layer-3 `NetworkSnapshot` is used directly as the authoritative Layer-4 input contract; Layer 4 does not reconstruct Layer-3 alignment, topology selection, CRP matching or SARG selection.

## External package inspection

- Twins: `MESA_NAV.fmu`, `WingMPET.fmu`, `python/twins_fmi`, and `config/phoenix_drone_v3.yaml` were found.
- Phoenix is declared as `dual_rotor_tailsitter` / `fixed_wing_vtol`; runtime constraints are read from this external YAML when available.
- Climate: Python estimator and Layer-2 resources were found.
- SARG: 1,920 records, 1,920 lookup rows, 1,920 patterns, 10 scenarios and 60 stage-summary rows were found in the supplied generated dataset.
- CRP: 32 clusters and `CRP-runtime-statistics-v1` with 11 runtime features were found.
- Layer 3: `NetworkSnapshot`, `StepResult`, `Layer3FMURuntime`, snapshots, configuration and documentation were found and imported successfully.
- TDOC: the named TDOC archive was not present among the files mounted for this build. It remains an external configured dependency. Layer-4 normal snapshot prediction is still valid because the supplied Layer-3 snapshot is already harmonized; strict external/full-fidelity mode correctly refuses verification without TDOC.

## Calibration rule

The Layer-4 algorithms are implemented, but the numerical qLPV vertices and ROM included in `resources/` are reference/test realizations. Production flight requires aircraft-specific offline identification/validation; `fit-qlpv` and `fit-rom` are provided for that path. No claim is made that the reference matrices constitute a flight-certified Phoenix model.

## Full-fidelity rule

Only an actual successful execution through external `Layer3FMURuntime` can set `verified=true`. Missing dependencies, ROM screening, qLPV prediction, or nullable Layer-3 consistency evidence can never produce a verified label.


## 2026-08-26 17:05 conformance corrections

- Layer-3.3 invocation validation now accepts Fast, Meso, or Slow synchronization-boundary evidence, matching Layer4-details eq. (8).
- qLPV feasibility now applies conservative interval/tube state tightening for airspeed, wind, terrain clearance, and obstacle clearance; action tightening remains in `PeriodicTubeMPC`.
- Full-fidelity verification derives `P_viol_full` from the actual Layer-3 replay feasibility result and does not reuse the surrogate chance-risk label.
- TEP is recorded as inherited Layer2/Layer3 evidence; Layer 4 still performs no independent TEP/CRP/SARG reselection.
- Distribution packaging excludes runtime outputs, Python caches, and `*.egg-info`; package validation explicitly checks the final tarball.

## 2026-08-26 17:23 complete optimization update

- Added `Layer4MultiObjectiveOptimizer`: all seven E4-69 objectives now participate in the online solve instead of being post-hoc ranking fields only.
- Mission cost now contains discounted stage distance plus terminal distance; time cost includes a bounded predictive time-to-go term so both can influence controls on a fixed horizon.
- Hard physical/Twin/network constraints expose continuous normalized violation measures used inside the optimizer while retaining binary final acceptance.
- A candidate action is optimized against an uncertainty-only reduced pool; min-max robust cost and E4-63/E4-64 chance probability are evaluated for the same intervention.
- Tube-tightened input bounds are intersected across robust cases before every optimizer probe.
- Replaced the transient-radius terminal heuristic with a periodic robust-positive-invariant box fixed-point certificate implementing the E4-42 containment condition; the certificate is mandatory in the default configuration.
- The final Pareto front is still computed in the original seven-objective space, but candidate trajectories reaching it are now objective-aware optimized trajectories.
- Shipped one validated reference explicit PWA warm-start region for the packaged qLPV/demo snapshot. It is scoped as reference-only; deployment regions remain aircraft-calibration artifacts.
- Added regression tests proving objective-weight sensitivity, mission-target sensitivity, in-loop robust/chance evidence, periodic-RPI certification, and non-empty validated explicit-region lookup.


## Problem 16 — operational FF certificate reuse

`scenario_id`/`candidate_id` are runtime identities and are no longer part of the v3 certificate eligibility signature. Reuse is keyed by phase, model/parameter hashes, climate/map fingerprints, and a physical `scenario_semantics_hash` covering topology, disturbance, degradation, coupling/model parameters, and constraints; state/action/freshness gates remain unchanged. Legacy certificates retain only their exact legacy-ID rule. Runtime provenance includes `ff_certificate_reuse_stats` with attempts/hits/rejection reasons.

## Problem 17 — mission-time certificate freshness and envelopes

`Layer4-FF-certificate-v4` separates wall-clock audit time from mission-reference freshness. `created_unix_s` is diagnostic; freshness is evaluated on `reference_time_s` so a long Offline→Online preparation interval does not expire otherwise identical mission/climate evidence. State reuse is uncertainty-envelope-aware and action reuse is scaled by each hard actuator/control channel range. The legacy `0.05/0.01` values remain minimum slack floors. Legacy certificates keep their old exact-ID/wall-clock behavior and are not promoted automatically. RTMO additionally audits the live certificate bank before advertising phase readiness.
