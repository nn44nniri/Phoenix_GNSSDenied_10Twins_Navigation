# Segregation of integrity, quality and offline control coverage — R2.01

Report Contract: `TDOC-offline-knowledge-assessment-v1`.

Handoff/SETD identity health, policy availability, and successful control experience are three separate claims. A geometric mission that went to touchdown or recorded HOLD experience alone does not prove successful control.

`knowledge_assessment` is available in the outputs of `record_finalized`, `resolve` and `validate_online_start`. This projection is located outside the hash manifest; it is not added to the saved file, handoff hash or KStore, and does not overwrite them when read. Historical reports lacking this field are also claimed as unexamined projection; self-reporting does not claim hash check.

| the Division | Meaning |
|---|---|
| `integrity` | The result of existing caller checks for handoff, hash, identity and finalization; this function does not revalidate package bytes, forcing, freshness or version |
| `quality.classification` | was not, defect or contradiction control evidence; quality is not inferred from the healthiness of hash |
| `joint_control_proof_cycles` | same-cycle count has L4 verified, L5 FINAL and Layer2 control effect; sum of three independent counts is not proof |
| `count_source` | `manifest_claim`, `timeline_recomputed` or `unavailable`; the stored claim is separated by viewing the recount |
| `coverage` | Proof number of each 9 control phase, non-proof phases and unknown data phases |
| `consistency_issues` | Dispute of claim and timeline, sum of numbers or claims of completeness without proof; original data is not named modified or successful |
| `legacy_flags` | Historical flags for audit; they do not change. |
| `claims_trust` | hash checked or claim not checked; invalid hash document information not shown to be valid |

The absence of a counter is not replaced by a zero. The CSV timeline is recounted by explicitly interpreting True/False; the `False` string is not converted to proof because Python is true.

In the `OFFLINE_VALIDATION`:

- `OFFLINE_KNOWLEDGE_VALID`: Final handoff with valid integrity and SETD loaded; its scope registers explicit.
- `OFFLINE_POLICY_AVAILABLE`: The result of building policy; absent/unsuccessful policy is not the same as knowledge failure.
- `OFFLINE_PIPELINE_READY`: Same general result as previous finalization/pipeline, including current dependency on policy.
- `OFFLINE_CONTROL_READY`: Same as previous conjunction control and readiness pipeline; this gate step has not released it.

R2.01 is a report and evidence breakdown. Changing absent policy status, separating startup from policy, and modifying the trigger layer 4 remain in R2.02 to R2.04, respectively. No hash, forcing, compatibility, or safety gate is omitted. `actuation_authority=false` and `online_matching_offline_sample_required=false` are explicit in the evaluation; the Online decision must come from the current state and loop 2 to 7.

To report from existing data, from the TDOC folder and after the source environment, with the new output:

```bash
PYTHONDONTWRITEBYTECODE=1 "$PYTHON" -B scripts/audit_r2_01_quality.py \
  --output-dir reports/online/R2_01_repeat_01
```

`--check-rebuild` is added to Python stability test after reset and rebuild. This option only resets temporary copy in `/tmp`; all `TDDT_*` environment variables are removed from the subprocess. The wheel is then built with the Debian local backend, installed in the temporary target and reproduced the assessment of the fixed input. Execution of the compiled bytecode is checked. venv is enabled and its data is not changed.

The R2.01 change is in the Python source; the model, C/C++, schema map/CRP/SARG/TEP, and forcing are unchanged. Refactoring native FMU or downloading/building environment datasets are not dependent on this change.
