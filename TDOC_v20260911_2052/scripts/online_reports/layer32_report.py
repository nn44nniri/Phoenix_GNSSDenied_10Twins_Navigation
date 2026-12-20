from .twin_schema import packets,node
"""Describe sublayer 3.2 from same-run records, without invoking its dormant engine."""
from collections import Counter
import gzip
import html
import json
from pathlib import Path

import pandas as pd

from .data import digest
from .provenance import file_hash, write_json

CATALOG = [
    ('STD', 'STD', 'state shared aligned complete; twins alone STD complete is not', 'std'),
    ('G', 'G', 'graph formal with gate and metadata; matrix declaration D replacement that is not', 'topology'),
    ('W', 'W', 'weight epistemic normalized Twin; quality_score weight W is not', 'weights'),
    ('K', 'K', 'magnitude numerical coupling; index source/target matrix K is not', 'couplings'),
    ('K_types', 'K_by_type', 'magnitude six type Data/Model/State/Error/Objective/Control', 'coupling_details'),
    ('Phi', 'Φ effects', 'recorded effects recorded operator transfer; not re-execution independent operator', 'specialists.coupling_receipts'),
    ('C_star', 'C*', 'center consistency shared', 'center_of_consistency'),
    ('J_C', 'J_C', 'inconsistency network; residual layer 7 same J_C is not', 'mismatch'),
    ('Omega', 'Ω', 'region consistency; alone evidence stability dynamic is not', 'consistency_region'),
    ('stability', 'stability', 'assessment stability with domain and evidence itself', 'stability'),
    ('X_E', 'X_E', 'state collective; absence experiment ablation is never replaced with zero', 'emergence'),
    ('LCI', 'LCI', 'metric hidden-loop; acyclicity D to meaning LCI=0 is not', 'hidden_loop.lci'),
    ('margin', 'margin', 'margin consistency assessed', 'consistency_margin'),
    ('policy', 'policy/commit', 'policy network and status version/commit recorded', 'version_state'),
]
COUPLING_TYPES = ['Data', 'Model', 'State', 'Error', 'Objective', 'Control']
STATUS_FA = {'NOT_RECORDED': 'recording not performed', 'RECORDED': 'value recorded; without evidence correctness complete',
    'RECORDED_NULL': 'field recorded with value null', 'RECORDED_EMPTY': 'field recorded but empty',
    'DECLARATION_LIST_ONLY': 'only index relations; K numerical is not'}


def _lookup(obj, path):
    for key in path.split('.'):
        if not isinstance(obj, dict) or key not in obj:
            return False, None
        obj = obj[key]
    return True, obj


def _field(snapshot, key, path):
    present, value = _lookup(snapshot, path)
    if not present:
        status = 'NOT_RECORDED'
    elif key == 'K' and isinstance(value, list):
        return {'status': 'DECLARATION_LIST_ONLY', 'value': None}
    elif value is None:
        status = 'RECORDED_NULL'
    elif isinstance(value, (dict, list)) and not value:
        status = 'RECORDED_EMPTY'
    else:
        status = 'RECORDED'
    return {'status': status, 'value': value}


def owner(field):
    if field.startswith('Layer2.WingMPET'):
        return 'WingMPET'
    return node(field)


def _cyclic(nodes, edges):
    if not nodes:
        return None
    graph = {n: [] for n in nodes}
    for e in edges:
        graph[e['source_node']].append(e['target_node'])
    seen, path = set(), set()
    def visit(n):
        if n in path:
            return True
        if n in seen:
            return False
        seen.add(n); path.add(n)
        if any(visit(t) for t in graph[n]):
            return True
        path.remove(n)
        return False
    return any(visit(n) for n in nodes)


