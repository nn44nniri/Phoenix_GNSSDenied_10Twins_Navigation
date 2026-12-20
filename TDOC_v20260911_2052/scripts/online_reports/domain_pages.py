"""One evidence projection for all layer/domain pages in Offline and Online."""
from collections import Counter,defaultdict
import csv,html,json,math
from pathlib import Path
import pandas as pd
import plotly.graph_objects as go
from .twin_schema import packets,NAMES,ALIASES
from .provenance import write_json

UNITS={'position_ned_m':'m','velocity_ned_m_s':'m/s','q_wxyz':'1','body_rates_rad_s':'rad/s',
 'wind_ned_m_s':'m/s','air_density_kg_m3':'kg/m3','power_observed_W':'W','energy_delivered_Wh':'Wh',
 'shaft_power_model_W':'W','terrain_height_m':'m','slope_rad':'rad','wind_neu_m_s':'m/s','div_rms':'1/s',
 'gap':'m','normal_force':'N','elastic_energy':'J','total_force_z':'N','airspeed_reported_m_s':'m/s',
 'vehicle_bus_power_W':'W','auxiliary_power_W':'W','terminal_voltage_V':'V','terminal_current_A':'A','pressure_Pa':'Pa',
 'tas_est_m_s':'m/s','age':'s','covered_s':'s','soc_est':'1','efficiency':'1'}
UNITS.update({'measurement_Pa':'Pa','source_timestamp_s':'s','receive_timestamp_s':'s','snapshot_timestamp_s':'s',
 'host_processing_latency_s':'s','receive_age':'s','minimum_foot_gap_m':'m','body_nose_up_inclination_deg':'deg',
 'residual':'Pa','normalized_residual':'1','evidence_count':'1','unique_bundle_count':'1','sampled_support_count':'1',
 'total_force_x':'N','total_force_y':'N','total_torque_x':'N m','total_torque_y':'N m','total_torque_z':'N m'})
for _foot in (2,3,4):
    for _field,_unit in [('gap','m'),('normal_force','N'),('elastic_energy','J')]:UNITS[f'p{_foot}_{_field}']=_unit


def participation_figure(states):
    ids=sorted(states,key=lambda name:int(name[2:]) if name.startswith('DT') else 999)
    f=go.Figure()
    for state in ('Active','Conditional','Cached','Shadow','Inactive','Unavailable'):
        f.add_trace(go.Bar(x=ids,y=[states[tid].get(state,0) for tid in ids],name=state))
    f.update_layout(template='plotly_dark',barmode='stack',height=530,title='Layer 2: recorded packet states for every participating twin',xaxis_title='Specialist twin',yaxis_title='Recorded cycles')
    return f


