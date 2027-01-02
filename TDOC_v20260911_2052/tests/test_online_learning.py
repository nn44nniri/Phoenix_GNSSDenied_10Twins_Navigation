"""Controlled cross-episode learning; no real mission is implied."""
from copy import deepcopy
import json
from types import SimpleNamespace
from tddt_tdoc.online_learning import context,load,apply,save
import pytest


def test_three_episodes_preserve_offline_and_chain_only_consumed_feedback(tmp_path):
    prior={'knowledge_hash':'offline','phase_power_bias_W':{'takeoff':1.,'cruise':2.}}
    original=deepcopy(prior);identity=context(prior,{'model_id':'model','forcing_file_sha256':'forcing'})
    parent=None
    for n in range(1,4):
        loaded=load(tmp_path,identity)
        merged=apply(prior,loaded)
        assert prior==original
        assert merged['phase_power_bias_W']['takeoff']==(1. if n==1 else float(n-1))
        parent=save(tmp_path,identity,loaded,f'controlled-{n}',{'takeoff':{'power_bias_W':float(n),'feedback_id':f'qualified-{n}','consumer_transaction_id':f'consumer-{n}'}},'FAIL' if n==2 else 'PASS')
        assert parent['generation']==n
    assert len(list((tmp_path/'knowledge/online/runs').glob('*.json')))==3
    assert load(tmp_path,identity)['phase_power_bias_W']['takeoff']==3.
    assert prior==original


def test_empty_episode_keeps_last_accepted_state(tmp_path):
    identity={'model_id':'model'}
    saved=save(tmp_path,identity,None,'one',{'cruise':{'power_bias_W':1.}},'PASS')
    assert save(tmp_path,identity,saved,'failed-start',{},'FAIL') is None
    assert load(tmp_path,identity)==saved


def test_incompatible_or_corrupted_prior_is_never_silently_applied(tmp_path):
    identity={'model_id':'model'}
    save(tmp_path,identity,None,'one',{'cruise':{'power_bias_W':1.}},'PASS')
    assert load(tmp_path,{'model_id':'changed'}) is None
    path=tmp_path/'knowledge/online/latest.json';value=json.loads(path.read_text());value['phase_power_bias_W']['cruise']=9.;path.write_text(json.dumps(value))
    with pytest.raises(ValueError,match='hash mismatch'):load(tmp_path,identity)


def test_nonfinite_update_does_not_replace_accepted_prior(tmp_path):
    identity={'model_id':'model'}
    saved=save(tmp_path,identity,None,'one',{'cruise':{'power_bias_W':1.}},'PASS')
    with pytest.raises(ValueError,match='Nonfinite'):save(tmp_path,identity,saved,'bad',{'cruise':{'power_bias_W':float('nan')}},'FAIL')
    assert load(tmp_path,identity)==saved


def test_failed_prototype_without_cycles_still_has_honest_complete_reports(tmp_path):
    import sys
    from pathlib import Path
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
    from online_reports.generate import generate
    native=tmp_path/'native';native.mkdir()
    (native/'MISSION_RESULT.json').write_text(json.dumps({'status':'FAIL','error':'source observation expired before MPC submission',
        'DEC_TDDT':{'produced_packets':{'DT5':1},'specialist_feedback_consumed':[]}}))
    out=tmp_path/'mission'
    summary=generate(native,out,evidence=tmp_path)
    assert summary['qualification']['status']=='FAIL'
    assert summary['activity_report']['status']=='UNAVAILABLE'
    assert (out/'REPORT_MANIFEST.json').is_file()
    assert (out/'MISSION_MANAGEMENT_DASHBOARD.html').is_file()


def test_motion_learning_keeps_existing_bounds_and_records_consumption(tmp_path):
    identity={'model_id':'controlled'}
    updates={'cruise':{'disturbance_ned_m_s2':[.1,-.2,.3], 'feedback_id':'qualified-motion','consumer_transaction_id':'later-cycle'}}
    state=save(tmp_path,identity,None,'one',{},'FAIL',motion_updates=updates)
    assert load(tmp_path,identity)['phase_disturbance_ned_m_s2']=={'cruise':[.1,-.2,.3]}
    updates['cruise']['disturbance_ned_m_s2']=[3.,0.,0.]
    with pytest.raises(ValueError,match='bounded'):save(tmp_path,identity,state,'bad',{},'PASS',motion_updates=updates)
    assert load(tmp_path,identity)==state


def test_owned_startup_timeout_stops_session_without_resetting_knowledge(monkeypatch):
    from tddt_tdoc.adapters.layer6 import Layer6OnlineAdapter
    from tddt_tdoc import native_ground_policy
    monkeypatch.setattr(native_ground_policy,'require_native_contacts',lambda cfg:None)
    stopped=[]
    class Client:
        _owned_native_session=None
        def stack_responding(self):return False
        def ensure_stack_started(self,timeout):
            self._owned_native_session='controlled-owned-session'
            raise RuntimeError('controlled GUI readiness timeout')
        def stop_stack(self):stopped.append(self._owned_native_session)
    adapter=Layer6OnlineAdapter.__new__(Layer6OnlineAdapter)
    adapter.config=SimpleNamespace()
    adapter._client=Client();adapter._owns_stack=False
    adapter._option=lambda name,default:default
    adapter._get_client=lambda:adapter._client
    result=adapter.prepare_online_transport_session()
    assert not result['ok'] and result['stage']=='stack_start'
    assert stopped==['controlled-owned-session']


