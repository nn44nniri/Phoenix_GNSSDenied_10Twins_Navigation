"""Mode-aware gate evolution, evidence lineage and energy budget from saved rows."""
from collections import Counter,defaultdict
import csv,html,json,math
from pathlib import Path
import plotly.graph_objects as go
from .data import digest
from .provenance import write_json,file_hash

PAGES={'NETWORK_EVOLUTION_REPORT.html':'Dynamic relations, gates and network versions',
 'DOMAIN_CONSISTENCY_REPORT.html':'Domain consistency and unresolved validity',
 'EVIDENCE_LINEAGE_REPORT.html':'Evidence lineage, consumption and dependence',
 'BATTERY_BUDGET_REPORT.html':'Energy budget and mission sufficiency'}


def build(out,rows,result,summary,config,page,lines=None):
    import yaml
    out=Path(out);summary.setdefault('report_pages',{}).update(PAGES)
    times=[r['L3']['time_s']-rows[0]['L3']['time_s'] for r in rows];ids=sorted({e['edge_id'] for r in rows for e in r['L3'].get('prototype_relations',[])})
    counts=Counter();events=[];gates=[];lineage=defaultdict(set);statuses=defaultdict(Counter);contexts=[]
    with (out/'RELATION_CONSUMER_RECEIPTS.jsonl').open('w') as stream:
        for r in rows:
            s=r['L3'];edges={e['edge_id']:e for e in s.get('prototype_relations',[])}
            gates.append([int(edges.get(e,{}).get('consumed',False)) for e in ids])
            version=s.get('version_state') or {}
            if version.get('event'):events.append({'transaction_id':r['transaction_id'],'phase':r['phase'],**version['event']})
            for eid,e in edges.items():
                statuses[eid][e['status']]+=1
                if e['consumed']:counts[eid]+=1
                if e.get('receipt') and e['consumed']:
                    for sid in e['receipt'].get('sample_ids') or []:lineage[sid].update((e['source'],e['target']))
                if e.get('receipt'):stream.write(json.dumps({'transaction_id':r['transaction_id'],'edge':eid,'consumed':e['consumed'],'receipt':e['receipt']},separators=(',',':'))+'\n')
            for tid,p in s.get('specialists',{}).get('twins',{}).items():
                for sid in p.get('sample_ids') or []:lineage[sid].add(tid)
            contexts.append({'transaction_id':r['transaction_id'],'time_s':s['time_s'],'CoC':s.get('center_of_consistency'),
                'LCI':s.get('hidden_loop'),'maximum_age_s':s.get('center_of_consistency',{}).get('timing',{}).get('maximum_specialist_age_s'),
                'residual_J':(r['L7'].get('specialists') or {}).get('residual_J')})
    write_json(out/'NETWORK_EVOLUTION.json',{'registered':len(ids),'consumed_cycle_counts':counts,'states':statuses,'events':events,
        'gating':'Fast applicability; Meso counts every 0.5 source seconds; source/model/TEP updates require new handoff',
        'K_W_tau':'unknown; gate is not reliability or causal strength','ARM64':'NOT_RUN'})
    heat=go.Figure(go.Heatmap(z=list(map(list,zip(*gates))) if gates else [],x=times,y=ids,zmin=0,zmax=1,colorscale=[[0,'#24344b'],[1,'#39c9a3']],colorbar={'title':'Consumed gate a'}))
    heat.update_layout(title='34 relation recorded; gate consumption actual in each cycle',xaxis_title='time [s]',height=900,template='plotly_dark')
    versions=go.Figure(go.Scatter(x=times,y=[r['L3'].get('version_state',{}).get('topology_version') for r in rows],line_shape='hv',name='topology_version'))
    versions.update_layout(title='version topology after from change gate',template='plotly_dark',xaxis_title='time [s]')
    info=lambda x:'<pre>'+html.escape(json.dumps(x,ensure_ascii=False,indent=2))+'</pre>'
    page(out/'NETWORK_EVOLUTION_REPORT.html',PAGES['NETWORK_EVOLUTION_REPORT.html'],[heat,versions],summary,
        info({'registered':len(ids),'counts':counts,'transitions':events[:30]})+'<p>Registered, Conditional and Active separate are; Cached a status product is. gate zero, magnitude coupling zero  proof does not. all changes in NETWORK_EVOLUTION.json recording performed.</p>')
    write_json(out/'DOMAIN_CONSISTENCY.json',{'cycles':contexts,'scope':'conditional consistency; no calibrated C*, Jc, stability or LCI claim'})
    fig=go.Figure(go.Scatter(x=times,y=[c['maximum_age_s'] for c in contexts],name='maximum_specialist_age_s'));fig.update_layout(title='maximum age product specialist',template='plotly_dark',yaxis_title='s')
    page(out/'DOMAIN_CONSISTENCY_REPORT.html',PAGES['DOMAIN_CONSISTENCY_REPORT.html'],[fig],summary,info(contexts[-1] if contexts else {})+
        '<p>residual balance electrical with load auxiliary unknown calculation is not. shaft, bus and terminal boundaries differ. DEM geometry and simulator contact plane do not have a qualified common datum. pair graph alone evidence LCI or stability is not.</p>')
    shared=[{'sample_id':sid,'consumers':sorted(twins)} for sid,twins in lineage.items() if len(twins)>1]
    report={'unique_sample_ids':len(lineage),'shared_sample_ids':len(shared),'shared_examples':shared[:30],
        'R12':'same terminal V/I shared lineage; bus evaluated once, not once per rotor',
        'R02_R34':'same terrain dataset reused as reference/mask; no independent geometry evidence',
        'DT4_DT3':'cached field derived from weather forcing; correlated environmental products',
        'R05_DT8_DT1':'same airspeed observation when online; not two independent observations',
        'confidence_gain':None,'U_Q_V_R':'unknown remains null'}
    write_json(out/'EVIDENCE_LINEAGE.json',report)
    page(out/'EVIDENCE_LINEAGE_REPORT.html',PAGES['EVIDENCE_LINEAGE_REPORT.html'],[],summary,info(report)+'<p><a href="RELATION_CONSUMER_RECEIPTS.jsonl">receipt operator, time, identifier sample, unit and transaction</a></p>')
    battery={};source=None
    if config:
        source=config.path_value('TDDT_TWINS_ROOT')/'config/phoenix_drone_v3.yaml';battery=yaml.safe_load(source.read_text())['battery']
    terminal=[(r['L3'].get('specialists') or {}).get('twins',{}).get('DT5',{}).get('outputs',{}).get('energy_delivered_Wh') for r in rows]
    used=next((v for v in reversed(terminal) if v is not None),None);v=battery.get('nominal_voltage_V');capacity=battery.get('capacity_Ah');nominal=battery.get('nominal_energy_Wh');usable=battery.get('usable_energy_Wh')
    budget={'execution_kind':summary.get('execution_kind'),'terminal_energy_Wh':used,'nominal_voltage_V':v,'capacity_Ah':capacity,'nominal_energy_Wh':nominal,'usable_energy_Wh':usable,
        'source_profile':str(source),'source_sha256':file_hash(source) if source else None,
        'capacity_lower_bound_Ah':used/v if used is not None and v else None,
        'capacity_same_usable_fraction_Ah':capacity*used/usable if used is not None and capacity and usable else None,
        'hardware_capacity_recommendation':None,'mass_effect_qualified':False,'electrochemical_endurance_qualified':False,
        'energy_model_corrected':True,'capacity_parameters_modified':False,'warning_suppressed':False,
        'interpretation':'capacity comparison assumes unchanged power/voltage; larger battery changes mass, current, thrust and efficiency; not modelled by this what-if'}
    if config and summary.get('mode')!='OFFLINE_SE':
        model_source=config.path_value('TDDT_LAYER6_ROOT')/'FlightStack/ardupilot/libraries/SITL/SIM_JSBSim.cpp'
        wire=Path(summary['source_directory'])/'telemetry_wire.jsonl'
        warnings=[]
        if wire.is_file():
            for line in wire.open():
                packet=json.loads(line);text=str(packet.get('data',{}).get('text',''))
                if packet.get('type')=='STATUSTEXT' and ('batt' in text.lower() or 'energy' in text.lower()):warnings.append({'text':text,'received_monotonic':packet.get('received_monotonic'),'severity':packet.get('data',{}).get('severity')})
        budget['battery_statustext_records']=warnings
        budget['console_warning_completeness']='UI-only messages may not be in recorded STATUSTEXT'
        if model_source.is_file():budget['SITL_battery_source']={'file':str(model_source),'sha256':file_hash(model_source),'model':'Phoenix electrical v2: same-frame JSBSim motor torque*omega -> assumed motor/ESC efficiency -> source Rint terminal V/I; generic 50-A model retained only for other aircraft'}
    budgets=[r['L3'].get('specialists',{}).get('energy_mission') or {} for r in rows]
    budget['final_mission_energy_assessment']=budgets[-1] if budgets else None
    budget['preflight_assessment']=result.get('energy_preflight')
    budget['energy_contingency']=result.get('energy_contingency')
    budget['next_cycle_mission_policy_receipts']=sum(bool(r.get('energy_policy_consumed')) for r in rows)
    budget['next_cycle_energy_contingencies_applied']=sum(bool((r.get('energy_policy_consumed') or {}).get('applied_contingency')) for r in rows)
    write_json(out/'BATTERY_BUDGET.json',budget)
    fig=go.Figure(go.Scatter(x=times,y=terminal,name='DT5 terminal energy [Wh]'))
    for label,value in [('Nominal profile',nominal),('Usable profile',usable)]:
        if value is not None:fig.add_hline(y=value,annotation_text=label)
    fig.update_layout(title='balance capacity current with integral terminal',template='plotly_dark',xaxis_title='time [s]',yaxis_title='Wh')
    scenario='<p>analysis hypothetical capacity with constant remaining consumption; result hardware is not.</p>'
    if capacity and usable and used is not None:
        scenario+='<label>capacity hypothetical [Ah] <input id="capacity-ah" type="range" min="'+str(capacity)+'" max="'+str(max(10.,capacity*used/usable*1.5))+'" step="0.1" value="'+str(capacity)+'"></label><p id="capacity-result"></p><script>const cap=document.getElementById("capacity-ah"),msg=document.getElementById("capacity-result");function budget(){const ah=Number(cap.value),wh=ah*'+str(usable/capacity)+';msg.textContent="assumption capacity: "+ah.toFixed(1)+" Ah | usable: "+wh.toFixed(2)+" Wh | margin: "+(wh-'+str(used)+').toFixed(2)+" Wh — effect mass and efficiency calculation not performed"}cap.addEventListener("input",budget);budget();</script>'
    page(out/'BATTERY_BUDGET_REPORT.html',PAGES['BATTERY_BUDGET_REPORT.html'],[fig],summary,scenario+info(budget))
