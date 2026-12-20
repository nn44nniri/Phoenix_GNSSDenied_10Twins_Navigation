"""Heterogeneous research STD and evidence graph; no state injection/actuation.

Unknown W/K/CoC/LCI remain unknown. A conceptual registry edge is never made
active by loading an FMU. Consumption requires a separately recorded receipt.
"""
from copy import deepcopy
import hashlib
import json
import math


def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':'),
        ensure_ascii=False,allow_nan=False).encode()).hexdigest()


def validate_packet(p,*,now,clock_id,transaction_id):
    errors=[]
    for key in ('twin_id','source_time_s','clock_id','transaction_id','model_sha256',
                'source_kind','sample_ids','source_chain','correlation_group','ports','U','Q','V','R'):
        if key not in p:errors.append('missing:'+key)
    if errors:return errors
    if p['source_kind'] not in {'MEASURED','MODEL','PRIOR','SYNTHETIC','ANALYTIC','SIMULATED','VALIDATION_ONLY'}:errors.append('source_kind')
    if p['source_kind']=='VALIDATION_ONLY':errors.append('validation_only_not_operational')
    if p['clock_id']!=clock_id:errors.append('clock_domain')
    if p['transaction_id']!=transaction_id:errors.append('transaction_id')
    t=p['source_time_s'];age=p.get('max_age_s')
    if isinstance(t,bool) or not isinstance(t,(float,int)) or not math.isfinite(t):errors.append('source_time')
    elif not isinstance(age,(int,float)) or isinstance(age,bool) or not math.isfinite(age) or age<0 or not 0<=now-t<=age:errors.append('freshness')
    if not p['sample_ids'] or not p['source_chain'] or not p['correlation_group']:errors.append('lineage')
    if not isinstance(p['model_sha256'],str) or len(p['model_sha256'])!=64:errors.append('model_identity')
    for name,v in p['ports'].items():
        if not isinstance(v,dict):errors.append('port_metadata:'+name);continue
        if v.get('value') is not None:
            if any(v.get(k) is None for k in ('unit','frame','semantic_type')):errors.append('port_contract:'+name)
            if v.get('kind') in ('field_ref','geometry_ref'):
                if not isinstance(v['value'],dict) or not all(v['value'].get(k) for k in ('path','sha256','coverage')):errors.append('reference_identity:'+name)
    try:json.dumps(p,allow_nan=False)
    except (TypeError,ValueError):errors.append('non_json_or_nonfinite')
    return errors


def evidence_snapshot(registry,packets,*,now,clock_id,transaction_id,model_manifest_hash,receipts=()):
    if not transaction_id or not clock_id or not model_manifest_hash:raise ValueError('Snapshot identity required')
    if not math.isfinite(now):raise ValueError('Snapshot time must be finite')
    ids={r['twin_id'] for r in registry['twins']}
    if set(packets)-ids:raise ValueError('Unregistered twin')
    std={};accepted={}
    for tid in sorted(ids):
        p=packets.get(tid)
        errors=validate_packet(p,now=now,clock_id=clock_id,transaction_id=transaction_id) if p else ['missing_packet']
        std[tid]={'status':'INVALID' if p and errors else 'UNKNOWN' if errors else 'AVAILABLE',
                  'reasons':errors,'packet':deepcopy(p) if p else None}
        if not errors:accepted[tid]=p
    by_id={e['edge_id']:e for e in registry['relations']};consumption={}
    for receipt in receipts:
        eid=receipt.get('edge_id');edge=by_id.get(eid)
        if edge is None:raise ValueError('Receipt for unregistered relation')
        a=accepted.get(edge['from_twin']);b=accepted.get(edge['to_twin'])
        if (not a or not b or not edge.get('from_port') or not edge.get('to_port')
            or receipt.get('transaction_id')!=transaction_id or receipt.get('clock_id')!=clock_id
            or receipt.get('source_packet_hash')!=digest(a) or receipt.get('target_packet_hash')!=digest(b)
            or receipt.get('edge_version')!=edge['version'] or not receipt.get('consumer')
            or receipt.get('status')!='CONSUMED'):
            raise ValueError('Unbound consumption receipt: '+eid)
        if receipt.get('source_port')!=edge['from_port'] or receipt.get('target_port')!=edge['to_port']:
            raise ValueError('Consumption port mismatch: '+eid)
        if edge['from_port'] not in a['ports'] or a['ports'][edge['from_port']].get('value') is None:
            raise ValueError('Consumption of missing source product: '+eid)
        consumption[eid]=deepcopy(receipt)
    edges=[]
    for original in registry['relations']:
        e=deepcopy(original);src=accepted.get(e['from_twin']);dst=accepted.get(e['to_twin'])
        ready=bool(src and dst and e.get('from_port') and e.get('to_port') and e.get('transform_ref')
                   and e.get('evidence_status') in ('VERIFIED','VALIDATED'))
        e.update(active=ready,consumed=e['edge_id'] in consumption,
                 runtime_status='CONSUMED' if e['edge_id'] in consumption else 'ACTIVE' if ready else
                 'INVALID' if std[e['from_twin']]['status']=='INVALID' or std[e['to_twin']]['status']=='INVALID' else
                 'CONDITIONAL' if e.get('from_port') and e.get('to_port') else 'PROPOSED')
        if e['consumed'] and not ready:raise ValueError('Unqualified relation consumption')
        e['receipt']=consumption.get(e['edge_id']);edges.append(e)
    # Lineage groups are retained, never counted as independent confirmations.
    groups={}
    for tid,p in accepted.items():groups.setdefault(p['correlation_group'],[]).append(tid)
    shared=[]
    names=sorted(accepted)
    for index,a in enumerate(names):
        for b in names[index+1:]:
            pa,pb=accepted[a],accepted[b]
            if set(pa['sample_ids'])&set(pb['sample_ids']) or set(pa['source_chain'])&set(pb['source_chain']):
                shared.append({'twins':[a,b],'reason':'shared_sample_or_source_chain','independent':False})
    body={'schema':'DEC-TDDT-evidence-snapshot-v1','transaction_id':transaction_id,'time_s':now,
        'clock_id':clock_id,'model_manifest_hash':model_manifest_hash,'STD':std,'relations':edges,
        'G':{'nodes':sorted(ids),'active_edges':[e['edge_id'] for e in edges if e['active']]},
        'W':{i:None for i in sorted(ids)},'K':{e['edge_id']:e.get('K') for e in edges},
        'CoC':{'status':'NOT_EVALUATED','reason':'no calibrated cross-domain consistency operators'},
        'LCI':{'status':'NOT_EVALUATED'},'correlation_groups':groups,
        'shared_evidence':shared,
        'command_influence':False}
    body=json.loads(json.dumps(body,allow_nan=False));body['snapshot_hash']=digest(body)
    return body
