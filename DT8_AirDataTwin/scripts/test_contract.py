import csv,json,pathlib,sys,math,xml.etree.ElementTree as ET,zipfile
root=pathlib.Path(__file__).resolve().parents[1]
fields='value unit frame timestamp source context_id stage_id uncertainty uncertainty_type uncertainty_source quality_score quality_flag quality_reason validity_score validity_reason reliability_prior reliability_posterior reliability_evidence_count provenance model_version tep_version semantic_type sample_id source_chain applicability_domain source_timestamp receive_timestamp correlation_group'.split()
for case in ['pressure_bench','scalar_replay']:
 rows=list(csv.DictReader(open(root/'results'/f'{case}.csv'))); records=[json.loads(l) for l in open(root/'results'/f'{case}.jsonl')]; assert len(records)==14*len(rows),(len(records),len(rows))
 for r in records:
  assert set(fields)<=set(r);assert r['quality_score'] is None and r['validity_score'] is None and r['reliability_prior'] is None and r['reliability_posterior'] is None and r['reliability_evidence_count']==0 and r['tep_version'] is None
  if r['port_id'] in ('aoa','aos','wind_vector','ground_speed'):assert r['value'] is None
  if case=='scalar_replay':
   assert r['source_timestamp'] is None and r['receive_timestamp'] is not None
   if r['port_id'] in ('dynamic_pressure_cal_Pa','tas_est_m_s'): assert r['value'] is None
 assert len({r['sample_id'] for r in rows})==len(rows)
 print(case,'TwinOutput fields and conservative unknown policy checked',len(records),'records')
with zipfile.ZipFile(root/'fmu/AirDataTwin.fmu') as z:
 assert z.testzip() is None
 e=ET.fromstring(z.read('modelDescription.xml'));assert e.attrib['fmiVersion']=='2.0';assert 'binaries/linux64/AirDataTwin.so' in z.namelist();v=e.find('ModelVariables');vr=[x.attrib['valueReference'] for x in v];assert len(vr)==len(set(vr));assert len(e.find('ModelStructure/Outputs'))==len([x for x in v if x.attrib['causality']=='output'])
 print('FMU ZIP/XML structural checks passed (not FMI XSD validation)')