def test_motion_warm_start_never_overwrites_qualified_feedback_on_phase_change():
    from tddt_tdoc.online_learning import seed_motion_prior
    model={'feedback_version':0,'disturbance_ned_m_s2':[0.,0.,0.]}
    state={'phase_disturbance_ned_m_s2':{'takeoff':[.1,.1,.1],'cruise':[1.,1.,1.]}}
    seeded=set()
    seed_motion_prior(model,state,seeded,'takeoff')
    assert model['disturbance_ned_m_s2']==[.1,.1,.1]
    model.update(feedback_version=1,disturbance_ned_m_s2=[.2,.2,.2])
    seed_motion_prior(model,state,seeded,'cruise')
    assert model['disturbance_ned_m_s2']==[.2,.2,.2]
    assert state['phase_disturbance_ned_m_s2']['cruise']==[1.,1.,1.]


def test_ground_calibration_reacquires_pending_environment_before_arm(monkeypatch):
    from tddt_tdoc.adapters.layer6 import Layer6OnlineAdapter
    from tddt_tdoc import online_imu,native_control_binding
    adapter=Layer6OnlineAdapter.__new__(Layer6OnlineAdapter)
    adapter.config=SimpleNamespace(get=lambda key,default:.5)
    adapter._native_history_reader=SimpleNamespace(window=lambda a,b:[],session='controlled',domain='controlled',target=(1,1))
    status={'plant_time_s':0.,'armed':False,'throttle':0.,'telemetry_metadata':{'SCALED_IMU':{'history_sequence':1}}}
    calls=[]
    def acquire():
        calls.append(1)
        if len(calls)==1:
            adapter._environment_rejection={'code':'ENVIRONMENT_APPLICATION_PENDING'}
            raise RuntimeError('controlled pending forcing')
        return {**status,'plant_time_s':1.}
    adapter._status=acquire
    monkeypatch.setattr(native_control_binding,'ground_contact',lambda value:True)
    monkeypatch.setattr(online_imu,'prepare_native_imu_history',lambda *args,**kwargs:'controlled-history')
    monkeypatch.setattr(online_imu,'prepare_ground_calibration',lambda *args,**kwargs:'controlled-calibration')
    assert adapter._prepare_ground_calibration(status)['plant_time_s']==1.
    assert len(calls)==3
    assert adapter._ground_calibration=='controlled-calibration'


def test_ground_pending_environment_still_obeys_original_deadline(monkeypatch):
    from tddt_tdoc.adapters.layer6 import Layer6OnlineAdapter
    import tddt_tdoc.adapters.layer6 as module
    adapter=Layer6OnlineAdapter.__new__(Layer6OnlineAdapter)
    adapter.config=SimpleNamespace(get=lambda key,default:.5)
    adapter._native_history_reader=None
    adapter._environment_rejection={'code':'ENVIRONMENT_APPLICATION_PENDING'}
    adapter._status=lambda:(_ for _ in ()).throw(RuntimeError('controlled pending'))
    clock=iter([0.,0.,100.])
    monkeypatch.setattr(module.time,'monotonic',lambda:next(clock))
    with pytest.raises(RuntimeError,match='controlled pending'):
        adapter._prepare_ground_calibration({'plant_time_s':0.})


def test_empty_gui_response_is_transport_timeout_not_identity_mismatch():
    from tddt_tdoc.adapters.layer6 import Layer6OnlineAdapter
    adapter=Layer6OnlineAdapter.__new__(Layer6OnlineAdapter)
    adapter._check_environment_binding=lambda: {'expected':{'binding_id':'controlled'}}
    adapter._get_client=lambda:SimpleNamespace(gui_status=lambda **kwargs:None)
    adapter._environment_state_ready=lambda *args:pytest.fail('No response must not enter the identity validator')
    assert adapter._acquire_environment_status()==(None,False)
    assert adapter._environment_rejection['code']=='STATUS_RESPONSE_UNAVAILABLE'


def test_fresh_control_acquisition_rejects_old_sample_without_losing_interval(monkeypatch):
    import tddt_tdoc.realtime as realtime
    clock=iter([10.,10.,10.01,10.02])
    monkeypatch.setattr(realtime.time,'monotonic',lambda:next(clock))
    monkeypatch.setattr(realtime.time,'sleep',lambda _:None)
    calls=[]
    def sample(after):
        calls.append(after)
        timestamp=9.74 if len(calls)==1 else 10.01
        return {'HIGHRES_IMU':{'received_monotonic':timestamp}},[{'plant_time_s':4.1}],{}
    measurements,samples,_=realtime.fresh_control_sample(SimpleNamespace(sample=sample),4.)
    assert calls==[4.,4.]
    assert measurements['HIGHRES_IMU']['received_monotonic']==10.01
    assert samples[0]['plant_time_s']==4.1


def test_fresh_control_acquisition_fails_on_persistent_old_samples(monkeypatch):
    import tddt_tdoc.realtime as realtime
    clock=iter([10.,10.25,10.26])
    monkeypatch.setattr(realtime.time,'monotonic',lambda:next(clock))
    io=SimpleNamespace(sample=lambda after:({'HIGHRES_IMU':{'received_monotonic':9.99}},[{}],{}))
    with pytest.raises(ValueError,match='fresh control observation unavailable'):
        realtime.fresh_control_sample(io,4.)
