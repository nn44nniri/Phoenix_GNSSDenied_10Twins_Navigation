"""Explicit synthetic interface tests, distinct from actual SITL results."""
from pathlib import Path
import json
import pytest
from scipy.spatial.transform import Rotation

from tddt_tdoc.config import TDOCConfig
from tddt_tdoc.dec_prototype import PrototypeTwins
from tddt_layer7.realtime import specialist_feedback
from layer4.realtime import specialist_assessment

ROOT=Path(__file__).resolve().parents[1]


@pytest.fixture
def prototype():
    cfg=TDOCConfig.from_yaml(ROOT/'configs/tdoc.yaml',profile='dec_tddt_10twin')
    origin={'longitude_deg':-105.238,'latitude_deg':40.111,'altitude_msl_m':1800.,'cg_height_agl_m':.141}
    p=PrototypeTwins(cfg,origin,'SYNTHETIC_TEST_CLOCK')
    yield p
    p.close()


def cycle(p,k):
    t=k*.1;sid='synthetic-'+str(k)
    observations={'HIGHRES_IMU':{'wire_sha256':sid,'plant_time_s':t,'data':{'abs_pressure':900.}},
        'VFR_HUD':{'wire_sha256':sid,'data':{'airspeed':3.}},
        'SYS_STATUS':{'wire_sha256':sid,'reception_plant_time_s':t,'data':{'voltage_battery':12000,'current_battery':100}}}
    measurements={'HIGHRES_IMU':observations['HIGHRES_IMU'],'AIRSPEED':{'airspeed_m_s':3.,'wire_sha256':sid},'ULTRASONIC_WIND':{'present':False}}
    admitted=p.ingress(measurements,observations,t)
    r=Rotation.from_euler('y',89,degrees=True).as_quat()
    nav={'time_s':t,'position_ned_m':[0,0,0],'velocity_ned_m_s':[0,0,0],'body_rates_rad_s':[0,0,0],'q_wxyz':[r[3],*r[:3]]}
    wing={'rotor_model_outputs':{'next_omega_left':100.,'next_omega_right':100.,'reaction_torque_left':-.01,'reaction_torque_right':.01}}
    packet=p.step(nav,wing,{},observations,'landing_flare','synthetic-'+str(k))
    return admitted,packet


def test_scalar_observation_is_preserved_without_inventing_TAS(prototype):
    admitted,packet=cycle(prototype,0)
    assert admitted['AIRSPEED']['airspeed_m_s']==3.
    air=packet['twins']['DT8']['outputs']
    assert air['airspeed_reported_m_s']==3. and air['tas_est_m_s'] is None and air['tas_available']==0
    assert admitted['PRESSURE_HEALTH']['freshness_valid']==1
    assert packet['twins']['DT9']['outputs']['health_status']=='unknown'


def test_terminal_energy_uses_interval_and_remains_separate_from_shaft_power(prototype):
    _,first=cycle(prototype,0);assert first['twins']['DT5']['outputs']['energy_delivered_Wh'] is None
    _,second=cycle(prototype,1);energy=second['twins']['DT5']['outputs']
    assert energy['energy_delivered_Wh']*3600==pytest.approx(1.2)
    assert energy['soc_est'] is None
    assert second['twins']['DT6']['outputs']['shaft_power_model_W']==pytest.approx(2.)
    assert second['twins']['DT6']['outputs']['efficiency'] is None


def test_all_seven_adapters_execute_and_unknowns_do_not_block_optional_assessment(prototype):
    _,packet=cycle(prototype,0)
    assert not packet['errors'] and set(packet['twins'])=={'DT'+str(i) for i in range(4,11)}
    assert packet['twins']['DT4']['status']=='Conditional'  # synthetic origin is outside the real DEM tile
    assert packet['twins']['DT4']['outputs']['query_covered'] is False
    assert packet['twins']['DT10']['status']=='Conditional'
    assessment=specialist_assessment({'specialists':packet,'time_s':packet['time_s']})
    assert len(assessment['consumed_twins'])==6
    assert 'DT4' not in assessment['consumed_twins']  # rejected geometry is not a valid field consumer
    json.dumps(assessment,allow_nan=False)


def test_specialist_feedback_is_consumed_in_a_later_cycle_once(prototype):
    _,packet=cycle(prototype,0)
    update={'feedback_id':'synthetic-feedback','power_bias_W':1.}
    prototype.next_feedback=update
    _,next_packet=cycle(prototype,1)
    assert next_packet['feedback_version']==1 and next_packet['power_bias_W']==1.
    prototype.next_feedback=update
    _,after=cycle(prototype,2)
    assert after['feedback_version']==1 and len(prototype.feedback_consumed)==1


