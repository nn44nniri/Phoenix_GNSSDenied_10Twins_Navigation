#!/usr/bin/env python3
"""Validate recorded DEC producer/consumer and subsequent feedback receipts."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path


def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',', ':'),allow_nan=False).encode()).hexdigest()


def validate(source,*,rows=None,result=None):
    source=Path(source)
    if result is None:result=json.loads((source/'MISSION_RESULT.json').read_text())
    if rows is None:rows=[json.loads(line) for line in (source/'cycles.jsonl').read_text().splitlines()]
    errors=[];produced={};versions={};l4=Counter();l5=Counter();states={};relations=Counter()
    for index,row in enumerate(rows):
        tx=row['transaction_id'];snapshot=row['L3'];specialists=snapshot.get('specialists')
        if not specialists:errors.append(tx+': missing specialist snapshot');continue
        if specialists['transaction_id']!=tx or specialists['time_s']!=snapshot['time_s']:errors.append(tx+': specialist transaction/time')
        if digest({k:v for k,v in specialists.items() if k!='snapshot_hash'})!=specialists['snapshot_hash']:errors.append(tx+': specialist hash')
        assessment=row['L4'].get('dec_assessment') or {}
        if assessment.get('source_snapshot_hash')!=specialists['snapshot_hash']:errors.append(tx+': L4 input hash')
        if row['L5'].get('dec_assessment_consumed')!=assessment:errors.append(tx+': L5 assessment receipt')
        l4.update(assessment.get('consumed_twins',[]));l5.update((row['L5'].get('dec_assessment_consumed') or {}).get('consumed_twins',[]))
        versions[tx]=(index,specialists['feedback_version'])
        for tid,packet in specialists['twins'].items():states.setdefault(tid,Counter())[packet['status']]+=1
        for edge in snapshot.get('prototype_relations',[]):
            if edge.get('consumed'):relations[edge['edge_id']]+=1
        feedback=row['L7'];update=(feedback.get('specialists') or {}).get('update')
        if update:
            fid=update['feedback_id']
            if fid in produced:errors.append(tx+': duplicate update')
            if digest({k:v for k,v in update.items() if k!='feedback_id'})!=fid:errors.append(tx+': update hash')
            if update['source_snapshot_hash']!=snapshot['snapshot_hash']:errors.append(tx+': update snapshot')
            base_route=digest({k:v for k,v in feedback.items() if k not in ('route_hash','specialists')})
            if not feedback['ok'] or update['execution_route_hash']!=base_route:errors.append(tx+': qualified execution route')
            produced[fid]=(index,tx)
    consumed=result.get('DEC_TDDT',{}).get('specialist_feedback_consumed',[]);seen=set()
    for entry in consumed:
        fid=entry['feedback_id'];target=entry['consumer_transaction_id']
        if fid in seen or fid not in produced or target not in versions:errors.append('missing/duplicate feedback receipt '+fid);continue
        seen.add(fid);origin_index=produced[fid][0];target_index,version=versions[target]
        if target_index!=origin_index+1 or entry['version']!=version:errors.append('feedback not consumed by next cycle '+fid)
    all_specialists={f'DT{i}' for i in range(4,11)}
    checks={'driver_mission_complete':result.get('status')=='PASS',
        'all_seven_assessed':all(l4[t]>0 and l5[t]>0 for t in all_specialists),
        'specialist_hash_and_receipt_integrity':not errors,
        'at_least_two_specialist_feedbacks_consumed':len(seen)>=2,
        'at_least_two_baseline_feedbacks_consumed':result.get('consumed_feedback',0)>=2,
        'no_GNSS_truth_navigation':all(not row['L2']['navigation'].get(k,False) for row in rows for k in ('GNSS_used','truth_used','vision_used','odometry_used')),
        'touchdown_and_disarm':result.get('touchdown_confirmed') is True and result.get('disarm_confirmed') is True}
    return {'schema':'DEC-recorded-closed-loop-validation-v1','run_id':result.get('run_id'),
        'status':'PASS' if all(checks.values()) else 'FAIL','source':str(source.resolve()),
        'checks':checks,'errors':errors,'cycles':len(rows),'twin_states':states,'L4_consumed':l4,'L5_consumed':l5,
        'consumed_relations':relations,'specialist_feedbacks_produced':len(produced),'specialist_feedbacks_consumed':len(seen),
        'scope':'recorded software prototype cooperation; no calibrated physics or causal improvement claim'}


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('source',type=Path);parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args();report=validate(args.source);args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2));raise SystemExit(0 if report['status']=='PASS' else 2)
