"""Rich Offline-equivalent reports sourced exclusively from a completed Online run."""
from collections import Counter
from datetime import datetime, timezone
import gzip
import html
import json
import math
import os
from pathlib import Path
import shutil
import uuid

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import plotly.io as pio
from plotly.offline import get_plotlyjs
from plotly.subplots import make_subplots

from .data import GEOD, load_json, norm, normalize, physical, rows_from, telemetry_alignment
from .provenance import file_hash, write_json
from .validation import qualify
from .terrain import build_terrain
from .performance import performance
from .route_details import (PHASE_LABELS, PHASE_COLORS, phase_segments, wind_samples,
    sampled_indices, wind_traces, export_route_details, phase_table, phase_viewer, wind_figure)
from .layer3_report import build_network_report


def clean(v):
    if isinstance(v, dict):
        return {str(k): clean(x) for k, x in v.items()}
    if isinstance(v, (list, tuple, np.ndarray)):
        return [clean(x) for x in v]
    if isinstance(v, np.generic):
        return clean(v.item())
    if isinstance(v, float) and not math.isfinite(v):
        return None
    return v


def stats(values):
    values = [v for v in values if v is not None and math.isfinite(v)]
    return dict(zip(('min', 'median', 'p95', 'p99', 'max'), map(float, np.percentile(values, [0, 50, 95, 99, 100])))) if values else None


PAGES = {
    'LAYER2_TWINS_REPORT.html': 'Layer 2: twin participation and provenance',
    'DOMAIN_TWINS_REPORT.html': 'Specialist domain products and validity',
    'LAYER4_MULTI_OBJECTIVE_REPORT.html': 'Layer 4: prediction and multi-objective assessment',
    'LAYER5_DECISION_REPORT.html': 'Layer 5: decisions and consumed knowledge',
    'LAYER6_EXECUTION_REPORT.html': 'Layer 6: execution evidence and authority',
    'LAYER7_SPECIALIST_FEEDBACK_REPORT.html': 'Layer 7: specialist residuals and feedback',
    'OFFLINE_ONLINE_KNOWLEDGE_REPORT.html': 'Offline knowledge and Online consumption',
    'MISSION_MANAGEMENT_DASHBOARD.html': 'Mission management dashboard Online',
    'MISSION_ROUTE_3D.html': 'Complete route over DEM, full orthographic projections, takeoff and landing',
    'LANDING_ENERGY_TIME_REPORT.html': 'Landing accuracy, energy and mission time',
    'LAYER3_DYNAMIC_NETWORK_REPORT.html': 'Layer 3: dynamic ten-twin knowledge network',
    'LAYER4_OPTIMIZATION_2D.html': 'Layer 4: predicted candidate paths',
    'LAYER4_OPTIMIZATION_3D.html': 'Layer 4: prediction tubes in 3D',
    'LAYER4_OPTIMIZATION_TIMELINE.html': 'Layer 4: candidate costs and feasibility',
    'DECISION_ACCURACY_EFFICIENCY_REPORT.html': 'Navigation accuracy and computational cost',
    'VTOL_PHASE_DASHBOARD.html': 'VTOL phases and completion evidence',
    'WIND_CAUSALITY_REPORT.html': 'Wind context and limits of causal inference',
    'SARG_CRP_TREEMAP.html': 'SARG and CRP scenario context',
    'SENSORS_ACTUATORS_REPORT.html': 'Sensors, commands and recorded servo outputs',
    'LAYER7_FEEDBACK_REPORT.html': 'Layer 7: feedback and later consumption',
    'EXECUTION_EVIDENCE_REPORT.html': 'Native qualification and execution evidence',
}


def _page(path, title, figures, summary, extra='', *, figure_titles=None):
    offline=summary.get('mode')=='OFFLINE_SE'
    if offline:title=title.replace('Online','Offline — replay training')
    links = ' · '.join('<a href="' + n + '">' + html.escape(t) + '</a>' for n, t in summary.get('report_pages',PAGES).items())
    qualification = summary['qualification']
    cards = {label: summary.get(key) for label, key in (
        ('Run identifier', 'run_id'), ('Native session', 'native_session_id'), ('Mission result', 'mission_status'),
        ('Cycle count', 'cycle_count'), ('Route distance [m]', 'route_distance_m'),
        ('Control-loop duration [s]', 'flight_duration_s'), ('Final physical destination distance [m]', 'actual_goal_error_m'),
        ('Final estimated destination distance [m]', 'estimated_goal_error_m'),
        ('SITL terminal energy [Wh]', 'energy_used_wh'),
        ('Energy telemetry coverage [s]', 'energy_telemetry_coverage_s'))}
    rows = ''.join('<tr><td>' + html.escape(str(k)) + '</td><td dir="ltr">' + html.escape('Unavailable' if v is None else f'{v:.3f}' if isinstance(v, float) else str(v)) + '</td></tr>' for k, v in cards.items())
    figures_html = ''.join(('<h2 id="route-section-' + str(i) + '">' + html.escape(figure_titles[i]) + '</h2>' if figure_titles else '') +
        pio.to_html(f, include_plotlyjs=False, full_html=False, auto_play=False,
        config={'responsive': True, 'displaylogo': False}) for i, f in enumerate(figures))
    style = '''body{font:15px/1.9 Tahoma,sans-serif;margin:24px;background:#101923;color:#e2ebf5}a{color:#7acbff}nav{padding:14px;background:#1d2a39}table{border-collapse:collapse;max-width:100%;font-size:13px}td,th{border:1px solid #41516a;padding:7px;vertical-align:top}code,pre{direction:ltr;unicode-bidi:embed}select,input{padding:7px;margin:8px}section{padding:16px;background:#182536;margin:20px 0}.badge{border:2px solid #d5b256;padding:12px}#detail-table td{word-break:break-word}summary{cursor:pointer}img{max-width:100%}'''
    explorer = '''<section><h2>Decision-cycle evidence explorer</h2><p>Complete records are available in <a href="RAW_CYCLE_RECORDS.jsonl.gz">raw cycle archive</a> and <a href="DECISION_POINT_DETAILS.json.gz">structured details</a> Physical simulator state is used only for evaluation and never enters navigation.</p><select id="cycle"></select><input id="query" placeholder="Search field name or value"><label><input id="nulls" type="checkbox">Show unavailable values</label><p id="count"></p><table id="detail-table"><thead><tr><th>field</th><th>value</th></tr></thead><tbody></tbody></table></section>
<script>
const d=window.TDDT_CYCLE_INDEX||[],s=document.getElementById('cycle'),q=document.getElementById('query'),n=document.getElementById('nulls'),b=document.querySelector('#detail-table tbody'),loads={};
d.forEach((x,i)=>{const o=document.createElement('option');o.value=i;o.textContent=x.cycle+' — '+x.transaction_id;s.appendChild(o)});
function flat(v,p,a){if(v!==null&&typeof v==='object'){Object.entries(v).forEach(([k,x])=>flat(x,p?p+'.'+k:k,a))}else a.push([p,v])}
function loadChunk(i){if(window.TDDT_DETAIL_CHUNKS[i])return Promise.resolve();if(!loads[i])loads[i]=new Promise((ok,fail)=>{const tag=document.createElement('script');tag.src='assets/details_'+String(i).padStart(4,'0')+'.js';tag.onload=ok;tag.onerror=fail;document.head.appendChild(tag)});return loads[i]}
async function show(){const selected=Number(s.value)||0,meta=d[selected],a=[];if(!meta){b.replaceChildren();return}document.getElementById('count').textContent='Loading this cycle’s recorded details…';try{await loadChunk(meta.chunk)}catch(e){document.getElementById('count').textContent='Could not load cycle details. Keep the assets directory alongside the report.';return}if((Number(s.value)||0)!==selected)return;flat(window.TDDT_DETAIL_CHUNKS[meta.chunk][meta.offset],'',a);b.replaceChildren();let count=0;for(const [k,v] of a){if(v===null&&!n.checked)continue;if(!(k+' '+String(v)).toLowerCase().includes(q.value.toLowerCase()))continue;const tr=document.createElement('tr');for(const x of [k,v===null?'Unavailable':String(v)]){const td=document.createElement('td');td.textContent=x;tr.appendChild(td)}b.appendChild(tr);count++}document.getElementById('count').textContent=count+' field';}
s.addEventListener('change',show);q.addEventListener('input',show);n.addEventListener('change',show);show();
</script>'''
    scope_text=('training Offline full mission from sensors recorded; commands L5 re-proposed performed and execution not performed. L6 and results physical belonging to mission sources.' if offline else 'New SITL execution using accepted Offline knowledge. Physical reference state is reserved for independent evaluation.')
    twin_text=' | '.join(k+': '+str(sum(v.values())) for k,v in (summary.get('DEC_TDDT',{}).get('twin_states') or {}).items())
    body = f'''<!doctype html><html lang="en" dir="ltr"><meta charset="utf-8"><title>{html.escape(title)}</title><style>{style}</style>
<script src="assets/plotly.min.js"></script><script src="assets/explorer_data.js"></script>
<h1>{html.escape(title)}</h1><nav>{links}</nav><p class="badge">Mission result: {html.escape(str(summary['mission_status']))}; Post-run qualification: <strong>{qualification['status']}</strong>. Report generation does not imply mission acceptance.</p>
<table>{rows}</table><p>{scope_text}</p><p>Report scope: {html.escape(str(summary.get('report_scope','OFFLINE_TRAINING')))}. {html.escape(str(summary.get('failure_reason') or ''))}</p><p>Recorded twin participation: {html.escape(twin_text)}</p><p>Unavailable values remain unknown. Plots and evidence exploration work without Internet access.</p>{extra}{figures_html}{explorer}</html>'''
    path.write_text(body, encoding='utf-8')


