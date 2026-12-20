#!/usr/bin/env python3
"""Audit complete mission views against their immutable recorded episode."""
import argparse,csv,hashlib,json,math,sys
from collections import Counter
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from online_reports.provenance import file_hash
from online_reports.data import digest

def audit(report):
    report=report.resolve();manifest=json.loads((report/'REPORT_MANIFEST.json').read_text());summary=json.loads((report/'MISSION_SUMMARY.json').read_text())
    source=Path(manifest['source']) if 'source' in manifest else Path(manifest['source_files']['cycles.jsonl']['path']).parent
    source=source if (source/'cycles.jsonl').is_file() else source/'evidence'
    result=json.loads((source/'MISSION_RESULT.json').read_text());offline=bool(result.get('independent_offline'))
    checks={};notes={};counts=Counter();rows=0;last=None;first_time=None;closest=None;previous_packet=None;previous_decision=None;previous_tx=None
    for line in (source/'cycles.jsonl').open():
        r=json.loads(line);rows+=1;last=r;time=r['L3']['time_s'];first_time=time if first_time is None else first_time
        s=r['L3']['specialists'];budget=s['energy_mission']
        receipt=r.get('energy_policy_consumed')
        if receipt:
            counts['next_cycle_mission_policy_receipts']+=1
            counts['next_cycle_mission_policy_valid']+=bool(previous_decision and receipt['budget_hash']==previous_decision.get('budget_hash') and receipt['source_transaction_id']==previous_tx)
        previous_decision=r['L5'].get('energy_policy');previous_tx=r['transaction_id']
        if budget:
            counts['budget_available']+=1
            counts['energy_L4_L5_hash_matches']+=r['L5'].get('energy_policy')==budget==r['L4']['dec_assessment'].get('energy_mission')
            counts['budget_digest_matches']+=digest({k:v for k,v in budget.items() if k!='budget_hash'})==budget['budget_hash']
        else:counts['initial_budget_unknown']+=1
        for receipt in s.get('coupling_receipts',[]):
            if receipt['edge_id']=='R13' and receipt.get('consumed'):
                counts['R13_consumed']+=1;p=receipt['source_packet']
                counts['R13_valid']+=digest(p)==receipt['source_packet_hash'] and p==previous_packet and receipt['source_time_s']<time and receipt['consumer_transaction_id']==r['transaction_id']
        previous_packet=s['twins']['DT6']
        if closest is None or abs(time-first_time-158)<closest[0]:closest=(abs(time-first_time-158),time-first_time,(s['twins']['DT5'].get('outputs') or {}).get('energy_delivered_Wh'),r)
        for tid in s['twins']:counts[tid]+=tid in r['L4']['dec_assessment'].get('consumed_twins',[])
        for k in (('GNSS_used','odometry_used','vision_used') if offline else ('GNSS_used','truth_used','odometry_used','vision_used')):counts['forbidden_navigation_inputs']+=bool(r['L2']['navigation'].get(k))
        if offline:counts['explicit_offline_model_alignment']+=bool(r['L2']['navigation'].get('truth_used'))
    with (report/'FULL_EPISODE_HISTORY.csv').open() as f:history=list(csv.DictReader(f))
    duration=float(history[-1]['time_s']);checks['complete_episode_over_400s']=duration>400 and rows>=4000 and result.get('touchdown_confirmed',result.get('mission_complete',False)) is True
    # Offline completion is recorded by its own qualifier, never Native status.
    if offline:checks['complete_episode_over_400s']=duration>400 and rows>=4000 and result['status']=='PASS'
    checks['history_matches_every_source_cycle']=len(history)==rows and math.isclose(duration,last['L3']['time_s']-first_time,abs_tol=1e-6)
    checks['all_seven_consumed_in_L4']=all(counts['DT'+str(i)]>0 for i in range(4,11))
    checks['energy_policy_bound_in_L4_L5']=counts['budget_available']>4000 and counts['energy_L4_L5_hash_matches']==counts['budget_available'] and counts['budget_digest_matches']==counts['budget_available']
    checks['next_cycle_mission_policy_route']=offline or (counts['next_cycle_mission_policy_receipts']>=rows-2 and counts['next_cycle_mission_policy_receipts']==counts['next_cycle_mission_policy_valid'])
    checks['R13_previous_cycle_source_hash_and_time']=counts['R13_consumed']>4000 and counts['R13_consumed']==counts['R13_valid']
    checks['no_forbidden_online_navigation_inputs_offline_model_alignment_separate']=counts['forbidden_navigation_inputs']==0
    checks['all_dedicated_domain_histories_complete']=all(sum(1 for _ in csv.DictReader((report/('DT'+str(i)+'_DOMAIN_HISTORY.csv')).open()))==rows for i in range(4,11))
    checks['page_count_matches_mode']=len(summary['report_pages'])==(36 if offline else 38) and all((report/name).is_file() for name in summary['report_pages'])
    import re
    pages={name:(report/name).read_text() for name in summary['report_pages']}
    from online_reports.evidence_views import has_graph
    checks['every_page_has_a_graph']=all(has_graph(text) for text in pages.values())
    checks['static_UI_English']=all(not re.search(r'[\u0621-\u064a\u067e\u0686\u0698\u06a9\u06af\u06cc]',text) and 'dir="rtl"' not in text for text in pages.values())
    health=list(csv.DictReader((report/'SENSOR_HEALTH_DETAIL.csv').open()))
    checks['health_unknown_preserved_without_fake_calibration']=len(health)==rows and all(v['health_status']=='unknown' and v['calibration_available']=='False' and v['independent_pressure_sample_count']=='' for v in health)
    checks['pressure_samples_not_flat_zero']=len({v['measurement_Pa'] for v in health})>10 and all(float(v['measurement_Pa'])>0 for v in health)
    feet=list(csv.DictReader((report/'LANDING_FOOT_HISTORY.csv').open()))
    checks['all_four_feet_recorded']=len(feet)>0 and all(key in feet[0] for key in ('gap','p2_gap','p3_gap','p4_gap','minimum_foot_gap_m'))
    flow=json.loads((report/'FFD_VISUAL_SCOPE.json').read_text());field=json.loads((report/'FFD_CONSUMED_FIELD.json').read_text())
    if 'runtime_fields' in flow:
        from validate_ffd_runtime import audit as audit_runtime
        runtime=audit_runtime(report);checks['actual_runtime_FFD_fields_and_consumers']=runtime['status']=='PASS';notes['FFD_runtime']=runtime
    else:
        checks['actual_field_hash_and_cell_volume']=flow['consumed_cache']['recorded_hash_verified'] is True and len(field['cell_velocity_samples'])==field['parameters']['nx']*field['parameters']['ny']*field['parameters']['nz']
        checks['CFD_diagnostics_separate_and_complete']=len(flow['diagnostic_cases'])==len({r['phase'] for r in history}) and all(v['status']=='PASS' for v in flow['diagnostic_cases']) and flow['diagnostic_guidance_coupled'] is False and flow['body_mesh_FRD_registration'] is None
    mixed=list(csv.DictReader((report/'ENERGY_MANEUVER_WIND.csv').open()))
    checks['energy_maneuver_context_complete']=len(mixed)==rows and all(k in mixed[0] for k in ('course_rate_rad_s','command_throttle','left_rotor_model_rpm','wind_along_track_m_s','Wh_per_m','Wh_per_turn_rad'))
    activity=json.loads((report/'TWIN_ACTIVITY_METRICS.json').read_text())
    qualification=json.loads((report/('OFFLINE_QUALIFICATION.json' if offline else 'NATIVE_QUALIFICATION.json')).read_text())
    with (report/'TWIN_ACTIVITY_HISTORY.csv').open() as f:activity_rows=list(csv.DictReader(f))
    with (report/'CLOSED_LOOP_EVENTS.csv').open() as f:closed_rows=list(csv.DictReader(f))
    per_cycle=Counter(x['transaction_id'] for x in activity_rows)
    checks['activity_complete_ten_twin_history']=activity['status']=='PASS' and activity['cycles']==rows and len(activity_rows)==rows*10 and len(per_cycle)==rows and all(n==10 for n in per_cycle.values()) and {x['twin_id'] for x in activity_rows}=={'DT'+str(i) for i in range(1,11)}
    checks['activity_full_source_duration']=math.isclose(activity['duration_s'],duration,abs_tol=1e-6) and math.isclose(max(float(x['elapsed_s']) for x in activity_rows),duration,abs_tol=1e-6)
    completed={x['producer_transaction_id'] for x in closed_rows if x['complete_command_loop']=='True'}
    checks['activity_closed_loops_match_independent_qualification']=len(completed)==activity['loops']['strict_completed_command_loops']==qualification['consumed_feedbacks']
    checks['all_report_hashes_match']=all(file_hash(report/f['path'])==f['sha256'] for f in manifest['files'])
    checks['raw_source_hash_matches']=file_hash(source/'cycles.jsonl')==(manifest['source_cycles_sha256'] if 'source_cycles_sha256' in manifest else manifest['source_files']['cycles.jsonl']['sha256'])
    full=json.loads((report/'FULL_EPISODE_SUMMARY.json').read_text());quality=json.loads((report/'LANDING_QUALITY.json').read_text())
    checks['terrain_datum_gap_declared']=full['DEM_contact_surface_qualified'] is False and quality['common_DEM_contact_datum_qualified'] is False
    checks['no_fabricated_impact_certification']=quality['impact_validation'] is None and quality['contact_force_applied_to_plant'] is False
    checks['online_truth_used_for_evaluation_only']=offline or all(h['source_kind']=='SIM_STATE_EVALUATION_ONLY' for h in history)
    checks['offline_no_fake_estimator_accuracy']=not offline or all(not h['horizontal_navigation_error_m'] for h in history)
    budget=last['L3']['specialists']['energy_mission'];checks['final_energy_budget_positive']=budget['remaining_budget_Wh']>0 and budget['accounting_covered'] is True
    notes.update(run_id=result['run_id'],model_id=result['model_id'],rows=rows,duration_s=duration,recorded_mission_status=result['status'],qualification=summary['qualification']['status'],actual_goal_error_m=result.get('actual_goal_error_m'),delivered_Wh=budget['delivered_Wh'],remaining_budget_Wh=budget['remaining_budget_Wh'],energy_at_nearest_158s_Wh=closest[2],nearest_time_s=closest[1],consumption_counts=dict(counts))
    return {'status':'PASS' if all(checks.values()) else 'FAIL','scope':'report/source integrity and energy-policy cooperation; mission navigation qualification is reported separately, never waived','report_directory':str(report),'checks':checks,'observations':notes}

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('report',type=Path);p.add_argument('--output',type=Path,required=True);a=p.parse_args();r=audit(a.report);a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2));raise SystemExit(0 if r['status']=='PASS' else 2)
