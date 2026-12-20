"""Post-run DEC participation, including absent products and conditional models."""
from collections import Counter
import csv
import html
import json


def build(rows, result, out):
    if not result.get('DEC_TDDT') and not any(r.get('L3', {}).get('specialists') for r in rows):
        return None
    states = {f'DT{i}': Counter() for i in range(1, 11)}
    l4 = Counter(); l5 = Counter(); relations = Counter(); records = []; updates = set()
    for row in rows:
        snap = row.get('L3', {}); specialized = snap.get('specialists', {})
        for tid in ('DT1', 'DT2', 'DT3'):
            if snap.get('twins'): states[tid]['Active'] += 1
        for tid, packet in specialized.get('twins', {}).items():
            states[tid][packet.get('status', 'Unavailable')] += 1
        assessment = row.get('L4', {}).get('dec_assessment') or {}
        l4.update(assessment.get('consumed_twins', []))
        decision = row.get('L5', {}).get('dec_assessment_consumed') or {}
        if isinstance(decision, dict): l5.update(decision.get('consumed_twins', []))
        for edge in snap.get('prototype_relations', []):
            if edge.get('consumed'): relations[edge['edge_id']] += 1
        feedback = row.get('L7', {}).get('specialists') or {}
        update = feedback.get('update') or {}
        if update.get('feedback_id'): updates.add(update['feedback_id'])
        twins = specialized.get('twins', {})
        energy = twins.get('DT5', {}).get('outputs', {})
        propulsion = twins.get('DT6', {}).get('outputs', {})
        landing = twins.get('DT10', {}).get('outputs', {})
        records.append({'transaction_id': row.get('transaction_id'), 'time_s': snap.get('time_s'),
            'phase': row.get('phase'), 'electrical_terminal_power_W': energy.get('power_observed_W'),
            'electrical_terminal_energy_J': None if energy.get('energy_delivered_Wh') is None else energy['energy_delivered_Wh'] * 3600.,
            'mechanical_shaft_power_model_W': propulsion.get('shaft_power_model_W'),
            'landing_total_force_z_N_hypothesis': landing.get('total_force_z_N'),
            'power_bias_W': specialized.get('power_bias_W'),
            'feedback_version': specialized.get('feedback_version'),
            'feedback_status': feedback.get('status'),
            'cycle_wall_s': row.get('cycle_wall_s')})
    runtime = result.get('DEC_TDDT', {})
    report = {'schema': 'DEC-prototype-participation-v1', 'run_id': result.get('run_id'),
        'mission_status': result.get('status'), 'cycles': len(rows), 'twin_states': states,
        'layer4_consumed_packets': l4, 'layer5_assessment_receipts': l5,
        'consumed_relations': relations, 'specialist_updates_produced': len(updates),
        'runtime': runtime, 'computation': result.get('computation'),
        'limits': ['Electrical terminal and mechanical model powers are distinct; never added.',
            'Landing forces are a launch-relative plane hypothesis; no force applied to JSBSim.',
            'Terrain has no certified common vertical datum; no navigation anchoring.',
            'FFD terrain fields evolve in the source solver and feed valid timestamped queries to Wing/L4/L5; body fields remain diagnostic. MicroMet lineage is shared.',
            'SoC, efficiencies, calibrated health and full U/Q/V/R remain unknown.',
            'Baseline controller remains command authority; multiobjective vector is diagnostic.']}
    (out / 'DEC_TDDT_PARTICIPATION.json').write_text(json.dumps(report, indent=2, ensure_ascii=False))
    if records:
        with (out / 'DEC_SPECIALIST_HISTORY.csv').open('w', newline='') as stream:
            writer = csv.DictWriter(stream, fieldnames=list(records[0])); writer.writeheader(); writer.writerows(records)
    table = '<table><tr><th>Twin</th><th>States / cycles</th><th>L4 consumption</th></tr>'
    for tid, counts in states.items():
        table += '<tr><td>' + tid + '</td><td>' + html.escape(json.dumps(counts)) + '</td><td>' + str(l4[tid]) + '</td></tr>'
    table += '</table>'
    validation_file='OFFLINE_QUALIFICATION.json' if result.get('mode')=='OFFLINE_SE' else 'DEC_CLOSED_LOOP_VALIDATION.json'
    display_runtime={k:v for k,v in runtime.items() if k!='specialist_feedback_consumed'}
    display_runtime['specialist_feedback_consumed_count']=len(runtime.get('specialist_feedback_consumed',[]))
    extra = '<section><h2>DEC-TDDT-10</h2>' + table + '<p><a href="DEC_TDDT_PARTICIPATION.json">Participation / feedback / timing evidence</a> · <a href="' + validation_file + '">Training / closed-loop receipt validation</a> · <a href="DEC_SPECIALIST_HISTORY.csv">Specialist history, SI units</a></p><pre>' + html.escape(json.dumps(display_runtime, indent=2)) + '</pre><ul>'
    extra += ''.join('<li>' + html.escape(s) + '</li>' for s in report['limits']) + '</ul></section>'
    return report, extra