def _lines(df, fields, title, *, x='flight_elapsed_s', unit=''):
    f = go.Figure()
    for col in fields:
        if col in df:
            f.add_trace(go.Scatter(x=df[x].tolist(), y=df[col].tolist(), name=col, mode='lines', connectgaps=False))
    f.update_layout(title=title, xaxis_title='Time since control start [s]', yaxis_title=unit,
                    template='plotly_dark', height=520, legend={'orientation': 'h'})
    return f


def _table_figure(obj, title):
    f = go.Figure(go.Table(header={'values': ['metric', 'value']},
        cells={'values': [list(obj), [json.dumps(clean(v), ensure_ascii=False) for v in obj.values()]]}))
    f.update_layout(title=title, template='plotly_dark', height=max(450, min(1800, len(obj) * 36)))
    return f


def _coverage(out, offline_dir):
    names = [p.name for p in Path(offline_dir).glob('*') if p.is_file()] if offline_dir else []
    coverage = []
    limited = {'WIND_CAUSALITY_METRICS.json': 'No same-command no-wind experiment was performed in Native; causal effect is unavailable.',
               'WIND_CAUSALITY_REPORT.html': 'Wind context and limits of causal inference',
               'SARG_CRP_TREEMAP.html': 'SARG and CRP scenario context',
               'SARG_CRP_RELATION.csv': 'Offline prior identity, not Online scenario selection.',
               'ENERGY_HISTORY.csv': 'SITL battery telemetry and model power are separate; no measured hardware energy claim.'}
    for name in names:
        target='NATIVE_QUALIFICATION.json' if name=='OFFLINE_QUALIFICATION.json' else name
        coverage.append({'offline_artifact': name, 'online_artifact': target,
            'created': (out / target).is_file(),
            'semantics': limited.get(name, 'Online same-session data; source semantics documented in DATA_AVAILABILITY.json')})
    return {'schema': 'TDOC-offline-online-report-equivalence-v1', 'artifacts': coverage,
            'all_offline_artifact_names_covered': all(x['created'] for x in coverage),
            'same_file_names_do_not_imply_same_control_or_validation_contract': True}


def _archive_native_session(evidence, sid):
    """Copy the completed, matching session so later resets cannot erase its evidence."""
    target = evidence / 'native_session'
    if target.exists():
        return
    for observation in rows_from(evidence / 'windows/native_observations.jsonl'):
        health = observation.get('health') or {}
        if health.get('session_id') != sid:
            continue
        session = Path(health.get('session_dir', ''))
        if session.is_dir() and session.name == sid:
            shutil.copytree(session, target)
            write_json(evidence / 'native_session_archive.json', {'native_session_id': sid,
                'copied_from': str(session), 'scope': 'post-flight copy, original files untouched',
                'files': {p.relative_to(target).as_posix(): file_hash(p) for p in target.rglob('*') if p.is_file()}})
        return


