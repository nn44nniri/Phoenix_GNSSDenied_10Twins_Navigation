"""Observed twin activity and trace-closed command loops; never count rows as loops."""
from collections import Counter
from pathlib import Path
import csv,html,json,math
import plotly.graph_objects as go
import plotly.io as pio
from .data import digest
from .provenance import write_json,file_hash

PAGE='TWIN_ACTIVITY_CLOSED_LOOP_REPORT.html'
PAGES={PAGE:'Twin activity, execution evidence and completed feedback loops'}
PRODUCTS=['TWIN_ACTIVITY_METRICS.json','TWIN_ACTIVITY_HISTORY.csv','CLOSED_LOOP_EVENTS.csv']
STATES=['Active','Conditional','Cached','Shadow','Inactive','Unavailable']
COLORS=['#34d399','#fbbf24','#38bdf8','#c084fc','#64748b','#fb7185']
NAMES=dict(zip(['DT'+str(i) for i in range(1,11)],['MESA-NAV','WingMPET','MicroMet','FFD-EORT','EnergyTwin','PropulsionTwin','TerrainTwin','AirDataTwin','SensorHealthTwin','LandingTwin']))
BASE={'DT1':'MESA_NAV','DT2':'WingMPET','DT3':'MicroMetTwin'}


def chain(r):
    s=r['L3'];d=r['L5'];f=r['L4']
    return (digest({k:v for k,v in s.items() if k!='snapshot_hash'})==s.get('snapshot_hash')
        and s.get('transaction_id')==r.get('transaction_id')==d.get('transaction_id')
        and s.get('snapshot_hash')==f.get('snapshot_hash')==d.get('snapshot_hash')
        and d.get('prediction') in f.get('candidates',[]))


