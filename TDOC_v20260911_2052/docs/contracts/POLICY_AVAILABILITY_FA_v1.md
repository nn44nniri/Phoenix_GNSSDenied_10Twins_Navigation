# Absentee or disproportionate offline guide status — R2.02

The offline guide is not the same as startup readiness, snapshot quality, and control permissions. The result of the guide status is explicit from TDOC to Layer5 consumer:

| The situation | Meaning | Useable data |
|---|---|---|
| `UNAVAILABLE` | absent artifact, absence of accepted control row, absent phase coverage or state out of support | `ok=false`, `available=false`, `availability=UNAVAILABLE`; No consumable artifact/phase policy; Command Help `None` |
| `REJECTED` | hash, version/contract, incompatible handoff identity or payload | `ok=false` and nonexistent availability; cause of rejection is maintained; discretionary absence is deemed successful |
| `FAILED` | illegible file or reading error | No usable data; error is retained |
| Available and valid | Valid artifact and appropriate support | TDOC has previous `READY/COMPILED` status with `availability=AVAILABLE`; Consumer Layer5 `status=AVAILABLE` and `used=true` |

`available=false` alone is not a permission to ignore the integrity error; the status and reason should also be checked. `actuation_authority=false` is in all results. `ok=false` is maintained in non-existent state; this step does not pass the startup gate or 4 layer.

`KnowledgePolicyCompiler.load/phase_policy/compile` does not create zero reference, prototype, path, or command for the absence of a guide. A policy build without the accepted joint row reaches `UNAVAILABLE` and does not write a replacement artifact. An invalid existing artifact is also not deleted or repaired. Hash control, algorithm, timeline source, and prior-only/no authority contract are in place; the compile checks identity/hash and final metadata of the handoff.

In the `PhoenixSpecialization._compiled_policy_action`:

- Absence, phase ineligibility, lack of support, and state outside the experience zone give the command `None`.
- The current attribute is absent, non-finite, or with invalid context is not filled with zero/identity.
- The instruction payload with the command outside the invalid pilot-domain, scale or radius and inconsistent quantile does not convert to the supposedly valid restricted command and is rejected.
- The featureless guide does not replay the first instance as an unfettered command for each state.
- The valid result is merely prior to the existing experience; `FINAL`, physical execution and safety are not inferred from it.

The absence of prior does not mean the absence of a current state or the prohibition of new prediction. It is separated from startup/binding in R2.03 and from the trigger of the 4 layer in R2.04; these two gates have not been changed in R2.02. The current state-based nominal controller is separated by the learned guide and safety/provider/FINAL remains necessary; its output is not labeled as fake prior.

To report from bundle enabled, no construct orchestrator or flight session, after source environment and from TDOC:

```bash
PYTHONDONTWRITEBYTECODE=1 "$PYTHON" -B scripts/audit_r2_02_policy.py \
  --output-dir reports/online/R2_02_repeat_01 --check-rebuild
```

The output path must be fresh. The experimental compile redirects to a separate output path; cache enabled, handoff, forcing, and KStore are intact. `--check-rebuild` only resets the temporary copy with the `TDDT_*`-free environment, builds TDOC and Layer5 wheels with the local backend, and installs in the temporary target; then checks the states and bytecode of both modules.

This change is Python; it does not create a new dependency for the map/CRP/SARG/TEP, forcing, or FMU dataset. The output of the guide state derivative is reproduced after the build. The official Layer6 preparation/compilation path is 3 `layer6_v20261007_1032/scripts/install_flightstack_rev1.sh` edited; for R2.02 no change to Layer6 was required and that installer was not executed.
