"""Bounded candidate rollouts of the native closed-inner-loop WingMPET twin.

The high-fidelity FMU supplies physical state/capability alongside an identified
low-order AP inner-loop response. It is not the old raw-motor affine mapping.
Prediction times stay in the actual source clock; no delayed output is retimed.
"""
import math
import numpy as np


def specialist_assessment(snapshot):
    """Separate objectives with known boundaries; optional unknowns stay null."""
    source=snapshot.get('specialists')
    if not source:return None
    twins=source['twins'];energy=twins.get('DT5',{});power=(energy.get('outputs') or {}).get('power_observed_W')
    if power is not None and not 0<=snapshot['time_s']-energy.get('time_s',-1e9)<=1.:power=None
    consumed={tid:digest for tid,p in twins.items() if p.get('outputs') and (tid!='DT4' or p['outputs'].get('query_covered'))
        for digest in [source['snapshot_hash']]}
    return {'schema':'DEC-prototype-multiobjective-assessment-v1','source_snapshot_hash':source['snapshot_hash'],
        'consumed_twins':sorted(consumed),'electrical_terminal_power_W':power,
        'electrical_energy_hold_horizon_J':None if power is None else max(0.,power+source.get('power_bias_W',0.))*2.,
        'energy_mission':source.get('energy_mission'),
        'electrical_model_bias_W':source.get('power_bias_W',0.),
        'mechanical_shaft_power_model_W':(twins.get('DT6',{}).get('outputs') or {}).get('shaft_power_model_W'),
        'network_context':{'topology':snapshot.get('topology'),'consistency':snapshot.get('center_of_consistency'),'dynamics_terrain_reference':snapshot.get('twins',{}).get('WingMPET',{}).get('terrain_context')},
        'terrain':twins.get('DT7'),'environment_field':twins.get('DT4'),
        'flow_mechanical_evaluation':snapshot.get('twins',{}).get('WingMPET',{}).get('ffd_model_evaluation'),
        'landing':twins.get('DT10'),'observation_health':twins.get('DT9'),
        'airspeed_semantics':twins.get('DT8'),
        'accounting':'electrical terminal and model shaft powers are separate, never summed as one energy',
        'decision_policy':'baseline tracking/feasibility primary; specialist vector retained without uncalibrated scalar weights'}


