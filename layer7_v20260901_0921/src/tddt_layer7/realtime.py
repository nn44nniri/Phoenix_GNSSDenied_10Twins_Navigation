"""Time-matched, command-correlated sensor-domain feedback; never FCU truth aiding."""
import hashlib,json
import numpy as np


def digest(obj):
    return hashlib.sha256(json.dumps(obj,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()


def specialist_feedback(snapshot,forecast,decision,execution_feedback,previous):
    """Electrical hold-predictor residual, distinct from mechanical power error."""
    assessment=forecast.get('dec_assessment')
    if not assessment:return {'status':'Unavailable'}
    packet=snapshot.get('specialists',{}).get('twins',{}).get('DT5',{})
    values=packet.get('outputs') or {};energy=values.get('energy_delivered_Wh');power=values.get('power_observed_W')
    if energy is None or power is None:return {'status':'Conditional','reason':'electrical interval unavailable'}
    current={'source_time_s':packet['time_s'],'energy_J':energy*3600.,'power_W':power,
        'sample_ids':packet['sample_ids'],'transaction_id':snapshot['transaction_id'],
        'bias_W':assessment.get('electrical_model_bias_W',0.)}
    if previous is None:return {'status':'Active','energy_reference':current,'update':None}
    dt=current['source_time_s']-previous['source_time_s']
    if dt<=0 or current['sample_ids']==previous['sample_ids']:return {'status':'Cached','update':None}
    if not execution_feedback.get('ok'):return {'status':'Conditional','reason':'qualified execution feedback pending','update':None}
    if dt>1.:return {'status':'Conditional','reason':'electrical sample gap','energy_reference':current,'update':None}
    predicted=(previous['power_W']+previous['bias_W'])*dt
    residual=current['energy_J']-previous['energy_J']-predicted
    # Reuse the baseline model-adaptation gain; it is an algorithm parameter,
    # never a physical calibration or reliability score.
    bias=float(np.clip(previous['bias_W']+.06*residual/dt,-power,power))
    update={'destination':'next DEC Layer2/Layer4 electrical hold predictor','power_bias_W':bias,
        'source_transaction_id':snapshot['transaction_id'],'source_snapshot_hash':snapshot['snapshot_hash'],
        'execution_route_hash':execution_feedback['route_hash'],'energy_residual_J':residual,
        'sample_ids':current['sample_ids'],'source_time_s':current['source_time_s'],
        'physical_fault_attribution':'UNKNOWN'}
    update['feedback_id']=digest(update)
    return {'status':'Active','update':update,'energy_reference':current,'residual_J':residual,
        'scope':'observed terminal-energy hold model; no Wing-versus-battery equivalence assumption'}


def feedback(nav,receipt,pending,model):
    if not receipt:return {'ok':False,'reason':'receipt_pending'}
    correlation=receipt.get('correlation') or {};record=correlation.get('record') or {}
    context=record.get('context') or {};tx=context.get('transaction_id')
    if correlation.get('available') is not True or correlation.get('record_hash')!=digest(record):
        return {'ok':False,'reason':'bounded_MAVLink_receipt_pending'}
    if (not record.get('transport_write_verified') or not record.get('ordered_stream')
        or not record.get('local_source_contract_verified') or receipt.get('armed') is not True
        or receipt.get('mode') not in ('QHOVER','QSTABILIZE')):
        return {'ok':False,'reason':'Native_execution_not_qualified'}
    if tx not in pending:return {'ok':False,'reason':'unknown_or_already_consumed_command'}
    decision=pending[tx];requested=context.get('requested_gui_state') or {}
    if receipt.get('mode')!=decision.get('mode','QHOVER'):
        return {'ok':False,'reason':'executed_mode_mismatch'}
    from layer6.command_correlation import verified_send_bounds
    if verified_send_bounds(receipt.get('execution_witness') or {},tx) is None:
        return {'ok':False,'reason':'raw_MAVLink_temporal_witness_rejected'}
    if context.get('instance_id')!=decision.get('intake_instance_id'):
        return {'ok':False,'reason':'command_instance_mismatch'}
    if [requested.get(k) for k in ('roll','pitch','throttle','yaw')]!=decision['u_cmd']:
        return {'ok':False,'reason':'executed_command_identity_mismatch'}
    tube=decision['prediction']['prediction_tube'];t=float(nav['time_s'])
    if not tube[0]['time_s']<t<=tube[-1]['time_s']:
        return {'ok':False,'reason':'observation_outside_original_prediction_time'}
    bounds=record.get('plant_time_bounds') or {}
    if not bounds.get('verified') or t<float(bounds['upper_s']):
        return {'ok':False,'reason':'observation_not_after_verified_command_send'}
    times=np.array([row['time_s'] for row in tube]);states=np.array([row['state'] for row in tube])
    predicted=np.array([np.interp(t,times,states[:,j]) for j in range(6)])
    actual=np.array(nav['position_ned_m']+nav['velocity_ned_m_s']);residual=actual-predicted
    age=t-decision['source_time_s'];old=np.array(model['disturbance_ned_m_s2'])
    # Model adaptation from the approved-sensor reconstructed velocity only.
    # No FCU POSITION/VELOCITY/ATTITUDE residual is routed into MESA.
    correction=np.clip(residual[3:]/max(.1,age),-2.,2.)
    update={'disturbance_ned_m_s2':np.clip(old+.06*correction,-2.,2.).tolist(),
        'feedback_version':int(model['feedback_version'])+1,'feedback_source':tx,
        'inner_loop_tau_s':float(model['inner_loop_tau_s'])}
    evidence={'ok':True,'source_transaction_id':tx,'source_snapshot_hash':decision['snapshot_hash'],
        'candidate_id':decision['candidate_id'],'observation_time_s':t,
        'prediction_source_time_s':decision['source_time_s'],'prediction_retimed':False,
        'state_residual':residual.tolist(),'receipt_record_hash':correlation['record_hash'],
        'model_update':update,'destination':'Layer2/model-only','sensor_only':True,
        'FCU_pose_feedback':False,'GNSS_used':False,'actual_u_cmd':decision['u_cmd']}
    evidence['route_hash']=digest(evidence);pending.pop(tx)
    return evidence