def generate(source, out, *, evidence=None, config=None):
    source, out = Path(source).resolve(), Path(out).resolve()
    if out == source or out.is_relative_to(source):
        raise ValueError('Reports must not overwrite or be nested inside Native source evidence')
    if config is not None:
        offline = (config.package_root / 'reports/offline').resolve()
        if out == offline or out.is_relative_to(offline):
            raise ValueError('Online reporting must never overwrite Offline reports')
    evidence = Path(evidence or source.parent).resolve()
    result = load_json(source / 'MISSION_RESULT.json')
    offline=result.get('mode')=='OFFLINE_SE'
    if config is not None and hasattr(config,'reports_root'):
        forbidden=(config.reports_root/('online' if offline else 'offline')).resolve()
        if out==forbidden or out.is_relative_to(forbidden):raise ValueError('Offline/Online report destination conflicts with evidence mode')
    out.mkdir(parents=True, exist_ok=True)
    if result.get('native_session_id') and not offline:
        _archive_native_session(evidence, result['native_session_id'])
    rows = list(rows_from(source / 'cycles.jsonl'))
    if result.get('execution_kind')=='INDEPENDENT_MODEL_SIMULATION':
        from .model_reports import generate as model_generate
        return model_generate(source,out,rows,result,config)
    from .dec_report import build as build_dec_report
    dec_report = build_dec_report(rows, result, out)
    samples, counts, final_wire, raw_verified = telemetry_alignment(rows, source / 'telemetry_wire.jsonl')
    timeline, candidates, details, pulses = normalize(rows, result, samples)
    df = pd.DataFrame(timeline) if timeline else pd.DataFrame(columns=['cycle', 'transaction_id', 'flight_elapsed_s'])
    cdf = pd.DataFrame(candidates) if candidates else pd.DataFrame(columns=['cycle', 'candidate_id', 'feasible'])
    preservation = load_json(evidence / 'preservation.json')
    expected_goal = None
    if config is not None and result.get('requested_hover_seconds') is None:
        region = load_json(config.package_root / 'region/region_v1.geojson')
        expected_goal = next(f['geometry']['coordinates'] for f in region['features'] if f['properties'].get('feature_role') == 'destination')
    if offline:
        from .offline_validation import qualify_replay
        qualification=qualify_replay(rows,result,raw_verified)
        write_json(out/'OFFLINE_QUALIFICATION.json',qualification)
    else:qualification = qualify(rows, result, samples, final_wire, raw_verified, evidence, preservation, expected_goal)
    if dec_report and not offline:
        from validate_dec_mission import validate as validate_dec_mission
        closed_loop=validate_dec_mission(source,rows=rows,result=result)
        write_json(out / 'DEC_CLOSED_LOOP_VALIDATION.json', closed_loop)
        qualification['checks']['DEC_specialist_closed_loop']=closed_loop['status']=='PASS'
        qualification['required_checks'].append('DEC_specialist_closed_loop')
        if closed_loop['status']!='PASS':qualification['status']='FAIL'
    initial_t = timeline[0]['source_time_s'] if timeline else None
    duration = timeline[-1]['flight_elapsed_s'] if timeline else 0.
    result_goal = qualification.get('actual_goal_error_m_independent')
    route_length = 0.
    previous = None
    for x in timeline:
        if x['physical_lon_deg'] is not None:
            if previous is not None:
                route_length += GEOD.inv(previous['physical_lon_deg'], previous['physical_lat_deg'], x['physical_lon_deg'], x['physical_lat_deg'])[2]
            previous = x
    energy_covered = timeline[-1]['energy_covered_duration_s'] if timeline else 0.
    summary = {'schema': 'TDOC-native-online-mission-summary-v1', 'run_id': out.parent.name,
        'execution_run_id':result.get('run_id'),'report_revision':out.name,
        'generated_utc': datetime.now(timezone.utc).isoformat(), 'mode': 'OFFLINE_SE' if offline else 'ONLINE_JSBSIM',
        'source_directory': str(source), 'native_session_id': result.get('native_session_id'),
        'model_id': result.get('model_id'), 'mission_status': result.get('status', 'BLOCKED'),
        'driver_error': result.get('error'), 'qualification': qualification, 'cycle_count': len(rows),
        'cycles_completed': len(rows), 'flight_duration_s': duration, 'source_start_s': initial_t,
        'route_distance_m': result.get('route_distance_m'), 'realized_route_distance_m': route_length,
        'goal_lonlat': result.get('goal_lonlat'), 'actual_goal_error_m': result_goal,
        'estimated_goal_error_m': result.get('estimated_goal_error_m'), 'goal_tolerance_m': 25.,
        'mission_complete': qualification['status'] == 'PASS',
        'touchdown_reached': qualification['checks'].get('physical_contact_and_stationary'),
        'disarm_confirmed': qualification['checks'].get('FCU_disarmed'),
        'accepted_feedback': qualification['accepted_feedbacks'], 'consumed_feedback': qualification['consumed_feedbacks'],
        'raw_message_counts': dict(counts), 'preservation': preservation,
        'profile_scope': 'full sensor replay training; current proposals not actuated' if offline else 'Native sensor VTOL prototype; profile-bound Offline knowledge; no vision/odometry/GNSS navigation',
        'reporting_only': True, 'current_control_state_changed_by_reporting': False,
        'energy_telemetry_coverage_s': energy_covered,
        'energy_telemetry_covered_wh': timeline[-1]['telemetry_energy_integral_covered_wh'] if timeline else None,
        'energy_used_wh': timeline[-1]['telemetry_energy_integral_covered_wh'] if timeline and duration > 0 and energy_covered / duration >= .95 else None,
        'energy_source': 'SITL AP_BattMonitor telemetry; independent of Wing SOC=1 assumption',
        'full_formalism_verified': False}
    from .dynamic_domains import PAGES as DYNAMIC_PAGES
    from .mission_views import PAGES as VIEW_PAGES,DOMAIN_PAGES
    from .insights import PAGES as INSIGHT_PAGES
    summary['report_pages']={**PAGES,**(DYNAMIC_PAGES if dec_report else {}),**(VIEW_PAGES if dec_report else {}),**({n:t for n,(_,t,_) in DOMAIN_PAGES.items()} if dec_report else {})}
    if dec_report:
        summary['report_pages'].update(INSIGHT_PAGES)
        from .twin_activity import PAGES as ACTIVITY_PAGES
        summary['report_pages'].update(ACTIVITY_PAGES)
    if not offline:
        summary['report_scope']='FULL_MISSION' if result.get('touchdown_confirmed') and result.get('disarm_confirmed') else ('PARTIAL_MISSION' if rows else 'STARTUP_DIAGNOSTICS')
        summary['failure_reason']=result.get('error')
        if not rows and getattr(config,'profile',None)=='dec_tddt_10twin':
            from .twin_activity import PAGES as ACTIVITY_PAGES
            summary['report_pages'].update({**DYNAMIC_PAGES,**VIEW_PAGES,**{n:title for n,(_,title,_) in DOMAIN_PAGES.items()},**INSIGHT_PAGES,**ACTIVITY_PAGES})
    summary['offline_training']=result.get('learned_knowledge') if offline else (result.get('DEC_TDDT') or {}).get('offline_knowledge_consumed')
    summary['execution_kind']=result.get('execution_kind','LIVE_SITL')
    if dec_report:
        summary['DEC_TDDT'] = dec_report[0]
        summary['DEC_TDDT_report_html'] = dec_report[1]
    availability = {'schema': 'TDOC-online-data-availability-v1',
        'navigation': {'available': bool(rows), 'source': 'MESA approved sensors'},
        'physical_pose': {'available': any(x['physical_lon_deg'] is not None for x in timeline), 'scope': 'validation/display only'},
        'candidate_FF_verified': {'available': False, 'reason': 'Realtime reduced candidates have no old FF verification certificate'},
        'seven_objective_costs': {'available': False, 'reason': 'Current MPC exposes scalar cost, not the legacy seven objectives'},
        'wind_counterfactual': {'available': False, 'reason': 'No same-command no-wind Native experiment was run'},
        'Online_CRP_SARG_selection': {'available': False, 'reason': 'Only compatible Offline prior context is loaded'},
        'terrain_constraint_execution': {'available': False, 'reason': 'This realtime control profile does not certify terrain/obstacle constraints'},
        'energy': {'available': energy_covered > 0, 'coverage_s': energy_covered, 'source': summary['energy_source']},
        'temperature_humidity_pressure_in_snapshot': {'available': False, 'reason': 'Not published by current realtime climate packet'},
        'physical_weather_application': {'scope': 'Native adapter horizontal wind parameter readbacks only; no full atmosphere equivalence claim'}}
    energy_quality = {'schema': 'TDOC-native-online-energy-data-quality-v1',
        'telemetry_source': summary['energy_source'],
        'hardware_energy_measurement': False, 'energy_budget_certified': False,
        'WingMPET_SOC_input': 1.0, 'battery_telemetry_used_by_MPC': False,
        'energy_budget_used_by_mission_decision': bool(rows and (rows[-1]['L5'].get('energy_policy') or {}).get('budget_hash')),
        'decision_scope': 'DT5 route budget is consumed by L4/L5 mission policy and next-cycle contingency; tracking MPC scalar cost remains unchanged',
        'telemetry_integral_wh': summary['energy_used_wh'],
        'Wing_model_power_integral_wh': timeline[-1]['model_power_integral_wh'] if timeline else None,
        'battery_remaining_final_pct': timeline[-1]['battery_remaining_pct'] if timeline else None,
        'zero_remaining_reported_during_run': any(x['battery_remaining_pct'] == 0 for x in timeline),
        'interpretation': 'AP_BattMonitor SITL and WingMPET use different energy models; do not interpret either as calibrated hardware energy or MPC energy feasibility.'}
    l4 = {'schema': 'TDOC-native-online-layer4-v1', 'candidate_records': len(candidates),
        'decision_points': len(rows), 'feasible_ratio': float(cdf.feasible.mean()) if not cdf.empty else None,
        'verified_ratio': None, 'pareto_rank_1_ratio': None, 'FF_certificate_available': False,
        'scalar_cost_statistics': stats([c['scalar_cost'] for c in candidates]),
        'FMU_feasible_false_cycles': sum(x.get('FMU_vtol_feasible') == 0 for x in timeline),
        'semantics': 'limited reduced-model feasibility; differs from physical FMU vtol_feasible'}
    metrics = {'schema': 'TDOC-native-online-accuracy-efficiency-v1', 'actual_destination_error_m': result_goal,
        'navigation_horizontal_error_m': stats([x['navigation_position_error_horizontal_m'] for x in timeline]),
        'navigation_velocity_error_m_s': stats([x['navigation_velocity_error_m_s'] for x in timeline]),
        'L7_sensor_prediction_position_residual_m': stats([x['l7_position_residual_m'] for x in timeline]),
        'L7_sensor_prediction_velocity_residual_m_s': stats([x['l7_velocity_residual_m_s'] for x in timeline]),
        'cycle_wall_s': stats([x['cycle_wall_s'] for x in timeline]),
        'source_interval_s': stats([x['source_interval_s'] for x in timeline]),
        'cycles_over_100ms': sum(x['cycle_wall_s'] > .1 for x in timeline),
        'realized_route_distance_m': route_length, 'duration_s': duration,
        'mean_route_speed_m_s': route_length / duration if duration else None,
        'energy_used_wh': summary['energy_used_wh'],
        'wh_per_km': summary['energy_used_wh'] / (route_length / 1000.) if summary['energy_used_wh'] is not None and route_length else None,
        'physical_truth_used_for_control': False,
        'prediction_residual_is_sensor_domain_not_truth': True}
    perf = performance(timeline, result, qualification, final_wire, summary)
    export_route_details(out, df, perf)
    terrain, terrain_grid, terrain_route = build_terrain(out, evidence, timeline, rows, result, config)
    availability['terrain_visualization'] = {'available': terrain['available'],
        'source': terrain.get('source_raster'), 'reason': terrain.get('reason'), 'used_for_control': False}
    summary['landing_energy_time'] = perf
    summary['terrain_visualization_available'] = terrain['available']
    phases = list(dict.fromkeys(x['phase'] for x in timeline))
    phase_metrics = {'schema': 'TDOC-native-online-vtol-phase-v1', 'phases_seen': phases,
        'phase_counts': dict(Counter(x['phase'] for x in timeline)),
        'takeoff_physical': qualification['checks'].get('actual_takeoff'),
        'contact_physical': qualification['checks'].get('physical_contact_and_stationary'),
        'upright_physical': qualification['checks'].get('upright_after_landing'),
        'disarmed': qualification['checks'].get('FCU_disarmed'),
        'all_11_original_control_phases_certified': False,
        'startup_and_DISARM_are_lifecycle_events_not_invented_control_cycles': True}
    mpc = {'schema': 'TDOC-native-online-MPC-participation-v1', 'cycle_count': len(rows),
        'layer4_invoked': len(rows), 'layer5_invoked': len(rows),
        'cycles_with_multiple_candidates': sum(x['l4_candidate_count'] > 1 for x in timeline),
        'cycles_with_one_candidate': sum(x['l4_candidate_count'] == 1 for x in timeline),
        'FINAL_guard_passed': sum(x['l5_final_gate'] is True for x in timeline),
        'L6_intake_accepted': sum(x['l6_intake_ok'] is True for x in timeline),
        'L7_accepted': qualification['accepted_feedbacks'], 'L7_consumed_unique': qualification['consumed_feedbacks'],
        'semantics': 'realtime finite-candidate MPC/guards, not full legacy qLPV/PSF certification'}
    wind = {'schema': 'TDOC-native-online-wind-context-v1', 'samples': len(rows),
        'counterfactual_available': False, 'wind_causal_effect_verified': False,
        'max_counterfactual_displacement_m': None, 'final_counterfactual_displacement_m': None,
        'model_wind_speed_m_s': stats([x['wind_speed_m_s'] for x in timeline]),
        'interpretation': 'Recorded climate model and tracking errors; no causal no-wind comparison is fabricated'}
    offline_root = config.reports_root / 'offline/mission' if config and not offline else None
    prior_summary = load_json(offline_root / 'MISSION_SUMMARY.json') if offline_root else {}
    prior = prior_summary.get('reference_route') or {}
    prior_context = {'schema': 'TDOC-native-online-prior-context-v1',
        'scenario_id': prior.get('scenario_id'), 'crp_id': prior.get('crp_id'),
        'offline_cycles': prior_summary.get('cycles_completed'),
        'source': 'existing Offline prior metadata, not Online scenario selection',
        'Online_context_classification_available': False}
    analytics = {'schema': 'TDOC-native-online-mission-analytics-v1', 'summary': summary,
        'layer4': l4, 'accuracy_efficiency': metrics, 'mpc_participation': mpc,
        'vtol': phase_metrics, 'wind': wind, 'sarg_crp': prior_context,
        'landing_energy_time': perf, 'terrain': terrain}
    for name, value in {'MISSION_SUMMARY.json': summary, 'MISSION_ANALYTICS.json': analytics,
        'LAYER4_OPTIMIZATION_SUMMARY.json': l4, 'DECISION_ACCURACY_EFFICIENCY.json': metrics,
        'MPC_PARTICIPATION.json': mpc, 'VTOL_PHASE_METRICS.json': phase_metrics,
        'WIND_CAUSALITY_METRICS.json': wind, 'DATA_AVAILABILITY.json': availability,
        'ENERGY_DATA_QUALITY.json': energy_quality,
        'LANDING_ENERGY_TIME_METRICS.json': perf,
        'NATIVE_QUALIFICATION.json': qualification, 'OFFLINE_PRIOR_CONTEXT.json': prior_context}.items():
        write_json(out / name, clean(value))
    pd.DataFrame(perf['phases'], columns=['phase', 'start_s', 'end_s', 'duration_s', 'samples',
        'telemetry_energy_covered_wh', 'energy_coverage_s', 'energy_coverage_fraction', 'energy_used_wh',
        'Wing_model_energy_wh']).to_csv(out / 'PHASE_PERFORMANCE.csv', index=False)
    df.to_csv(out / 'MISSION_TIMELINE.csv', index=False)
    cdf.to_csv(out / 'LAYER4_CANDIDATES.csv', index=False)
    if timeline:
        groups = {'PHASE_HISTORY.csv': ['cycle', 'flight_elapsed_s', 'phase', 'phase_id', 'l5_mode', 'l6_mode_observed', 'l6_armed_observed'],
            'ROUTE_HISTORY.csv': [k for k in df if any(v in k for v in ('north', 'east', 'height', 'lon_deg', 'lat_deg', 'goal_distance', 'position_error', 'altitude'))],
            'CLIMATE_HISTORY.csv': [k for k in df if any(v in k for v in ('wind_', 'density', 'climate_', 'temperature', 'humidity', 'pressure_pa'))],
            'ENERGY_HISTORY.csv': [k for k in df if any(v in k for v in ('power', 'energy', 'battery', 'SOC'))],
            'ACTUATOR_HISTORY.csv': [k for k in df if any(v in k for v in ('servo', 'pilot_cmd', 'motor_command', 'l5_mode', 'l6_mode', 'l6_armed', 'rate_rad', 'vtol_'))]}
        for name, columns in groups.items():
            columns = list(dict.fromkeys(['cycle', 'flight_elapsed_s'] + columns))
            df[columns].to_csv(out / name, index=False)
    else:
        for name in ('PHASE_HISTORY.csv', 'ROUTE_HISTORY.csv', 'CLIMATE_HISTORY.csv', 'ENERGY_HISTORY.csv', 'ACTUATOR_HISTORY.csv'):
            pd.DataFrame(columns=['cycle', 'flight_elapsed_s']).to_csv(out / name, index=False)
    pd.DataFrame(pulses, columns=['cycle', 'flight_elapsed_s', 'layer', 'transaction_id', 'status', 'semantics']).to_csv(out / 'EXTERNAL_LAYER_RETURN_PULSES.csv', index=False)
    pd.DataFrame([prior_context]).to_csv(out / 'SARG_CRP_RELATION.csv', index=False)
    # Per-cycle scalar details, with every channel retaining its own name/frame.
    detail_frame = pd.json_normalize(details, sep='.') if details else pd.DataFrame(columns=['cycle', 'transaction_id'])
    detail_frame.drop(columns=[k for k in detail_frame.columns
        if k.endswith('candidate_summaries') or k.endswith('selected_original_prediction_tube')], errors='ignore').to_csv(out / 'MISSION_DETAIL_TIMESERIES.csv', index=False)
    for name, value in [('DECISION_POINT_DETAILS.json.gz', details), ('EXTERNAL_LAYER_RETURN_PULSES.json.gz', pulses)]:
        with gzip.open(out / name, 'wt', encoding='utf-8') as stream:
            json.dump(clean(value), stream, ensure_ascii=False, separators=(',', ':'), allow_nan=False)
    if (source / 'cycles.jsonl').exists():
        with (source / 'cycles.jsonl').open('rb') as src, gzip.open(out / 'RAW_CYCLE_RECORDS.jsonl.gz', 'wb') as dst:
            shutil.copyfileobj(src, dst)
    else:
        with gzip.open(out / 'RAW_CYCLE_RECORDS.jsonl.gz', 'wb'):
            pass
    assets = out / 'assets'; assets.mkdir(exist_ok=True)
    (assets / 'plotly.min.js').write_text(get_plotlyjs(), encoding='utf-8')
    index = []
    for start in range(0, len(details), 64):
        chunk = start // 64
        group = details[start:start + 64]
        payload = json.dumps(clean(group), ensure_ascii=False, separators=(',', ':'), allow_nan=False).replace('<', chr(92) + 'u003c')
        (assets / ('details_%04d.js' % chunk)).write_text('window.TDDT_DETAIL_CHUNKS[' + str(chunk) + ']=' + payload + ';', encoding='utf-8')
        index.extend({'cycle': d['cycle'], 'transaction_id': d['transaction_id'], 'chunk': chunk, 'offset': i}
                     for i, d in enumerate(group))
    (assets / 'explorer_data.js').write_text('window.TDDT_DETAIL_CHUNKS={};window.TDDT_CYCLE_INDEX=' + json.dumps(index, ensure_ascii=False,
        separators=(',', ':'), allow_nan=False) + ';', encoding='utf-8')
    _render(out, df, cdf, summary, metrics, l4, phase_metrics, wind, prior_context, energy_quality,
            perf, terrain, terrain_grid, terrain_route)
    build_network_report(out, rows, summary, _page, PAGES['LAYER3_DYNAMIC_NETWORK_REPORT.html'])
    from .domain_pages import render
    render(out,rows,result,summary,_page,_lines,_table_figure)
    write_json(out / 'CSV_SCHEMA.json', {'columns': list(df.columns),
        'physical_fields': 'independent validation only', 'navigation_fields': 'MESA current sensor state',
        'nulls': 'unavailable, never auto-zero-filled', 'power': summary['energy_source']})
    from .dynamic_domains import build as build_dynamic
    if dec_report:build_dynamic(out,rows,result,summary,config,_page,_lines)
    if dec_report:
        from .mission_views import build as build_views
        build_views(out,rows,result,summary,config,_page,evidence)
    if dec_report:
        from .twin_activity import build as build_activity
        if rows:
            build_activity(out,rows,result,summary)
        else:
            summary['activity_report']={'status':'UNAVAILABLE','reason':'No recorded mission cycles; startup/control failed before first completed cycle','completed_command_loops':0}
            write_json(out/'TWIN_ACTIVITY_METRICS.json',summary['activity_report'])
            from .twin_activity import PAGES as activity_pages
            summary.setdefault('report_pages',{}).update(activity_pages)
            for name,title in activity_pages.items():
                (out/name).write_text('<!doctype html><html lang="en"><meta charset="utf-8"><title>'+title+'</title><h1>'+title+'</h1><p>Unavailable: no completed mission cycles were recorded. The mission remains FAIL; no activity or successful command loops are inferred.</p><a href="MISSION_MANAGEMENT_DASHBOARD.html">Mission dashboard</a></html>')
    # A startup failure has diagnostic pages but cannot contain route or
    # takeoff/landing history. Every advertised link must still be usable.
    if not rows:
        for name,title in summary['report_pages'].items():
            if not (out/name).exists():
                _page(out/name,title,[],summary,'<p>Unavailable: no mission control cycles were recorded.</p>')
    equivalence = _coverage(out, offline_root)
    write_json(out / 'REPORT_EQUIVALENCE.json', equivalence)
    write_json(out / 'MISSION_SUMMARY.json',clean(summary))
    artifacts = [{'path': p.relative_to(out).as_posix(), 'bytes': p.stat().st_size, 'sha256': file_hash(p)}
                 for p in sorted(out.rglob('*')) if p.is_file() and p != out / 'REPORT_MANIFEST.json']
    write_json(out / 'REPORT_MANIFEST.json', {'schema': 'DEC-profile-report-manifest-v2','mode':summary['mode'],'twin_count':len((summary.get('DEC_TDDT') or {}).get('twin_states',{})),
        'native_session_id': result.get('native_session_id'), 'model_id': result.get('model_id'),
        'source_files': {p.name: {'path': str(p), 'sha256': file_hash(p)} for p in
            (source / 'cycles.jsonl', source / 'telemetry_wire.jsonl', source / 'MISSION_RESULT.json') if p.exists()},
        'report_generator_sources': {p.name: file_hash(p) for p in Path(__file__).parent.glob('*.py')},
        'terrain_source': {k: terrain.get(k) for k in ('source_raster', 'source_sha256', 'binding_sha256_verified')},
        'files': artifacts, 'qualification_status': qualification['status'],
        'all_offline_artifact_names_covered': equivalence['all_offline_artifact_names_covered']})
    return summary


