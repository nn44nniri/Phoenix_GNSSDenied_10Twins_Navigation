#!/usr/bin/env python3
"""Create display-only reference geometry from the existing exact input files."""
import csv,json,pathlib,hashlib
P=pathlib.Path(__file__).resolve().parents[1]
for case in ['dem','phoenix']:
 d=P/'data'/case;pr=json.loads((d/'provenance.json').read_text());shape=pr['shape'];o=pr['origin'];h=pr['spacing'];data={'shape':shape,'origin':o,'spacing':h,'source':pr,'kind':case}
 if case=='dem':
  p=d/'elevation_sample.csv';a=[[float(x) for x in r] for r in csv.reader(p.open())];assert len(a)==shape[1] and all(len(r)==shape[0] for r in a);v=[[o[0]+(i+.5)*h[0],o[1]+(j+.5)*h[1],z] for j,r in enumerate(a) for i,z in enumerate(r)];t=[]
  for j in range(shape[1]-1):
   for i in range(shape[0]-1):
    q=j*shape[0]+i;t.extend([[q,q+1,q+shape[0]],[q+1,q+shape[0]+1,q+shape[0]]])
  data['display_note']='Triangulated existing DEM samples, not higher-resolution survey or solver geometry';data['elevation']=a
 else:
  p=next(d.glob('*.msh'));lines=p.read_text().splitlines();i=lines.index('$Nodes');n=int(lines[i+1]);vs=[r.split() for r in lines[i+2:i+2+n]];ids={int(r[0]):k for k,r in enumerate(vs)};v=[[float(x) for x in r[1:]] for r in vs];j=lines.index('$Elements');t=[]
  for r in lines[j+2:j+2+int(lines[j+1])]:
   x=list(map(int,r.split()));assert x[1]==2;t.append([ids[k] for k in x[3+x[2]:]])
  data['display_note']='Original MSH triangular surface, native XYZ meters; display separate from voxel solver mask.'
 data.update(vertices=v,triangles=t,source_sha256=hashlib.sha256(p.read_bytes()).hexdigest());(d/'report_geometry.json').write_text(json.dumps(data,separators=(',',':')))
