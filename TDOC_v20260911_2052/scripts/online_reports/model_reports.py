"""Independent Offline reports: only source models/datasets and this training run."""
from collections import Counter
import gzip,html,json,math
from pathlib import Path
import numpy as np
import plotly.graph_objects as go
import plotly.io as pio
from plotly.offline import get_plotlyjs
from .data import digest
from .provenance import write_json,file_hash

PAGES={
 'MISSION_MANAGEMENT_DASHBOARD.html':'Independent Offline training dashboard',
 'MISSION_ROUTE_3D.html':'Complete route over DEM, full orthographic projections, takeoff and landing',
 'LANDING_ENERGY_TIME_REPORT.html':'Landing accuracy, energy and mission time',
 'LAYER2_TWINS_REPORT.html':'Layer 2: twin participation and provenance',
 'DOMAIN_TWINS_REPORT.html':'Specialist domain products and validity',
 'LAYER3_DYNAMIC_NETWORK_REPORT.html':'Layer 3: dynamic ten-twin knowledge network',
 'LAYER4_MULTI_OBJECTIVE_REPORT.html':'Layer 4: prediction and multi-objective assessment',
 'LAYER5_DECISION_REPORT.html':'Layer 5: decisions and consumed knowledge',
 'LAYER6_EXECUTION_REPORT.html':'Layer 6: execution evidence and authority',
 'LAYER7_SPECIALIST_FEEDBACK_REPORT.html':'Layer 7: specialist residuals and feedback',
 'OFFLINE_ONLINE_KNOWLEDGE_REPORT.html':'Offline knowledge and Online consumption',
 'NETWORK_EVOLUTION_REPORT.html':'Dynamic relations, gates and network versions',
 'DOMAIN_CONSISTENCY_REPORT.html':'Domain consistency and unresolved validity',
 'EVIDENCE_LINEAGE_REPORT.html':'Evidence lineage, consumption and dependence',
 'BATTERY_BUDGET_REPORT.html':'Energy budget and mission sufficiency',
 'LAYER4_OPTIMIZATION_2D.html':'Layer 4: predicted candidate paths',
 'LAYER4_OPTIMIZATION_3D.html':'Layer 4: prediction tubes in 3D',
 'LAYER4_OPTIMIZATION_TIMELINE.html':'Layer 4: candidate costs and feasibility',
 'DECISION_ACCURACY_EFFICIENCY_REPORT.html':'Navigation accuracy and computational cost',
 'VTOL_PHASE_DASHBOARD.html':'VTOL phases and completion evidence',
 'WIND_CAUSALITY_REPORT.html':'Wind context and limits of causal inference',
 'SARG_CRP_TREEMAP.html':'SARG and CRP scenario context',
 'LAYER7_FEEDBACK_REPORT.html':'Layer 7: feedback and later consumption',
}

from .mission_views import PAGES as VIEW_PAGES, DOMAIN_PAGES
PAGES.update(VIEW_PAGES)
PAGES.update({name:title for name,(_,title,_) in DOMAIN_PAGES.items()})
from .insights import PAGES as INSIGHT_PAGES
PAGES.update(INSIGHT_PAGES)
from .twin_activity import PAGES as ACTIVITY_PAGES,build as build_activity
PAGES.update(ACTIVITY_PAGES)


