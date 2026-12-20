import json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
required=set('port value unit frame timestamp source context_id stage_id uncertainty uncertainty_type uncertainty_source quality_score quality_flag quality_reason validity_score validity_reason reliability_prior reliability_posterior reliability_evidence_count provenance model_version tep_version semantic_type sample_id source_chain applicability_domain source_timestamp receive_timestamp correlation_group'.split())
for case,n in [('battery_bench',301),('energy_replay',11)]:
 rows=[json.loads(l) for l in (root/f'reports/{case}.csv.jsonl').open()];assert len(rows)==n*12;assert all(required<=r.keys() for r in rows);assert all(r['reliability_posterior'] is None and r['source_timestamp'] is None and r['receive_timestamp'] is None for r in rows);assert len({(r['port'],r['sample_id']) for r in rows})==len(rows)
 if case=='energy_replay':assert all(r['value'] is None for r in rows if r['port'] in ('soc_est','voltage_pred_V','power_pred_W','current_cap_est_A','battery_temperature_K'))
 else:assert all(r['quality_flag']=='synthetic_test' for r in rows)
 print(f'PASS provisional envelope fields and unknown preservation: {case}, {len(rows)} records')
