"""Full recorded-sensor mission training, invoked by the existing TDOC workflow.

Recompute domain models and assessments; Layer6 is recorded evidence, never
execution of newly proposed replay commands. No simulator truth enters MESA.
"""
from collections import Counter,defaultdict
from copy import deepcopy
import hashlib,json,math,resource,time,uuid
from pathlib import Path
import numpy as np

from .dec_fmi import file_hash
from .model_compatibility import capture_model_dependencies,digest


def source_files(path):
    path=Path(path).resolve()
    values={n:path/n for n in ('MISSION_RESULT.json','cycles.jsonl','telemetry_wire.jsonl')}
    values['binding.json']=path.parent/'native_session/binding.json'
    return {name:{'path':str(p),'sha256':file_hash(p)} for name,p in values.items()}


def replay_inputs(source,first):
    """As-of sensor acquisition; calibration precedes first integration interval."""
    target=first['L2']['navigation']['source_wire_sha256'];all_imu=[];latest={};found=False
    keep={'VFR_HUD','SYS_STATUS','BATTERY_STATUS','SERVO_OUTPUT_RAW','HIGHRES_IMU','HEARTBEAT'}
    with (source/'telemetry_wire.jsonl').open() as stream:
        for line in stream:
            packet=json.loads(line)
            if packet.get('wire_hex') and hashlib.sha256(bytes.fromhex(packet['wire_hex'])).hexdigest()!=packet.get('wire_sha256'):
                raise ValueError('Corrupt recorded wire '+str(packet.get('type')))
            if packet['type'] in keep:latest[packet['type']]=packet
            if packet['type']=='HIGHRES_IMU':
                all_imu.append(packet)
                if packet['wire_sha256']==target:
                    count=int(first['L2']['navigation']['integrated_IMU_samples'])
                    boundary=len(all_imu)-count
                    if boundary<=0:raise ValueError('Recorded stationary calibration missing')
                    end=all_imu[boundary-1]['plant_time_s']
                    calibration=[p for p in all_imu[:boundary] if end-60.<=p['plant_time_s']<=end]
                    yield 'calibration',calibration
                    yield 'sample',(packet,all_imu[boundary:],deepcopy(latest))
                    found=True;break
        if not found:raise ValueError('First cycle source wire absent')
        pending=[]
        for line in stream:
            packet=json.loads(line)
            if packet.get('wire_hex') and hashlib.sha256(bytes.fromhex(packet['wire_hex'])).hexdigest()!=packet.get('wire_sha256'):
                raise ValueError('Corrupt recorded wire '+str(packet.get('type')))
            if packet['type'] in keep:latest[packet['type']]=packet
            if packet['type']=='HIGHRES_IMU':
                pending.append(packet)
                yield 'sample',(packet,pending,deepcopy(latest));pending=[]