def describe_layer32(payload):
    s = payload['snapshot']; twins = packets(s); nodes = list(twins)
    formal = {key: _field(s, key, field) for key, _, _, field in CATALOG}
    internal, boundary = [], []
    for e in payload['edges']:
        src, dst = owner(e['source']), owner(e['target'])
        entry = {**e, 'source_node': src, 'target_node': dst}
        if src not in nodes or dst not in nodes:
            boundary.append(entry)
            continue
        source, destination = twins[src], twins[dst]
        initial = 'initial_wind_prior' in e['target']
        context = {}
        if src == 'MESA_NAV':
            context = {k: source.get(k) for k in ('position_ned_m', 'velocity_ned_m_s', 'q_wxyz', 'source_wire_sha256')}
        elif src == 'MicroMetTwin':
            context = {k: source.get(k) for k in ('wind_ned_m_s', 'air_density_kg_m3', 'forcing_sha256')}
        entry.update(initial_prior_only=initial, source_time_s=source.get('time_s'), target_time_s=destination.get('time_s'),
            available_source_packet_value=context,
            source_age_at_snapshot_s=s['time_s']-source['time_s'] if s.get('time_s') is not None and source.get('time_s') is not None else None,
            target_binding={k: destination.get(k) for k in ('FMU_operation', 'climate_input_time_s', 'climate_input_forcing_sha256') if k in destination},
            numeric_gate_a=None, numeric_strength_K=None, six_type_strengths={c: None for c in COUPLING_TYPES},
            transfer_delay_tau_s=None, transferred_value=None,
            transfer_evidence='source packet and provenance only; inspect explicit consumer receipt where present',
            initial_prior_value_is_current_packet=False if initial else None)
        # Preserve explicit edge metadata only; never infer a gate or gain from MATCH.
        declared=e.get('declaration') or ((s.get('couplings') or [])[e['edge_index']] if e['edge_index']<len(s.get('couplings') or []) else {})
        for target, field in [('numeric_gate_a', 'a'), ('numeric_strength_K', 'K'), ('transfer_delay_tau_s', 'tau_s')]:
            if field in declared:
                entry[target] = declared[field]
        if isinstance(declared.get('K_by_type'), dict):
            entry['six_type_strengths'] = {c: declared['K_by_type'].get(c) for c in COUPLING_TYPES}
        if declared.get('receipt'):
            entry['consumer_receipt']=declared['receipt']
            entry['transfer_evidence']='explicit domain consumer receipt; shared lineage, no independent confidence gain'
        internal.append(entry)
    adjacency = [[int(any(e['source_node'] == src and e['target_node'] == dst for e in internal)) for dst in nodes] for src in nodes]
    current = [[int(any(e['source_node'] == src and e['target_node'] == dst and not e['initial_prior_only'] for e in internal)) for dst in nodes] for src in nodes]
    return {'schema': 'TDOC-online-layer32-cycle-detail-v1', 'cycle': payload['cycle'],
        'snapshot_hash': s.get('snapshot_hash'), 'node_order': nodes,
        'declaration_adjacency_D': adjacency, 'noninitial_declaration_adjacency_D': current,
        'consumed_adjacency_G':[[int(any(e['source_node']==a and e['target_node']==b and e.get('consumed') is True for e in internal)) for b in nodes] for a in nodes],
        'matrix_semantics': 'rows=source; columns=target; 1=declared, 0=not declared; neither a runtime gate nor numeric K',
        'formal_outputs': formal, 'internal_edges': internal, 'boundary_edges': boundary,
        'declared_graph_has_directed_cycle': _cyclic(nodes, internal),
        'LCI_inferred_from_graph': False, 'controller_or_engine_executed_by_report': False,
        'formal_assessment': 'NOT_ASSESSED_BY_REPORT',
        'initial_prior_warning': 'current MicroMet value is not evidence of the initial prior value actually used',
        'feedback_delay_warning': 'prior accepted-cycle gap is not per-edge transport tau',
        'coverage_note': 'inspect exact recorded formal fields; missing fields are not recomputed from Offline or a separate engine'}


def reference_context():
    root = Path(__file__).resolve().parents[3]
    paths = [
        'docs/dec_tddt_10/sources/doc_v3/TDDT_Dynamic_NTwin_Layer3_details_FA_v5.md',
        'docs/dec_tddt_10/sources/doc_v3/TDDT_Dynamic_NTwin_Registry_FA_v1.md',
        'layer3_v20260911_1131/src/layer3/realtime.py',
        'layer3_v20260911_1131/src/layer3/engine.py',
        'layer3_v20260911_1131/src/layer3/models.py',
        'TDOC_v20260911_2052/src/tddt_tdoc/realtime.py',
    ]
    references = [{'path': name, 'sha256': file_hash(root/name) if (root/name).is_file() else None} for name in paths]
    return {'references': references,
        'formal_contract': {'inputs': ['STD', 'Z', 'W', 'Policy_G', 'Policy_K'],
            'outputs': ['G', 'K', 'C*', 'J_C', 'Omega', 'X_E', 'LCI']},
        'source_scope': 'realtime.py emits the scoped model/SITL snapshot; engine.py contains the separate full plan_network/step path',
        'full_engine_invoked_to_fill_report': False}


