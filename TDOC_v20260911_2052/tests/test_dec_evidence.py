from copy import deepcopy
import json
from pathlib import Path
import pytest

from tddt_tdoc.config import TDOCConfig
from layer3.dec_evidence import evidence_snapshot,validate_packet,digest

ROOT=Path(__file__).resolve().parents[1]


def registry():
    return {'twins':[{'twin_id':'DT5'},{'twin_id':'DT6'}],
        'relations':[{'edge_id':'R12','from_twin':'DT5','to_twin':'DT6','from_port':None,
            'to_port':None,'transform_ref':None,'evidence_status':'PROPOSED','version':'v1','K':None}]}


def packet(tid):
    return {'twin_id':tid,'source_time_s':1.,'receive_time_s':1.,'clock_id':'test-clock',
        'transaction_id':'tx','model_sha256':'a'*64,'source_kind':'SYNTHETIC','sample_ids':['same-sample'],
        'source_chain':['same-source'],'correlation_group':tid,'max_age_s':.1,
        'ports':{'p':{'value':10.,'unit':'W','frame':'not_applicable','semantic_type':'electrical_power'}},
        'U':None,'Q':None,'V':None,'R':None}


def snapshot(packets,**kwargs):
    return evidence_snapshot(registry(),packets,now=1.,clock_id='test-clock',transaction_id='tx',
        model_manifest_hash='manifest',**kwargs)


@pytest.mark.parametrize('field,value,reason',[
    ('clock_id','foreign','clock_domain'),('transaction_id','old','transaction_id'),
    ('source_time_s',0.,'freshness'),('source_time_s',2.,'freshness'),
    ('source_time_s',float('nan'),'source_time'),('source_kind','VALIDATION_ONLY','validation_only_not_operational'),
    ('sample_ids',[],'lineage'),('max_age_s',float('nan'),'freshness')])
def test_invalid_evidence_not_admitted(field,value,reason):
    p=packet('DT5');p[field]=value
    assert reason in validate_packet(p,now=1.,clock_id='test-clock',transaction_id='tx')


def test_missing_data_and_registry_do_not_activate_edges():
    s=snapshot({});assert s['STD']['DT5']['status']=='UNKNOWN'
    assert s['G']['active_edges']==[] and not s['relations'][0]['consumed']
    assert s['W']=={'DT5':None,'DT6':None} and s['CoC']['status']=='NOT_EVALUATED'


def test_shared_samples_remain_correlated_despite_different_declared_groups():
    s=snapshot({'DT5':packet('DT5'),'DT6':packet('DT6')})
    assert s['shared_evidence']==[{'twins':['DT5','DT6'],'reason':'shared_sample_or_source_chain','independent':False}]
    assert not s['relations'][0]['active']


def test_snapshot_detaches_aliases_and_binds_all_metadata():
    p=packet('DT5');s=snapshot({'DT5':p});old=s['snapshot_hash'];p['ports']['p']['value']=99
    assert s['STD']['DT5']['packet']['ports']['p']['value']==10
    assert digest({k:v for k,v in s.items() if k!='snapshot_hash'})==old


def test_unbound_consumption_receipt_is_rejected():
    with pytest.raises(ValueError,match='Unbound consumption'):
        snapshot({'DT5':packet('DT5'),'DT6':packet('DT6')},receipts=[{'edge_id':'R12','status':'CONSUMED'}])


def test_missing_units_do_not_pass_std_gate():
    p=packet('DT5');p['ports']['p']['unit']=None
    assert snapshot({'DT5':p})['STD']['DT5']['status']=='INVALID'