def run_full_replay(orch,cfg,args,report_root):
    from .adapters.layer2 import Layer2Adapter
    from .dec_prototype import PrototypeTwins
    from .realtime import ClimatePrediction
    from twins_fmi.realtime import RealtimeTwins
    from layer3.realtime import atomic_snapshot,attach_specialists,RelationState
    from layer4.realtime import predict
    from layer5.realtime import decide
    from tddt_layer7.realtime import feedback,specialist_feedback,digest as feedback_digest
    from .storage import read_json_auto
    if args.offline_replay_source:source=Path(args.offline_replay_source).resolve()
    else:
        candidates=sorted((report_root/'online/runs').glob('*/evidence/native/MISSION_RESULT.json'),key=lambda p:p.stat().st_mtime,reverse=True)
        source=next((p.parent for p in candidates if json.loads(p.read_text()).get('status')=='PASS' and json.loads(p.read_text()).get('requested_hover_seconds') is None),None)
        if source is None:raise ValueError('A complete recorded route mission is required as training data')
    lineage=source_files(source);original=json.loads((source/'MISSION_RESULT.json').read_text())
    if original.get('status')!='PASS' or original.get('GNSS_used') is not False:raise ValueError('A complete recorded sensor-only mission is required')
    original_count=int(original['cycles'])
    limit=int(args.offline_max_cycles or original_count)
    if limit!=original_count:raise ValueError('Full DEC training requires all recorded mission cycles; no truncated run is admitted as complete')
    network_state=RelationState()
    run_id='offline-dec-'+uuid.uuid4().hex
    run=report_root/'validation_replay/runs'/run_id;out=run/'evidence';out.mkdir(parents=True,exist_ok=False)
    before=capture_model_dependencies(cfg);started=time.perf_counter();cpu=time.process_time();durations=[]
    layer2=Layer2Adapter(cfg);specialists=None;twins=None;pending={};next_feedback=None
    phase_bias=defaultdict(list);phase_counts=Counter();relations=Counter();accepted=consumed=0
    packet_counts=Counter();recomputed=Counter();training_error=None;recorded={}
    source_binding=json.loads((source.parent/'native_session/binding.json').read_text())
    origin=source_binding['mission_origin'];parameters={k:v['value'] for k,v in original['parameter_readbacks'].items()}
    climate=ClimatePrediction.__new__(ClimatePrediction);climate.cfg=cfg;climate.binding=source_binding
    l5=orch.adapters[5];l5._ensure();store=l5.engine.kstore;store.start_episode(run_id)
    iterator=(json.loads(line) for line in (source/'cycles.jsonl').open())
    first=next(iterator);inputs=replay_inputs(source,first);tag,calibration=next(inputs)
    assert tag=='calibration'
    climate.point=(0.,0.,0.,calibration[-1]['plant_time_s']);climate.calculate()
    twins=RealtimeTwins(layer2,origin,calibration,climate.value);twins.takeoff_requested=True
    specialists=PrototypeTwins(cfg,origin,'OFFLINE_REPLAY:'+original['native_session_id'])
    source_cycle=first;sample_buffer=[];count=0;last_climate=-math.inf
    print('[DEC Offline] Full recorded sensor mission:',source,'cycles=',original_count,flush=True)
    try:
        with (out/'cycles.jsonl').open('w') as log:
            for tag,(imu,chunk,aux) in inputs:
                sample_buffer.extend(chunk)
                if imu['wire_sha256']!=source_cycle['L2']['navigation']['source_wire_sha256']:continue
                tick=time.perf_counter();count+=1;tx=run_id+f'-c{count:06d}';phase=source_cycle['phase'];now=imu['plant_time_s']
                air=aux.get('VFR_HUD')
                measurements={'HIGHRES_IMU':imu,'ULTRASONIC_WIND':{'present':False},
                    'AIRSPEED':{'airspeed_m_s':air['data']['airspeed'] if air else None,'wire_sha256':air['wire_sha256'] if air else None}}
                measurements=specialists.ingress(measurements,aux,now)
                if next_feedback:consumed+=1
                nav=twins.step(measurements,sample_buffer,next_feedback);sample_buffer=[];next_feedback=None
                if now-last_climate>=.5:
                    climate.point=(*nav['position_ned_m'],now);climate.calculate();last_climate=now
                twins.climate=deepcopy(climate.value)
                wing=twins.wing_packet(nav,(aux.get('SERVO_OUTPUT_RAW') or {}).get('data') or {})
                specialist_output=specialists.step(nav,wing,climate.value,aux,phase,tx)
                snapshot=atomic_snapshot(nav,wing,climate.value,phase=phase,reference=deepcopy(source_cycle['L3']['reference']),
                    transaction_id=tx,origin=origin,feedback_hash=nav['feedback_consumed'])
                snapshot=attach_specialists(snapshot,specialist_output,network_state)
                for edge in snapshot['prototype_relations']:
                    if edge['consumed']:relations[edge['edge_id']]+=1;specialists.consumed[edge['edge_id']]=relations[edge['edge_id']]
                forecast=predict(snapshot);decision=decide(snapshot,forecast,parameters,heading_reference=math.radians(origin['heading_deg']))
                decision['execution_role']='RECOMPUTED_PROPOSAL_NOT_ACTUATED'
                twins.model['last_command_acceleration_ne_m_s2']=decision['prediction']['acceleration_ne_m_s2']
                pending[source_cycle['transaction_id']]=deepcopy(source_cycle['L5'])
                receipt=deepcopy(source_cycle['L6'].get('execution_receipt'))
                f=feedback(nav,receipt,pending,twins.model)
                sf=specialist_feedback(snapshot,forecast,decision,f,specialists.previous_energy)
                if sf.get('update'):
                    specialists.next_feedback=sf['update'];phase_bias[phase].append(sf['update']['power_bias_W'])
                if sf.get('energy_reference'):specialists.previous_energy=sf['energy_reference']
                f['specialists']=sf;f['execution_semantics']='residual against source recorded command/prediction; replay proposals are not executed'
                if f.get('ok'):
                    f['route_hash']=feedback_digest({k:v for k,v in f.items() if k!='route_hash'});accepted+=1;next_feedback=f
                for key in list(pending):
                    if now-pending[key]['source_time_s']>2.:pending.pop(key)
                s=snapshot['specialists'];phase_counts[phase]+=1
                packet_counts.update(k for k,v in s['twins'].items() if v.get('outputs'))
                recomputed.update(['DT1','DT2']);recomputed['DT3']+=int(now==last_climate)
                record={'transaction_id':tx,'phase':phase,'L2':{'navigation':nav,'wing':wing,'climate':deepcopy(climate.value)},
                    'L3':snapshot,'L4':forecast,'L5':decision,'L6':{'execution_kind':'RECORDED_SOURCE_EXECUTION_ONLY',
                        'intake':deepcopy(source_cycle['L6']['intake']),'execution_receipt':receipt,
                        'source_transaction_id':source_cycle['transaction_id'],'recorded_decision':source_cycle['L5'],
                        'current_proposal_executed':False},'L7':f,'external_validation_only':source_cycle['external_validation_only'],
                    'health':source_cycle['health'],'accepted_feedback':accepted,'consumed_feedback':consumed,
                    'cycle_wall_s':time.perf_counter()-tick,'learning_mode':'OFFLINE_SE',
                    'source_cycle':{'index':count,'run_id':original['run_id'],'transaction_id':source_cycle['transaction_id']}}
                log.write(json.dumps(record,separators=(',',':'),allow_nan=False)+'\n');durations.append(record['cycle_wall_s'])
                experience={'transaction_id':tx,'phase':phase,'source_record':record['source_cycle'],
                    'source_wire_sha256':nav['source_wire_sha256'],'snapshot_hash':snapshot['snapshot_hash'],
                    'domain_packets':s['twins'],'L4_objectives':forecast['dec_assessment'],
                    'L5_proposal_executed':False,'L7':f,'baseline_model':deepcopy(twins.model)}
                store.append(experience,kind='DEC_FULL_MISSION_REPLAY',cycle=count,
                    provenance={'source_kind':'RECORDED_SITL_SENSORS','source_manifest':lineage,'run_id':run_id})
                orch.knowledge.record({'transaction_id':tx,'status':'OFFLINE_REPLAY','provenance':{'learning_mode':'OFFLINE_SE'},
                    'layer2_packets':record['L2'],'layer3_result':{'snapshot':snapshot},'layer4_result':forecast,
                    'downstream_layers':{'5':{'status':'RECOMPUTED_PROPOSAL','output':{'result':decision}}}})
                if count%100==0:print(f'[DEC Offline {count}/{original_count}] {phase} energy feedback={specialists.feedback_version}',flush=True)
                try:source_cycle=next(iterator)
                except StopIteration:break
        if count!=original_count:raise ValueError('Recorded mission replay was not consumed completely')
        if before!=capture_model_dependencies(cfg):raise ValueError('Model changed during full offline training')
        if lineage!=source_files(source):raise ValueError('Training source changed during replay')
        if any(packet_counts[t]==0 for t in ('DT'+str(i) for i in range(4,11))):raise ValueError('A specialist never produced usable output')
        if specialists.feedback_version<2:raise ValueError('No specialist learning trajectory')
    except Exception as exc:
        training_error=repr(exc);raise
    finally:
        summary=specialists.summary() if specialists else {};summary['base_model_recomputed']=dict(recomputed)
        if specialists:specialists.close()
        layer2.close()
    learned={'schema':'DEC-offline-phase-energy-prior-v1','source_run_id':run_id,'source_manifest':lineage,
        'training_scope':'full recorded sensor mission; no control-authority certificate',
        'phase_power_bias_W':{p:float(np.median(v)) for p,v in phase_bias.items()},
        'phase_update_counts':{p:len(v) for p,v in phase_bias.items()},'baseline_model_final':twins.model,
        'new_control_authority':False}
    learned['knowledge_hash']=digest(learned)
    report={'schema':'DEC-full-mission-training-v1','run_id':run_id,'mode':'OFFLINE_SE','status':'PASS',
        'execution_kind':'RECORDED_SENSOR_REPLAY','native_session_id':original['native_session_id'],
        'model_id':before['model_id'],'source_run_id':original['run_id'],'source_manifest':lineage,
        'cycles':count,'expected_cycles':original_count,'full_mission_replay':True,'phase_counts':dict(phase_counts),
        'recorded_touchdown_confirmed':original['touchdown_confirmed'],'recorded_disarm_confirmed':original['disarm_confirmed'],
        'goal_lonlat':original['goal_lonlat'],'route_distance_m':original['route_distance_m'],
        'actual_goal_error_m':original['actual_goal_error_m'],'requested_hover_seconds':None,
        'parameter_readbacks':original['parameter_readbacks'],'calibration':twins.calibration,
        'GNSS_used':False,'truth_used':False,'accepted_feedback':accepted,'consumed_feedback':consumed,
        'DEC_TDDT':summary,'learned_knowledge':learned,'training_error':training_error,
        'computation':{'CPU_s':time.process_time()-cpu,'wall_s':time.perf_counter()-started,
            'peak_RSS_KiB':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
            **{f'cycle_p{p}_s':float(np.percentile(durations,p)) for p in (50,95,99)},
            'cycles_over_100ms':sum(v>.1 for v in durations),'ARM64_qualified':False}}
    (out/'MISSION_RESULT.json').write_text(json.dumps(report,indent=2));(out/'SOURCE_MANIFEST.json').write_text(json.dumps(lineage,indent=2))
    (out/'telemetry_wire.jsonl').symlink_to(source/'telemetry_wire.jsonl')
    (run/'evidence/preservation.json').write_text(json.dumps({'status':'PASS','checks':{'source_bytes_unchanged':True,'model_unchanged':True},'scope':'Offline stores intentionally updated; source mission and executable models immutable'},indent=2))
    q={'control_knowledge_valid':False,'full_mission_training_complete':True,'training_cycle_count':count,
        'training_kind':'RECORDED_SENSOR_REPLAY','phase_sample_counts':dict(phase_counts),
        'phase_control_coverage':{'all_required_control_phases':False,'missing_control_phases':['replay does not execute current proposals'],'coverage':{}},
        'safety_hold_cycles':0,'final_authorized_cycles':0,'closed_loop_effect_cycles':0}
    return {'status':'PASS','mission_complete':True,'training_kind':'RECORDED_SENSOR_REPLAY','report_run':str(run),
        'cycles_completed':count,'reference_cycle_count':original_count,'knowledge_quality':q,
        'training_knowledge':{'dec_full_mission_training':report,'dec_energy_phase_prior':learned},
        'climate_time_alignment':{'effective_climate_epoch':source_binding['effective_climate_epoch'],
            'forcing_start':min(p['start'] for p in source_binding['forcing']['point_coverage'].values()),
            'forcing_end':max(p['end'] for p in source_binding['forcing']['point_coverage'].values()),
            'basis':'source recorded mission binding; exact forcing identity preserved',
            'forcing_file_sha256':source_binding['forcing_file_sha256'],'forcing_file':source_binding['forcing_file']},
        'offline_validation':{'status':'PASS','full_mission_replay':True,'new_command_execution':False}}