def test_energy_feedback_requires_new_source_and_execution_evidence():
    packet={'time_s':1.,'sample_ids':['new'],'outputs':{'energy_delivered_Wh':2/3600,'power_observed_W':12.}}
    snapshot={'time_s':1.,'transaction_id':'tx','snapshot_hash':'s','specialists':{'twins':{'DT5':packet}}}
    forecast={'dec_assessment':{'electrical_model_bias_W':0.}}
    previous={'source_time_s':.9,'energy_J':0.,'power_W':10.,'bias_W':0.,'sample_ids':['old']}
    assert specialist_feedback(snapshot,forecast,{}, {'ok':False},previous)['update'] is None
    f=specialist_feedback(snapshot,forecast,{}, {'ok':True,'route_hash':'execution-proof'},previous)
    assert f['update']['source_transaction_id']=='tx' and f['update']['energy_residual_J']==pytest.approx(1.)
    assert f['update']['physical_fault_attribution']=='UNKNOWN'


def test_weather_surface_scenario_never_changes_navigation_altitude(monkeypatch):
    import sys
    from types import SimpleNamespace
    from tddt_tdoc.realtime import ClimatePrediction
    calls=[]
    def estimate(args):
        calls.append(args.elevation_sea_level)
        if len(calls)==1:
            return {'ok':False,'error':{'code':'CLIMATE_ALTITUDE_BELOW_GROUND',
                'details':{'ground_elevation_msl_m':1800.}}}
        return {'wind_v_3dw':1.,'wind_u_3dw':2.,'diagnostic_vertical_wind':0.,'air_density':1.}
    monkeypatch.setitem(sys.modules,'estimate_climate',SimpleNamespace(estimate=estimate))
    c=ClimatePrediction.__new__(ClimatePrediction)
    c.cfg=TDOCConfig.from_yaml(ROOT/'configs/tdoc.yaml',profile='dec_tddt_10twin')
    c.point=(0.,0.,.2,5.);c.binding={'mission_origin':{'latitude_deg':40.,'longitude_deg':-105.,'altitude_msl_m':1800.},
        'effective_climate_epoch':'2026-10-28T16:00:00','forcing_file':'synthetic-test.csv','forcing_file_sha256':'test'}
    c.calculate()
    assert calls==[1799.8,1800.] and c.point==(0.,0.,.2,5.)
    assert c.value['navigation_altitude_modified'] is False
    assert 'common datum unqualified' in c.value['weather_query_policy']


def test_offline_phase_prior_warms_once_then_live_feedback_takes_over(prototype):
    prototype.learned_prior={'knowledge_hash':'synthetic-interface-prior','phase_power_bias_W':{'landing_flare':1.5}}
    _,first=cycle(prototype,0)
    assert first['power_bias_W']==1.5
    prototype.next_feedback={'feedback_id':'synthetic-live','power_bias_W':.3}
    _,second=cycle(prototype,1)
    assert second['power_bias_W']==.3 and len(prototype.prior_receipts)==1
    assert prototype.prior_receipts[0]['consumer_transaction_id']=='synthetic-0'


def test_single_vehicle_bus_has_real_consumer_receipt(prototype):
    _,packet=cycle(prototype,0)
    assert packet['twins']['DT6']['outputs']['vehicle_bus_power_W']==pytest.approx(12.)
    receipt=next(r for r in packet['coupling_receipts'] if r['edge_id']=='R12')
    assert receipt['consumed'] and receipt['source_ports']==['terminal_voltage_V','terminal_current_A']
    assert receipt['consumer_transaction_id']=='synthetic-0' and receipt['shared_lineage'] is True
    assert packet['twins']['DT6']['outputs']['auxiliary_power_W'] is None


def test_dem_mask_is_consumed_even_when_rejecting_field_query(prototype):
    _,packet=cycle(prototype,0)
    receipt=next(r for r in packet['coupling_receipts'] if r['edge_id']=='R02')
    assert receipt['consumed'] and packet['twins']['DT4']['outputs']['query_covered'] is False
    assert next(r for r in packet['coupling_receipts'] if r['edge_id']=='R34')['consumed'] is False


def test_topology_versions_follow_consumption_gates():
    from layer3.realtime import RelationState
    state=RelationState();edges=[{'edge_id':'R12','consumed':True}]
    assert state.observe(0.,edges)['topology_version']==1
    assert state.observe(.1,edges)['changed'] is False
    edges[0]['consumed']=False
    changed=state.observe(.6,edges)
    assert changed['topology_version']==2 and changed['event']['deactivated']==['R12']
    assert changed['meso_updated'] and changed['consumed_cycle_counts']=={'R12':2}