def render(out,rows,result,summary,page,lines,table):
    data=[];states=defaultdict(Counter);unique=defaultdict(set);transfers=Counter();objectives=[]
    source_index={};source_kind=summary.get('execution_kind');registry=json.loads((Path(__file__).resolve().parents[2]/'configs/dec_registry.json').read_text())
    origin_t=rows[0]['L3']['time_s'] if rows else 0.
    header=['cycle','transaction_id','phase','twin_id','model','state','time_s','age_s','field','unit','value','frame','clock_id','source_kind','quantity_kind','sample_ids','model_sha256','U','Q','V','R']
    with (out/'TWIN_OUTPUTS.csv').open('w',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=header);writer.writeheader()
        for i,r in enumerate(rows,1):
            s=r['L3'];special=s.get('specialists') or {};ps=packets(s);now=s['time_s']
            item={'cycle':i,'transaction_id':r['transaction_id'],'phase':r['phase'],'flight_elapsed_s':now-origin_t,
                'cycle_wall_s':r.get('cycle_wall_s'),'power_bias_W':special.get('power_bias_W'),
                'specialist_feedback_version':special.get('feedback_version')}
            for name,p in ps.items():
                tid=next((k for k,v in ALIASES.items() if v==name),name);state=p.get('status','Active')
                states[tid][state]+=1;value=p.get('outputs')
                if value is None:value={k:v for k,v in p.items() if k in ('position_ned_m','velocity_ned_m_s','q_wxyz','body_rates_rad_s','wind_ned_m_s','air_density_kg_m3','physical_outputs','rotor_model_outputs')}
                timestamp=p.get('time_s');age=None if timestamp is None else now-timestamp
                ids=p.get('sample_ids') or [p.get('source_wire_sha256') or (str(timestamp)+':'+p.get('forcing_sha256',''))]
                unique[tid].add(json.dumps(ids,sort_keys=True))
                for field,v in value.items():
                    bus=(special.get('twins') or {}).get('DT5',{}) if tid=='DT6' and field=='vehicle_bus_power_W' else None
                    source_ids=bus.get('sample_ids',[]) if bus else ids
                    source_kind=bus.get('source_kind') if bus else p.get('source_kind',p.get('source','MODEL'))
                    writer.writerow({'cycle':i,'transaction_id':r['transaction_id'],'phase':r['phase'],'twin_id':tid,
                        'model':p.get('model',name),'state':state,'time_s':timestamp,'age_s':age,'field':field,
                        'unit':UNITS.get(field),'value':json.dumps(v,ensure_ascii=False),'frame':p.get('frame') or {'DT1':'LOCAL_NED','DT2':'FMI_MODEL_PORT_CONTRACT','DT3':'LOCAL_NED' if field=='wind_ned_m_s' else 'SCALAR','DT4':'LOCAL_NEU','DT5':'SCALAR_TERMINAL_BUS','DT6':'SCALAR_SHAFT_POWER','DT7':'MAP_ENU_VERTICAL_DATUM_UNQUALIFIED','DT8':'SCALAR_AIRSPEED_SEMANTIC_UNRESOLVED','DT9':'SCALAR_PRESSURE_HEALTH','DT10':'LOCAL_ENU_LAUNCH_SUPPORT_HYPOTHESIS'}.get(tid),
                        'clock_id':p.get('clock_id',result.get('native_session_id')),
                        'source_kind':source_kind,
                        'quantity_kind':{'DT1':'ESTIMATED_STATE','DT2':'DYNAMICS_MODEL','DT3':'METEOROLOGICAL_MODEL','DT4':'CACHED_FIELD_QUERY','DT5':'SIMULATED_TERMINAL_OBSERVATION_DERIVED','DT6':'SHAFT_MODEL','DT7':'MAP_GEOMETRY','DT8':'AIR_OBSERVATION_SEMANTICS','DT9':'SENSOR_EVIDENCE','DT10':'CONTACT_HYPOTHESIS'}.get(tid),'sample_ids':json.dumps(source_ids),
                        'model_sha256':p.get('model_sha256'),'U':p.get('U'),'Q':p.get('Q'),'V':p.get('V'),'R':p.get('R')})
                    if isinstance(v,(int,float)) and not isinstance(v,bool) and math.isfinite(v):item[tid+'.'+field]=v
            a=r['L4'].get('dec_assessment') or {};f=(r['L7'].get('specialists') or {})
            item.update({'electrical_terminal_power_W':a.get('electrical_terminal_power_W'),
                'mechanical_shaft_power_model_W':a.get('mechanical_shaft_power_model_W'),
                'electrical_hold_horizon_J':a.get('electrical_energy_hold_horizon_J'),
                'electrical_model_residual_J':f.get('residual_J'),'L7_specialist_status':f.get('status'),
                'L4_consumed_twin_count':len(a.get('consumed_twins') or []),
                'L5_assessment_consumed':a==r['L5'].get('dec_assessment_consumed'),
                'L6_execution_kind':r['L6'].get('execution_kind','LIVE_SITL'),
                'L6_current_proposal_executed':r['L6'].get('current_proposal_executed',True)})
            data.append(item);objectives.append({'transaction_id':r['transaction_id'],'time_s':now,'objectives':a,
                'control_policy':(a.get('decision_policy') if a else None)})
            for edge in s.get('prototype_relations') or []:
                if edge.get('consumed'):transfers[edge['edge_id']]+=1
    frame=pd.DataFrame(data)
    if frame.empty:frame=pd.DataFrame(columns=['flight_elapsed_s'])
    frame.to_csv(out/'TEN_TWIN_LAYER_HISTORY.csv',index=False)
    pd.DataFrame([{'twin_id':tid,'states':json.dumps(counts),'packet_cycles':sum(counts.values()),
        'unique_source_id_groups':len(unique[tid])} for tid,counts in states.items()]).to_csv(out/'TEN_TWIN_PARTICIPATION.csv',index=False)
    write_json(out/'TEN_TWIN_MODEL_REGISTRY.json',registry)
    relation_registry=[{**entry,'consumed_cycle_count':transfers[entry['edge_id']],
        'run_status':'CONSUMED' if transfers[entry['edge_id']] else 'REGISTERED_NOT_CONSUMED'} for entry in registry['relations']]
    write_json(out/'TEN_TWIN_RELATION_REGISTRY.json',{'relations':relation_registry,'scope':'registry is not evidence of activation; cycle receipts determine consumption'})
    layer_info={'schema':'DEC-layer-participation-v2','mode':summary['mode'],'execution_kind':source_kind,
        'twin_count':len(states),'registered_ids':sorted(states),'states':states,'unique_source_groups':{k:len(v) for k,v in unique.items()},
        'consumed_relations':transfers,'layers':{'2':'domain packets; raw observations distinct from models',
        '3':'time/frame/units/transaction aligned snapshot and conditional relations',
        '4':'tracking prediction plus separate electrical/mechanical/environment/landing vector',
        '5':'baseline tracking decision plus specialist assessment receipt',
        '6':'recorded source execution; proposals not actuated' if summary['mode']=='OFFLINE_SE' else 'unique Native command gateway',
        '7':'qualified motion and electrical prediction feedback; no causal physical attribution'},
        'offline_training':summary.get('offline_training'),'model_id':summary.get('model_id')}
    write_json(out/'LAYER_PARTICIPATION.json',layer_info)
    with (out/'LAYER4_OBJECTIVE_VECTORS.jsonl').open('w') as stream:
        for item in objectives:stream.write(json.dumps(item,ensure_ascii=False,separators=(',',':'))+'\n')
    modelcards='<table><tr><th>twin</th><th>states / cycle</th><th>Unique provenance groups</th></tr>'
    for tid,counts in states.items():
        name=NAMES.get(ALIASES.get(tid,tid),tid)
        modelcards+='<tr><td>'+html.escape(name)+'</td><td>'+html.escape(json.dumps(counts))+'</td><td>'+str(len(unique[tid]))+'</td></tr>'
    modelcards+='</table><p>count cycle consumption with count evidence independent equal is not. cache and inputs shared a evidence independent new created do not.</p>'
    links='<p><a href="TWIN_OUTPUTS.csv">output all twins: time/unit/lineage/UQVR</a> · <a href="TEN_TWIN_PARTICIPATION.csv">participation and identifiers unique source</a> · <a href="TEN_TWIN_RELATION_REGISTRY.json">registry 34 relation and consumption actual</a> · <a href="LAYER_PARTICIPATION.json">knowledge layers 2 to 7</a></p>'
    page(out/'LAYER2_TWINS_REPORT.html',f'Layer 2 — {len(states)} twins',[participation_figure(states)],summary,modelcards+links)
    domain_fields={'DT4':['DT4.div_rms'],'DT5':['electrical_terminal_power_W','DT5.energy_delivered_Wh'],
        'DT6':['mechanical_shaft_power_model_W'],'DT7':['DT7.terrain_height_m','DT7.slope_rad'],
        'DT8':['DT8.airspeed_reported_m_s','DT8.tas_est_m_s'],'DT9':['DT9.age','DT9.freshness_valid','DT9.range_valid'],
        'DT10':['DT10.gap','DT10.normal_force','DT10.elastic_energy']}
    figures=[lines(frame,fields,NAMES.get(tid,tid)+' — unit each series in name and TWIN_OUTPUTS.csv') for tid,fields in domain_fields.items() if tid in states]
    page(out/'DOMAIN_TWINS_REPORT.html','products specialist and limits validity',figures,summary,modelcards+links+
        '<p>electrical terminal and power shaft model two boundary independent; sum are not. SoC/efficiency calibrated unknown; force contact hypothetical to plant application is not. plot empty or gap data Unavailable is.</p>')
    page(out/'LAYER4_MULTI_OBJECTIVE_REPORT.html','assessment multi-objective layer 4',[
        lines(frame,['electrical_terminal_power_W','mechanical_shaft_power_model_W'],'power electrical / shaft; two boundary separate',unit='W'),
        lines(frame,['electrical_hold_horizon_J'],'prediction hold energy in horizon current',unit='J'),
        lines(frame,['L4_consumed_twin_count'],'count packets specialist consumed in assessment')],summary,links+
        '<p><a href="LAYER4_OBJECTIVE_VECTORS.jsonl">vector objective each cycle and provenance</a>. vector diagnostic is; weight or optimization uncalibrated fabrication not performed is.</p>')
    page(out/'LAYER5_DECISION_REPORT.html','consumption knowledge in decision',[
        lines(frame,['L5_assessment_consumed'],'receipt equality assessment L4 and knowledge consumed L5')],summary,links+
        '<p>controller baseline reference command is. in replay, proposal new L5 to simulator sent not performed is. receipt assessment to meaning optimization energy is not.</p>')
    exec_info={'execution_kind':source_kind,'new_commands_executed':summary['mode']!='OFFLINE_SE',
        'native_session_id':summary.get('native_session_id'),'source_run_id':result.get('source_run_id'),
        'GNSS_navigation_used':result.get('GNSS_used'),'qualification':summary['qualification']['checks']}
    page(out/'LAYER6_EXECUTION_REPORT.html','evidence execution and boundary training/guidance',[table(exec_info,'layer 6')],summary,links)
    page(out/'LAYER7_SPECIALIST_FEEDBACK_REPORT.html','residual and feedback specialist',[
        lines(frame,['electrical_model_residual_J'],'error prediction hold in equal energy observed',unit='J'),
        lines(frame,['power_bias_W'],'bias model prediction power',unit='W'),
        lines(frame,['specialist_feedback_version'],'version after from consumption feedback specialist')],summary,links+
        '<p>SensorHealthTwin evidence specialist is; replacement analysis L7/L-EPAC is not. residual does not establish a physical cause or sensor fault on its own.</p>')
    info={'mode':summary['mode'],'learned_knowledge_or_consumption_receipt':summary.get('offline_training'),
        'accepted_handoff':result.get('offline_handoff'),'training_source':result.get('source_manifest'),
        'control_authority_from_training':False,'source_kind':source_kind}
    write_json(out/'OFFLINE_ONLINE_KNOWLEDGE.json',info)
    page(out/'OFFLINE_ONLINE_KNOWLEDGE_REPORT.html','training and transfer knowledge',[table(info,'product knowledge and receipt consumption')],summary,links+
        '<p>lineage knowledge with identifier training and receipt accepted transfer available traceability is; coverage a scenario, certificate all conditions control or calibration physical complete is not.</p>')
