"""Report view of actual packets. Never mutate a hash-bound snapshot."""
ALIASES={'DT1':'MESA_NAV','DT2':'WingMPET','DT3':'MicroMetTwin'}
NAMES={'MESA_NAV':'DT1 — MESA-NAV','WingMPET':'DT2 — WingMPET','MicroMetTwin':'DT3 — MicroMet',
 'DT4':'DT4 — FFD-EORT','DT5':'DT5 — EnergyTwin','DT6':'DT6 — PropulsionTwin','DT7':'DT7 — TerrainTwin',
 'DT8':'DT8 — AirDataTwin','DT9':'DT9 — SensorHealthTwin','DT10':'DT10 — LandingTwin'}


def packets(snapshot):
    values={**(snapshot.get('twins') or {}),**((snapshot.get('specialists') or {}).get('twins') or {})}
    order=['MESA_NAV','WingMPET','MicroMetTwin']+[f'DT{i}' for i in range(4,11)]
    return {key:values[key] for key in order+list(values) if key in values}


def node(value):
    value=value.split('.')[0]
    return ALIASES.get(value,value)


def trace_edges(snapshot,assessment=None):
    out=[]
    for i,edge in enumerate(snapshot.get('couplings') or []):out.append({**edge,'declaration':edge,'edge_index':i})
    for edge in snapshot.get('prototype_relations') or []:
        if edge.get('status')=='Registered':continue
        out.append({**edge,'source':node(edge['source']),'target':node(edge['target']),
            'declaration':edge,'edge_index':len(out),'specialist_edge':True})
    for tid in (assessment or {}).get('consumed_twins') or []:
        out.append({'source':node(tid),'target':'Layer4','edge_index':len(out),'specialist_edge':True,
            'edge_id':tid+'-assessment','consumed':True,'status':'Active',
            'product':'specialist multiobjective assessment','declaration':{}})
    return out
