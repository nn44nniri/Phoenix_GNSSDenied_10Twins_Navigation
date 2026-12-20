#!/usr/bin/env python3
"""Convert an existing MicroMet CSV to a grid-indexed FFD_FIELD_V1 initial field.
No implicit reprojection, interpolation, nearest-neighbor extrapolation or time matching.
An explicit audited map from TDOC/Terrain/Semantic Adapter is required. Each map row
specifies a 1-based DATA ROW in the source CSV (excluding the header) and i,j,k of a
fluid cell. Source timestamp must exactly match requested source timestamp. A missing
cell or source value is an error, not a fabricated zero. Conversion uses native known
MicroMet column names or explicit per-field aliases. Does not certify the supplied map.
"""
import argparse,csv,hashlib,math,pathlib,json
from make_field_fixture import config

def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 a=argparse.ArgumentParser(description=__doc__);a.add_argument('--input',required=True);a.add_argument('--mapping',required=True);a.add_argument('--config',required=True);a.add_argument('--output',required=True);a.add_argument('--source-time-column',required=True);a.add_argument('--source-time',required=True);a.add_argument('--initial-time',required=True,type=float);a.add_argument('--mapping-provenance',required=True);a.add_argument('--column-map-json',help='JSON object canonical field -> native header, explicit source units as defined by canonical names');x=a.parse_args()
 p,m,o=map(pathlib.Path,[x.input,x.mapping,x.output]);cfg=config(x.config);n=[int(cfg['n'+s]) for s in 'xyz'];h=[float(cfg['d'+s]) for s in 'xyz'];origin=[float(cfg.get('origin-'+s,v)) for s,v in zip('xyz',[-.6,-.5,-.4])];frame=cfg.get('frame','local Cartesian')
 if not math.isfinite(x.initial_time) or x.initial_time<0 or not x.mapping_provenance.strip():raise ValueError('invalid timestamp/provenance')
 solid=set(tuple(map(int,l.split())) for l in pathlib.Path(cfg['mask']).read_text().splitlines() if l.strip()) if cfg.get('mask') else set();expected={(i,j,k) for i in range(n[0]) for j in range(n[1]) for k in range(n[2])}-solid
 with p.open(newline='') as f:r=csv.DictReader(f);src=list(r);header=r.fieldnames or []
 if len(header)!=len(set(header)) or not src or x.source_time_column not in header:raise ValueError('missing/duplicate source header or empty source')
 default={'u_m_s':'u','v_m_s':'v','w_m_s':'w','temperature_C':'T_air_C','pressure_Pa':'p_Pa','density_kg_m3':'rho_kg_m3','rh_pct':'RH_pct'};cm=json.loads(pathlib.Path(x.column_map_json).read_text()) if x.column_map_json else default
 required={'u_m_s','v_m_s','w_m_s','pressure_Pa','density_kg_m3','rh_pct'};temps={'temperature_C','temperature_K','theta_K'}
 if not required<=set(cm) or len(set(cm)&temps)!=1 or not set(cm)<=required|temps|{'background_theta_K'} or not set(cm.values())<=set(header):raise ValueError('complete native field column map required, including units')
 records={};refs=set()
 with m.open(newline='') as f:
  rd=csv.DictReader(f)
  if not {'i','j','k','source_row'}<=set(rd.fieldnames or []):raise ValueError('mapping needs i,j,k,source_row')
  for r in rd:
   q=tuple(int(r[z]) for z in 'ijk');j=int(r['source_row'])-1
   if q not in expected or q in records or not 0<=j<len(src):raise ValueError('mapping cell/index invalid/duplicated')
   row=src[j]
   if row[x.source_time_column]!=x.source_time:raise ValueError('source time differs from requested exact source time')
   vals=[float(row[cm[k]]) for k in cm]
   if not all(math.isfinite(v) for v in vals):raise ValueError('nonfinite input')
   records[q]=vals;refs.add(j)
 if records.keys()!=expected:raise ValueError('mapping does not cover every fluid cell')
 o.parent.mkdir(exist_ok=True,parents=True)
 prov=f'MicroMet CSV {p.name}; sha256 {digest(p)}; mapping sha256 {digest(m)}; source time {x.source_time}; mapping provenance {x.mapping_provenance}'
 if '\n' in prov or '\r' in prov:raise ValueError('newlines in provenance')
 with o.open('w',newline='') as f:
  f.write('#schema=FFD_FIELD_V1\n#frame='+frame+'\n#shape='+','.join(map(str,n))+'\n#spacing_m='+','.join(map(str,h))+'\n#origin_m='+','.join(map(str,origin))+'\n#source='+prov+'\n#time_s='+str(x.initial_time)+'\n');w=csv.writer(f,lineterminator='\n');w.writerow(['i','j','k',*cm]);
  for q in sorted(records,key=lambda q:(q[2],q[1],q[0])):w.writerow([*q,*records[q]])
 sidecar={'source_sha256':digest(p),'mapping_sha256':digest(m),'output_sha256':digest(o),'source_time':x.source_time,'simulation_epoch_s':x.initial_time,'frame':frame,'mapped_cells':len(records),'distinct_source_rows':len(refs),'mapping_provenance':x.mapping_provenance,'spatial_alignment':'externally supplied, not independently certified','evidence_type':'source metadata, not independent validation'};o.with_suffix('.provenance.json').write_text(json.dumps(sidecar,indent=2));print(json.dumps(sidecar))
if __name__=='__main__':main()