def closure(rows,result,qualification):
    """Correlate original producer, execution receipt, feedback and later state use."""
    by_tx={r['transaction_id']:(i,r) for i,r in enumerate(rows)};valid={r['transaction_id']:chain(r) for r in rows}
    routes={};updates={};events=[];used=set();closed_commands=set();aux_used=set();bad=[]
    offline=result.get('execution_kind')=='INDEPENDENT_MODEL_SIMULATION'
    raw_proof=qualification.get('checks',{}).get('raw_receipt_and_original_prediction_time') is True
    for i,r in enumerate(rows):
        f=r['L7'];tx=r['transaction_id'];good=f.get('ok') is True and f.get('route_hash')==digest({k:v for k,v in f.items() if k!='route_hash'})
        source=by_tx.get(f.get('source_transaction_id'))
        if source:
            si,s=source;d=s['L5'];good &= si<=i and valid[s['transaction_id']] and f.get('source_snapshot_hash')==s['L3']['snapshot_hash']
        else:good=False
        if good and not offline:
            receipt=r['L6'].get('execution_receipt') or {};cor=receipt.get('correlation') or {};record=cor.get('record') or {};ctx=record.get('context') or {};req=ctx.get('requested_gui_state') or {};bounds=record.get('plant_time_bounds') or {};tube=d['prediction']['prediction_tube'];observation=f.get('observation_time_s',-1)
            good=bool(raw_proof and cor.get('available') is True and digest(record)==f.get('receipt_record_hash')
                and ctx.get('transaction_id')==s['transaction_id'] and ctx.get('instance_id')==s['L6']['intake'].get('command_instance_id')
                and [req.get(k) for k in ['roll','pitch','throttle','yaw']]==d['u_cmd']==f.get('actual_u_cmd')
                and d['candidate_id']==f.get('candidate_id') and bounds.get('verified') is True
                and observation>=bounds.get('upper_s',float('inf')) and tube[0]['time_s']<observation<=tube[-1]['time_s'] and f.get('prediction_retimed') is False)
        if good and offline:
            receipt=r['L6'].get('model_receipt') or {}
            good=bool(r['L6'].get('current_proposal_executed') is True and receipt.get('operation')==7
                and receipt.get('source_transaction_id')==tx==s['transaction_id'] and receipt.get('receipt_hash')==digest({k:v for k,v in receipt.items() if k!='receipt_hash'})
                and f.get('execution_receipt_hash')==receipt.get('receipt_hash'))
        if f.get('ok') and not good:bad.append({'transaction_id':tx,'reason':'unverified_execution_feedback'})
        if good:routes[f['route_hash']]={'index':i,'row':r,'producer':s,'feedback':f}
        update=(f.get('specialists') or {}).get('update') or {}
        if update:
            identity=update.get('feedback_id');uvalid=identity==digest({k:v for k,v in update.items() if k!='feedback_id'})
            base=digest({k:v for k,v in f.items() if k not in ('route_hash','specialists')})
            uvalid &= update.get('source_transaction_id')==tx and update.get('source_snapshot_hash')==r['L3']['snapshot_hash'] and update.get('execution_route_hash')==base
            updates[identity]={'index':i,'row':r,'update':update,'valid':bool(uvalid),'same_command':bool(good and f.get('source_transaction_id')==tx)}
    def event(kind,identity,producer,generated,consumer,recipient,strict,version):
        events.append({'kind':kind,'feedback_id':identity,'producer_transaction_id':producer['transaction_id'],
            'producer_snapshot_hash':producer['L3']['snapshot_hash'],'feedback_transaction_id':generated['transaction_id'],
            'consumer_transaction_id':consumer['transaction_id'],'consumer_time_s':consumer['L3']['time_s']-rows[0]['L3']['time_s'],
            'recipient':recipient,'version':version,'complete_command_loop':bool(strict)})
        if strict:closed_commands.add(producer['transaction_id'])
    for i,r in enumerate(rows):
        identity=r['L2']['navigation'].get('feedback_consumed')
        if not identity or identity in used:continue
        route=routes.get(identity)
        if route:
            f=route['feedback'];model=r['L2']['wing'].get('reduced_inner_loop') or {};update=f.get('model_update') or {}
            if route['index']<i and update and all(model.get(k)==v for k,v in update.items()):
                used.add(identity);event('motion_model',identity,route['producer'],route['row'],r,'DT2 reduced model; not MESA correction',True,update.get('feedback_version'))
            else:bad.append({'transaction_id':r['transaction_id'],'reason':'motion_feedback_not_used_by_later_model'})
        else:bad.append({'transaction_id':r['transaction_id'],'reason':'unknown_motion_feedback'})
    for receipt in result.get('DEC_TDDT',{}).get('specialist_feedback_consumed',[]):
        identity=receipt['feedback_id'];u=updates.get(identity);consumer=by_tx.get(receipt['consumer_transaction_id'])
        if identity in aux_used:continue
        if not u or not consumer or not u['valid'] or consumer[0]<=u['index']:
            bad.append({'feedback_id':identity,'reason':'invalid_specialist_feedback_route'});continue
        r=consumer[1];state=r['L3']['specialists'];applied=state.get('feedback_version')==receipt['version'] and state.get('power_bias_W')==u['update']['power_bias_W']
        aux_used.add(identity);strict=bool(applied and u['same_command'] and valid[r['transaction_id']])
        event('electrical_hold_adapter',identity,u['row'],u['row'],r,'Layer2 specialist adapter / Layer4 electrical hold model',strict,receipt['version'])
    return {'recorded_coordinator_passes':len(rows),'valid_atomic_passes':sum(valid.values()),'qualified_execution_feedback_routes':len(routes),
        'motion_feedback_consumed':len(used),'specialist_feedback_generated':len(updates),'specialist_feedback_consumed':len(aux_used),
        'strict_completed_command_loops':len(closed_commands),'pending_motion_feedback':len(set(routes)-used) if not offline else None,
        'pending_specialist_feedback':len(set(updates)-aux_used),'invalid_routes':bad,
        'scope':'Unique executed source commands with a verified later Layer2 state/adapter consumer. Correlated feedback branches are not added as independent command loops.'},events