def predict(snapshot):
    assessment=specialist_assessment(snapshot)
    nav=snapshot['twins']['MESA_NAV'];wing=snapshot['twins']['WingMPET']
    x=np.array(nav['position_ned_m']+nav['velocity_ned_m_s'],float)
    if snapshot['phase']=='contact_settle':
        evidence=snapshot['reference'].get('contact_evidence',{})
        qualified=(evidence.get('qualified') is True and -x[2]<.8
                   and 0<=snapshot['time_s']-evidence.get('qualified_time_s',-999)<=12.
                   and (evidence.get('source')=='MESA/barometer/IMU only' or (snapshot.get('execution_scope')=='OFFLINE_MODEL' and evidence.get('simulation_only') is True and evidence.get('source')=='OFFLINE_MODEL_PLANE_SUPPORT')))
        rows=[{'time_s':snapshot['time_s']+k*.1,
               'state':np.r_[x[:3],x[3:]*math.exp(-k*.1/.2)].tolist()} for k in range(21)]
        return {'schema':'Layer4-realtime-candidates-v1','snapshot_hash':snapshot['snapshot_hash'],
            'dec_assessment':assessment,
            'source_time_s':snapshot['time_s'],'actuation_authority':False,
            'candidates':[{'candidate_id':'CONTACT-SUPPORT','acceleration_ne_m_s2':[0.,0.],
                'climb_rate_up_m_s':0.,'prediction_tube':rows,'cost':0.,'feasible':bool(qualified),
                'model':'qualified ground contact support; no airborne zero-velocity observation',
                'source_snapshot_hash':snapshot['snapshot_hash'],'source_time_s':snapshot['time_s'],
                'physical_FMU_operation':wing['FMU_operation']}]}
    target=np.array(snapshot['reference']['position_ned_m'],float)
    vmax=float(snapshot['reference'].get('speed_m_s',3.))
    vref=.45*(target-x[:3]);speed=np.linalg.norm(vref[:2])
    if speed>vmax:vref[:2]*=vmax/speed
    flare=snapshot['phase']=='landing_flare'
    if flare:vref[:2]=x[3:5]
    vref[2]=np.clip(vref[2],-1.2,.25 if flare else .8)
    model=wing['reduced_inner_loop'];bias=np.array(model['disturbance_ned_m_s2'],float)
    # Identified Native attitude response is around one second. A fast outer
    # velocity loop fighting that lag produces alternating lean saturation.
    desired=.25*(vref[:2]-x[3:5])-bias[:2]
    previous=np.array(model.get('last_command_acceleration_ne_m_s2',[0.,0.]),float)
    if flare:desired[:]=0.
    limit=9.80665*math.tan(math.radians(snapshot['constraints']['max_lean_deg']))
    field=((assessment or {}).get('environment_field') or {}).get('outputs') or {}
    local_wind=None
    if field.get('query_covered') and field.get('fresh') is True and field.get('wind_neu_m_s') is not None:
        w=field['wind_neu_m_s'];local_wind=np.array([w[0],w[1],-w[2]],float)
    gradient=field.get('wind_gradient_ned_s_inv');G=None if gradient is None else np.asarray(gradient,float)
    angle=field.get('flow_heading_rad',0.);ca,sa=math.cos(angle),math.sin(angle);basis=np.array([[ca,sa,0],[-sa,ca,0],[0,0,-1.]])
    spacing=np.asarray(field.get('grid_spacing_m',[1.,1.,1.]),float)
    candidates=[];dt=.1;horizon=20
    neighbourhood=(0.,) if flare else (-.1,0.,.1)
    labels=[(i,j) for i in range(len(neighbourhood)) for j in range(len(neighbourhood))]
    accelerations=np.asarray([desired+np.array([dn,de]) for dn in neighbourhood for de in neighbourhood])
    norms=np.linalg.norm(accelerations,axis=1);limited=norms>limit
    accelerations[limited]*=(limit/norms[limited])[:,None]
    states=np.tile(x,(len(labels),1));responses=np.tile(wing.get('initial_acceleration_ne_m_s2',[0.,0.]),(len(labels),1))
    tau=float(model['inner_loop_tau_s']);gain=1.-math.exp(-dt/tau);costs=np.zeros(len(labels));tubes=[[{'time_s':snapshot['time_s'],'state':x.tolist()}] for _ in labels]
    # Batch independent candidates; preserve each candidate's recurrence and cost.
    for k in range(horizon):
        responses+=gain*(accelerations-responses)
        acc=np.column_stack((responses+bias[:2],1.5*(vref[2]-states[:,5])))
        states[:,:3]+=states[:,3:]*dt+.5*acc*dt*dt;states[:,3:]+=acc*dt
        desired_position=x[:3]+vref*(k+1)*dt
        costs+=(np.sum((states[:,3:]-vref)**2,axis=1)+.15*np.sum((states[:,:3]-desired_position)**2,axis=1)
                +.025*np.sum(accelerations*accelerations,axis=1)+.5*np.sum((accelerations-previous)**2,axis=1))
        for tube,state in zip(tubes,states):tube.append({'time_s':snapshot['time_s']+(k+1)*dt,'state':state.tolist()})
    for (i,j),a,z,cost,rows in zip(labels,accelerations,states,costs,tubes):
        safe=bool(np.all(np.isfinite(z)) and np.linalg.norm(a)<=limit+1e-8
                  and wing['maximum_total_thrust_N']/wing['mass_kg']>9.80665/math.cos(math.radians(18)))
        airspeeds=[]
        if local_wind is not None:
            states=np.asarray([row['state'] for row in rows],float);delta=states[:,:3]-x[:3]
            winds=np.broadcast_to(local_wind,(len(rows),3)).copy()
            if G is not None:
                within=np.all(np.abs(delta@basis.T)<=.5*spacing,axis=1)
                winds[within]+=delta[within]@G.T
            airspeeds=np.linalg.norm(states[:,3:]-winds,axis=1).tolist()
        environment={'WingMPET_FMI_evaluation_consumed':bool((assessment or {}).get('flow_mechanical_evaluation')),'consumed':local_wind is not None,'field_sha256':field.get('field_sha256'),'source_timestamp_s':field.get('source_timestamp_s'),'field_age_s':field.get('field_age_s'),'maximum_predicted_air_speed_m_s':max(airspeeds) if airspeeds else None,'limit_m_s':snapshot['constraints']['max_airspeed_m_s'],'feasible':None if not airspeeds else max(airspeeds)<=snapshot['constraints']['max_airspeed_m_s'],'approximation':'local source-field gradient within half a cell, otherwise held wind; 2-s model envelope, no added wind force or independent observation','relative_air_kinetic_proxy_m2_s2':sum(v*v for v in airspeeds)/len(airspeeds) if airspeeds else None}
        if airspeeds:safe=safe and environment['feasible']
        candidates.append({'environmental_constraint':environment,'candidate_id':f'RT-{i}-{j}','acceleration_ne_m_s2':a.tolist(),
            'climb_rate_up_m_s':float(-vref[2]),'prediction_tube':rows,'cost':float(cost),
            'feasible':safe,'model':'WingMPET/AP-inner-loop-reduced-v1',
            'source_snapshot_hash':snapshot['snapshot_hash'],'source_time_s':snapshot['time_s'],
            'physical_FMU_operation':wing['FMU_operation'],'scenarios':'bounded control neighbourhood',
            'prediction_error_state':'Layer7 sensor-domain feedback; not Native truth'})
    return {'schema':'Layer4-realtime-candidates-v1','snapshot_hash':snapshot['snapshot_hash'],
        'dec_assessment':assessment,
        'source_time_s':snapshot['time_s'],'candidates':candidates,'actuation_authority':False}
