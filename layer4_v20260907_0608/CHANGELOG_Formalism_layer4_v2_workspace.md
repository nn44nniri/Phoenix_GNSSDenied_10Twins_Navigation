# Layer 4 v2 workspace update

This workspace-only update implements the computational realization changes defined by `docs/Formalism_layer4_v2.md` while preserving the existing Layer-4 top-level input/output contract.

Implemented:
- FF-origin, phase/context/envelope/freshness-gated certificate reuse; no surrogate-only verification.
- Event semantics: missing valid certificate falls back to the existing current full-fidelity verifier; failure remains unverified.
- Beta trust and FF-RLS coupling update once per invocation/scenario, with bounded horizon hold and topology gating.
- Square-root affine/qLPV covariance propagation as the default UQ path with conservative model-noise inflation; cubature code remains available.
- In-memory scenario-reduction codebook/cache without changing Scenario representation.
- New conformance metadata for FF origin, certificate envelope and phase capability.
- Formalism v2 copied into package docs.

Compatibility:
- `AtomicSnapshot`, `Candidate`, and `Layer4Result` top-level schemas are unchanged.
- Existing candidate aliases consumed by Layer 5 are unchanged.
- Layer 4 remains predict/evaluate/optimize/verify only; no actuation or network commit was added.
- No certificate is created unless the existing full-fidelity verifier reports `executed=true`, `candidate_verified=true`, and `verified=true`.

Validation:
- Full Layer-4 pytest regression: 49 passed.
- Package preflight completed in non-strict external-root mode; missing external roots remain reported, not vendored.