def analyze(rows,result,summary,ffd_scope=None):
    if not rows:raise ValueError('Activity requires recorded mission cycles')
    t0=rows[0]['L3']['time_s'];times=[r['L3']['time_s']-t0 for r in rows]
    if any(b<a for a,b in zip(times,times[1:])):raise ValueError('Nonmonotone activity source clock')
    duration=times[-1];weights=[b-a for a,b in zip(times,times[1:])]+[0.];seen={k:set() for k in NAMES};history=[];counts={k:Counter() for k in NAMES};seconds={k:Counter() for k in NAMES};matrix={k:[] for k in NAMES}
    for i,r in enumerate(rows):
        s=r['L3'];packets={tid:s.get('twins',{}).get(name,{}) for tid,name in BASE.items()};packets.update(s.get('specialists',{}).get('twins',{}))
        l3={e['source'] for e in s.get('prototype_relations',[]) if e.get('consumed')};l4=set((r['L4'].get('dec_assessment') or {}).get('consumed_twins',[]))
        for tid in NAMES:
            p=packets.get(tid) or {};v=p.get('outputs');available=bool(p and (v if tid not in BASE else p.get('time_s') is not None))
            key=(p.get('time_s'),tuple(p.get('sample_ids') or []),p.get('model_sha256'))
            if tid=='DT3':key+=(p.get('received_monotonic'),)
            if tid=='DT4':key=((v or {}).get('field_sha256'),);available=bool(key[0])
            new=available and key not in seen[tid]
            if available:seen[tid].add(key)
            state=p.get('status')
            if state is None:state=('Active' if new else 'Cached') if available else 'Unavailable'
            if state not in STATES:state='Unavailable'
            if tid=='DT3' and i==0 and p.get('time_s',t0)<t0:state='Cached'
            use_l4=(tid in l4) or (tid in ('DT1','DT2') and bool(r['L4'].get('candidates')))
            counts[tid][state]+=1;seconds[tid][state]+=weights[i];matrix[tid].append(STATES.index(state));counts[tid]['new_epochs']+=int(new);counts[tid]['L3_uses']+=int(tid in l3);counts[tid]['L4_uses']+=int(use_l4)
            history.append({'cycle':i+1,'transaction_id':r['transaction_id'],'elapsed_s':times[i],'phase':r['phase'],'twin_id':tid,'state':state,
                'source_time_s':p.get('time_s'),'source_age_s':None if p.get('time_s') is None else s['time_s']-p['time_s'],
                'new_observed_epoch':bool(new),'L3_outgoing_consumed':tid in l3,'L4_consumed':bool(use_l4),'field_index':(v or {}).get('field_index') if tid=='DT4' else None})
    runtime=result.get('DEC_TDDT') or {};twins={}
    for tid in NAMES:
        execution=runtime.get('produced_packets',{}).get(tid);unit='Recorded adapter output publications'
        if tid in ('DT1','DT2'):execution=len(rows);unit='Recorded network model evaluations; lower-level operation total not instrumented'
        elif tid=='DT3':execution=counts[tid]['new_epochs'];unit='Observed weather epochs including initial carried epoch; not an exhaustive background-call count'
        elif tid=='DT4':execution=(ffd_scope or {}).get('field_frames');unit='Produced terrain/body field pairs; separate from coordinator queries'
        timing=runtime.get('FMI_timing_s',{}).get(tid) or {}
        twins[tid]={'name':NAMES[tid],'state_cycles':{k:counts[tid][k] for k in STATES},'state_seconds':{k:seconds[tid][k] for k in STATES},
            'state_percent':{k:(100*seconds[tid][k]/duration if duration else None) for k in STATES},'observed_source_epochs':counts[tid]['new_epochs'],
            'execution_evidence_count':execution,'execution_unit':unit,'L3_consumption_cycles':counts[tid]['L3_uses'],'L4_consumption_cycles':counts[tid]['L4_uses'],
            'recorded_FMI_adapter_accesses':timing.get('samples') if tid in ('DT5','DT6','DT7','DT8','DT9','DT10') else None,
            'recorded_query_adapter_calls':timing.get('samples') if tid=='DT4' else None,
            'access_scope':'DT5 includes initial output read; DT6 includes two rotor and one bus host. Unknown lower-level totals remain null.'}
    loops,events=closure(rows,result,summary['qualification'])
    metrics={'schema':'DEC-observed-activity-and-closed-command-loops-v1','run_id':summary['run_id'],'model_id':summary['model_id'],'mode':summary['mode'],
        'duration_s':duration,'source_start_s':t0,'cycles':len(rows),'twins':twins,'loops':loops,'FFD_work':{k:(ffd_scope or {}).get(k) for k in ['field_frames','accepted_internal_steps','L4_consumption_cycles','L5_environment_constraint_cycles']},
        'status':'PASS' if loops['valid_atomic_passes']==len(rows) and not loops['invalid_routes'] and loops['strict_completed_command_loops']>=2 else 'FAIL',
        'limits':['Activity is routing/computation evidence, not calibrated confidence or physical CFD accuracy.',
          'Conditional LandingTwin outputs are diagnostic; no additional contact forces are applied.',
          'Native specialist adapter updates can reference a different executed command; these are not counted as completed current-command loops.',
          'Pre-ARM calibration and post-control DISARM are lifecycle evidence, not invented control-loop rows.']}
    return metrics,history,events,times,matrix