def attach_layer32(out, payloads, mission_summary):
    counts = {key: Counter() for key, _, _, _ in CATALOG}
    timeline, detailed = [], []
    for p in payloads:
        detail = describe_layer32(p); p['sublayer32'] = detail; detailed.append(detail)
        for key, value in detail['formal_outputs'].items():
            counts[key][value['status']] += 1
        timeline.append({'cycle': p['cycle'], 'snapshot_hash': p['snapshot'].get('snapshot_hash'),
            'node_count': len(detail['node_order']), 'internal_declared_edges': len(detail['internal_edges']),
            'initial_prior_edges': sum(e['initial_prior_only'] for e in detail['internal_edges']),
            'boundary_edges': len(detail['boundary_edges']),
            'declaration_topology_hash': digest({'nodes': detail['node_order'], 'D': detail['declaration_adjacency_D']}),
            'declared_graph_has_directed_cycle': detail['declared_graph_has_directed_cycle'],
            **{key+'_status': value['status'] for key, value in detail['formal_outputs'].items()}})
    coverage = [{'key': key, 'symbol': symbol, 'meaning_fa': meaning, 'snapshot_path': path,
        'status_counts': dict(counts[key])} for key, symbol, meaning, path in CATALOG]
    summary = {'schema': 'TDOC-online-layer32-coverage-v1', 'snapshot_count': len(payloads),
        **{k: mission_summary.get(k) for k in ('native_session_id', 'model_id', 'source_directory')},
        'coverage': coverage, 'coupling_types': COUPLING_TYPES,
        'internal_edge_record_count': sum(t['internal_declared_edges'] for t in timeline),
        'boundary_edge_record_count': sum(t['boundary_edges'] for t in timeline),
        'internal_declaration_topologies': len({t['declaration_topology_hash'] for t in timeline}),
        'formal_assessment': 'NOT_ASSESSED_BY_REPORT', 'reporting_only': True,
        'missing_values_recomputed': False, 'runtime_graph_is_fully_observed': False,
        'reference_context': reference_context()}
    write_json(out/'LAYER32_COVERAGE.json', summary)
    pd.DataFrame(timeline, columns=list(timeline[0]) if timeline else ['cycle', 'snapshot_hash', 'node_count']).to_csv(out/'LAYER32_TIMELINE.csv', index=False)
    pd.DataFrame([{'key': c['key'], 'symbol': c['symbol'], 'meaning_fa': c['meaning_fa'], 'snapshot_path': c['snapshot_path'],
        **{status: c['status_counts'].get(status, 0) for status in STATUS_FA}} for c in coverage]).to_csv(out/'LAYER32_FIELD_COVERAGE.csv', index=False)
    with gzip.open(out/'LAYER32_DETAILS.jsonl.gz', 'wt', encoding='utf-8') as f:
        for detail in detailed:
            f.write(json.dumps(detail, ensure_ascii=False, allow_nan=False, separators=(',', ':'))+'\n')
    (out/'assets').mkdir(exist_ok=True)
    (out/'assets/layer32_catalog.js').write_text('window.TDDT_L32_CATALOG='+json.dumps(coverage, ensure_ascii=False).replace('<', '\\u003c')+
        ';window.TDDT_L32_STATUS='+json.dumps(STATUS_FA, ensure_ascii=False)+';', encoding='utf-8')
    return summary


