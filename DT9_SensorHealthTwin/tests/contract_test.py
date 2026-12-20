import json,pathlib,math
p=pathlib.Path(__file__).resolve().parents[1]
required='state unit frame timestamp source context_id stage_id uncertainty uncertainty_type uncertainty_source quality_score quality_flag quality_reason validity_score validity_reason reliability_prior reliability_posterior reliability_evidence_count provenance model_version tep_version semantic_type sample_id source_chain applicability_domain source_timestamp receive_timestamp correlation_group'.split()
for name in ('fault_injection','sensor_replay'):
 rows=[json.loads(l) for l in (p/'reports'/f'{name}.jsonl').open()];last=0
 for r in rows:
  assert set(required)<=r.keys();assert r['health_status'] in ('nominal_evidence','suspect','invalid','unknown'); assert r['reliability_prior'] is None and r['reliability_posterior'] is None
  assert r['evidence_count']>=last;last=r['evidence_count']
  if r['evaluation_truth']=='dropout':assert r['measurement'] is None and r['health_status']=='unknown'
  if name=='sensor_replay':assert r['health_status']=='unknown' and r['residual'] is None and r['freshness_valid'] is None
  if r['normalized_residual'] is not None:assert math.isclose(r['normalized_residual'],r['residual']/math.sqrt(r['residual_variance']),rel_tol=1e-12)
 print(name,len(rows),'local envelope and null semantics verified (not full TCCF integration)')