def qualify_model(rows,result):
    valid=True;effects=True;learning=True;produced={};consumed=[];domains=set();routed=Counter();phases=Counter()
    for i,r in enumerate(rows):
        s=r['L3'];p=s['specialists'];n=r['L2']['navigation'];f=r['L7'];receipt=r['L6']['model_receipt']
        valid &= digest({k:v for k,v in s.items() if k!='snapshot_hash'})==s['snapshot_hash']==r['L4']['snapshot_hash']==r['L5']['snapshot_hash']
        valid &= digest({k:v for k,v in p.items() if k!='snapshot_hash'})==p['snapshot_hash']
        valid &= r['L4']['dec_assessment']==r['L5']['dec_assessment_consumed']
        valid &= s.get('execution_scope')=='OFFLINE_MODEL' and n['model_alignment'].get('simulation_only') is True
        valid &= not n.get('GNSS_used') and n.get('source_wire_sha256') is None and not r['L6'].get('intake')
        effects &= receipt['receipt_hash']==digest({k:v for k,v in receipt.items() if k!='receipt_hash'}) and receipt['source_transaction_id']==r['transaction_id'] and receipt['operation']==7
        valid &= digest({k:v for k,v in f.items() if k!='route_hash'})==f.get('route_hash')
        effects &= f.get('execution_receipt_hash')==receipt['receipt_hash'] and r['L6']['current_proposal_executed'] is True
        domains.update(s['registered_twin_ids']);phases[r['phase']]+=1
        for e in s['prototype_relations']:
            if e['consumed']:routed[e['edge_id']]+=1
        sf=f.get('specialists') or {};update=sf.get('update')
        if update:
            produced[update['feedback_id']]=i
            learning &= digest({k:v for k,v in update.items() if k!='feedback_id'})==update['feedback_id']
    for receipt in result.get('DEC_TDDT',{}).get('specialist_feedback_consumed',[]):
        dest=next((i for i,r in enumerate(rows) if r['transaction_id']==receipt['consumer_transaction_id']),None)
        learning &= dest==produced.get(receipt['feedback_id'],-2)+1;consumed.append(receipt['feedback_id'])
    learned=result['learned_knowledge'];manifest=result['source_manifest']
    checks={'independent_inputs':result.get('independent_offline') is True and result.get('online_inputs_used') is False and result.get('native_session_id') is None,
        'source_inputs_unchanged':all(Path(p).is_file() and file_hash(Path(p))==v for p,v in manifest.items()),
        'whole_model_scenario_complete':result.get('status')=='PASS' and result.get('full_mission_training') is True and len(rows)==result.get('cycles') and result.get('model_contact_complete') is True,
        'required_model_phases':all(phases.get(p) for p in ('vertical_takeoff','cruise_vtol','vertical_landing','landing_flare','contact_settle')),
        'snapshot_and_scope_integrity':bool(valid),'decision_to_FMI_receipt':bool(effects),'ten_registered_domains':len(domains)==10,
        'energy_and_terrain_real_consumers':all(routed[e]>0 for e in ('R02','R12','R34')),
        'later_cycle_learning':bool(learning and len(consumed)>1 and len(consumed)==len(set(consumed))),
        'learned_knowledge_identity':digest({k:v for k,v in learned.items() if k!='knowledge_hash'})==learned['knowledge_hash']}
    return {'schema':'DEC-independent-model-qualification-v1','status':'PASS' if all(checks.values()) else 'FAIL','checks':checks,'required_checks':list(checks),
        'accepted_feedbacks':len(produced),'consumed_feedbacks':len(consumed),'actual_goal_error_m_independent':None,
        'model_goal_error_m':result.get('model_goal_error_m'),'execution_kind':'INDEPENDENT_MODEL_SIMULATION','scope':'model scenario training; no sensor-navigation or physical contact certification'}


