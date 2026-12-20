# Climate Twin Dynamic N-Twin Layer-2 / TEP v2 final test report

- Source package: `climate_twin_v20260812_1058`
- Scientific contract: expanded and machine-readable.
- Runtime packet: state + state semantics + U/Q/V/R/context/timestamp/provenance.
- TEP: 18 Epistemic Operating Cells; 24 build perturbation trials per cell.
- Executed TEP tests: physical, numerical, metamorphic, deterministic repeatability, finite-difference convergence.
- Held-out synthetic validation: 18 independent points; mean profile distance `0.2520850632716174`; implementation acceptance threshold `0.30`; PASS.
- TEP uncertainty: full covariance + std + diagonal variance for quantified outputs.
- Explicitly unquantified by the packaged TEP: longwave radiation, precipitation, and 3DW state uncertainty/validity support.
- Posterior update: field-only, validated identity/provenance required, prior evidence cap 20, reliability Beta update, field residual covariance posterior, versioning + rollback.
- Weak/legacy evidence schema rejection: PASS (rejected).
- Scenario test: 12 state values + 12 companion state semantics, covariance present.
- FMU numerical core regression against v1058: `modelDescription.xml` and `MicroMet.so` byte-identical; prior numeric regression reported 93 comparable outputs with max absolute difference `0.0`.
- Layer-3 topology/coupling/network weight/Center of Consistency remain intentionally excluded from this standalone Layer-2 climate package.