def test_truth_scope_cannot_be_enabled_for_online():
    from layer3.realtime import atomic_snapshot
    nav={'time_s':0.,'truth_used':True,'model_alignment':{'simulation_only':True}}
    args=dict(phase='test',reference={},transaction_id='test',origin={})
    with pytest.raises(ValueError):atomic_snapshot(nav,{'time_s':0.},{},**args)
    snapshot=atomic_snapshot(nav,{'time_s':0.},{},execution_scope='OFFLINE_MODEL',**args)
    assert snapshot['navigation_authority']=='MESA_MODEL_ALIGNED_OFFLINE'


def test_health_contract_retains_unknown_calibration_and_records_actual_sample(prototype):
    _,first=cycle(prototype,0)
    _,second=cycle(prototype,1)
    evidence=second['twins']['DT9']['outputs']
    assert evidence['measurement_Pa']==90000.
    assert evidence['health_status']=='unknown' and not evidence['calibration_available']
    assert evidence['pressure_value_changed'] is False
    assert evidence['host_processing_latency_s'] is None  # no host timestamp in synthetic input
    assert evidence['independent_pressure_sample_count'] is None
    assert evidence['unique_bundle_count']==2


def test_all_four_source_feet_are_queried_without_applying_contact_force(prototype):
    _,packet=cycle(prototype,0)
    landing=packet['twins']['DT10']['outputs']
    gaps=[landing[p+'gap'] for p in ('','p2_','p3_','p4_')]
    assert all(isinstance(g,(int,float)) for g in gaps)
    assert landing['minimum_foot_gap_m']==min(gaps)
    assert 0<=landing['sampled_support_count']<=4
    assert packet['twins']['DT10']['status']=='Conditional'
    assert 'no plant forces' in packet['twins']['DT10']['notes']



def test_live_ffd_replaces_background_in_actual_wing_fmi_adapter(monkeypatch,prototype):
    """Synthetic adapter data prove a real callback and prevent wind summation."""
    import tddt_tdoc.ffd_live as module
    class ControlledLive:
        def __init__(self,*args,**kwargs):self.identity={'binary_sha256':'synthetic-worker'}
        def sample(self,nav,climate,geometry,phase,tx):
            return {'runtime_production':True,'wind_neu_m_s':[-1.,2.,3.],'query_covered':True,'fresh':True,'new_field_snapshot':True,'source_timestamp_s':nav['time_s'],'field_sha256':'synthetic-field','boundary_job':{'climate':climate}}
        def close(self):pass
    monkeypatch.setattr(module,'LiveFFD',ControlledLive);prototype.assets['live_spec']='synthetic-interface-only'
    original_step=prototype._step
    def domain_step(tid,*args,**kwargs):
        if tid=='DT7':return {'coverage_flag':1,'height_available':1,'terrain_height_m':1800.,'slope_rad':0.}
        return original_step(tid,*args,**kwargs)
    monkeypatch.setattr(prototype,'_step',domain_step)
    calls=[]
    class Wing:
        def evaluate_operation(self,operation,**kwargs):calls.append((operation,kwargs));return {'airspeed':4.,'drag':.1,'predicted_power':10.}
    step=prototype.step
    def coupled(nav,wing,climate,obs,phase,tx):
        wing['physical_model_inputs']={'wind_n':100.,'wind_e':100.,'wind_d':100.}
        return step(nav,wing,{'wind_ned_m_s':[1.,1.,0.],'pressure_Pa':90000.,'air_density_kg_m3':1.1,'time_s':nav['time_s'],'forcing_sha256':'synthetic-forcing'},obs,phase,tx,wing_fmu=Wing())
    monkeypatch.setattr(prototype,'step',coupled)
    _,packet=cycle(prototype,0)
    assert len(calls)==1 and calls[0][0]==27
    assert calls[0][1]['inputs']=={'wind_n':-1.,'wind_e':2.,'wind_d':-3.}
    receipt=next(r for r in packet['coupling_receipts'] if r['edge_id']=='R07')
    assert receipt['consumed'] and receipt['consumer_transaction_id']=='synthetic-0'


def test_phase_prior_receipt_is_deferred_when_live_feedback_owns_tick(prototype):
    prototype.learned_prior={'knowledge_hash':'controlled-prior','phase_power_bias_W':{'landing_flare':1.5}}
    prototype.next_feedback={'feedback_id':'controlled-live','power_bias_W':.3}
    _,first=cycle(prototype,0)
    assert first['power_bias_W']==.3
    assert not prototype.prior_receipts
    _,second=cycle(prototype,1)
    assert second['power_bias_W']==1.5
    assert prototype.prior_receipts[0]['consumer_transaction_id']=='synthetic-1'
    assert prototype.prior_receipts[0]['power_bias_W']==second['power_bias_W']
