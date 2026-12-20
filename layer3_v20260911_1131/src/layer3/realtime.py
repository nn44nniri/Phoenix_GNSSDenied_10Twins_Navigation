"""Atomic three-twin network for the explicitly scoped realtime VTOL profile."""
from copy import deepcopy
import hashlib,json,math


def digest(obj):
    return hashlib.sha256(json.dumps(obj,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()


class RelationState:
    """Versioned Fast gates and Meso evidence aggregation; no physics/commands."""
    def __init__(self):
        self.version=0;self.previous=None;self.last_meso=None;self.events=[];self.counts={}

    def observe(self,time_s,edges):
        active=tuple(e['edge_id'] for e in edges if e['consumed'])
        changed=active!=self.previous
        if changed:
            old=set(self.previous or ());current=set(active);self.version+=1
            self.events.append({'time_s':time_s,'version':self.version,'activated':sorted(current-old),'deactivated':sorted(old-current)})
            self.previous=active
        for e in edges:
            if e['consumed']:self.counts[e['edge_id']]=self.counts.get(e['edge_id'],0)+1
        meso=self.last_meso is None or time_s-self.last_meso>=.5
        if meso:self.last_meso=time_s
        return {'topology_version':self.version,'changed':changed,'event':self.events[-1] if changed else None,
            'fast_source_time_s':time_s,'meso_updated':meso,'meso_period_s':.5,
            'consumed_cycle_counts':dict(self.counts) if meso else None,
            'slow_policy':'source/TEP/model changes require new validated Offline handoff'}


def attach_specialists(snapshot,specialists,network_state=None):
    """Doc-v3 candidate registry plus actual typed consumer receipts and gates."""
    import os
    from pathlib import Path
    if specialists['transaction_id']!=snapshot['transaction_id'] or specialists['time_s']!=snapshot['time_s']:
        raise ValueError('Specialist snapshot transaction/source time mismatch')
    data=deepcopy(snapshot);data.pop('snapshot_hash',None);data['specialists']=deepcopy(specialists)
    packets=specialists['twins'];now=snapshot['time_s'];receipts={r['edge_id']:r for r in specialists.get('coupling_receipts',[])}
    implementation={
        'R08':('DT3','DT2','current wind and density',True),
        'R09':('DT1','DT2','current navigation/model state',True),
        'R10':('DT2','DT6','source rotor mechanical response',bool(packets.get('DT6',{}).get('outputs'))),
        'R05':('DT8','DT1','same scalar air observation',bool(packets.get('DT8',{}).get('outputs')) and snapshot.get('execution_scope')!='OFFLINE_MODEL'),
        'R15':('DT9','DT1','same-source freshness evidence',bool(snapshot['twins']['MESA_NAV'].get('specialist_health_consumed'))),
        'R29':('DT1','DT4','estimated/model location field query',bool(packets.get('DT4',{}).get('outputs',{}).get('query_covered'))),
        'R20':('DT1','DT10','pose into conditional contact model',bool(packets.get('DT10',{}).get('outputs')))}
    for eid,r in receipts.items():implementation[eid]=(r['source'],r['target'],r['operator'],bool(r['consumed']))
    registry_path=Path(os.environ.get('TDDT_ORCHESTRATOR_ROOT',Path(__file__).resolve().parents[3]/'TDOC_v20260911_2052'))/'configs/dec_registry.json'
    registry=json.loads(registry_path.read_text())['relations'];relations=[]
    for rule in registry:
        eid=rule['edge_id'];candidate=implementation.get(eid);receipt=receipts.get(eid)
        consumed=bool(candidate and candidate[3]);status='Active' if consumed else 'Conditional' if eid in ('R19','R13','R31') or candidate else 'Registered'
        reason='validated adapter consumer receipt' if receipt and consumed else 'baseline source binding' if consumed else 'no qualified runtime operator/inputs'
        if eid=='R19':reason='DEM contact surface/common vertical datum unqualified; force transfer forbidden'
        if eid=='R13' and not consumed:reason='mechanical shaft power and terminal bus differ; auxiliary load/calibration unknown'
        if eid=='R31':reason='electrical capacity/SoC not calibrated; not contact impact energy'
        record={'edge_id':eid,'source':rule['from_twin'],'target':rule['to_twin'],
            'product':candidate[2] if candidate else rule['product'],'coupling_types':rule['coupling_types'],
            'status':status,'consumed':consumed,'a':int(consumed),'K':None,'W':None,'tau_s':None,
            'reason':reason,'transaction_id':snapshot['transaction_id'],'edge_version':'doc-v3-prototype-v2',
            'specialist_snapshot_hash':specialists['snapshot_hash'],'receipt':deepcopy(receipt),
            'scope':'domain operator execution evidence; no independent-evidence or actuation authority'}
        relations.append(record)
    data['prototype_relations']=relations;data['registered_twin_ids']=['DT'+str(i) for i in range(1,11)]
    state=network_state or RelationState();version=state.observe(now,relations)
    data['topology']={'schema':'DEC-doc-v3-gated-topology-v2','nodes':data['registered_twin_ids'],
        'registered_edges':len(registry),'edges':relations,'active_edge_ids':[r['edge_id'] for r in relations if r['consumed']],
        'gate_semantics':'a is observed routing/applicability gate, never reliability or K','version':version['topology_version']}
    data['weights']={tid:None for tid in data['registered_twin_ids']};data['coupling_details']={r['edge_id']:{t:None for t in r['coupling_types']} for r in relations}
    data['std']={'schema':'DEC-typed-STD-v2','time_s':now,'frame':data['frame'],
        'packet_refs':{tid:{'packet_sha256':digest(p),'time_s':p.get('time_s'),'status':p.get('status'),
        'sample_ids':p.get('sample_ids'),'U':p.get('U'),'Q':p.get('Q'),'V':p.get('V'),'R':p.get('R')} for tid,p in {'DT1':data['twins']['MESA_NAV'],'DT2':data['twins']['WingMPET'],'DT3':data['twins']['MicroMetTwin'],**packets}.items()}}
    data['center_of_consistency']={'schema':'DEC-conditional-consistency-v2','state':'PARTIAL',
        'power_balance':{'residual_W':None,'status':'NOT_EVALUABLE','reason':'auxiliary load unknown; same terminal sample is correlated, not independent evidence'},
        'contact_geometry':{'status':'CONDITIONAL','reason':'map/contact datum unqualified'},
        'timing':{'maximum_specialist_age_s':max([now-p['time_s'] for p in packets.values() if p.get('time_s') is not None] or [0.])},
        'navigation_feedback':'model-only; no map/field overwrite','confidence_gain':None}
    data['hidden_loop']={'lci':None,'assessment':'NOT_QUALIFIED','potential_feedback_pair':['R12','R13'],
        'reason':'R13 not active; graph structure alone cannot establish loop current or stability'}
    data['version_state']=version;data['snapshot_hash']=digest(data);return data


def atomic_snapshot(nav,wing,climate,*,phase,reference,transaction_id,origin,feedback_hash=None,execution_scope="ONLINE_SENSOR"):
    t=float(nav['time_s'])
    if abs(float(wing['time_s'])-t)>1e-9:raise ValueError('non-atomic twin source time')
    if 'climate_input_time_s' in wing:
        if (wing['climate_input_time_s']!=climate.get('time_s')
            or wing.get('climate_input_forcing_sha256')!=climate.get('forcing_sha256')):
            raise ValueError('WingMPET climate inputs differ from the atomic MicroMet snapshot')
    model_only=execution_scope=='OFFLINE_MODEL' and nav.get('model_alignment',{}).get('simulation_only') is True
    if (nav.get('truth_used') and not model_only) or nav.get('GNSS_used') or nav.get('odometry_used') or nav.get('vision_used'):
        raise ValueError('navigation source outside allowed sensor set')
    data={'schema':'TDDT-realtime-atomic-snapshot-v1','transaction_id':transaction_id,
        'time_s':t,'frame':'LOCAL_NED_MISSION_ORIGIN','origin':origin,
        'execution_scope':execution_scope,'phase':phase,'reference':reference,'twins':{'MESA_NAV':nav,'WingMPET':wing,'MicroMetTwin':climate},
        'couplings':[{'source':'MicroMetTwin.wind_ned_m_s','target':'MESA_NAV.initial_wind_prior; not an observation'},
                     {'source':'MicroMetTwin.current_wind/density','target':'WingMPET.current_physical_model_inputs'},
                     {'source':'MESA_NAV.position/velocity/attitude','target':'WingMPET.current_state'},
                     {'source':'WingMPET.reduced_inner_loop','target':'Layer4.reachable_predictions'},
                     {'source':'Layer7.model_residual','target':'Layer2.WingMPET.model_parameters'}],
        'feedback_route_hash':feedback_hash,'navigation_authority':'MESA_MODEL_ALIGNED_OFFLINE' if model_only else 'MESA',
        'constraints':{'max_airspeed_m_s':18.,'max_lean_deg':8.,'max_climb_m_s':1.2,
                       'max_navigation_age_s':.3,'command_lease_s':.5},
        'snapshot_atomic':True,'prior_role':'model/candidate warm start only'}
    # Round-trip rejects NaN and breaks mutable aliases before publication.
    data=json.loads(json.dumps(data,allow_nan=False));data['snapshot_hash']=digest(data)
    return data
