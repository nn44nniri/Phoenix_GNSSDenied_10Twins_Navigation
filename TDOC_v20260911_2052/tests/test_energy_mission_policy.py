"""Synthetic policy edges and actual source-model electrical checks; not hardware data."""
import copy,math,json
from pathlib import Path
import yaml,pytest
from tddt_tdoc.energy_policy import terminal_from_shaft,preflight,mission_budget
ROOT=Path(__file__).resolve().parents[2]
PROFILE=yaml.safe_load((ROOT/'layer2_common/config/phoenix_drone_v3.yaml').read_text())


def test_source_conversion_preserves_electrical_and_shaft_boundaries():
    r=terminal_from_shaft(PROFILE,93.334)
    assert r['power_W']==pytest.approx(r['voltage_V']*r['current_A'])
    assert r['power_W']*.8*.95==pytest.approx(r['shaft_power_W'])
    assert r['voltage_V']==pytest.approx(12.6-.08*r['current_A'])
    assert 10<r['current_A']<11


def test_unreachable_source_power_is_rejected():
    with pytest.raises(ValueError):terminal_from_shaft(PROFILE,10000.)


def test_source_mission_passes_but_very_long_mission_is_rejected():
    assert preflight(PROFILE,2385.23,6,10)['sufficient'] is True
    assert preflight(PROFILE,10000.,6,10)['sufficient'] is False


def test_energy_shortfall_requests_landing_and_missing_coverage_does_not_invent_certainty():
    packet={'outputs':{'energy_delivered_Wh':20.,'energy_coverage':1.,'power_observed_W':123.},'sample_ids':['synthetic'],'source_kind':'SYNTHETIC','time_s':100.}
    nav={'position_ned_m':[0,0,-10]}
    r=mission_budget(PROFILE,packet,nav,'cruise_vtol',[1600,1700],6.)
    assert r['sufficient'] is False and r['margin_to_goal_Wh']<0
    assert r['policy_action']=='LAND_AT_CURRENT_ESTIMATED_POSITION' and r['physical_soc'] is None
    packet['outputs']['energy_coverage']=None
    assert mission_budget(PROFILE,packet,nav,'cruise_vtol',[1600,1700],6.)['accounting_covered'] is False


def test_existing_usable_budget_is_not_derated_twice():
    packet={'outputs':{'energy_delivered_Wh':5.,'energy_coverage':1.},'time_s':1.}
    r=mission_budget(PROFILE,packet,{'position_ned_m':[0,0,-1]},'contact_settle',[0,0],6.)
    assert r['remaining_budget_Wh']==15.5


def test_l5_consumes_energy_action_without_a_second_command_gateway():
    from layer5.realtime import decide
    p=ROOT/'TDOC_v20260911_2052/tests/fixtures/online_native_report_cycle.json';row=json.loads(p.read_text());s=row['L3'];f=row['L4']
    policy={'policy_action':'LAND_AT_CURRENT_ESTIMATED_POSITION','budget_hash':'synthetic'}
    f['dec_assessment']={'energy_mission':policy}
    result=decide(s,f,{'Q_A_ANGLE_MAX':30,'RC1_DZ':30,'RC2_DZ':30,'RC3_DZ':30,'Q_PILOT_SPD_UP':2.5,'Q_PILOT_SPD_DN':0,'Q_TAILSIT_INPUT':0},heading_reference=0.)
    assert result['energy_policy']==policy and result['direct_pwm'] is False


def test_next_cycle_consumes_shortfall_choice_using_only_estimated_position():
    from tddt_tdoc.energy_policy import consume_mission_policy
    packet={'outputs':{'energy_delivered_Wh':20.,'energy_coverage':1.},'time_s':100.}
    nav={'position_ned_m':[20.,30.,-10.]};goal=[1600.,1700.,-10.]
    policy=mission_budget(PROFILE,packet,nav,'cruise_vtol',goal,6.)
    phase,target,receipt=consume_mission_policy(policy,'synthetic-previous-decision','cruise_vtol',nav['position_ned_m'],goal)
    assert phase=='vertical_landing' and target[:2]==[20.,30.] and goal[:2]==[1600.,1700.]
    assert receipt['applied_contingency'] and receipt['budget_hash']==policy['budget_hash']
    assert receipt['source_transaction_id']=='synthetic-previous-decision'
    # No new target or transition when the required accounting is unknown.
    policy['accounting_covered']=False
    phase,target,receipt=consume_mission_policy(policy,'synthetic','cruise_vtol',nav['position_ned_m'],goal)
    assert phase=='cruise_vtol' and target==goal and not receipt['applied_contingency']


def test_native_geometry_and_flight_forces_are_unchanged_by_electrical_channel():
    import xml.etree.ElementTree as ET
    root=ROOT/'layer6_v20261007_1032/FlightStack/ardupilot'
    before=ROOT/'TDOC_v20260911_2052/reports/development/energy_visual_update/before/layer6_v20261007_1032/FlightStack/ardupilot'
    old=ET.parse(before/'Tools/autotest/aircraft/phoenix_v3/phoenix_v3.xml').getroot();new=ET.parse(root/'Tools/autotest/aircraft/phoenix_v3/phoenix_v3.xml').getroot()
    def canonical(node):return [(e.tag,dict(e.attrib),(e.text or '').strip()) for e in node.iter()]
    for section in ('metrics','mass_balance','ground_reactions','external_reactions','aerodynamics'):
        assert canonical(old.find(section))==canonical(new.find(section))
    old=(before/'libraries/SITL/SIM_JSBSim.cpp').read_text();new=(root/'libraries/SITL/SIM_JSBSim.cpp').read_text()
    a='    char *jsbsim_reset;';b='    created_templates = true;'
    assert old[old.index(a):old.index(b)]==new[new.index(a):new.index(b)]