def build(out,rows,result,summary):
    out=Path(out);scope_path=out/'FFD_RUNTIME_SCOPE.json';scope=json.loads(scope_path.read_text()) if scope_path.is_file() else {}
    metrics,history,events,times,matrix=analyze(rows,result,summary,scope);summary.setdefault('report_pages',{}).update(PAGES);summary['activity_report']={'status':metrics['status'],'completed_command_loops':metrics['loops']['strict_completed_command_loops'],'artifact':'TWIN_ACTIVITY_METRICS.json'}
    write_json(out/'TWIN_ACTIVITY_METRICS.json',metrics)
    for name,data,fields in [('TWIN_ACTIVITY_HISTORY.csv',history,list(history[0])),('CLOSED_LOOP_EVENTS.csv',events,['kind','feedback_id','producer_transaction_id','producer_snapshot_hash','feedback_transaction_id','consumer_transaction_id','consumer_time_s','recipient','version','complete_command_loop'])]:
        with (out/name).open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(data)
    labels=[k+' — '+v for k,v in NAMES.items()];figures=[]
    heat=go.Figure(go.Heatmap(x=times,y=labels,z=[matrix[k] for k in NAMES],zmin=-.5,zmax=5.5,colorscale=[item for i,c in enumerate(COLORS) for item in ([i/6,c],[(i+1)/6,c])],colorbar={'tickvals':list(range(6)),'ticktext':STATES},customdata=[[STATES[v] for v in matrix[k]] for k in NAMES],hovertemplate='%{y}<br>%{x:.3f} s<br>%{customdata}<extra></extra>'))
    heat.update_layout(title='Every recorded cycle: execution/routing state of all ten twins',height=740,yaxis={'autorange':'reversed'},margin={'t':180})
    start=0;phase_index=0
    for i in range(1,len(rows)+1):
        if i==len(rows) or rows[i]['phase']!=rows[start]['phase']:
            if start:heat.add_vline(x=times[start],line_width=1,line_dash='dot',line_color='white')
            heat.add_annotation(x=(times[start]+times[i-1])/2,y=1.02+(phase_index%3)*.06,yref='paper',text=rows[start]['phase'].replace('_',' '),showarrow=False,font={'size':12})
            start=i;phase_index+=1
    figures.append(heat)
    shares=go.Figure()
    for state,color in zip(STATES,COLORS):shares.add_trace(go.Bar(x=labels,y=[metrics['twins'][k]['state_percent'][state] for k in NAMES],name=state,marker_color=color))
    shares.update_layout(title='Duration-weighted state share; Cached use is distinct from new execution',barmode='stack',yaxis_title='Recorded control time [%]',height=520);figures.append(shares)
    executions=go.Figure()
    for key,title in [('execution_evidence_count','Domain execution evidence'),('observed_source_epochs','Observed output epochs'),('L4_consumption_cycles','Layer 4 consumption')]:executions.add_trace(go.Bar(x=labels,y=[metrics['twins'][k][key] for k in NAMES],name=title,customdata=[metrics['twins'][k]['execution_unit'] for k in NAMES],hovertemplate='%{x}<br>%{y}<br>%{customdata}<extra>%{fullData.name}</extra>'))
    executions.update_layout(title='Execution and consumption counts — hover for each execution unit',barmode='group',height=550,yaxis_title='Recorded events');figures.append(executions)
    loop_fig=go.Figure();loop_fig.add_trace(go.Scatter(x=times,y=list(range(1,len(rows)+1)),name='Coordinator passes (not closed loops)',line_shape='hv'))
    first={}
    for e in events:
        if e['complete_command_loop']:first[e['producer_transaction_id']]=min(first.get(e['producer_transaction_id'],float('inf')),e['consumer_time_s'])
    completed=sorted(first.values());j=0;series=[]
    for t in times:
        while j<len(completed) and completed[j]<=t+1e-9:j+=1
        series.append(j)
    loop_fig.add_trace(go.Scatter(x=times,y=series,name='Verified L2→7→L2 command loops',line_shape='hv'));loop_fig.update_layout(title='Full mission: passes versus completed feedback loops',height=520,yaxis_title='Cumulative count');figures.append(loop_fig)
    loop_counts=metrics['loops'];bars=go.Figure(go.Bar(x=['Coordinator passes','Completed command loops','Motion feedback consumed','Electrical adapter feedback consumed'],y=[loop_counts[k] for k in ['recorded_coordinator_passes','strict_completed_command_loops','motion_feedback_consumed','specialist_feedback_consumed']]))
    bars.update_layout(title='Final counts — feedback branches share lineage and are not summed',height=500,yaxis_title='Count');figures.append(bars)
    for fig in figures:fig.update_layout(template='plotly_dark',xaxis_title='Mission elapsed time [s]' if fig in (heat,loop_fig) else None,margin={'b':130})
    links=' · '.join('<a href="'+n+'">'+html.escape(t)+'</a>' for n,t in summary['report_pages'].items())
    mode='Independent Offline model training' if result.get('independent_offline') else 'Online ArduPilot / JSBSim SITL'
    plots=''.join(pio.to_html(f,full_html=False,include_plotlyjs=False,auto_play=False) for f in figures)
    table=''.join('<tr><td>'+html.escape(k+' — '+v['name'])+'</td><td>'+str(v['execution_evidence_count'])+'</td><td>'+html.escape(v['execution_unit'])+'</td><td>'+('Unknown' if v['recorded_FMI_adapter_accesses'] is None else str(v['recorded_FMI_adapter_accesses']))+'</td></tr>' for k,v in metrics['twins'].items())
    (out/PAGE).write_text('<!doctype html><html lang="en" dir="ltr"><meta charset="utf-8"><title>'+PAGES[PAGE]+'</title><style>body{font:15px/1.7 system-ui;margin:24px;background:#101923;color:#e2ebf5}a{color:#7acbff}nav,section{padding:16px;background:#1d2a39;margin:16px 0}table{border-collapse:collapse}td,th{padding:8px;border:1px solid #41516a}code{word-break:break-all}</style><script src="assets/plotly.min.js"></script><h1>'+PAGES[PAGE]+'</h1><nav>'+links+'</nav><p>'+mode+' | '+html.escape(summary['run_id'])+' | '+f'{times[-1]:.3f} s / {len(rows)} recorded passes'+'</p><p>Mission qualification: '+summary['qualification']['status']+'; activity/closure integrity: '+metrics['status']+'.</p><section><p>A completed loop requires an original Layer 2/3 snapshot, Layer 4/5 decision, correlated Layer 6 execution, Layer 7 feedback, and a verified later Layer 2 model/adapter consumer. Every log row is not a completed loop. Native motion feedback updates the DT2 reduced model; it does not correct MESA state. Offline closure uses the specialist electrical hold-model adapter and model execution receipt.</p><p>Execution units differ by twin. Weather epochs are observable publications, not an exhaustive background FMI-call counter. DT4 field pairs, per-cycle queries and internal solver steps are distinct. Unknown call totals remain unknown. Cached output can participate without a new physics execution.</p><p><a href="TWIN_ACTIVITY_METRICS.json">Metrics and definitions</a> · <a href="TWIN_ACTIVITY_HISTORY.csv">Every-cycle ten-twin history</a> · <a href="CLOSED_LOOP_EVENTS.csv">Producer/execution/feedback/consumer links</a></p></section>'+plots+'<h2>Recorded execution units</h2><table><tr><th>Twin</th><th>Execution evidence</th><th>Unit</th><th>Recorded FMI adapter accesses</th></tr>'+table+'</table><section>'+''.join('<p>'+html.escape(x)+'</p>' for x in metrics['limits'])+'</section></html>')
    return metrics
