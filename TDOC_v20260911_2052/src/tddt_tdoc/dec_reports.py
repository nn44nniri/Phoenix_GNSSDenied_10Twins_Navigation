"""Reports from saved DEC evidence. No inferred performance/flight qualification."""
import html
import json
from pathlib import Path
import uuid


def render(title,data):
    return ('<!doctype html><html lang="en"><meta charset="utf-8"><title>'+html.escape(title)+
        '</title><style>body{font:16px system-ui;margin:2rem;max-width:1000px}pre{white-space:pre-wrap;word-break:break-word;'
        'background:#f4f6f8;padding:1rem}h1{font-size:1.5rem}</style><h1>'+html.escape(title)+
        '</h1><p>Software research evidence; command influence: false. Missing products remain UNKNOWN.</p><pre>'+
        html.escape(json.dumps(data,ensure_ascii=False,indent=2,allow_nan=False))+'</pre></html>')


def generate(cfg,*,cycles,output=None):
    from .dec_build import load_registry
    source=Path(cycles);rows=[]
    with source.open() as f:
        for line in f:rows.append(json.loads(line))
    out=Path(output) if output else cfg.reports_root/'dec'/('report-'+uuid.uuid4().hex)
    out.mkdir(parents=True,exist_ok=False)
    entries=load_registry(cfg)['twins'];summary={}
    for e in entries:
        tid=e['twin_id'];samples=[]
        for r in rows:
            snapshot=r.get('snapshot') or {};std=(snapshot.get('STD') or {}).get(tid,{})
            samples.append({'transaction_id':r.get('transaction_id'),'time_s':r.get('time_s'),
                'clock_id':r.get('clock_id'),'status':std.get('status','UNKNOWN'),
                'reasons':std.get('reasons',[]),'packet':std.get('packet'),
                'exchange_and_step_s':r.get('fmi_exchange_and_step_s',{}).get(tid)})
        summary[tid]={'model':e['model'],'cycles':len(samples),'available':sum(s['status']=='AVAILABLE' for s in samples),
            'limitations':e.get('limitations',[])}
        if tid not in ('DT1','DT2','DT3'):
            (out/(e['model'].upper()+'_REPORT.html')).write_text(render(e['model'],samples))
    qualification={'schema':'DEC-TDDT-research-qualification-v1','status':'PARTIAL','profile':cfg.profile,
        'source_cycles':str(source.resolve()),'scope':'saved research packets only','cycles':len(rows),'twins':summary,
        'full_offline_mission':'NOT_RUN','integrated_SITL':'NOT_RUN','ARM64':'NOT_RUN',
        'energy_improvement':None,'landing_improvement':None,'navigation_improvement':None,
        'command_influence':False,'flight_authority':False}
    (out/'NATIVE_QUALIFICATION.json').write_text(json.dumps(qualification,indent=2))
    (out/'MISSION_MANAGEMENT_DASHBOARD.html').write_text(render('DEC-TDDT evidence dashboard',qualification))
    networks=[r.get('snapshot') for r in rows]
    (out/'LAYER3_DYNAMIC_NETWORK_REPORT.html').write_text(render('Registered, active and consumed relations',networks))
    (out/'LANDING_ENERGY_TIME_REPORT.html').write_text(render('Landing and energy evidence',
        {'status':'NOT_RUN','reason':'No calibrated joint Phoenix energy/contact scenario supplied','twins':{k:summary[k] for k in ('DT5','DT6','DT7','DT10')}}))
    (out/'MISSION_ROUTE_3D.html').write_text(render('Mission route',{'status':'NOT_RUN','reason':'No new qualified mission trajectory in this evidence stream'}))
    (out/'L_EPAC_REPORT.html').write_text(render('Conditional fault provenance and KnowledgeGap',
        {'status':'NOT_RUN','reason':'Specialist discrepancies do not establish causal origin',
         'specialist_evidence':summary,'attribution':'UNKNOWN','Layer7_replaced':False}))
    return {'status':'PARTIAL','output':str(out),'qualification':qualification}