def test_profiles_isolate_existing_historical_state(monkeypatch):
    monkeypatch.delenv('TDDT_PROFILE',raising=False)
    legacy=TDOCConfig.from_yaml(ROOT/'configs/tdoc.yaml')
    baseline=TDOCConfig.from_yaml(ROOT/'configs/tdoc.yaml',profile='baseline_3twin')
    dec=TDOCConfig.from_yaml(ROOT/'configs/tdoc.yaml',profile='dec_tddt_10twin')
    assert len({legacy.runtime_root,baseline.runtime_root,dec.runtime_root})==3
    assert len({legacy.reports_root,baseline.reports_root,dec.reports_root})==3
    assert baseline.runtime_root.parent==dec.runtime_root.parent
    assert not legacy.runtime_root.is_relative_to(baseline.runtime_root)
    assert dec.get('architecture.command_influence') is False


def test_profile_file_keeps_package_root(monkeypatch):
    monkeypatch.delenv('TDDT_PROFILE',raising=False)
    c=TDOCConfig.from_yaml(ROOT/'configs/profiles/dec_tddt_10twin.yaml')
    assert c.package_root==ROOT and c.profile=='dec_tddt_10twin'
    assert c.get('layers.layer6.online.transport')=='Layer6Client_GUI_MAVLink'


def test_registry_comes_from_actual_ten_models_and_doc_v3():
    r=json.loads((ROOT/'configs/dec_registry.json').read_text())
    assert len(r['twins'])==10 and len(r['relations'])==34
    assert all(not e['active'] and not e['consumed'] and e['evidence_status']=='PROPOSED' for e in r['relations'])
    assert all(e['ports'] and e['fmi_version']=='2.0' for e in r['twins'])
    assert len({e['twin_id'] for e in r['twins']})==10


def test_unknown_reference_or_nan_cannot_enter_snapshot():
    p=packet('DT5');p['ports']['p']={'kind':'field_ref','value':{'path':'unhashed'},
        'unit':'m/s','frame':'ENU','semantic_type':'flow_field'}
    assert snapshot({'DT5':p})['STD']['DT5']['status']=='INVALID'


def test_reset_shared_outputs_is_blocked_before_deletion(monkeypatch):
    from tddt_tdoc.reset import reset_tdoc
    monkeypatch.delenv('TDDT_PROFILE',raising=False)
    c=TDOCConfig.from_yaml(ROOT/'configs/tdoc.yaml',profile='dec_tddt_10twin')
    with pytest.raises(ValueError,match='shared external'):
        reset_tdoc(c,dry_run=True,include_external=True)


def test_yaml_read_does_not_change_process_profile(monkeypatch):
    import os
    monkeypatch.delenv('TDDT_PROFILE',raising=False)
    TDOCConfig.from_yaml(ROOT/'configs/tdoc.yaml',profile='dec_tddt_10twin')
    assert 'TDDT_PROFILE' not in os.environ


def test_native_binding_cannot_read_validation_or_gnss_context():
    from tddt_tdoc.dec_runtime import EvidenceRuntime
    for path in [['validation','SIM_STATE'],['external_validation_only'],['GNSS'],[]]:
        with pytest.raises(ValueError,match='approved observation'):
            EvidenceRuntime._lookup({'validation':{'SIM_STATE':{}}},path)


@pytest.mark.parametrize('architecture',[None,{'profile':'baseline_3twin'},
    {'profile':'dec_tddt_10twin','ten_twin_offline_qualified':False}])
def test_baseline_or_diagnostic_prior_never_starts_ten_twin_online(tmp_path,monkeypatch,architecture):
    from types import SimpleNamespace
    from tddt_tdoc.knowledge_handoff import OfflineKnowledgeHandoff
    import tddt_tdoc.model_compatibility as mc
    monkeypatch.setattr(mc,'capture_model_dependencies',lambda cfg:{'model_id':'current','dec_dependencies':{'missing':[]}})
    handoff=OfflineKnowledgeHandoff(tmp_path,config=SimpleNamespace(profile='dec_tddt_10twin',get=lambda *args:None))
    monkeypatch.setattr(handoff,'resolve',lambda request:{'ok':True,'manifest':{'architecture':architecture},'manifest_path':'diagnostic-prior'})
    gate=handoff.validate_online_start()
    assert gate['ok'] is False and gate['reason']=='PROFILE_BOUND_OFFLINE_KNOWLEDGE_REQUIRED'
