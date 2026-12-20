#!/usr/bin/env python3
"""Offline preprocessing only. No synthetic fallback. Standard library for masks."""
import argparse,csv,hashlib,json,math,pathlib,urllib.request
ROOT=pathlib.Path(__file__).resolve().parents[1]
BASE='https://raw.githubusercontent.com/nn44nniri/TDDT_phoenixdrone_navigation_GPSdenied/main/boulder_multilayer_map_builder_v20260814_1215/outputs/region_v1_map/terrain_obstacles.tif'
SHA='accb700535fb40eaab8b4743261ecad83fea86ec'
def dem(refresh):
    p=ROOT/'data/dem/elevation_sample.csv'
    if refresh:
        import rasterio
        import numpy as np
        dst=ROOT/'data/dem/terrain_obstacles.tif';urllib.request.urlretrieve(BASE,dst)
        b=dst.read_bytes(); assert hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()==SHA,'Git blob changed'
        with rasterio.open(dst) as ds:
            assert ds.crs.to_epsg()==32613 and ds.descriptions[0]=='terrain_elevation_m'
            a=ds.read(1,masked=True)[176:55:-8,56:177:8];assert a.shape==(16,16) and not a.mask.any();np.savetxt(p,a,delimiter=',',fmt='%.3f')
    a=[[float(v) for v in r] for r in csv.reader(p.open())]
    assert len(a)==16 and all(len(r)==16 and all(math.isfinite(v) and 1000<v<3000 for v in r) for r in a)
    dx=9.983676797900085*8;dy=9.973155301290275*8;dz=25.;z0=1600.;nz=20
    ox=473539.5947014014+(56.5-4)*9.983676797900085;oy=4431445.291367799-(176.5+4)*9.973155301290275
    dest=ROOT/'data/dem/mask.txt';count=0
    with dest.open('w') as f:
        for j,row in enumerate(a):
            for i,z in enumerate(row):
                for k in range(nz):
                    if z0+k*dz<z: # conservative full voxel if intersected by terrain
                        f.write(f'{i} {j} {k}\n');count+=1
    info=dict(source=BASE,git_blob_sha1=SHA,band=1,band_semantic='terrain_elevation_m',sample_rows=list(range(176,55,-8)),sample_cols=list(range(56,177,8)),rounding='3 decimal metres, manually transferred from decoded GitHub blob; refresh to verify all samples',crs='EPSG:32613',vertical_datum='not independently verified; source elevation datum retained',origin=[ox,oy,z0],spacing=[dx,dy,dz],shape=[16,16,nz],solid_cells=count,elevation_min=min(map(min,a)),elevation_max=max(map(max,a)),limitations='sampled raster with stair-step conservative mask; no OSM/DSM obstacles, no actual forcing, no exact ENU reprojection')
    (ROOT/'data/dem/provenance.json').write_text(json.dumps(info,indent=2)); print(info)
    return info

