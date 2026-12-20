# Problem 16 Fix — Operational Full-Fidelity Certificate Reuse

## Defect
Layer 4 had a real FF certificate bank and checked it before running FF, but the certificate context signature also hashed the generated `scenario_id`. A physically identical regenerated scenario could therefore miss before physical freshness/state/action gates were reached, and observed execution contained no `FF_CERT_REUSE`.

## Fix
- `scenario_id` and `candidate_id` remain provenance only.
- New `Layer4-FF-certificate-v3` certificates store `scenario_semantics_hash`.
- Physical scenario semantics cover topology/topology sequence, disturbance sequence, degradation, coupling/model parameters, and constraints.
- Eligibility remains phase/model/parameter/climate/map gated.
- Existing freshness (300 s), state tolerance (0.05), and action tolerance (0.01) remain unchanged for Problem 17.
- Legacy certificates are accepted only under their old exact-ID signature; they are never silently broadened.
- Reuse attempts/hits/miss reasons are emitted in Layer4 provenance.

## Safety boundary
Only certificates originating from successful executed `FF_CURRENT` verification can be created. No ROM/qLPV result is promoted to verified by this change.
