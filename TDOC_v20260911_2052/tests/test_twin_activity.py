"""Synthetic transaction fixtures test counters, not flight/model performance."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from online_reports.twin_activity import closure,analyze
from online_reports.data import digest


def fixture(n=4):
    rows=[];receipts=[]
    for i in range(n):
        tx=f'controlled-synthetic-{i}';s={'transaction_id':tx,'time_s':float(i),'twins':{},'specialists':{'feedback_version':i,'power_bias_W':float(i),'twins':{'DT4':{'time_s':0.,'status':'Active' if i==0 else 'Cached','outputs':{'field_sha256':'synthetic-only-field','field_index':0}}}},'prototype_relations':[]}
        s['snapshot_hash']=digest(s);candidate={'candidate_id':'synthetic-candidate','state':[i]};d={'transaction_id':tx,'snapshot_hash':s['snapshot_hash'],'prediction':candidate}
        receipt={'operation':7,'source_transaction_id':tx,'outputs':{'controlled_value':i}};receipt['receipt_hash']=digest(receipt)
        f={'ok':True,'source_transaction_id':tx,'source_snapshot_hash':s['snapshot_hash'],'execution_receipt_hash':receipt['receipt_hash']};base=digest(f)
        u={'source_transaction_id':tx,'source_snapshot_hash':s['snapshot_hash'],'execution_route_hash':base,'power_bias_W':float(i+1)};u['feedback_id']=digest(u)
        f['specialists']={'update':u};f['route_hash']=digest(f)
        rows.append({'transaction_id':tx,'phase':'synthetic_phase','L2':{'navigation':{'feedback_consumed':None},'wing':{}},'L3':s,'L4':{'snapshot_hash':s['snapshot_hash'],'candidates':[candidate]},'L5':d,'L6':{'current_proposal_executed':True,'model_receipt':receipt},'L7':f})
        if i<n-1:receipts.append({'feedback_id':u['feedback_id'],'consumer_transaction_id':f'controlled-synthetic-{i+1}','version':i+1})
    result={'execution_kind':'INDEPENDENT_MODEL_SIMULATION','DEC_TDDT':{'specialist_feedback_consumed':receipts}}
    return rows,result


def test_rows_are_not_complete_loops_without_later_consumption():
    rows,result=fixture();m,events=closure(rows,result,{'checks':{}})
    assert m['recorded_coordinator_passes']==4 and m['strict_completed_command_loops']==3
    result['DEC_TDDT']['specialist_feedback_consumed']=[]
    assert closure(rows,result,{'checks':{}})[0]['strict_completed_command_loops']==0


def test_duplicate_consumption_is_not_an_additional_loop():
    rows,result=fixture();result['DEC_TDDT']['specialist_feedback_consumed']*=2
    m,_=closure(rows,result,{'checks':{}})
    assert m['strict_completed_command_loops']==3 and m['specialist_feedback_consumed']==3


def test_tampered_execution_receipt_cannot_complete_its_loop():
    rows,result=fixture();rows[0]['L6']['model_receipt']['outputs']['controlled_value']=999
    m,_=closure(rows,result,{'checks':{}})
    assert m['strict_completed_command_loops']==2 and m['invalid_routes']


def test_cached_field_reads_do_not_create_new_source_executions():
    rows,result=fixture();summary={'run_id':'CONTROLLED_SYNTHETIC','model_id':'not-a-certificate','mode':'OFFLINE_SE','qualification':{'checks':{}}}
    m,history,*_=analyze(rows,result,summary,{'field_frames':2})
    assert m['twins']['DT4']['observed_source_epochs']==1
    assert m['twins']['DT4']['execution_evidence_count']==2
    assert m['twins']['DT4']['state_cycles']['Cached']==3
    assert len(history)==40 and len(m['twins'])==10
