#!/usr/bin/env python3
"""Explicit, deterministic geometry adapter. Mesh/DEM inputs are read-only.
Mesh: existing ASCII Gmsh 2.2 triangular surface, conservative AABB voxelization.
DEM: GeoTIFF projected metre CRS, conservative max raster over cell footprint.
All products bound to grid, source bytes and mask; no implicit CRS/datum claims.
"""
import argparse, hashlib, json, math, pathlib, shutil, sys, csv
from collections import deque
P=pathlib.Path

def sha(p):
    with P(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest() if hasattr(hashlib,'file_digest') else hashlib.sha256(f.read()).hexdigest()
def write(p,x):
    p=P(p); t=p.with_suffix(p.suffix+'.tmp');t.write_text(json.dumps(x,allow_nan=False,indent=2)+'\n');t.replace(p)
def cfg(path):return dict(l.split('=',1) for l in P(path).read_text().splitlines() if l and not l.startswith('#'))
def msh(p,scale):
    a=P(p).read_text().splitlines();i=a.index('$MeshFormat');
    if a[i+1].split()!=['2.2','0','8']:raise ValueError('requires ASCII Gmsh 2.2 surface (existing Phoenix format)')
    i=a.index('$Nodes');n=int(a[i+1]);v=[];ids={}
    for r in a[i+2:i+2+n]:
        q=r.split();idx=int(q[0]);xyz=[float(x)*scale for x in q[1:]]
        if idx in ids or len(xyz)!=3 or not all(map(math.isfinite,xyz)):raise ValueError('invalid mesh node')
        ids[idx]=len(v);v.append(xyz)
    j=a.index('$Elements');nt=int(a[j+1]);tri=[]
    for r in a[j+2:j+2+nt]:
        q=list(map(int,r.split()));typ=q[1]
        if typ in (1,15):continue
        if typ!=2 or len(q[3+q[2]:])!=3:raise ValueError('unsupported mesh element; triangle surface required')
        t=[ids[x] for x in q[3+q[2]:]]
        if len(set(t))!=3:raise ValueError('degenerate triangle')
        tri.append(t)
    if not tri:raise ValueError('no triangles')
    return v,tri

def mesh_mask(v,tri,n,o,h):
    if any(min(x[d] for x in v)<o[d]-1e-9 or max(x[d] for x in v)>o[d]+n[d]*h[d]+1e-9 for d in range(3)):raise ValueError('mesh outside grid; enlarge domain or set explicit origin/scale')
    occ=set()
    for t in tri:
        a=[v[x] for x in t];lo=[max(0,math.floor((min(x[d] for x in a)-o[d])/h[d])) for d in range(3)];hi=[min(n[d]-1,math.floor((max(x[d] for x in a)-o[d])/h[d])) for d in range(3)]
        for k in range(lo[2],hi[2]+1):
            for j in range(lo[1],hi[1]+1):
                for i in range(lo[0],hi[0]+1):occ.add((i,j,k))
    q=deque();seen=set()
    for k in range(n[2]):
      for j in range(n[1]):
       for i in range(n[0]):
        a=(i,j,k)
        if any(a[d] in (0,n[d]-1) for d in range(3)) and a not in occ:seen.add(a);q.append(a)
    while q:
        a=q.popleft()
        for d in range(3):
            for s in (-1,1):
                b=list(a);b[d]+=s;b=tuple(b)
                if all(0<=b[i]<n[i] for i in range(3)) and b not in seen and b not in occ:seen.add(b);q.append(b)
    return {(i,j,k) for k in range(n[2]) for j in range(n[1]) for i in range(n[0]) if (i,j,k) not in seen}

def dem_mask(p,n,o,h,crs,band):
    import rasterio
    from rasterio.windows import Window
    import numpy as np
    with rasterio.open(p) as ds:
        if not ds.crs or not ds.crs.is_projected or ds.crs.linear_units.lower() not in ('metre','meter','metres','meters'):raise ValueError('DEM requires projected metre CRS; transform upstream, no guessed ENU')
        if not crs or rasterio.crs.CRS.from_string(crs)!=ds.crs:raise ValueError('explicit --geometry-crs must equal DEM CRS')
        if ds.transform.b!=0 or ds.transform.d!=0 or ds.transform.a<=0 or ds.transform.e>=0:raise ValueError('north-up DEM required')
        if not 1<=band<=ds.count:raise ValueError('DEM band outside dataset')
        # Require complete footprint; no extrapolation or NoData filling.
        if o[0]<ds.bounds.left-1e-8 or o[1]<ds.bounds.bottom-1e-8 or o[0]+n[0]*h[0]>ds.bounds.right+1e-8 or o[1]+n[1]*h[1]>ds.bounds.top+1e-8:raise ValueError('grid outside DEM coverage')
        occ=set();e=[]
        for j in range(n[1]):
            row=[]
            for i in range(n[0]):
                x,y=o[0]+i*h[0],o[1]+j*h[1];w=rasterio.windows.from_bounds(x,y,x+h[0],y+h[1],ds.transform);l=math.floor(w.col_off+1e-9);r=math.ceil(w.col_off+w.width-1e-9);t=math.floor(w.row_off+1e-9);b=math.ceil(w.row_off+w.height-1e-9)
                a=ds.read(band,window=Window(l,t,r-l,b-t),masked=True)
                if a.size==0 or np.ma.getmaskarray(a).any() or not np.isfinite(a).all():raise ValueError('DEM NoData/invalid footprint')
                z=float(a.max());row.append(z)
                for k in range(n[2]):
                    if o[2]+k*h[2]<z:occ.add((i,j,k))
            e.append(row)
    v=[[o[0]+(i+.5)*h[0],o[1]+(j+.5)*h[1],e[j][i]] for j in range(n[1]) for i in range(n[0])];tri=[]
    for j in range(n[1]-1):
        for i in range(n[0]-1):
            q=j*n[0]+i;tri.extend([[q,q+1,q+n[0]],[q+1,q+n[0]+1,q+n[0]]])
    return occ,v,tri,e

def same(a,b):return len(a)==len(b) and all(math.isclose(float(x),float(y),rel_tol=1e-12,abs_tol=1e-10) for x,y in zip(a,b))
def main():
    a=argparse.ArgumentParser();a.add_argument('options');a.add_argument('out');a.add_argument('--bind-only',action='store_true');x=a.parse_args();c=cfg(x.options);out=P(x.out);out.mkdir(parents=True,exist_ok=True)
    n=[int(c['n'+d]) for d in 'xyz'];o=[float(c['origin-'+d]) for d in 'xyz'];h=[float(c['d'+d]) for d in 'xyz'];frame=c['frame'];mesh=c.get('mesh');dem=c.get('dem');mask=c.get('mask');datum=c.get('vertical-datum','unknown');crs=c.get('geometry-crs');geo=None
    if mesh and dem:raise ValueError('choose mesh OR DEM')
    if mesh or dem:
        src=P(mesh or dem).resolve();digest=sha(src)
        if mesh:
            scale=float(c.get('mesh-scale','1'))
            if not math.isfinite(scale) or scale<=0:raise ValueError('invalid mesh-scale')
            v,tri=msh(src,scale);occ=mesh_mask(v,tri,n,o,h);method='conservative triangle AABB + enclosed voxel flood fill';kind='mesh';extra={'mesh_scale_to_m':scale}
        else:
            occ,v,tri,e=dem_mask(src,n,o,h,crs,int(c.get('dem-band','1')));method='conservative maximum of native raster pixels in each footprint';kind='dem';extra={'elevation':e}
        if not occ or len(occ)>=math.prod(n):raise ValueError('geometry must contain solid and fluid cells; check origin/spacing')
        dst=out/'mask.txt';dst.write_text(''.join(f'{i} {j} {k}\n' for i,j,k in sorted(occ)))
        geo={'kind':kind,'shape':n,'origin':o,'spacing':h,'vertices':v,'triangles':tri,'source_sha256':digest,'display_note':method+'; reference surface not identical to voxel occupancy',**extra};write(out/'report_geometry.json',geo)
        info={'source':str(src),'source_sha256':digest,'method':method,'kind':kind,'frame':frame,'crs':crs,'vertical_datum':datum,'physical_transform_verified':False,'shape':n,'origin':o,'spacing':h,'solid_cells':len(occ),'mask_sha256':sha(dst),'report_geometry_sha256':sha(out/'report_geometry.json')}
    elif mask:
        src=P(mask).resolve();side=src.parent/'geometry_binding.json'
        if not side.exists():raise ValueError('unbound mask; use --mesh/--dem or prepared mask with geometry_binding.json')
        info=json.loads(side.read_text())
        if not same(info['shape'],n) or not same(info['origin'],o) or not same(info['spacing'],h) or info['frame']!=frame or info['mask_sha256']!=sha(src):raise ValueError('geometry binding mismatch: grid/frame/mask; regenerate from source')
        original=info.get('source');
        if original and P(original).is_file() and info.get('source_sha256')!=sha(original):raise ValueError('geometry source hash mismatch')
        shutil.copyfile(src,out/'mask.txt');g=src.parent/'report_geometry.json'
        if info.get('report_geometry_sha256'):
            if not g.exists() or sha(g)!=info['report_geometry_sha256']:raise ValueError('reference geometry hash mismatch')
            shutil.copyfile(g,out/'report_geometry.json')
    else:
        info={'kind':'empty_controlled_domain','shape':n,'origin':o,'spacing':h,'frame':frame,'vertical_datum':'unknown','physical_transform_verified':False,'mask_sha256':None,'report_geometry_sha256':None,'solid_cells':0}
    write(out/'geometry_binding.json',info)
if __name__=='__main__':
    try:main()
    except Exception as e:sys.exit('geometry: '+str(e))
