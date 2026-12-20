"""Verified model-only knowledge must never become a Native control policy."""
from copy import deepcopy
from types import SimpleNamespace
import pytest
from tddt_tdoc.knowledge_handoff import OfflineKnowledgeHandoff
from tddt_tdoc.knowledge_policy import KnowledgePolicyCompiler
from tddt_tdoc.knowledge_startup import optional_policy_admission
from tddt_tdoc.storage import read_json_auto,write_json_gz
from tddt_tdoc.utils import sha256_obj


def model_prior(tmp_path,change=None):
    config=SimpleNamespace(runtime_root=tmp_path/'runtime',package_root=tmp_path,
        get=lambda key,default=None:'independent_model_training' if key=='architecture.prior_scope' else default,
        path_value=lambda key:None)
    compiler=KnowledgePolicyCompiler(config);h=OfflineKnowledgeHandoff(config.runtime_root)
    h.record_finalized(ledger_record={'transaction_id':'manufactured-unit-model'},finalization={'ok':True,'committed':True},
        setd={'ok':True,'manifest':{'committed':True,'package_id':'UNIT-MODEL','knowledge_quality':{'control_knowledge_valid':False,'joint_control_proof_cycles':0}}},
        kstore_fingerprint={},source_version='unit',layer5_root='/fixture')
    handoff=read_json_auto(h.latest_path)
    handoff['architecture']={'independent_offline':True,'full_mission_training_complete':True,'training_kind':'INDEPENDENT_MODEL_SIMULATION'}
    if change:change(handoff,config)
    handoff['handoff_hash']=sha256_obj({k:v for k,v in handoff.items() if k not in {'handoff_hash','knowledge_id','knowledge_version','ok'}})
    write_json_gz(h.latest_path,handoff)
    return compiler,h


def test_complete_model_prior_has_no_policy_and_no_control_authority(tmp_path):
    compiler,h=model_prior(tmp_path);before=h.latest_path.read_bytes();result=compiler.compile()
    assert result['reason']=='no_joint_closed_loop_policy_rows' and result['accepted_rows']==0
    admission=optional_policy_admission(result)
    assert admission['ok'] and not admission['policy_available'] and not admission['actuation_authority'] and not admission['flight_ready']
    assert not compiler.path.exists() and not compiler.timeline_path.exists() and h.latest_path.read_bytes()==before


@pytest.mark.parametrize('change',[
    lambda h,c:h['architecture'].update(independent_offline=False),
    lambda h,c:h['architecture'].update(full_mission_training_complete=False),
    lambda h,c:h['architecture'].update(training_kind='RECORDED_SENSOR_REPLAY'),
    lambda h,c:h['knowledge_quality'].update(control_knowledge_valid=True),
    lambda h,c:h['knowledge_quality'].update(joint_control_proof_cycles=1),
    lambda h,c:setattr(c,'get',lambda key,default=None:default),
])
def test_other_scopes_do_not_turn_missing_control_timeline_into_benign_absence(tmp_path,change):
    compiler,_=model_prior(tmp_path,change);result=compiler.compile()
    assert result['reason']=='offline_timeline_missing'
    assert not optional_policy_admission(result)['ok']


def test_tampered_model_handoff_is_rejected_before_model_only_classification(tmp_path):
    compiler,h=model_prior(tmp_path);data=read_json_auto(h.latest_path);data['source_version']='tampered';write_json_gz(h.latest_path,data)
    result=compiler.compile();assert result['status']=='REJECTED' and result['reason']=='offline_handoff_hash_mismatch'
    assert not optional_policy_admission(result)['ok']
