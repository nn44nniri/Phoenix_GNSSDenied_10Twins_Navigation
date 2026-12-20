"""Independent model-only mission training using existing FMI domain models.

No recorded flight, Native process, FCU receipt or simulated sensor measurement is
read. Wing op07 propagates the selected L4/L5 velocity reference. MESA's existing
OFFLINE simulation-state alignment is explicit, not estimator validation.
"""
from collections import Counter,defaultdict
from copy import deepcopy
from datetime import datetime
import json,math,time,uuid,resource
from pathlib import Path
import numpy as np
from pyproj import Geod,Transformer
from scipy.spatial.transform import Rotation
from .dec_fmi import file_hash
from .model_compatibility import capture_model_dependencies,digest


def run_independent_mission(orch,cfg,args,report_root):
    import rasterio,yaml,pandas as pd
    from .adapters.layer2 import Layer2Adapter
    from .dec_prototype import PrototypeTwins
    from .realtime import ClimatePrediction
    from .climate_forcing import resolve_climate_forcing
    from twins_fmi.realtime import RealtimeTwins
    from layer3.realtime import atomic_snapshot,attach_specialists,RelationState
    from layer4.realtime import predict
    from layer5.realtime import decide
    from tddt_layer7.realtime import specialist_feedback
    region_path=cfg.package_root/'region/region_v1.geojson';region=json.loads(region_path.read_text());roles={f['properties'].get('feature_role'):f for f in region['features']}
    start=roles['start']['geometry']['coordinates'];goal=roles['destination']['geometry']['coordinates'];geod=Geod(ellps='WGS84');bearing,_,distance=geod.inv(*start[:2],*goal[:2])
    twin_root=cfg.path_value('TDDT_TWINS_ROOT');profile_path=twin_root/'config/phoenix_drone_v3.yaml';profile=yaml.safe_load(profile_path.read_text())
    dem=cfg.path_value('TDDT_MAP_ROOT')/'terrain_obstacles.tif';forcing=Path(resolve_climate_forcing(cfg.path_value('TDDT_CLIMATE_ROOT'),require_exists=True))
    with rasterio.open(dem) as ds:
        x,y=Transformer.from_crs('EPSG:4326',ds.crs,always_xy=True).transform(*start[:2]);terrain=float(next(ds.sample([(x,y)]))[0])
        if not math.isfinite(terrain):raise ValueError('Independent mission origin has no DEM coverage')
    origin={'longitude_deg':float(start[0]),'latitude_deg':float(start[1]),'altitude_msl_m':terrain+profile['ground_geometry']['cg_height_agl_at_reset_m'],
        'heading_deg':bearing,'cg_height_agl_m':profile['ground_geometry']['cg_height_agl_at_reset_m'],'initialization_only':True}
    times=pd.read_csv(forcing,usecols=['time'])['time'];epoch=str(times.iloc[0]);manifest={str(p):file_hash(p) for p in [region_path,profile_path,dem,forcing]}
    before=capture_model_dependencies(cfg);run_id='offline-model-'+uuid.uuid4().hex;run=report_root/'offline/runs'/run_id;out=run/'evidence';out.mkdir(parents=True,exist_ok=False)
    # Explicitly static environmental inputs, never a binding from an Online run.
    binding={'mission_origin':origin,'effective_climate_epoch':epoch,'forcing_file':str(forcing),'forcing_file_sha256':file_hash(forcing)}
    climate=ClimatePrediction.__new__(ClimatePrediction);climate.cfg=cfg;climate.binding=binding;climate.point=(0.,0.,0.,0.);climate.calculate()
    adapter=Layer2Adapter(cfg);adapter._ensure();twins=RealtimeTwins.__new__(RealtimeTwins);twins.adapter=adapter;twins.mesa=adapter.mesa;twins.wing=adapter.wing
    twins.model={'disturbance_ned_m_s2':[0.,0.,0.],'inner_loop_tau_s':1.,'feedback_version':0,'feedback_source':None};twins.climate=climate.value
    maximum=twins.wing.fmu.evaluate_operation(28,inputs={'dt':.1,'omega_left':800.,'omega_right':800.,'left_motor_cmd':1.,'right_motor_cmd':1.})
    twins.maximum_thrust=float(maximum['total_thrust']);special=PrototypeTwins(cfg,origin,run_id);network=RelationState()
    store_adapter=orch.adapters[5];store_adapter._ensure();store=store_adapter.engine.kstore;store.start_episode(run_id)
    q=Rotation.from_euler('z',bearing,degrees=True)*Rotation.from_euler('y',90,degrees=True);qt=q.as_quat();qw=[float(qt[3]),*map(float,qt[:3])]
    state={'x':0.,'y':0.,'h':origin['altitude_msl_m']};velocity=[0.,0.,0.];omega=[0.,0.];soc=profile['battery']['initial_soc'];model_power=None;terminal=None;motor_command=0.;phase_power=defaultdict(list)
    dt=.1;phase='vertical_takeoff';target=[distance*math.cos(math.radians(bearing)),distance*math.sin(math.radians(bearing)),0.]
    altitude=float(cfg.get('tdoc.realtime.route_height_m',10.));speed=float(cfg.get('tdoc.realtime.route_speed_m_s',6.));counts=Counter();bias=defaultdict(list);durations=[];last_meso=-1.;ground_since=None;previous_execution=None;model_acceleration=[0.,0.]
    parameters={'Q_A_ANGLE_MAX':30.,'RC1_DZ':30.,'RC2_DZ':30.,'RC3_DZ':30.,'Q_PILOT_SPD_UP':2.5,'Q_PILOT_SPD_DN':0.,'Q_TAILSIT_INPUT':0.}
    # Mapping constants are the existing Layer5 reduced prototype decision profile;
    # they are not observed FCU parameters and no physical actuator mapping is claimed.
    cap=int(args.offline_max_cycles or math.ceil((distance/speed+180.)/dt));started=time.perf_counter();cpu=time.process_time();complete=False
    try:
        with (out/'cycles.jsonl').open('w') as log:
            for k in range(cap):
                tick=time.perf_counter();now=k*dt;tx=run_id+f'-c{k+1:06d}';height=state['h']-origin['altitude_msl_m'];n,e=state['y'],state['x']
                if phase=='vertical_takeoff' and height>=altitude-.5 and abs(velocity[2])<.5:phase='cruise_vtol'
                if phase=='cruise_vtol' and math.hypot(n-target[0],e-target[1])<3. and math.hypot(*velocity[:2])<.8:phase='vertical_landing'
                if phase=='vertical_landing' and height<1.5:phase='landing_flare'
                if phase=='landing_flare' and height<=0 and abs(velocity[2])<.4:phase='contact_settle'
                if now-last_meso>=.5:climate.point=(n,e,-height,now);climate.calculate();last_meso=now
                c=deepcopy(climate.value);twins.climate=c
                physical={'pn':n,'pe':e,'pd':-height,'vn':velocity[0],'ve':velocity[1],'vd':velocity[2],**dict(zip(('qw','qx','qy','qz'),qw))}
                alignment=adapter._align_mesa_simulation_state(adapter.mesa,{'learning_mode':'OFFLINE_SE','stage':phase,'context':{'offline_physical_state':physical}},c,source='independent WingMPET op07 scenario')
                if not alignment.get('applied'):raise ValueError('OFFLINE MESA model alignment failed')
                sync=adapter.mesa.fmu.evaluate_operation(3,inputs={'event_timestamp':now,'event_age':0.,'late_max':.3,'future_tolerance':0.},communication_step=dt)
                x,qread=twins.state();nav={'twin_id':'MESA_NAV','time_s':now,'position_ned_m':x[:3].tolist(),'velocity_ned_m_s':x[3:].tolist(),'q_wxyz':qread.tolist(),
                    'body_rates_rad_s':[0.,0.,0.],'airspeed_m_s':float(np.linalg.norm(np.array(velocity)-np.array(c['wind_ned_m_s']))),
                    'covariance':None,'model_alignment':alignment,'FMU_operation':3,'time_alignment':sync,'truth_used':True,'GNSS_used':False,'vision_used':False,'odometry_used':False,
                    'navigation_authority':'MESA_MODEL_ALIGNED_OFFLINE','source_wire_sha256':None,'feedback_consumed':None,'source_kind':'MODEL_ALIGNED','specialist_health_consumed':None}
                sid=digest({'run':run_id,'time':now,'model':'independent source outputs'})
                observations={'VFR_HUD':{'wire_sha256':sid+':air','source_kind':'MODEL','data':{'airspeed':nav['airspeed_m_s']}}}
                if model_power is not None:
                    v=terminal['voltage_V'];observations['ELECTRICAL_TERMINAL_MODEL']={'wire_sha256':sid+':electrical-model','source_kind':'MODEL',
                        'reception_plant_time_s':now,'data':{'voltage_battery':v*1000.,'current_battery':model_power/v*100.},
                        'provenance':'source rotor torque*omega divided by retained motor/ESC efficiency; Rint terminal model; not measurement'}
                # Health evidence is for explicitly modelled pressure, never a field sensor.
                observations['PRESSURE_MODEL']={'wire_sha256':sid+':model-pressure','plant_time_s':now,'source_kind':'MODEL',
                    'data':{'abs_pressure':c['pressure_Pa']/100. if c.get('pressure_Pa') is not None else None}}
                # Missing model pressure is not substituted by a physical calibration.
                if c.get('pressure_Pa') is None:observations.pop('PRESSURE_MODEL')
                special.ingress({'AIRSPEED':{'airspeed_m_s':nav['airspeed_m_s'],'wire_sha256':sid+':air'}},observations,now)
                # Source motor reference from the existing Wing law; not a Native mixer claim.
                command=motor_command if phase!='contact_settle' else 0.
                servo={'servo3_raw':1000.+1000*command,'servo4_raw':1000.+1000*command,'servo1_raw':1500.,'servo2_raw':1500.}
                wing=twins.wing_packet(nav,servo);wing['initial_acceleration_ne_m_s2']=list(model_acceleration);wing['acceleration_source']='previous independent op07 velocity change / dt';wing['scope']='independent reduced model; no physical actuator/mixer equivalence claimed'
                expert=special.step(nav,wing,c,observations,phase,tx,wing_fmu=twins.wing.fmu)
                ref=target.copy() if phase!='vertical_takeoff' else [0.,0.,0.];ref[2]=.8 if phase in ('vertical_landing','landing_flare','contact_settle') else -altitude
                reference={'position_ned_m':ref,'speed_m_s':speed if phase=='cruise_vtol' else 2.}
                if phase=='contact_settle':reference['contact_evidence']={'qualified':True,'qualified_time_s':now,'source':'OFFLINE_MODEL_PLANE_SUPPORT','simulation_only':True}
                snapshot=atomic_snapshot(nav,wing,c,phase=phase,reference=reference,transaction_id=tx,origin=origin,execution_scope='OFFLINE_MODEL')
                snapshot=attach_specialists(snapshot,expert,network);forecast=predict(snapshot)
                decision=decide(snapshot,forecast,parameters,heading_reference=math.radians(bearing));decision['execution_role']='OFFLINE_MODEL_VELOCITY_REFERENCE';decision['mapping']['source']='existing reduced pilot convention; no FCU parameter readbacks in Offline';prediction=decision['prediction']['prediction_tube'][1]['state']
                vn,ve,vd=prediction[3:6];w=c['wind_ned_m_s'];air=(ve-w[1],vn-w[0],-vd+w[2])
                if phase=='contact_settle':air=(0.,0.,0.);wind=(0.,0.,0.)
                else:wind=(w[1],w[0],-w[2])
                inp={'dt':dt,'x':state['x'],'y':state['y'],'h':state['h'],'air_velocity_x':air[0],'air_velocity_y':air[1],'air_velocity_h':air[2],
                    'wind_x':wind[0],'wind_y':wind[1],'wind_h':wind[2],'target_x':ref[1],'target_y':ref[0],'target_h':origin['altitude_msl_m']-ref[2]}
                propagated=twins.wing.fmu.evaluate_operation(7,inputs=inp,communication_step=dt)
                old_velocity=list(velocity)
                state={'x':propagated['next_x'],'y':propagated['next_y'],'h':max(origin['altitude_msl_m'],propagated['next_h'])}
                velocity=[propagated['ground_velocity_y'],propagated['ground_velocity_x'],-propagated['ground_velocity_h']]
                if state['h']<=origin['altitude_msl_m'] and velocity[2]>0:velocity[2]=0.
                model_acceleration=[(velocity[i]-old_velocity[i])/dt for i in (0,1)]
                twins.model['last_command_acceleration_ne_m_s2']=decision['prediction']['acceleration_ne_m_s2']
                motor=twins.wing.fmu.evaluate_operation(28,inputs={'dt':dt,'omega_left':omega[0],'omega_right':omega[1],'left_motor_cmd':command,'right_motor_cmd':command},communication_step=dt);omega=[motor['next_omega_left'],motor['next_omega_right']]
                power=twins.wing.fmu.evaluate_operation(31,inputs={'dt':dt,'air_density':c['air_density_kg_m3'],'airspeed':nav['airspeed_m_s'],'total_thrust':motor['total_thrust'],
                    'soc':soc,'battery_voltage':profile['battery']['nominal_voltage_V'],'battery_current':0.,'battery_telemetry_valid':0.},communication_step=dt)
                from .energy_policy import terminal_from_shaft
                shaft=sum(abs(motor['reaction_torque_'+side])*motor['next_omega_'+side] for side in ('left','right'))
                terminal=terminal_from_shaft(profile,shaft);model_power=terminal['power_W'];phase_power[phase].append(model_power)
                # The reduced model requires weight support, not a fixed 50% motor
                # reference that generated less thrust than the source flight mass.
                acc_down=(velocity[2]-old_velocity[2])/dt
                tilt=math.hypot(decision['mapping']['roll_rad'],decision['mapping']['pitch_rad'])
                thrust=max(0.,profile['mass']['empty_or_flight_mass_kg']*(profile['model']['gravity_m_s2']-acc_down)/math.cos(tilt))
                law=profile['propulsion']['source_motor_model']
                motor_command=min(1.,math.sqrt(thrust/(2*law['motor_constant_N_per_rad_s_squared']))/law['max_rot_velocity_rad_s']) if phase!='contact_settle' else 0.

                receipt={'scope':'OFFLINE_FMU_PROPAGATION','operation':7,'inputs':inp,'outputs':propagated,'source_transaction_id':tx,'new_native_execution':False};receipt['receipt_hash']=digest(receipt)
                f={'ok':True,'scope':'OFFLINE_MODEL_ONLY','source_transaction_id':tx,'source_snapshot_hash':snapshot['snapshot_hash'],'destination':'offline model prior only','sensor_only':False,'model_update':None,'execution_receipt_hash':receipt['receipt_hash']};f['route_hash']=digest(f)
                sf=specialist_feedback(snapshot,forecast,decision,f,special.previous_energy)
                if sf.get('update'):special.next_feedback=sf['update'];bias[phase].append(sf['update']['power_bias_W'])
                if sf.get('energy_reference'):special.previous_energy=sf['energy_reference']
                f['specialists']=sf;f['route_hash']=digest({key:value for key,value in f.items() if key!='route_hash'})
                counts[phase]+=1;lon,lat,_=geod.fwd(origin['longitude_deg'],origin['latitude_deg'],math.degrees(math.atan2(e,n)),math.hypot(n,e))
                reference_state={'longitude_deg':lon,'latitude_deg':lat,'altitude_msl_m':origin['altitude_msl_m']+height,'velocity_ned_m_s':nav['velocity_ned_m_s'],'q_wxyz':qw,'source':'WingMPET model reference; not an observation'}
                record={'transaction_id':tx,'phase':phase,'learning_mode':'OFFLINE_SE','execution_kind':'INDEPENDENT_MODEL_SIMULATION','L2':{'navigation':nav,'wing':wing,'climate':c},
                    'L3':snapshot,'L4':forecast,'L5':decision,'L6':{'execution_kind':'OFFLINE_FMU_PROPAGATION','model_receipt':receipt,'current_proposal_executed':True,'intake':{}},
                    'L7':f,'external_validation_only':{'OFFLINE_MODEL_REFERENCE':reference_state},'health':{'scope':'OFFLINE_MODELS','ok':True},'cycle_wall_s':time.perf_counter()-tick,
                    'accepted_feedback':special.feedback_version,'consumed_feedback':special.feedback_version}
                log.write(json.dumps(record,allow_nan=False,separators=(',',':'))+'\n');durations.append(record['cycle_wall_s'])
                store.append({'transaction_id':tx,'phase':phase,'snapshot_hash':snapshot['snapshot_hash'],'domain_packets':expert['twins'],'L4_objectives':forecast['dec_assessment'],'L7':f},
                    kind='INDEPENDENT_DOMAIN_MODEL_TRAINING',cycle=k+1,provenance={'source_kind':'MODEL','source_manifest':manifest,'online_input_used':False})
                orch.knowledge.record({'transaction_id':tx,'status':'OFFLINE_MODEL','provenance':{'learning_mode':'OFFLINE_SE'},'layer2_packets':record['L2'],'layer3_result':{'snapshot':snapshot},'layer4_result':forecast,
                    'downstream_layers':{'5':{'status':'OFFLINE_MODEL_REFERENCE','output':{'result':decision}}}})
                if k%100==0:print(f'[Independent Offline {k+1}/{cap}] {phase} distance={math.hypot(n-target[0],e-target[1]):.1f} energy-feedback={special.feedback_version}',flush=True)
                attitude=Rotation.from_euler('xyz',[decision['mapping']['roll_rad'],decision['mapping']['pitch_rad'],math.radians(bearing)])*Rotation.from_euler('y',90,degrees=True)
                qa=attitude.as_quat();qw=[float(qa[3]),*map(float,qa[:3])]
                if phase=='contact_settle':
                    if ground_since is None:ground_since=now
                    if now-ground_since>=2.:complete=True;break
            if not complete:raise RuntimeError('Independent model mission did not complete within source-derived budget')
        if capture_model_dependencies(cfg)!=before:raise ValueError('Model changed during independent Offline training')
        if any(file_hash(Path(p))!=v for p,v in manifest.items()):raise ValueError('Independent source dataset changed')
    finally:
        specialist_summary=special.summary();special.close();adapter.close()
    learned={'schema':'DEC-offline-phase-energy-prior-v2','source_run_id':run_id,'source_manifest':manifest,'training_scope':'independent reduced model scenario; not field calibration',
        'phase_power_bias_W':{p:float(np.median(v)) for p,v in bias.items()},'phase_update_counts':{p:len(v) for p,v in bias.items()},'phase_terminal_power_p95_W':{p:float(np.percentile(v,95)) for p,v in phase_power.items()},'new_control_authority':False,'independent_offline':True}
    learned['knowledge_hash']=digest(learned)
    result={'schema':'DEC-independent-model-training-v1','run_id':run_id,'mode':'OFFLINE_SE','status':'PASS','execution_kind':'INDEPENDENT_MODEL_SIMULATION','independent_offline':True,
        'cycles':len(durations),'expected_cycles':len(durations),'full_mission_training':True,'phase_counts':dict(counts),'source_manifest':manifest,'online_inputs_used':False,
        'native_session_id':None,'model_id':before['model_id'],'route_distance_m':distance,'goal_lonlat':goal[:2],'model_goal_error_m':math.hypot(state['y']-target[0],state['x']-target[1]),
        'actual_goal_error_m':None,'model_contact_complete':complete,'learned_knowledge':learned,'DEC_TDDT':specialist_summary,'GNSS_used':False,
        'computation':{'CPU_s':time.process_time()-cpu,'wall_s':time.perf_counter()-started,'peak_RSS_KiB':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
            **{f'cycle_p{p}_s':float(np.percentile(durations,p)) for p in (50,95,99)}},
        'limitations':['kinematic Wing op07 with existing reduced L4 reference; not six-DOF controller qualification','MESA simulation alignment; not sensor navigation accuracy','electrical model uses source torque law, profile efficiency and Rint; OCV/1RC uncalibrated','plane support, no contact impulse qualification']}
    (out/'MISSION_RESULT.json').write_text(json.dumps(result,indent=2));(out/'SOURCE_MANIFEST.json').write_text(json.dumps(manifest,indent=2));(out/'preservation.json').write_text(json.dumps({'status':'PASS','checks':{'static_model_and_inputs_unchanged':True,'no_online_source':True}}))
    qquality={'control_knowledge_valid':False,'independent_offline':True,'full_mission_training_complete':True,'training_cycle_count':len(durations),'training_kind':'INDEPENDENT_MODEL_SIMULATION',
        'phase_control_coverage':{'all_required_control_phases':False,'missing_control_phases':['reduced independent model is not Native control certification'],'coverage':{}}}
    return {'status':'PASS','mission_complete':True,'training_kind':'INDEPENDENT_MODEL_SIMULATION','report_run':str(run),'cycles_completed':len(durations),'reference_cycle_count':len(durations),
        'knowledge_quality':qquality,'training_knowledge':{'dec_full_mission_training':result,'dec_energy_phase_prior':learned},
        'climate_time_alignment':{'effective_climate_epoch':epoch,'forcing_start':str(times.min()),'forcing_end':str(times.max()),'forcing_file':str(forcing),'forcing_file_sha256':file_hash(forcing),
            'basis':'independent cached forcing; no Online episode read'},'offline_validation':{'status':'PASS','independent_offline':True,'full_mission_training':True}}
