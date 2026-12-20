"""Topic-specific graphs from actual receipts; layout templates are not data."""
import csv,html,json,re
from collections import Counter
import plotly.graph_objects as go
from plotly.subplots import make_subplots


def actual_trace_types(content):
    result=[]
    for match in re.finditer(r'Plotly\.newPlot\(\s*"[^"]+"\s*,\s*',content):
        try:traces,_=json.JSONDecoder().raw_decode(content[match.end():])
        except ValueError:continue
        result.extend(t.get('type','scatter') for t in traces)
    return result


def has_graph(content):
    return any(t!='table' for t in actual_trace_types(content)) or '<svg' in content or 'data-ffd-report-version="2"' in content


def boolean(value):return int(value) if type(value) is bool else None


def chart(title,y):
    f=go.Figure();f.update_layout(template='plotly_dark',title=title,height=500,xaxis_title='Mission time [s]',yaxis_title=y,legend={'orientation':'h','y':1.15},margin={'t':110});return f


def save_csv(path,records):
    with path.open('w',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(records[0]));writer.writeheader();writer.writerows(records)


def build(out,rows,result,frame,summary,page):
    times=frame.time_s.tolist();records=[];offline=summary.get('mode')=='OFFLINE_SE'
    for r,t in zip(rows,times):
        l6=r.get('L6') or {};receipt=l6.get('execution_receipt') or {};witness=receipt.get('execution_witness') or {};correlation=receipt.get('correlation') or {};intake=l6.get('intake') or {}
        match=None if not witness.get('applied_transaction_id') else witness['applied_transaction_id']==r['transaction_id']
        records.append({'time_s':t,'transaction_id':r['transaction_id'],'phase':r['phase'],
            'proposal_intake_accepted':boolean(intake.get('ok')),
            'model_proposal_executed':boolean(l6.get('current_proposal_executed')) if offline else None,
            'native_correlation_available':boolean(correlation.get('available')) if not offline else None,
            'native_witness_matches_transaction':boolean(match) if not offline else None,
            'native_armed':boolean(receipt.get('armed')) if not offline else None,
            'L7_accepted_cumulative':r.get('accepted_feedback'), 'L7_consumed_cumulative':r.get('consumed_feedback'),
            'specialist_feedback_version':(r['L3'].get('specialists') or {}).get('feedback_version')})
    save_csv(out/'KNOWLEDGE_TRANSFER_HISTORY.csv',records);save_csv(out/'EXECUTION_EVIDENCE_HISTORY.csv',records)
    feedback=chart('Recorded knowledge feedback: accepted, consumed and specialist version','Recorded count / version')
    for key,label in [('L7_accepted_cumulative','Accepted Layer 7 feedback'),('L7_consumed_cumulative','Consumed Layer 7 feedback'),('specialist_feedback_version','Specialist feedback version')]:
        feedback.add_trace(go.Scatter(x=times,y=[r[key] for r in records],name=label,connectgaps=False,meta={'role':'knowledge_feedback','source_field':key}))
    counts=Counter()
    for r in rows:
        for tid in r['L4'].get('dec_assessment',{}).get('consumed_twins',[]):counts[tid]+=1
    ids=sorted(counts,key=lambda k:int(k[2:]));consumption=go.Figure(go.Bar(x=ids,y=[counts[k] for k in ids],name='Actual L4 receipts',meta={'role':'knowledge_domain_consumption'}))
    consumption.update_layout(template='plotly_dark',title='Specialist products consumed in Layer 4 assessments',xaxis_title='Twin owner',yaxis_title='Recorded cycles',height=480)
    learned=result.get('learned_knowledge') or summary.get('offline_training') or {};source_run=learned.get('source_run_id');binding={'model_id':summary.get('model_id'),'knowledge_source_run':source_run,'knowledge_hash':learned.get('knowledge_hash'),'setd_package_id':learned.get('setd_package_id'),'mode':summary.get('mode'),'scope':'Feedback counts are not independent evidence counts or calibrated confidence.'}
    details='<details><summary>Knowledge identity and source binding</summary><pre>'+html.escape(json.dumps(binding,indent=2))+'</pre></details><p><a href="KNOWLEDGE_TRANSFER_HISTORY.csv">Full recorded knowledge/feedback history</a>. '+('This is model-only Offline propagation; it does not claim Online execution.' if offline else 'The accepted prior is bound before Native execution. Feedback and specialist consumption are shown from actual transactions.')+'</p>'
    page(out/'OFFLINE_ONLINE_KNOWLEDGE_REPORT.html','Offline knowledge binding and recorded consumption',[feedback,consumption],summary,details)
    execution=chart('Layer 6: proposal intake and corresponding execution evidence','0 false / 1 true; unknown omitted')
    fields=[('proposal_intake_accepted','Proposal intake accepted')]+([('model_proposal_executed','Independent model executed proposal')] if offline else [('native_correlation_available','Native correlation available'),('native_witness_matches_transaction','Native witness matches this transaction'),('native_armed','FCU armed')])
    for key,label in fields:execution.add_trace(go.Scatter(x=times,y=[r[key] for r in records],name=label,connectgaps=False,line={'shape':'hv'},meta={'role':'actual_execution_receipt','source_field':key}))
    execution.update_yaxes(range=[-.08,1.08])
    q=summary.get('qualification',{}).get('checks',{});acceptance=go.Figure(go.Bar(x=list(q),y=[boolean(v) for v in q.values()],name='Acceptance',meta={'role':'recorded_qualification'}));acceptance.update_layout(template='plotly_dark',title='Recorded acceptance checks; unknown is not a failure or a pass',height=600,yaxis_title='0 FAIL / 1 PASS')
    note='<p><a href="EXECUTION_EVIDENCE_HISTORY.csv">Full receipt history</a>. Intake acceptance alone is not execution confirmation. Unknown witness fields remain gaps. '+('Model propagation has no Native actuator receipt.' if offline else 'Physical reference data are used only by independent evaluation; they are not navigation observations.')+'</p>'
    page(out/'LAYER6_EXECUTION_REPORT.html','Layer 6 execution and transaction evidence',[execution],summary,note)
    if (out/'EXECUTION_EVIDENCE_REPORT.html').exists():page(out/'EXECUTION_EVIDENCE_REPORT.html','Native execution receipts and mission acceptance',[execution,acceptance],summary,note)
    # The old treemap had no area when SARG/CRP identifiers were absent. Show
    # actual mission coverage, while retaining the binding's unavailable state.
    phases=Counter(r['phase'] for r in rows);coverage=go.Figure(go.Bar(x=list(phases),y=list(phases.values()),meta={'role':'recorded_scenario_phase_coverage'},name='Recorded mission cycles'));coverage.update_layout(template='plotly_dark',title='Recorded mission phase coverage for knowledge-library comparison',height=480,yaxis_title='Cycles',xaxis_title='Mission phase')
    page(out/'SARG_CRP_TREEMAP.html','SARG / CRP binding and recorded scenario coverage',[coverage],summary,'<p>Counts show this recorded episode, not library scenario visit counts. Missing SARG/CRP binding identifiers remain unavailable; they are not inferred from the route or invented as a hierarchy.</p>'+details)
