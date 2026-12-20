# Formalism-to-code mapping — Layer 7 v0.3.0

| Formalism area | Implementation |
|---|---|
| L7-5..10 evidence/version/correlation/semantic gate | `models.py`, `evidence.py`, `ptlib_adapter.py`, `tdoc_adapter.py` |
| L7-11..13, L7-124..137 residual decomposition/offline split | `residuals.py`, `pipeline.py::process_offline` |
| L7-14..23 Sparse GP, anomaly, corrected mean/UQ | `gp.py`, `pipeline.py::_corrected_prediction` |
| L7-24..27 Bayesian/OOBN attribution | `attribution.py` |
| L7-28..32 changepoint/persistence | `drift.py` |
| L7-33..35 ESS | `triggers.py::EvidenceSufficiency` |
| L7-36..40, L7-138..139 TEP FIELD posterior + tempered simulation prior | `reliability.py`, `pipeline.py` version snapshots |
| L7-140..142 CRP/SARG/MRG/KStore conditioning | `adaptation.py::_context_scale`, `kstore.py`, `pipeline.py` |
| L7-41..43, L7-143..144 Fast/Meso/Slow triggers and rate hierarchy | `triggers.py`, `config.py`, `adaptation.py` |
| L7-44, L7-145..153 deterministic Route + `R_pol/R_exec` | `routing.py` |
| L7-49..51 Anti-Compensation | `safety.py`, `adaptation.py` |
| L7-52..59, L7-154..158 state/model/bias/policy updates | `adaptation.py` |
| L7-60..70 W/K update; formal K-loss components | `adaptation.py`, `reliability.py` |
| L7-71..74 G hysteresis, dwell and sparsity | `graph.py`, `pipeline.py::_apply_topology_chatter_guard` |
| L7-159..161 epsilon/Omega | `adaptation.py` |
| L7-79..82, L7-162..163 bounded SCC/hidden loop/edge attribution | `graph.py`, `residuals.py`, `attribution.py` |
| L7-83..91 hard bounds + candidate-specific stability | `safety.py`, `validation.py` |
| L7-92..96 shadow validation | TDOC validation callback contract + `validation.py` |
| L7-97..104 safe commit, active snapshot, rollback | `commit.py`, `pipeline.py` |
| L7-100..101 governance/provenance | `governance.py`, `validation.py` |
| L7-164..168 anti-oscillation/chattering/catastrophic | `pipeline.py`, `graph.py`, `safety.py` |
| L7-105..106 Out-of-TEP `COLLECT_ONLY` | `safety.py::TEPCoverageGuard`, `pipeline.py` |
| L7-107..110 typed feedback | `pipeline.py::_feedback`, output JSON schema |
| L7-169..170 supervisory vs persistent | transient MRG vs `CommitManager` |
| L7-171..172 `Compliance_7` | `compliance.py`, `pipeline.py::_compliance` |
| TDOC side-module contract | `tdoc_adapter.py`, `docs/TDOC_INTEGRATION.md`, JSON schemas |

Application-specific dynamics/Jacobians, physical bounds and external full-fidelity shadow execution remain explicit inputs/callbacks because Layer 7 is not allowed to invent them or take ownership from TDOC/Layers 2–4. Their absence fails closed for persistent structural change.
