# Independent Education and Ten Twini Reports

The `dec_tddt_10twin` profile is trained from start to finish the *independent model-based* scenario; it does not use the Native session, the recorded sensor, or the previous guidance result as the training input. The origin of the situation is the WingMPET model and the explicitly offline alignment of MESA. This training is not a sensor estimator accuracy test or a six-degree control verification.

## Reproduction

```bash
export PROJECT_ROOT="/media/p1/DigitalTwin/TDDT_navigation/TDOC/code/chatgpg/reference_v4/TDDT_integrated_fix_v4"
cd "$PROJECT_ROOT/TDOC_v20260911_2052"
source configs/environment_fixed.sh
./scripts/prepare_dec_prototype.sh --refresh-assets --new-prior
"$PYTHON" scripts/run_online_with_reports.py --profile dec_tddt_10twin
```

Preparation Script, runtime/reports/KStore Archive the previous one ahead of fresh training; reset or download the repository is not done. Environmental data cache and FMUAvailable valid ones are used. Driver driver `mission` In this profile the equivalent `dec-model` is; baseline The previous track holds its own. `dec-replay` Validation of Separate Replay in `validation_replay` and for Handoff Independent is not enough. List of options `--source` Old does not apply to independent education; Selection of the recorded source only with `--offline-driver dec-replay --offline-replay-source ...` It has meaning.

## The Frontier of Education and Guidance

- Offline: Release status with FMI/WingMPET op07, reference selection by existing L4/L5, evaluation of seven specialized models and feedback generation/consumption in the next cycle.
- Online: Basic controller, Layer6, MAVLink and Native available path; GNSS turned off; SIM_STATE independent path-evaluator. Permission to align the MESA model in offline scope is not passed to Online.
- SS/SETD and stage prior are generated after the end of the model scenario. Handoff controls the training autonomy and the exact identity of the model/data/FMU/forcing.
- `OFFLINE_QUALIFICATION.json` evaluates model training only; `NATIVE_QUALIFICATION.json` is generated only in Online. Native execution pages and real sensor/operators do not exist in Offline.

## Reports

Offline 23 and online 25 have pages. The number difference is caused by assigning Native and real sensor/operator evidence pages to Online. Offline path page displays only the model path. L2 reports, seven new domains, prediction/decision/execute/feedback and knowledge transfer, are generated for the true meaning of the same mode.

| Report | Witness |
|---|---|
| `NETWORK_EVOLUTION_REPORT.html` | heatmap consumes 34 time relation, topology version, transfer gate |
| `DOMAIN_CONSISTENCY_REPORT.html` | Product Age, Partial CoC, Power/Shaft/Contact Boundaries and Unknowns |
| `EVIDENCE_LINEAGE_REPORT.html` | Share sample and source; repeated consumption equals independent witness |
| `BATTERY_BUDGET_REPORT.html` | Integral Terminal, Current Capacity and Slider Hypothetical Capacity with Constant Consumption |
| `LAYER3_DYNAMIC_NETWORK_REPORT.html` | Ten nodes, 10×10 notification/consumption matrix and probe each cycle |
| `TWIN_OUTPUTS.csv` | Time, clock, frame, unit, origin, U/Q/V/R and recorded output |
| `RELATION_CONSUMER_RECEIPTS.jsonl` | Hash Package Origin, Port, Unit, Time and Consumer Transaction |
| `REPORT_MANIFEST.json` | source hash, code report builder and artifact |

R12 the Data Center V/I The End of the Year DT5 the Really Bass Port DT6 He will deliver; Bass power only counts once. Subdivision R02 Coverage DEM the Credit query Square DT4 It consumes; Model is not solid or roughness. R34 Geometric reference field DT7 the Door Wing/L4 It consumes; Does not generate contact force or location observation. The partial domain of each relationship is in the record receipt. All the All 34 Relationships are not active; gate with W, K, reliability or τ is not assumed the same.

Current routes:

```text
reports/profiles/dec_tddt_10twin/offline/INDEX.html
reports/profiles/dec_tddt_10twin/offline/mission/
reports/profiles/dec_tddt_10twin/online/INDEX.html
reports/profiles/dec_tddt_10twin/online/mission/
```

Rebuild just the report, in the new folder and without sending the command:

```bash
"$PYTHON" scripts/regenerate_mission_reports.py --profile dec_tddt_10twin --mode offline
"$PYTHON" scripts/regenerate_mission_reports.py --profile dec_tddt_10twin --mode online
```

The report builder prevents writing Online data under Offline and vice versa. Canonical do not change the accepted offline report during the guidance. A report correction is generated in `revisions` and published after the session ends.

[Conformance details doc_v3](../../integration_dec_tddt_10/fidelity_update/DOC_V3_IMPLEMENTATION_FA.md) · [Supplementary Instructions and Limitations](../../integration_dec_tddt_10/fidelity_update/INDEPENDENT_WORKFLOW_FA.md) · [Real Results of Last Run](../../integration_dec_tddt_10/FINAL_REPORT_FA.md).
