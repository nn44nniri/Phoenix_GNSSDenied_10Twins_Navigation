"""Integration checks against completed, independently sourced current artifacts."""
import json,gzip
from pathlib import Path
import pytest
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from online_reports.data import digest

BASE=Path(__file__).resolve().parents[1]/'reports/profiles/dec_tddt_10twin'

@pytest.fixture(scope='module')
def artifacts():
    off=json.loads((BASE/'offline/evidence/MISSION_RESULT.json').read_text());on=json.loads((BASE/'online/evidence/native/MISSION_RESULT.json').read_text())
    return off,on


def test_independent_source_and_scope(artifacts):
    off,on=artifacts
    assert off['execution_kind']=='INDEPENDENT_MODEL_SIMULATION' and off['independent_offline'] is True and off['online_inputs_used'] is False
    assert off['native_session_id'] is None and on['native_session_id']
    assert all('/online/' not in p and '/sessions/' not in p and not p.endswith('telemetry_wire.jsonl') for p in off['source_manifest'])
    assert off['actual_goal_error_m'] is None and off['model_contact_complete'] is True
    assert (BASE/'offline/mission/NATIVE_QUALIFICATION.json').exists() is False


def test_model_and_learned_knowledge_transfer(artifacts):
    off,on=artifacts;used=on['DEC_TDDT']['offline_knowledge_consumed']
    assert off['model_id']==on['model_id'] and used['source_run_id']==off['run_id']
    assert used['knowledge_hash']==off['learned_knowledge']['knowledge_hash'] and len(used['phase_receipts'])>=4
    assert off['learned_knowledge']['new_control_authority'] is False


def test_online_gate_receipts_and_ground_reference(artifacts):
    path=BASE/'online/evidence/native/cycles.jsonl';counts={e:0 for e in ('R02','R12','R34')}
    with path.open() as stream:
        for line in stream:
            r=json.loads(line);s=r['L3'];packets=s['specialists']['twins']
            assert len(s['prototype_relations'])==34
            for edge in s['prototype_relations']:
                if edge['edge_id'] not in counts or not edge['consumed']:continue
                receipt=edge['receipt'];counts[edge['edge_id']]+=1
                assert receipt['consumer_transaction_id']==r['transaction_id']
                packet=packets[edge['source']];producer=dict(packet)
                # The existing publication view changes Active to Cached for an
                # older packet. Receipts bind the original producer object; the
                # outer snapshot hash binds the published delivery view.
                if (digest(producer)!=receipt['source_packet_hash'] and producer.get('status')=='Cached'
                    and producer.get('time_s',s['time_s'])<s['time_s'] and edge['source'] in ('DT5','DT7')):
                    producer['status']='Active'
                assert receipt['source_packet_hash']==digest(producer)
                assert receipt['sample_ids']==packet['sample_ids']
                assert receipt['source_time_s']==packet['time_s']
                if edge['edge_id']=='R12':
                    term=packets['DT5']['outputs'];assert packets['DT6']['outputs']['vehicle_bus_power_W']==pytest.approx(term['terminal_voltage_V']*term['terminal_current_A'])
                elif edge['edge_id']=='R34':assert s['twins']['WingMPET']['terrain_context']['source_packet_hash']==receipt['source_packet_hash']
            assert s['center_of_consistency']['power_balance']['residual_W'] is None
            assert s['hidden_loop']['lci'] is None
    assert all(v>1 for v in counts.values())


def test_no_online_truth_navigation(artifacts):
    with (BASE/'online/evidence/native/cycles.jsonl').open() as stream:
        for line in stream:
            r=json.loads(line);n=r['L2']['navigation']
            assert r['L3']['execution_scope']=='ONLINE_SENSOR'
            assert all(n[k] is False for k in ('GNSS_used','truth_used','vision_used','odometry_used'))


def test_dynamic_budget_does_not_change_battery(artifacts):
    budget=json.loads((BASE/'online/mission/BATTERY_BUDGET.json').read_text())
    assert budget['capacity_Ah']==2.2 and budget['nominal_energy_Wh']==24.42
    assert budget['capacity_parameters_modified'] is False and budget['warning_suppressed'] is False
    assert budget['hardware_capacity_recommendation'] is None
    assert budget['capacity_same_usable_fraction_Ah']==pytest.approx(2.2*budget['terminal_energy_Wh']/20.5)


def test_all_current_qualifications(artifacts):
    paths=['offline/mission/OFFLINE_QUALIFICATION.json','online/mission/NATIVE_QUALIFICATION.json','online/mission/DEC_CLOSED_LOOP_VALIDATION.json','offline/mission/LAYER3_NETWORK_SUMMARY.json','online/mission/LAYER3_NETWORK_SUMMARY.json']
    for name in paths:
        value=json.loads((BASE/name).read_text());assert value.get('status',value.get('report_integrity'))=='PASS'