def phoenix():
    p=next((ROOT/'data/phoenix').glob('*.msh'));s=next((ROOT/'data/phoenix').glob('*.vspscript'));lines=p.read_text().splitlines();assert lines[1]=='2.2 0 8';i=lines.index('$Nodes');n=int(lines[i+1]);v={int(r.split()[0]):[float(x) for x in r.split()[1:]] for r in lines[i+2:i+2+n]};j=lines.index('$Elements');nt=int(lines[j+1]);assert 'lengths in METERS' in s.read_text();low=[min(x[k] for x in v.values()) for k in range(3)];high=[max(x[k] for x in v.values()) for k in range(3)];origin=[-.5,-.5,-.24];h=[.04,.04,.04];shape=[26,26,12];mask=set();
    # Conservative triangle AABB rasterization: overestimates occupied volumes. Not watertight solid CFD.
    for line in lines[j+2:j+2+nt]:
        row=list(map(int,line.split()));assert row[1]==2; tri=[v[a] for a in row[3+row[2]:]];assert len(tri)==3
        lo=[max(0,math.floor((min(t[k] for t in tri)-origin[k])/h[k])) for k in range(3)];hi=[min(shape[k]-1,math.floor((max(t[k] for t in tri)-origin[k])/h[k])) for k in range(3)]
        for x in range(lo[0],hi[0]+1):
            for y in range(lo[1],hi[1]+1):
                for z in range(lo[2],hi[2]+1):mask.add((x,y,z))
    # Fill any isolated interior pockets using a flood from all boundary cells.
    from collections import deque
    q=deque();seen=set();
    for x in range(shape[0]):
        for y in range(shape[1]):
            for z in range(shape[2]):
                a=(x,y,z)
                if any(a[k] in (0,shape[k]-1) for k in range(3)) and a not in mask:seen.add(a);q.append(a)
    while q:
        a=q.popleft()
        for k in range(3):
            for sg in (-1,1):
                b=list(a);b[k]+=sg;b=tuple(b)
                if all(0<=b[i]<shape[i] for i in range(3)) and b not in mask and b not in seen:seen.add(b);q.append(b)
    for x in range(shape[0]):
        for y in range(shape[1]):
            for z in range(shape[2]):
                if (x,y,z) not in seen:mask.add((x,y,z))
    (ROOT/'data/phoenix/mask.txt').write_text(''.join(f'{i} {j} {k}\n' for i,j,k in sorted(mask)))
    info=dict(source_msh='https://drive.google.com/file/d/1N_aTWGvB6rekIcCK3uurkrlp5gaCRZNp/view',source_vspscript='https://drive.google.com/file/d/1x7-om0fMlHhTS6p8YbYtah9WHFOoFSm_/view',sha256_msh=hashlib.sha256(p.read_bytes()).hexdigest(),sha256_vspscript=hashlib.sha256(s.read_bytes()).hexdigest(),node_count=n,triangles=nt,bounds_m=[low,high],origin=origin,spacing=h,shape=shape,solid_cells=len(mask),units='meters according to VSPSCRIPT; mesh coordinate ranges consistent with its stated wing tip locations',frame='native mesh XYZ; no body FRD or Earth ENU transformation certified',method='conservative triangle AABB voxels + isolated cavity fill',limitations='coarse, stationary geometry; no rotor actuation, drag calibration, wall shear or detailed aerodynamic validation; no OpenVSP execution')
    (ROOT/'data/phoenix/provenance.json').write_text(json.dumps(info,indent=2));print(info);return info

def cfg(info,case):
    d=dict(zip(('nx','ny','nz'),info['shape']));d.update(zip(('dx','dy','dz'),info['spacing']));d.update(zip(('origin-x','origin-y','origin-z'),info['origin']));d.update({'case':case,'mask':f'data/{case}/mask.txt','source':('GitHub terrain_obstacles.tif sample, controlled forcing' if case=='dem' else 'Drive Phoenix MSH + VSPSCRIPT unit evidence, controlled forcing'),'frame':('UTM 13N grid axes, source elevation datum (not independently confirmed)' if case=='dem' else 'native mesh XYZ, meters; not ENU/FRD'),'wind':3 if case=='dem' else .5,'dt':1 if case=='dem' else .015,'duration':4 if case=='dem' else .09,'frame-dt':1 if case=='dem' else .03,'theta0':300,'theta-gradient':0.002 if case=='dem' else 0,'nu':1.5e-5,'kappa':2.1e-5,'rho':1.2,'heat':0,'bc':'open-x','tol':1e-7,'div-tol':1e-6,'maxiter':2000,'memory-mib':128,'cfl':.5,'closure':'smagorinsky','advection':'SL_HYBRID' if case=='dem' else 'SL_LINEAR','Cs':0.1,'Prt':0.7,'karman':0.41,'diff-tol':1e-9,'flux-tol':1e-5});(ROOT/f'configs/{case}.cfg').write_text(''.join(f'{k}={v}\n' for k,v in d.items()))
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--refresh-dem',action='store_true');args=a.parse_args();cfg(dem(args.refresh_dem),'dem');cfg(phoenix(),'phoenix')