def generate(source,out,rows,result,config):
    from .layer3_report import build_network_report
    out=Path(out);out.mkdir(parents=True,exist_ok=True);assets=out/'assets';assets.mkdir(exist_ok=True)
    (assets/'plotly.min.js').write_text(get_plotlyjs())
    q=qualify_model(rows,result);write_json(out/'OFFLINE_QUALIFICATION.json',q)
    summary={'mode':'OFFLINE_SE','execution_kind':'INDEPENDENT_MODEL_SIMULATION','qualification':q,'mission_status':result['status'],
        'run_id':result['run_id'],'model_id':result['model_id'],'cycle_count':len(rows),'cycles_completed':len(rows),'source_directory':str(source),
        'model_goal_error_m':result.get('model_goal_error_m'),'flight_duration_s':rows[-1]['L3']['time_s'],'actual_goal_error_m':None,'native_session_id':None,
        'route_distance_m':result['route_distance_m'],'offline_training':result['learned_knowledge'],'phase_counts':result['phase_counts'],'report_pages':PAGES,
        'limitations':result['limitations'],'computation':result['computation'],'mission_complete':q['status']=='PASS'}
    def page(path,title,figures,summary,extra='',**kw):
        links=' · '.join('<a href="'+n+'">'+html.escape(t)+'</a>' for n,t in summary['report_pages'].items())
        plots=''.join(pio.to_html(f,full_html=False,include_plotlyjs=False,auto_play=False) for f in figures)
        Path(path).write_text('<!doctype html><html lang="en" dir="ltr"><meta charset="utf-8"><title>'+html.escape(title)+'</title><style>body{font:15px/1.9 Tahoma;margin:24px;background:#101923;color:#e2ebf5}a{color:#7acbff}nav,section{padding:14px;background:#1d2a39;margin:12px 0}table{border-collapse:collapse}td,th{border:1px solid #41516a;padding:8px}pre{direction:ltr;white-space:pre-wrap;word-break:break-word}</style><script src="assets/plotly.min.js"></script><h1>'+html.escape(title)+'</h1><nav>'+links+'</nav><p>Independent ten-twin model training — scenario qualification: '+q['status']+'</p><p>This training uses source models and cached environmental data, independently of Online guidance. Trajectory and power are model outputs. Offline MESA state alignment is a simulation mechanism and does not validate navigation accuracy.</p><p dir="ltr">'+result['run_id']+' | model '+result['model_id']+'</p>'+extra+plots+'</html>')
    def info(obj):return '<pre>'+html.escape(json.dumps(obj,ensure_ascii=False,indent=2))+'</pre>'
    def lines(series,title,unit=''):
        fig=go.Figure()
        for name,values in series.items():fig.add_trace(go.Scatter(x=times,y=values,name=name,connectgaps=False))
        fig.update_layout(title=title,xaxis_title='Model scenario time [s]',yaxis_title=unit,template='plotly_dark');return fig
    times=[r['L3']['time_s'] for r in rows];states=Counter(r['phase'] for r in rows)
    with gzip.open(out/'RAW_CYCLE_RECORDS.jsonl.gz','wt') as stream:
        for r in rows:stream.write(json.dumps(r,separators=(',',':'))+'\n')
    route=go.Figure();route.add_trace(go.Scatter3d(x=[r['L2']['navigation']['position_ned_m'][1] for r in rows],y=[r['L2']['navigation']['position_ned_m'][0] for r in rows],z=[-r['L2']['navigation']['position_ned_m'][2] for r in rows],mode='lines',name='WingMPET op07 — model'))
    route.update_layout(template='plotly_dark',scene={'xaxis_title':'East [m]','yaxis_title':'North [m]','zaxis_title':'Height above model support [m]'},title='route training independent model')
    energy=lines({'electrical_terminal_model_W':[r['L3']['specialists']['twins'].get('DT5',{}).get('outputs',{}).get('power_observed_W') for r in rows],
        'shaft_model_W':[r['L3']['specialists']['twins'].get('DT6',{}).get('outputs',{}).get('shaft_power_model_W') for r in rows]},'boundary electrical and shaft — model, without sum two boundary','W')
    feedback=lines({'power_bias_W':[r['L3']['specialists']['power_bias_W'] for r in rows]},'feedback specialist consumed','W')
    domains={}
    import csv
    from .domain_pages import UNITS
    registry=json.loads((Path(__file__).resolve().parents[2]/'configs/dec_registry.json').read_text())
    write_json(out/'TEN_TWIN_MODEL_REGISTRY.json',registry)
    with (out/'TWIN_OUTPUTS.csv').open('w',newline='') as stream:
        fields=['transaction_id','time_s','age_s','clock_id','twin_id','status','source_kind','packet_hash','field','value','unit','frame','sample_ids','U','Q','V','R']
        writer=csv.DictWriter(stream,fieldnames=fields);writer.writeheader()
        frames={'DT1':'LOCAL_NED','DT2':'FMI_MODEL_CONTRACT','DT3':'LOCAL_NED_WEATHER','DT4':'LOCAL_NEU','DT5':'SCALAR_TERMINAL_BUS','DT6':'SCALAR_SHAFT','DT7':'MAP_ENU_DATUM_UNQUALIFIED','DT8':'SCALAR_AIR_MODEL','DT9':'SCALAR_PRESSURE_MODEL','DT10':'LOCAL_ENU_SUPPORT_HYPOTHESIS'}
        for r in rows:
            s=r['L3'];packets={'DT1':s['twins']['MESA_NAV'],'DT2':s['twins']['WingMPET'],'DT3':s['twins']['MicroMetTwin'],**s['specialists']['twins']}
            for tid,p in packets.items():
                domains.setdefault(tid,Counter())[p.get('status','Active')]+=1
                outputs=p.get('outputs')
                if outputs is None:outputs={k:v for k,v in p.items() if k in ('position_ned_m','velocity_ned_m_s','q_wxyz','wind_ned_m_s','air_density_kg_m3','pressure_Pa','physical_outputs','terrain_context')}
                for field,value in outputs.items():
                    source_packet=s['specialists']['twins'].get('DT5') if tid=='DT6' and field=='vehicle_bus_power_W' else p
                    source_packet=source_packet or p
                    writer.writerow({'transaction_id':r['transaction_id'],'time_s':p['time_s'],'age_s':s['time_s']-p['time_s'],'clock_id':p.get('clock_id',result['run_id']),'twin_id':tid,
                        'status':p.get('status','Active'),'source_kind':source_packet.get('source_kind','MODEL'),'packet_hash':digest(p),'field':field,'value':json.dumps(value),
                        'unit':UNITS.get(field,{'pressure_Pa':'Pa','vehicle_bus_power_W':'W','terminal_voltage_V':'V','terminal_current_A':'A'}.get(field)),
                        'frame':frames[tid],'sample_ids':json.dumps(source_packet.get('sample_ids',[])),'U':p.get('U'),'Q':p.get('Q'),'V':p.get('V'),'R':p.get('R')})
    domain_figs=[]
    for tid,fields in {'DT4':['div_rms'],'DT5':['power_observed_W'],'DT6':['shaft_power_model_W','vehicle_bus_power_W'],'DT7':['terrain_height_m'],'DT8':['airspeed_reported_m_s'],'DT9':['age'],'DT10':['gap','normal_force']}.items():
        series={tid+'.'+f:[r['L3']['specialists']['twins'].get(tid,{}).get('outputs',{}).get(f) for r in rows] for f in fields}
        domain_figs.append(lines(series,tid+' — unit and frame in TWIN_OUTPUTS.csv'))
    write_json(out/'LAYER_PARTICIPATION.json',{'mode':'OFFLINE_SE','execution_kind':'INDEPENDENT_MODEL_SIMULATION','twin_count':10,'states':domains,
        'layers':{'2':'source models','3':'typed shared snapshot and gated consumers','4':'reduced prediction and domain assessment','5':'selected model velocity reference','6':'FMI op07 model propagation','7':'phase energy prior updated and consumed later'},
        'scope':'independent scenario; no hardware navigation or flight certification'})
    summary['DEC_TDDT']={'twin_states':domains};write_json(out/'DEC_TDDT_PARTICIPATION.json',summary['DEC_TDDT'])
    candidate_plot=go.Figure()
    middle=rows[len(rows)//2]
    candidate_plot.add_trace(go.Scatter(x=[c['acceleration_ne_m_s2'][0] for c in middle['L4']['candidates']],y=[c['acceleration_ne_m_s2'][1] for c in middle['L4']['candidates']],
        mode='markers',marker={'color':[c['cost'] for c in middle['L4']['candidates']],'colorscale':'Viridis','showscale':True},text=[c['candidate_id'] for c in middle['L4']['candidates']]))
    candidate_plot.update_layout(title='candidates actual a cycle middle — cost tracking',xaxis_title='North acceleration [m/s²]',yaxis_title='East acceleration [m/s²]',template='plotly_dark')
    tubes=go.Figure()
    for r in rows[::max(1,len(rows)//50)]:
        pred=r['L5']['prediction']['prediction_tube'];tubes.add_trace(go.Scatter3d(x=[v['state'][1] for v in pred],y=[v['state'][0] for v in pred],z=[-v['state'][2] for v in pred],mode='lines',name=r['transaction_id'],showlegend=False))
    tubes.update_layout(title='tubes prediction selected — Model trajectory, not a measured flight',template='plotly_dark',scene={'xaxis_title':'East [m]','yaxis_title':'North [m]','zaxis_title':'Height [m]'})
    for name,title in PAGES.items():
        if name in ('LAYER3_DYNAMIC_NETWORK_REPORT.html','NETWORK_EVOLUTION_REPORT.html','DOMAIN_CONSISTENCY_REPORT.html','EVIDENCE_LINEAGE_REPORT.html','BATTERY_BUDGET_REPORT.html'):continue
        data={'run_id':result['run_id'],'model_id':result['model_id']};figs=[]
        if name in ('MISSION_MANAGEMENT_DASHBOARD.html','MISSION_ROUTE_3D.html'):figs=[route];data.update({'qualification':q,'phases':states,'limitations':result['limitations']})
        elif name=='LAYER2_TWINS_REPORT.html':
            from .domain_pages import participation_figure
            data.update({'twin_states':domains,'outputs':'TWIN_OUTPUTS.csv'});figs=[participation_figure(domains)]
        elif name=='DOMAIN_TWINS_REPORT.html':data.update({'twin_states':domains,'outputs':'TWIN_OUTPUTS.csv'});figs=domain_figs
        elif name=='LANDING_ENERGY_TIME_REPORT.html':figs=[energy];data.update({'model_contact':result['model_contact_complete'],'scope':'plane support; no impulse validation'})
        elif name=='LAYER6_EXECUTION_REPORT.html':data.update({'scope':'OFFLINE_FMU_PROPAGATION','operation':7,'example':rows[-1]['L6']['model_receipt'],'evidence':'RAW_CYCLE_RECORDS.jsonl.gz'})
        elif name=='LAYER7_SPECIALIST_FEEDBACK_REPORT.html':figs=[feedback];data.update({'produced':q['accepted_feedbacks'],'consumed':q['consumed_feedbacks'],'scope':'phase power prior; no field calibration'})
        elif name=='OFFLINE_ONLINE_KNOWLEDGE_REPORT.html':data.update({'learned_knowledge':result['learned_knowledge'],'handoff':result.get('offline_handoff'),'source_manifest':result['source_manifest']})
        elif name=='LAYER4_OPTIMIZATION_2D.html':figs=[candidate_plot];data['source_transaction']=middle['transaction_id']
        elif name=='LAYER4_OPTIMIZATION_3D.html':figs=[tubes]
        elif name=='LAYER4_OPTIMIZATION_TIMELINE.html':figs=[lines({'selected_cost':[r['L5']['prediction']['cost'] for r in rows]},'cost selected tracking — scalar cost, without calibration multi-objective')]
        elif name=='DECISION_ACCURACY_EFFICIENCY_REPORT.html':figs=[lines({'cycle_wall_s':[r['cycle_wall_s'] for r in rows]},'cost cycle — without I/O recording','s')];data.update({'computation':result['computation'],'estimator_accuracy':None,'reason':'MESA is aligned to model state; alignment is not an independent accuracy test'})
        elif name=='VTOL_PHASE_DASHBOARD.html':data.update({'phases':states,'model_goal_error_m':result['model_goal_error_m'],'contact_scope':'model support plane, not qualified impact'})
        elif name=='WIND_CAUSALITY_REPORT.html':figs=[lines({key:[r['L2']['climate']['wind_ned_m_s'][i] for r in rows] for i,key in enumerate(('North','East','Down'))},'wind MicroMet in scenario','m/s')];data['causal_effect']=None;data['reason']='same-command no-wind ablation NOT_RUN'
        elif name=='SARG_CRP_TREEMAP.html':data.update({'source_manifest':result['source_manifest'],'scenario':'source region origin-to-goal independent model scenario','CRP_classification':None,'SARG_used_as_next_state':False,'reason':'no per-cycle classifier implemented; scenario source identity only'})
        elif name=='LAYER7_FEEDBACK_REPORT.html':figs=[feedback];data.update({'accepted':q['accepted_feedbacks'],'consumed':q['consumed_feedbacks'],'causal_attribution':'UNKNOWN'})
        elif name=='LAYER4_MULTI_OBJECTIVE_REPORT.html':figs=[energy];data.update({'example':rows[-1]['L4']['dec_assessment'],'policy':'tracking reference plus diagnostic domain vector'})
        elif name=='LAYER5_DECISION_REPORT.html':data.update({'example':rows[-1]['L5'],'selected_velocity_reference_applied':True,'hardware_actuation':False})
        page(out/name,title,figs,summary,info(data)+'<p><a href="RAW_CYCLE_RECORDS.jsonl.gz">archive complete cycles model</a> · <a href="TWIN_OUTPUTS.csv">output ten twin</a></p>')
    build_network_report(out,rows,summary,page,PAGES['LAYER3_DYNAMIC_NETWORK_REPORT.html'])
    from .dynamic_domains import build
    build(out,rows,result,summary,config,page,lines)
    from .mission_views import build as build_views
    build_views(out,rows,result,summary,config,page,source)
    write_json(out/'DECISION_ACCURACY_EFFICIENCY.json',{'scope':'INDEPENDENT_MODEL_SIMULATION','computation':result['computation'],'model_goal_error_m':result['model_goal_error_m'],'estimator_accuracy':None,'physical_landing_accuracy':None,'reason':'MESA model alignment and plane support do not certify sensor navigation or physical contact'})
    with (out/'MISSION_TIMELINE.csv').open('w',newline='') as stream:
        fields=['transaction_id','model_time_s','phase','model_north_m','model_east_m','model_height_m','selected_candidate','topology_version','specialist_feedback_version']
        writer=csv.DictWriter(stream,fieldnames=fields);writer.writeheader()
        for r in rows:
            n,e,d=r['L2']['navigation']['position_ned_m']
            writer.writerow({'transaction_id':r['transaction_id'],'model_time_s':r['L3']['time_s'],'phase':r['phase'],'model_north_m':n,'model_east_m':e,'model_height_m':-d,
                'selected_candidate':r['L5']['candidate_id'],'topology_version':r['L3']['version_state']['topology_version'],'specialist_feedback_version':r['L3']['specialists']['feedback_version']})
    build_activity(out,rows,result,summary)
    write_json(out/'MISSION_SUMMARY.json',summary)
    write_json(out/'REPORT_MANIFEST.json',{'scope':'INDEPENDENT_MODEL_SIMULATION','source':str(source),'source_cycles_sha256':file_hash(Path(source)/'cycles.jsonl'),
        'pages':PAGES,'mode':'OFFLINE_SE','model_id':result['model_id'],'online_inputs_used':False,'report_generator_sources':{p.name:file_hash(p) for p in Path(__file__).parent.glob('*.py')},'source_files':{p.name:{'path':str(p),'sha256':file_hash(p)} for p in (Path(source)/'cycles.jsonl',Path(source)/'MISSION_RESULT.json')},'files':[{'path':p.relative_to(out).as_posix(),'sha256':file_hash(p),'bytes':p.stat().st_size} for p in out.rglob('*') if p.is_file() and p.name!='REPORT_MANIFEST.json']})
    return summary
