"""Offline training qualification: no replay proposal receives actuation credit."""
from .data import digest,physical,GEOD


def qualify_replay(rows,result,raw_verified):
    expected=result.get('expected_cycles');phase_counts=result.get('phase_counts') or {}
    specialist=set();valid=True;proposal_only=True;nav=True;feedback=0;received=set()
    by_tx={};versions={};produced={}
    for index,r in enumerate(rows):
        versions[r['transaction_id']]=(index,(r['L3'].get('specialists') or {}).get('feedback_version'))
        by_tx[r['L6'].get('source_transaction_id')]=r['L6'].get('recorded_decision')
        s=r['L3'];p=s.get('specialists') or {}
        valid &= bool(p) and digest({k:v for k,v in p.items() if k!='snapshot_hash'})==p.get('snapshot_hash')
        valid &= digest({k:v for k,v in s.items() if k!='snapshot_hash'})==s.get('snapshot_hash')==r['L4'].get('snapshot_hash')==r['L5'].get('snapshot_hash')
        valid &= r['L4'].get('dec_assessment')==r['L5'].get('dec_assessment_consumed')
        specialist.update((r['L4'].get('dec_assessment') or {}).get('consumed_twins') or [])
        proposal_only &= r['L6'].get('current_proposal_executed') is False and r['L6'].get('execution_kind')=='RECORDED_SOURCE_EXECUTION_ONLY'
        nav &= all(r['L2']['navigation'].get(k) is False for k in ('GNSS_used','truth_used','vision_used','odometry_used'))
        f=(r.get('L7') or {}).get('specialists') or {};u=f.get('update')
        base=r['L7']
        if base.get('ok'):
            valid &= digest({k:v for k,v in base.items() if k!='route_hash'})==base.get('route_hash')
            recorded=by_tx.get(base.get('source_transaction_id')) or {}
            receipt=(r['L6'].get('execution_receipt') or {}).get('correlation') or {}
            valid &= bool(recorded) and recorded.get('snapshot_hash')==base.get('source_snapshot_hash')
            valid &= digest(receipt.get('record') or {})==base.get('receipt_record_hash')
        if u:
            feedback+=1;received.add(u['feedback_id']);produced[u['feedback_id']]=index
            valid &= digest({k:v for k,v in u.items() if k!='feedback_id'})==u['feedback_id']
            valid &= u.get('source_snapshot_hash')==s['snapshot_hash']
            valid &= u.get('execution_route_hash')==digest({k:v for k,v in base.items() if k not in ('route_hash','specialists','execution_semantics')})
    consumed=result.get('DEC_TDDT',{}).get('specialist_feedback_consumed') or []
    unique=[r['feedback_id'] for r in consumed]
    valid &= len(unique)==len(set(unique)) and all(x in received for x in unique)
    for c in consumed:
        target=versions.get(c.get('consumer_transaction_id'))
        valid &= bool(target) and target[0]==produced.get(c['feedback_id'],-2)+1 and target[1]==c.get('version')
    knowledge=result.get('learned_knowledge') or {}
    checks={'driver_completed_without_error':result.get('status')=='PASS' and not result.get('training_error'),
        'complete_recorded_mission_recomputed':bool(rows) and len(rows)==expected==result.get('cycles') and result.get('full_mission_replay') is True,
        'raw_wire_hashes':raw_verified,'ten_twin_assessment':specialist=={f'DT{i}' for i in range(4,11)},
        'snapshot_and_assessment_integrity':valid,'recorded_execution_not_relabelled':proposal_only,
        'approved_navigation_inputs':nav,'specialist_learning_produced_and_consumed':feedback>=2 and len(unique)>=2,
        'learned_knowledge_hash':bool(knowledge) and digest({k:v for k,v in knowledge.items() if k!='knowledge_hash'})==knowledge.get('knowledge_hash'),
        'source_takeoff_to_contact_covered':all(phase_counts.get(x,0)>0 for x in ('vertical_takeoff','cruise_vtol','landing_flare','contact_settle')),
        'source_recorded_disarm':result.get('recorded_disarm_confirmed') is True,
        'source_recorded_touchdown':result.get('recorded_touchdown_confirmed') is True}
    final=physical(rows[-1]) if rows else None;goal=result.get('goal_lonlat');error=None
    if final and goal:error=GEOD.inv(final['longitude_deg'],final['latitude_deg'],*goal)[2]
    return {'schema':'DEC-full-mission-offline-qualification-v1','status':'PASS' if all(checks.values()) else 'FAIL',
        'checks':checks,'required_checks':list(checks),'optional_checks':[],
        'accepted_feedbacks':result.get('accepted_feedback',0),'consumed_feedbacks':result.get('consumed_feedback',0),
        'actual_goal_error_m_independent':error,'real_window_manifests':[],
        'execution_kind':'RECORDED_SENSOR_REPLAY','new_proposals_executed':False,
        'scope':'full offline recomputation/learning; physical outcomes belong to the recorded source mission'}