def _terrain_figure(df, terrain, grid, terrain_route, summary):
    """Plot original MSL values; never drape or raise a route to hide DEM mismatch."""
    fig = go.Figure()
    if grid:
        fig.add_trace(go.Surface(x=grid['east_m'], y=grid['north_m'], z=grid['elevation_msl_m'],
            name='elevations terrain DEM', colorscale='Earth', opacity=.87, connectgaps=False,
            showlegend=True, colorbar={'title': 'DEM [m MSL]', 'x': 1.02, 'len': .65},
            contours={'z': {'show': True, 'color': '#6d7761', 'width': 1}},
            hovertemplate='E=%{x:.1f} m<br>N=%{y:.1f} m<br>DEM=%{z:.2f} m MSL<extra>DEM</extra>'))
    seen = set()
    for a, b, phase in phase_segments(df):
        # Keep repeated occurrences separate; include the next boundary point.
        q = df.iloc[a:min(b+1, len(df))]
        fig.add_trace(go.Scatter3d(x=q.physical_east_m, y=q.physical_north_m,
            z=q.physical_altitude_msl_m, mode='lines', line={'color': PHASE_COLORS.get(phase, '#13cce4'), 'width': 6},
            name=PHASE_LABELS.get(phase, phase), showlegend=phase not in seen, legendgroup='phase-'+phase,
            customdata=q[['flight_elapsed_s', 'cycle']],
            hovertemplate='E=%{x:.2f} m<br>N=%{y:.2f} m<br>CG=%{z:.2f} m MSL<br>t=%{customdata[0]:.2f} s<br>cycle=%{customdata[1]}<extra>%{fullData.name}</extra>'))
        seen.add(phase)
    origin_msl = terrain.get('origin_altitude_msl_m')
    if origin_msl is not None:
        fig.add_trace(go.Scatter3d(x=df.navigation_east_m, y=df.navigation_north_m,
            z=origin_msl-df.navigation_down_m, mode='lines', line={'color': '#ffffff', 'width': 3, 'dash': 'dash'},
            visible='legendonly', name='estimate MESA in reference MSL origin'))
    points = df[['physical_east_m', 'physical_north_m', 'physical_altitude_msl_m']].dropna()
    if not points.empty:
        for point, label, color in [(points.iloc[0], 'start recording route', '#ffffff'), (points.iloc[-1], 'last cycle after from landing', '#ff4f64')]:
            fig.add_trace(go.Scatter3d(x=[point.iloc[0]], y=[point.iloc[1]], z=[point.iloc[2]],
                mode='markers', marker={'size': 6, 'color': color}, name=label))
    if terrain.get('origin_lonlat') and summary.get('goal_lonlat') and terrain.get('goal_terrain_elevation_msl_m') is not None:
        bearing, _, distance = GEOD.inv(*terrain['origin_lonlat'], *summary['goal_lonlat'])
        fig.add_trace(go.Scatter3d(x=[distance*math.sin(math.radians(bearing))], y=[distance*math.cos(math.radians(bearing))],
            z=[terrain['goal_terrain_elevation_msl_m']], mode='markers', marker={'size': 7, 'color': '#ee35f1', 'symbol': 'diamond'},
            name='coordinates destination on DEM; reference horizontal'))
    span = max(df.physical_east_m.max()-df.physical_east_m.min(), df.physical_north_m.max()-df.physical_north_m.min(), 1.)
    arrows, _, _ = wind_traces(wind_samples(df), sampled_indices(df), span_m=span)
    for trace in arrows:
        fig.add_trace(trace)
    fig.update_layout(title='map terrain and route phases flight; elevations original, without displacement or exaggeration',
        template='plotly_dark', height=1050, margin={'l': 15, 'r': 150, 't': 90, 'b': 180},
        legend={'orientation': 'h', 'entrywidth': 350, 'entrywidthmode': 'pixels',
            'x': 0, 'y': -.03, 'yanchor': 'top'}, scene={'xaxis_title': 'East [m]', 'yaxis_title': 'North [m]',
            'zaxis_title': 'Declared MSL [m]', 'aspectmode': 'data', 'camera': {'eye': {'x': 1.3, 'y': -1.6, 'z': 1.1}}})
    return fig