def finalize_reports(cfg,mode,finalization):
    """Post-training read-only rendering; never finalizes or trains a model."""
    import sys
    sys.path.insert(0,str(cfg.package_root/'scripts'))
    from online_reports.generate import generate,publish_latest
    run=Path(mode['report_run']);out=run/'evidence';p=out/'MISSION_RESULT.json';m=json.loads(p.read_text())
    m['offline_handoff']={k:finalization.get('handoff',{}).get(k) for k in ('knowledge_id','knowledge_version','handoff_hash','architecture')}
    p.write_text(json.dumps(m,indent=2))
    result=generate(out,run/'mission',evidence=out,config=cfg)
    if result['qualification']['status']!='PASS':raise ValueError('Training report independent qualification failed: '+str(result['qualification']))
    from online_reports.catalog import export_dataset
    export_dataset(cfg,run,m,result)
    publish_latest(cfg.reports_root/('offline' if m.get('independent_offline') else 'validation_replay'),run,result)
    return result


def load_phase_prior(cfg,adapter=None):
    """Load learned values only through the existing verified immutable SETD."""
    from .adapters.layer5 import Layer5Adapter
    owned=adapter is None
    if owned:adapter=Layer5Adapter(cfg)
    from .knowledge_handoff import OfflineKnowledgeHandoff
    gate=OfflineKnowledgeHandoff(cfg.runtime_root,config=cfg).validate_online_start()
    if not gate.get("ok"):raise ValueError("Current profile-bound Offline prior required")
    try:
        loaded=adapter.load_setd()
        if not loaded.get('ok'):raise ValueError('SETD not loadable for DEC phase prior')
        if loaded['manifest']['package_id']!=gate['manifest']['setd']['package_id']:raise ValueError('SETD package differs from accepted Handoff')
        value=((loaded.get('knowledge') or {}).get('knowledge') or {}).get('dec_energy_phase_prior')
        if not value:raise ValueError('Full ten-twin mission replay training is required before Online')
        if digest({k:v for k,v in value.items() if k!='knowledge_hash'})!=value.get('knowledge_hash'):raise ValueError('Learned phase prior hash mismatch')
        return {**value,'setd_package_id':loaded['manifest']['package_id']}
    finally:
        if owned:adapter.close()