PANEL = r'''
<script src="assets/layer32_catalog.js"></script>
<section id="layer32-detail"><h2>sublayer 3.2 — network coupling by</h2>
<p class="badge">this section, coverage actual data 3.2  display provides. absence output numerical with execution again motor other, data Offline or number hypothetical filled is not.</p>
<p>input formal: STD, space shared Z, weight W and Policy_G/Policy_K. output formal: G, K, C*, J_C, Ω, X_E and LCI.
presence snapshot twins profile to meaning execution complete this contract is not. route complete <code>Layer3Engine.plan_network/step</code> in bundle presence has; presence source that evidence execution that in current session is not.</p>
<label>cycle 3.2 <select id="l32-cycle" aria-label="cycle sublayer 3.2"></select></label>
<button id="l32-prev">cycle previous</button><button id="l32-next">cycle next</button>
<p id="l32-state" role="status">in currently reading data…</p>
<h3>graph twins profile; relations external separate are</h3>
<svg id="l32-graph" viewBox="0 0 1500 900" style="width:100%;max-height:900px;background:#10202e" role="img" aria-label="graph twins profile current"></svg>
<div style="display:flex;flex-wrap:wrap;gap:24px"><div><h3>matrix declaration D</h3><table id="l32-D"></table></div><div><h3>declarations non from prior initial</h3><table id="l32-current"></table><h3>adjacency consumption recorded; from receipt, not certificate G formal</h3><table id="l32-G"></table></div></div>
<p>row = origin, column = destination; 1 means in couplings declared performed and 0 means declared not performed is. this values gate actual a, coefficient K or result execution a transfer numerical are not.
edge prior initial in matrix second alongside excluded performed; exclusion that to meaning command deactivation is not. graph from index declared extracted is and completeness all calls execution  proof does not.</p>
<h3>outputs formal 3.2 in current cycle</h3><div style="overflow-x:auto"><table id="l32-formal"></table></div>
<h3>details edges between Twin</h3><div style="overflow-x:auto"><table id="l32-edges"></table></div>
<p>green being evidence edge, K=1 or a=1 is not. age packet, delay transfer τ is not. value current MicroMet for edge prior, value exact prior beginning flight assumption is not.
quality_score and covariance available also weight epistemic W are not. residual six-component L7 to place J_C or center consistency placement is not included. acyclic being graph declaration, LCI=0  result does not provide.</p>
<h3>magnitude six type coupling recorded per each edge</h3><div style="overflow-x:auto"><table id="l32-types"></table></div>
<h3>relations boundary; outside from matrix twins</h3><table id="l32-boundary"></table>
<label>details edge <select id="l32-edge-select"></select></label><pre id="l32-edge-packet" style="max-height:450px;overflow:auto;white-space:pre-wrap;text-align:left"></pre>
<details><summary>packet complete description 3.2 in this cycle, generated by report generator</summary><pre id="l32-json" style="max-height:550px;overflow:auto;white-space:pre-wrap;text-align:left"></pre></details>
<p><a href="LAYER32_COVERAGE.json">coverage and reference documentation/source with hash</a> · <a href="LAYER32_TIMELINE.csv">trend 3.2 in all cycles</a> ·
<a href="LAYER32_FIELD_COVERAGE.csv">coverage each quantity formal</a> · <a href="LAYER32_DETAILS.jsonl.gz">details complete 3.2 for all cycles</a></p>
</section>
<script>
document.addEventListener('DOMContentLoaded',()=>{const s=document.getElementById('l32-cycle');(window.TDDT_L3_INDEX||[]).forEach((v,i)=>{const o=document.createElement('option');o.value=i;o.textContent=v.cycle+' — '+v.phase;s.appendChild(o)});function go(i){window.TDDT_L3_SELECT?.(Math.max(0,Math.min(s.options.length-1,i)))}s.addEventListener('change',()=>go(Number(s.value)));document.getElementById('l32-prev').addEventListener('click',()=>go(Number(s.value)-1));document.getElementById('l32-next').addEventListener('click',()=>go(Number(s.value)+1))});
window.TDDT_L32_RENDER=p=>{const d=p.sublayer32;if(!d)return;const fmt=v=>v===null||v===undefined?'Unavailable':typeof v==='object'?JSON.stringify(v):String(v);function table(id,head,rows){const t=document.getElementById(id);t.replaceChildren();for(const [cells,tag] of [[head,'th'],...rows.map(r=>[r,'td'])]){const tr=document.createElement('tr');for(const v of cells){const e=document.createElement(tag);e.textContent=fmt(v);e.style.wordBreak='break-word';tr.appendChild(e)}t.appendChild(tr)}}
document.getElementById('l32-cycle').value=p.cycle-1;const recorded=Object.values(d.formal_outputs).filter(v=>v.status==='RECORDED').length;document.getElementById('l32-state').textContent='cycle '+p.cycle+'; '+d.internal_edges.length+' edge internal and '+d.boundary_edges.length+' Boundary relation; '+recorded+' from '+Object.keys(d.formal_outputs).length+' item formal containing value recorded is; this counting certificate correctness formalism is not.';
for(const [id,matrix] of [['l32-D',d.declaration_adjacency_D],['l32-current',d.noninitial_declaration_adjacency_D],['l32-G',d.consumed_adjacency_G]])table(id,['origin → destination',...d.node_order],matrix.map((r,i)=>[d.node_order[i],...r]));
table('l32-formal',['symbol','semantics','route actual in snapshot','status','value'],window.TDDT_L32_CATALOG.map(c=>[c.symbol,c.meaning_fa,c.snapshot_path,window.TDDT_L32_STATUS[d.formal_outputs[c.key].status],d.formal_outputs[c.key].value]));
table('l32-edges',['origin','destination','role','time origin [s]','age packet [s]','status evidence','a','K','τ [s]'],d.internal_edges.map(e=>[e.source_node,e.target_node,e.initial_prior_only?'prior initial; not observation current':'dependency current declared',e.source_time_s,e.source_age_at_snapshot_s,e.evidence_status,e.numeric_gate_a,e.numeric_strength_K,e.transfer_delay_tau_s]));
table('l32-types',['edge',...['Data','Model','State','Error','Objective','Control']],d.internal_edges.map(e=>[e.source_node+' → '+e.target_node,...Object.values(e.six_type_strengths)]));
table('l32-boundary',['origin','destination','evidence','reason separation'],d.boundary_edges.map(e=>[e.source,e.target,e.evidence_status,'each two end relation member set Twin snapshot are not']));
const select=document.getElementById('l32-edge-select');select.replaceChildren();d.internal_edges.forEach((e,i)=>{const o=document.createElement('option');o.value=i;o.textContent=e.source_node+' → '+e.target_node;select.appendChild(o)});function showEdge(){document.getElementById('l32-edge-packet').textContent=JSON.stringify(d.internal_edges[Number(select.value)]??null,null,2)}select.onchange=showEdge;showEdge();document.getElementById('l32-json').textContent=JSON.stringify(d,null,2);
const ns='http://www.w3.org/2000/svg',g=document.getElementById('l32-graph');g.replaceChildren();function svg(tag,a,text){const e=document.createElementNS(ns,tag);Object.entries(a).forEach(([k,v])=>e.setAttribute(k,v));if(text!==undefined)e.textContent=text;return e}const defs=svg('defs',{});for(const [id,color] of [['prior','#a4afbe'],['ok','#56c8a1'],['bad','#ff7180'],['unknown','#e8bf68']]){const m=svg('marker',{id:'l32-arrow-'+id,viewBox:'0 0 10 10',refX:9,refY:5,markerWidth:7,markerHeight:7,orient:'auto'});m.appendChild(svg('path',{d:'M0 0L10 5L0 10z',fill:color}));defs.appendChild(m)}g.appendChild(defs);const pos={};d.node_order.forEach((n,i)=>{const a=-Math.PI/2+2*Math.PI*i/d.node_order.length;pos[n]=[750+580*Math.cos(a),450+330*Math.sin(a)]});
d.internal_edges.forEach((e,i)=>{const a=pos[e.source_node],b=pos[e.target_node],dx=b[0]-a[0],dy=b[1]-a[1],k=Math.min(dx?120/Math.abs(dx):Infinity,dy?45/Math.abs(dy):Infinity);const kind=e.initial_prior_only?'prior':e.evidence_status==='MATCH'?'ok':e.evidence_status==='MISMATCH'?'bad':'unknown';const color={prior:'#a4afbe',ok:'#56c8a1',bad:'#ff7180',unknown:'#e8bf68'}[kind];const line=svg('path',{d:`M${a[0]+dx*k},${a[1]+dy*k}L${b[0]-dx*k},${b[1]-dy*k}`,fill:'none',stroke:color,'stroke-width':3,'stroke-dasharray':e.initial_prior_only?'7 5':'none','marker-end':'url(#l32-arrow-'+kind+')'});line.style.cursor='pointer';line.addEventListener('click',()=>{select.value=i;showEdge()});line.appendChild(svg('title',{},e.source+' → '+e.target));g.appendChild(line)});
for(const name of d.node_order){const [x,y]=pos[name];g.appendChild(svg('rect',{x:x-120,y:y-45,width:240,height:90,rx:13,fill:'#264b66',stroke:'#b8defe'}));g.appendChild(svg('text',{x,y:y-3,'text-anchor':'middle',fill:'#fff','font-size':19},window.TDDT_TWIN_LABELS?.[name]||name));g.appendChild(svg('text',{x,y:y+25,'text-anchor':'middle',fill:'#d9ecff','font-size':13},'t='+fmt((p.display_twins||p.snapshot.twins)[name]?.time_s)+' | '+((p.display_twins||p.snapshot.twins)[name]?.status||'Active')))}
window.TDDT_L32_RENDER_STATE={cycle:p.cycle,internal_edges:d.internal_edges.length,boundary_edges:d.boundary_edges.length,recorded_formal_fields:recorded,formal_K:d.formal_outputs.K.value,formal_LCI:d.formal_outputs.LCI.value};
};
</script>
'''


def panel(summary):
    refs = summary['reference_context']['references']
    sources = '<details><summary>reference definition 3.2 and implementation; route and hash</summary><ul>'+''.join(
        '<li><code>'+html.escape(r['path'])+'</code><br><code>'+html.escape(r['sha256'] or 'Unavailable')+'</code></li>' for r in refs)+'</ul></details>'
    return PANEL+sources