def _render(out, df, cdf, summary, metrics, l4, phases, wind, prior, energy_quality,
            perf, terrain, terrain_grid, terrain_route):
    if df.empty:
        for name, title in PAGES.items():
            _page(out / name, title, [_table_figure(summary, 'execution without cycle control')], summary,
                  '<p>no data flight generated or with execution previous replacement not performed is.</p>')
        return
    route = go.Figure()
    route.add_trace(go.Scatter(x=df.physical_east_m, y=df.physical_north_m, name='route physical  only assessment', mode='lines'))
    route.add_trace(go.Scatter(x=df.navigation_east_m, y=df.navigation_north_m, name='estimate MESA  input control', mode='lines'))
    route.update_layout(title='comparison route physical and navigation', xaxis_title='East [m]', yaxis_title='North [m]', template='plotly_dark')
    graphs = [route,
        _lines(df, ['navigation_height_above_launch_m', 'physical_height_above_launch_CG_m'], 'height relative to start; height CG and barometer a observation are not', unit='m'),
        _lines(df, ['actual_goal_distance_m', 'estimated_goal_distance_m', 'navigation_position_error_horizontal_m'], 'distance destination and error navigation', unit='m'),
        _lines(df, ['wind_n_m_s', 'wind_e_m_s', 'wind_d_m_s'], 'MicroMet current  model weather', unit='m/s'),
        _lines(df, ['l5_pilot_cmd_0', 'l5_pilot_cmd_1', 'l5_pilot_cmd_2', 'l5_pilot_cmd_3'], 'command pilot-domain layer 5'),
        _lines(df, ['cycle_wall_s', 'source_interval_s', 'climate_model_age_s'], 'scheduling and age model', unit='s')]
    _page(out / 'MISSION_MANAGEMENT_DASHBOARD.html', PAGES['MISSION_MANAGEMENT_DASHBOARD.html'], graphs, summary,
          '<p><a href="REPORT_EQUIVALENCE.json">matching with all reports Offline</a> · <a href="DATA_AVAILABILITY.json">data available and Unavailable</a></p>' + summary.get('DEC_TDDT_report_html', ''))
    f3 = _terrain_figure(df, terrain, terrain_grid, terrain_route, summary)
    if not cdf.empty:
        q = cdf[cdf.selected].iloc[::max(1, len(df) // 120)]
        # Use the same surveyed CG altitude frame, never height-above-launch on MSL terrain.
        origin_msl = terrain.get('origin_altitude_msl_m')
        if origin_msl is not None:
            f3.add_trace(go.Scatter3d(x=q.endpoint_e_m, y=q.endpoint_n_m, z=origin_msl-q.endpoint_down_m,
                mode='markers', marker={'size': 2}, visible='legendonly', name='endpoint prediction selected; sampling display-only'))
    route_wind = wind_samples(df)
    phase_details = pd.read_csv(out / 'ROUTE_PHASE_DETAILS.csv').to_dict('records')
    _page(out / 'MISSION_ROUTE_3D.html', PAGES['MISSION_ROUTE_3D.html'],
        [f3, phase_viewer(df, route_wind, terrain), wind_figure(route_wind), route], summary,
        '<p class="badge">' + html.escape(terrain['warning_fa']) + '</p><p>axes horizontal: metres relative to origin; axis vertical: MSL declared. '
        'surface terrain and route physical with values original rendering performed; surface terrain sensor new or input control is not. '
        'with click legend, terrain, each phase and estimate MESA  on/off select. plot 3D to WebGL browser requires has.</p>'
        '<p><a href="TERRAIN_CONTEXT.json">source and hash terrain</a> · <a href="TERRAIN_SURFACE.json">network elevations</a> · '
        '<a href="TERRAIN_ROUTE_HISTORY.csv">height route and DEM in each cycle</a> · '
        '<a href="ROUTE_PHASE_DETAILS.csv">details phases</a> · <a href="ROUTE_WIND_HISTORY.csv">wind all cycles</a> · '
        '<a href="ROUTE_DETAIL_CONTEXT.json">definition direction wind and domain report</a></p>'
        '<p><a href="#route-section-0">map full route</a> · <a href="#route-section-1">zoom and plots each phase</a> · '
        '<a href="#route-section-2">direction and speed wind in time</a></p>'
        '<p>arrows purple, direction motion air (TO)  display provide; direction meteorological FROM in hover and plot temporal separate provided is. '
        'angles clockwise from North true: 0 North, 90 East. component Down for display Up reversed is. '
        'length arrow scale display-only has and displacement aircraft is not. wind, output model MicroMet same cycle is; measurement sensor wind claim is not.</p>'
        '<p>view details from takeoff start is; from index above that descent, Landing flare and Contact settling  selection select. '
        'origin local each view, position physical start same phase is. all cycles that section and four plot simultaneous display data are. '
        'this zoom position or height raw  change does not provide.</p>' + phase_table(phase_details) +
        ('' if terrain['available'] else '<p>surface terrain Unavailable: ' + html.escape(terrain.get('reason', 'unknown')) + '</p>'),
        figure_titles=['map complete 3D and arrows wind', 'details 3D and telemetry each phase',
            'direction and speed wind recorded', 'comparison route 2D'])
    phase_df = pd.DataFrame(perf['phases'])
    phase_fig = make_subplots(rows=1, cols=2, subplot_titles=['time each phase [s]', 'energy telemetry on interval containing data [Wh]'])
    phase_fig.add_trace(go.Bar(x=phase_df.phase, y=phase_df.duration_s, name='time phase [s]'), row=1, col=1)
    phase_fig.add_trace(go.Bar(x=phase_df.phase, y=phase_df.energy_used_wh, name='energy phase [Wh]'), row=1, col=2)
    phase_fig.update_layout(template='plotly_dark', height=530)
    landing = perf['landing_accuracy']
    readable = {'error horizontal landing relative to destination [m]': landing['actual_horizontal_error_m'],
        'tolerance destination [m]': landing['tolerance_m'], 'difference northward location landing with destination [m]': landing['target_to_actual_north_m'],
        'difference eastward location landing with destination [m]': landing['target_to_actual_east_m'],
        'time recorded loop control [s]': perf['time']['control_duration_s'],
        'time recorded loop control [min]': perf['time']['control_duration_min'],
        'energy consumed SITL on interval control [Wh]': perf['energy']['consumed_wh'],
        'energy consumed SITL on interval control [J]': perf['energy']['consumed_j'],
        'coverage temporal data energy': perf['energy']['coverage_fraction'],
        'disabled GPS verified': landing['GNSS_disabled_verified'],
        'Verified approved navigation inputs': landing['approved_navigation_inputs_verified']}
    _page(out / 'LANDING_ENERGY_TIME_REPORT.html', PAGES['LANDING_ENERGY_TIME_REPORT.html'],
        [_table_figure(readable, 'summary accuracy landing, time and energy'), phase_fig,
         _lines(df, ['actual_goal_distance_m', 'estimated_goal_distance_m'], 'distance physical and estimated to destination', unit='m'),
         _lines(df, ['telemetry_energy_integral_covered_wh', 'model_power_integral_wh'], 'energy cumulative; telemetry SITL and model Wing separate are', unit='Wh')], summary,
        '<p>accuracy landing, distance horizontal destination to last SIM_STATE after from landing is; this data only reference assessment is. '
        'error vertical landing to reason absence reference independent valid report is not. time from first to last cycle in clock FCU is; '
        'startup, calibration and shutdown  includes is not. energy, integral voltage × current battery model SITL in current interval is; '
        'measurement energy hardware is not. total complete energy only with coverage minimum 95% provided is.</p>'
        '<p><a href="LANDING_ENERGY_TIME_METRICS.json">metrics and definition exact intervals</a> · '
        '<a href="PHASE_PERFORMANCE.csv">Phase durations and energy</a> · <a href="ENERGY_DATA_QUALITY.json">quality model battery</a></p>')
    f2 = go.Figure(); fcost = go.Figure()
    if not cdf.empty:
        shown = cdf.iloc[::max(1, math.ceil(len(cdf) / 12000))]
        f2.add_trace(go.Scatter(x=shown.acceleration_e_m_s2, y=shown.acceleration_n_m_s2,
            mode='markers', marker={'size': 3, 'color': shown.scalar_cost, 'colorscale': 'Viridis', 'showscale': True},
            text=shown.candidate_id, name='display sampled; all candidate in CSV'))
        q = cdf[cdf.selected]
        fcost.add_trace(go.Scatter3d(x=q.acceleration_e_m_s2, y=q.acceleration_n_m_s2, z=q.scalar_cost,
                                   mode='markers', marker={'size': 2}, name='selections'))
    f2.update_layout(title='space acceleration and cost scalar', template='plotly_dark', xaxis_title='a_E [m/s²]', yaxis_title='a_N [m/s²]')
    fcost.update_layout(title='acceleration candidate selected and cost; Pareto calculation not performed is', template='plotly_dark', height=800)
    _page(out / 'LAYER4_OPTIMIZATION_2D.html', PAGES['LAYER4_OPTIMIZATION_2D.html'], [f2], summary)
    _page(out / 'LAYER4_OPTIMIZATION_3D.html', PAGES['LAYER4_OPTIMIZATION_3D.html'], [fcost], summary)
    _page(out / 'LAYER4_OPTIMIZATION_TIMELINE.html', PAGES['LAYER4_OPTIMIZATION_TIMELINE.html'],
          [_lines(df, ['l4_scalar_cost'], 'cost candidate selected'),
           _lines(df, ['l4_candidate_count', 'l4_feasible_count', 'FMU_vtol_feasible', 'FMU_quality_score'], 'definition feasibility model reduced and FMU separate')], summary)
    _page(out / 'DECISION_ACCURACY_EFFICIENCY_REPORT.html', PAGES['DECISION_ACCURACY_EFFICIENCY_REPORT.html'],
          [_table_figure(metrics, 'metrics independent and sensor-based'),
           _lines(df, ['navigation_position_error_horizontal_m', 'navigation_sigma_n_m', 'navigation_sigma_e_m'], 'error and covariance reported; consumption that in MPC claim is not', unit='m'),
           _lines(df, ['telemetry_power_w', 'predicted_power_w'], 'power SITL and power model; two source different', unit='W'),
           _lines(df, ['telemetry_energy_integral_covered_wh', 'model_power_integral_wh'], 'integral power on interval containing data', unit='Wh'),
           _table_figure(energy_quality, 'domain validity data energy; budget energy confirmation not performed is')], summary)
    _page(out / 'VTOL_PHASE_DASHBOARD.html', PAGES['VTOL_PHASE_DASHBOARD.html'],
          [_table_figure(phases, 'coverage phase actual; all 11 phase claim not performed'),
           _lines(df, ['phase_id'], 'phases'),
           _lines(df, ['physical_height_above_launch_CG_m', 'navigation_height_above_launch_m'], 'climb and descent', unit='m'),
           _lines(df, ['physical_vtol_roll_deg', 'physical_vtol_pitch_deg'], 'status physical body  only assessment', unit='deg')], summary)
    _page(out / 'WIND_CAUSALITY_REPORT.html', PAGES['WIND_CAUSALITY_REPORT.html'],
          [_table_figure(wind, 'limitation inference'), _lines(df, ['wind_n_m_s', 'wind_e_m_s', 'wind_d_m_s'], 'wind model', unit='m/s'),
           _lines(df, ['navigation_position_error_horizontal_m', 'l7_position_residual_m'], 'error/residual; Correlation does not establish causation', unit='m')], summary,
          '<p class="badge">experiment counterfactual without wind execution not performed; no curve no-wind or effect causal fabricated presence does not have.</p>')
    if prior['scenario_id'] is not None and prior['crp_id'] is not None:
        labels = ['prior Offline', 'scenario ' + str(prior['scenario_id']), 'CRP ' + str(prior['crp_id'])]
        tree = go.Figure(go.Treemap(labels=labels, parents=['', labels[0], labels[1]], values=[1, 1, 1], branchvalues='total'))
    else:
        tree = go.Figure()
        tree.add_annotation(text='identifier SARG/CRP in metadata input available is not.', showarrow=False)
    tree.update_layout(title='only identifier prior; areas count visits Online are not', template='plotly_dark')
    _page(out / 'SARG_CRP_TREEMAP.html', PAGES['SARG_CRP_TREEMAP.html'], [tree, _table_figure(prior, 'domain context')], summary)
    sensor_figs = [
        _lines(df, ['sensor_xgyro', 'sensor_ygyro', 'sensor_zgyro'], 'gyro sensor', unit='rad/s'),
        _lines(df, ['sensor_xacc', 'sensor_yacc', 'sensor_zacc'], 'acceleration specific', unit='m/s²'),
        _lines(df, ['sensor_xmag', 'sensor_ymag', 'sensor_zmag'], 'magnetometer', unit='gauss'),
        _lines(df, ['sensor_pressure_alt'], 'height barometric', unit='m MSL'),
        _lines(df, ['airspeed_m_s'], 'pitot scalar', unit='m/s'),
        _lines(df, ['servo1_pwm_us', 'servo2_pwm_us', 'servo3_pwm_us', 'servo4_pwm_us'], 'PWM actual output FCU', unit='µs'),
        _lines(df, ['battery_voltage_v', 'battery_current_a', 'battery_remaining_pct'], 'telemetry auxiliary battery SITL; unit each series in name')]
    _page(out / 'SENSORS_ACTUATORS_REPORT.html', PAGES['SENSORS_ACTUATORS_REPORT.html'], sensor_figs, summary)
    _page(out / 'LAYER7_FEEDBACK_REPORT.html', PAGES['LAYER7_FEEDBACK_REPORT.html'],
          [_lines(df, ['feedback_version'], 'version model after from consumption feedback'),
           _lines(df, ['l7_position_residual_m', 'l7_velocity_residual_m_s'], 'residual in time prediction original; unit each series different is'),
           _lines(df, ['disturbance_n_m_s2', 'disturbance_e_m_s2', 'disturbance_d_m_s2'], 'parameters disturbance model', unit='m/s²')], summary)
    images = ''
    for manifest in summary['qualification']['real_window_manifests']:
        m = load_json(manifest)
        images += '<details><summary>' + html.escape(Path(manifest).parent.name) + '</summary>'
        for name, value in m['windows'].items():
            rel = os.path.relpath(value['image'], out)
            images += '<p>' + html.escape(name) + '</p><a href="' + html.escape(rel, quote=True) + '"><img loading="lazy" src="' + html.escape(rel, quote=True) + '"></a>'
        images += '</details>'
    _page(out / 'EXECUTION_EVIDENCE_REPORT.html', PAGES['EXECUTION_EVIDENCE_REPORT.html'],
          [_table_figure(summary['qualification']['checks'], 'checks actual after from flight'),
           _table_figure(summary['preservation'], 'preservation model, prior, forcing and report Offline')], summary, images)


def publish_latest(base, run, summary,report_dir=None):
    base, run = Path(base).resolve(), Path(run).resolve()
    report_dir=Path(report_dir or run/'mission').resolve()
    for name, target in (('latest', run), ('mission', report_dir), ('evidence', run / 'evidence')):
        dest = base / name
        if dest.exists() and not dest.is_symlink():
            raise ValueError('Refusing to overwrite an existing non-symlink report path: ' + str(dest))
        temp = base / ('.' + name + '_' + uuid.uuid4().hex)
        temp.symlink_to(os.path.relpath(target, base), target_is_directory=True)
        os.replace(temp, dest)
    offline=summary.get('mode')=='OFFLINE_SE'
    prefix='OFFLINE' if offline else 'ONLINE'
    write_json(base / ('MISSION_SUMMARY.json' if offline else 'ONLINE_JSBSIM_SUMMARY.json'), summary)
    write_json(base / (prefix+'_VALIDATION.json'), summary['qualification'])
    write_json(base / (prefix+'_FLIGHT_PERFORMANCE.json'), load_json(report_dir / 'DECISION_ACCURACY_EFFICIENCY.json'))
    alias = base / (prefix+'_FLIGHT_PERFORMANCE.html')
    if alias.exists() and not alias.is_symlink():
        raise ValueError('Refusing to overwrite existing performance report: ' + str(alias))
    temp = base / ('.performance_' + uuid.uuid4().hex)
    temp.symlink_to('mission/DECISION_ACCURACY_EFFICIENCY_REPORT.html')
    os.replace(temp, alias)
    links = ''.join('<li><a href="mission/' + n + '">' + html.escape(t) + '</a></li>' for n, t in summary.get('report_pages',PAGES).items())
    label=('training Offline' if offline else 'guidance Online SITL')+' — '+str(len((summary.get('DEC_TDDT') or {}).get('twin_states',{})))+' twin'
    from .catalog import publish_default
    if summary.get('DEC_TDDT'):
        from tddt_tdoc.config import TDOCConfig
        import os as _os
        _cfg=TDOCConfig.from_yaml(Path(__file__).resolve().parents[2]/'configs/tdoc.yaml',profile=_os.environ.get('TDDT_PROFILE','dec_tddt_10twin'))
        publish_default(_cfg,'offline' if offline else 'online',report_dir,summary)
    (base / 'INDEX.html').write_text('<!doctype html><html lang="en" dir="ltr"><meta charset="utf-8"><title>'+label+'</title>'
        '<h1>'+label+'</h1><p>result last execution: ' + summary['qualification']['status'] + '</p><ul>' + links +
        '</ul><p>runs previous in runs preservation are. Every report uses its own recorded session.</p></html>', encoding='utf-8')
