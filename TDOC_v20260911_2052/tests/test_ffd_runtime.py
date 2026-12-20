"""Controlled interface tests; no experimental/flight evidence is inferred."""
from collections import deque
from copy import deepcopy
import pytest
from tddt_tdoc.ffd_live import LiveFFD
from layer4.realtime import predict


def test_one_hz_requests_use_actual_as_of_samples_not_future_state():
    worker=LiveFFD.__new__(LiveFFD);worker.start=None;worker.next_t=0.;worker.requests=[];worker.samples=deque(maxlen=40);worker.blocking=False;worker.latest=None
    worker.poll=lambda **kwargs:None
    worker.query=lambda nav:{}
    worker.submit=lambda target,sample:worker.requests.append({'target':target,'sample':deepcopy(sample)})
    for stamp in [100.,100.9,101.1]:
        worker.sample({'time_s':stamp},{},'controlled-geometry','cruise_vtol','synthetic-'+str(stamp))
    assert [r['target'] for r in worker.requests]==[0.,1.]
    assert worker.requests[1]['sample']['nav']['time_s']==100.9
    assert worker.requests[1]['sample']['transaction_id']=='synthetic-100.9'


def snapshot(wind=None):
    d={'snapshot_hash':'controlled-snapshot','time_s':1.,'phase':'cruise_vtol','reference':{'position_ned_m':[100.,0.,-10.],'speed_m_s':6.},'constraints':{'max_lean_deg':8.,'max_airspeed_m_s':18.},'twins':{'MESA_NAV':{'position_ned_m':[0.,0.,-10.],'velocity_ned_m_s':[6.,0.,0.]},'WingMPET':{'reduced_inner_loop':{'disturbance_ned_m_s2':[0.,0.,0.],'inner_loop_tau_s':1.},'maximum_total_thrust_N':20.,'mass_kg':.65,'FMU_operation':27}}}
    if wind is not None:d['specialists']={'snapshot_hash':'controlled-specialists','twins':{'DT4':{'time_s':1.,'outputs':{'wind_neu_m_s':wind,'query_covered':True,'fresh':True,'field_sha256':'synthetic-field','source_timestamp_s':1.,'field_age_s':0.}}}}
    return d


def test_ffd_changes_candidate_admissibility_using_the_existing_airspeed_limit():
    calm=predict(snapshot())
    assert all(c['feasible'] for c in calm['candidates'])
    # Deliberately controlled headwind, never a claimed observed environment.
    constrained=predict(snapshot([-30.,0.,0.]))
    assert not any(c['feasible'] for c in constrained['candidates'])
    assert all(c['environmental_constraint']['consumed'] for c in constrained['candidates'])
    assert all(c['environmental_constraint']['maximum_predicted_air_speed_m_s']>18 for c in constrained['candidates'])


def test_stale_or_invalid_fields_do_not_become_valid_candidate_constraints():
    d=snapshot([-30.,0.,0.]);d['specialists']['twins']['DT4']['outputs']['query_covered']=False
    r=predict(d)
    assert 'DT4' not in r['dec_assessment']['consumed_twins']
    assert all(c['feasible'] and not c['environmental_constraint']['consumed'] for c in r['candidates'])


def test_flow_mechanical_assessment_retains_the_actual_wing_fmi_product():
    d=snapshot([2.,0.,0.]);product={'operation':27,'field_sha256':'synthetic-field','outputs':{'airspeed':4.},'physical_validation':False};d['twins']['WingMPET']['ffd_model_evaluation']=product
    assert predict(d)['dec_assessment']['flow_mechanical_evaluation']==product


def test_fresh_terrain_is_published_without_waiting_for_diagnostic_body(tmp_path,monkeypatch):
    import queue,json,gzip
    import numpy as np
    w=LiveFFD.__new__(LiveFFD);w.root=tmp_path;w.spec_path=tmp_path/'controlled.json';w.queue=queue.Queue();w.by_kind={'terrain':{},'body':{}};w.records=[];w.requests=[{'transaction_id':'synthetic-source'}];w.latest=None;w.start=0.;w.origin_altitude=0.;w.spec={'flow_heading_rad':0.,'maximum_consumable_age_s':2.};meta={'shape':[3,3,3],'spacing':[1.,1.,1.],'origin':[0.,0.,0.],'solid':[]};w.metadata={'terrain':meta,'body':meta}
    for kind in ['terrain','body']:
        p=tmp_path/kind;p.mkdir();(p/'summary_0.json').write_text(json.dumps({'t':0.,'diag':{'div_rms_s_inv':0.}}));(p/'frame_0.json.gz').write_bytes(gzip.compress(b'{"controlled":"transport test only"}'))
    values=np.zeros((27,12));values[:,0]=2.;values.tofile(tmp_path/'terrain/query_0.f64')
    w.fluid_index=np.arange(27,dtype=np.int32)
    terrain=w.prepare_delivery('terrain,0,0,0.1,0.1,1000');body=w.prepare_delivery('body,0,0,0.9,0.9,1000')
    # The guidance-side poll must not read/hash any bulk field file.
    monkeypatch.setattr('tddt_tdoc.ffd_live.file_hash',lambda *a:pytest.fail('Bulk IO entered guidance poll'))
    monkeypatch.setattr(np,'fromfile',lambda *a,**k:pytest.fail('Tensor IO entered guidance poll'))
    w.queue.put(terrain);w.poll()
    assert w.latest['index']==0 and not w.records
    value=w.query({'time_s':.2,'position_ned_m':[.5,.5,-.5]})
    assert value['query_covered'] and value['wind_neu_m_s']==[2.,0.,0.]
    assert value['body_field_ref'] is None and not value['body_same_epoch_available']
    w.queue.put(body);w.poll()
    assert len(w.records)==1 and w.query({'time_s':.3,'position_ned_m':[.5,.5,-.5]})['body_same_epoch_available']


def test_batched_candidates_preserve_reference_recurrence_cost_and_environment():
    import json
    from pathlib import Path
    import numpy as np
    fixture=json.loads((Path(__file__).parent/'fixtures/bounded_prediction_reference.json').read_text())
    for case in fixture['cases']:
        result=predict(case['input'])
        for actual,reference in zip(result['candidates'],case['reference']['candidates'],strict=True):
            assert actual['candidate_id']==reference['candidate_id']
            assert actual['feasible']==reference['feasible']
            assert actual['cost']==pytest.approx(reference['cost'],abs=1e-12)
            np.testing.assert_allclose([r['state'] for r in actual['prediction_tube']],
                [r['state'] for r in reference['prediction_tube']],rtol=0,atol=1e-12)
            for field in ['maximum_predicted_air_speed_m_s','relative_air_kinetic_proxy_m2_s2']:
                if reference['environmental_constraint'][field] is None:assert actual['environmental_constraint'][field] is None
                else:assert actual['environmental_constraint'][field]==pytest.approx(reference['environmental_constraint'][field],abs=1e-12)


def test_unexpected_worker_exit_never_becomes_a_field_delivery():
    import queue
    w=LiveFFD.__new__(LiveFFD);w.queue=queue.Queue();w.records=[];w.requests=[{}]
    w.queue.put('EXIT')
    with pytest.raises(RuntimeError,match='before all field deliveries'):w.poll()
    w.requests=[];w.queue.put('EXIT');w.poll()
