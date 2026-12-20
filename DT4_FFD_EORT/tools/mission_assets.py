"""Source-bound geometry for persistent TDDT DT4 fields; no aircraft commands."""
from pathlib import Path
import json,math,sys
import numpy as np
import rasterio
from rasterio.windows import from_bounds,Window
from pyproj import Geod,Transformer
from geometry_v5 import msh,mesh_mask,sha,write


def prepare(out,dem,origin,target,heading,background,package):
    out=Path(out);package=Path(package);out.mkdir(parents=True,exist_ok=True)
    geod=Geod(ellps='WGS84');ca,sa=math.cos(heading),math.sin(heading)
    def coordinates(x,y):
        n=ca*x-sa*y;e=sa*x+ca*y
        lon,lat,_=geod.fwd(origin['longitude_deg'],origin['latitude_deg'],math.degrees(math.atan2(e,n)),math.hypot(e,n));return lon,lat
    tx=ca*target[0]+sa*target[1];ty=-sa*target[0]+ca*target[1]
    n=[24,16,12];o=[min(0,tx)-150,min(0,ty)-150,0.];h=[(abs(tx)+300)/n[0],(abs(ty)+300)/n[1],1.]
    elevations=[]
    with rasterio.open(dem) as ds:
        trans=Transformer.from_crs('EPSG:4326',ds.crs,always_xy=True)
        for j in range(n[1]):
            row=[]
            for i in range(n[0]):
                corners=[trans.transform(*coordinates(o[0]+(i+a)*h[0],o[1]+(j+b)*h[1])) for a,b in [(0,0),(0,1),(1,0),(1,1)]]
                xs,ys=zip(*corners);bounds=(min(xs),min(ys),max(xs),max(ys))
                if bounds[0]<ds.bounds.left or bounds[1]<ds.bounds.bottom or bounds[2]>ds.bounds.right or bounds[3]>ds.bounds.top:raise ValueError('Live FFD domain outside real DEM coverage')
                w=from_bounds(*bounds,ds.transform);l=math.floor(w.col_off);top=math.floor(w.row_off);right=math.ceil(w.col_off+w.width);bottom=math.ceil(w.row_off+w.height)
                a=ds.read(1,window=Window(l,top,right-l,bottom-top),masked=True)
                if a.size==0 or np.ma.getmaskarray(a).any() or not np.isfinite(a).all():raise ValueError('Live FFD geometry has DEM NoData')
                row.append(float(a.max()*ds.scales[0]+ds.offsets[0]))
            elevations.append(row)
    e=np.array(elevations);o[2]=float(e.min())-10.;h[2]=5.;n[2]=int(math.ceil((max(float(e.max()),origin['altitude_msl_m']+25)-o[2]+20)/h[2]))
    occ={(i,j,k) for k in range(n[2]) for j in range(n[1]) for i in range(n[0]) if o[2]+k*h[2]<e[j,i]}
    vertices=[[o[0]+(i+.5)*h[0],o[1]+(j+.5)*h[1],e[j,i]] for j in range(n[1]) for i in range(n[0])];tri=[]
    for j in range(n[1]-1):
        for i in range(n[0]-1):
            k=j*n[0]+i;tri.extend([[k,k+1,k+n[0]],[k+1,k+n[0]+1,k+n[0]]])
    frame='FLOW_ALIGNED_XY_MSL_m'
    def products(name,n,o,h,occ,vertices,tri,frame,source,kind):
        p=out/name;p.mkdir();mask=p/'mask.txt';mask.write_text(''.join(f'{i} {j} {k}\n' for i,j,k in sorted(occ)))
        geo={'kind':kind,'shape':n,'origin':o,'spacing':h,'vertices':vertices,'triangles':tri,'source_sha256':sha(source),'display_note':'Original source geometry; voxel approximation, no calibrated surface-flow accuracy'};write(p/'report_geometry.json',geo)
        binding={'source':str(Path(source).resolve()),'source_sha256':sha(source),'mask_sha256':sha(mask),'report_geometry_sha256':sha(p/'report_geometry.json'),'shape':n,'origin':o,'spacing':h,'frame':frame,'physical_transform_verified':False,'kind':kind,'method':'Conservative maximum over source raster bounding footprint' if name=='terrain' else 'Source mesh conservative triangle AABB/flood fill','vertical_datum':'source declared MSL; Native contact registration unqualified'};write(p/'geometry_binding.json',binding)
        solid={(k*n[1]+j)*n[0]+i for i,j,k in occ};rho=background['air_density_kg_m3'];pressure=background['pressure_Pa'];temp=pressure/(287.05*rho);theta=temp*(100000/pressure)**(287.05/1004.)
        initial=p/'initial.csv'
        with initial.open('w') as f:
            f.write(f'#schema=FFD_FIELD_V1\n#frame={frame}\n#shape='+','.join(map(str,n))+'\n#spacing_m='+','.join(map(str,h))+'\n#origin_m='+','.join(map(str,o))+'\n#time_s=0\n#source=MicroMet source pressure/density; dry EOS theta; fixed Boussinesq reference\ni,j,k,pressure_Pa,density_kg_m3,background_theta_K,theta_K\n')
            for k in range(n[2]):
                for j in range(n[1]):
                    for i in range(n[0]):
                        if (k*n[1]+j)*n[0]+i in solid:continue
                        f.write(f'{i},{j},{k},{pressure},{rho},{theta},{theta}\n')
        base=dict(l.split('=',1) for l in (package/'configs/phoenix.cfg').read_text().splitlines() if '=' in l)
        base.update({**{'n'+a:str(v) for a,v in zip('xyz',n)},**{'d'+a:str(v) for a,v in zip('xyz',h)},**{'origin-'+a:str(v) for a,v in zip('xyz',o)},'mask':str(mask.resolve()),'initial-field':str(initial.resolve()),'frame':frame,'wind':str(math.hypot(*background['wind_ned_m_s'][:2])),'rho':str(rho),'theta0':str(theta),'theta-gradient':'0','duration':'1','dt':'0.02' if name=='body' else '0.5','frame-dt':'1','source':'TDDT persistent DT4; real source geometry and recorded MicroMet/MESA inputs','advection':'SL_LINEAR','closure':'smagorinsky','memory-mib':'256'})
        cfg=p/'live.cfg';cfg.write_text(''.join(k+'='+v+'\n' for k,v in base.items()))
        meta={'case':'TDDT live '+name,'source':base['source'],'frame':frame,'shape':n,'origin':o,'spacing':h,'solid':sorted(solid),'physical_validation':False,'uncertainty':None,'reliability':None,'closure':base['closure'],'advection':base['advection'],'input_density_scope':'Fixed initial Boussinesq reference; live input density logged separately','thermal_scope':'Spatially uniform initial dry theta derived from source p/rho; missing thermal/roughness forcing not invented','grid_convergence':'NOT_RUN; coarse prototype, no resolved wake/impact claim'};write(p/'meta.json',meta)
        return {'config':str(cfg.resolve()),'metadata':str((p/'meta.json').resolve()),'geometry':str((p/'report_geometry.json').resolve()),'binding':str((p/'geometry_binding.json').resolve()),'shape':n,'frame':frame}
    terrain=products('terrain',n,o,h,occ,vertices,tri,frame,dem,'source_dem_rotated_flow_basis')
    mesh=package/'data/phoenix/Phoenix_VTOL_MeshMatched_Compare_CenterStackFixed_v4.msh';v,tri=msh(mesh,1.);bn=[10,10,6];bo=[-.6,-.6,-.36];bh=[.12]*3
    body=products('body',bn,bo,bh,mesh_mask(v,tri,bn,bo,bh),v,tri,'native mesh XYZ, meters; not ENU/FRD',mesh,'source_phoenix_mesh')
    spec={'schema':'DT4-live-assets-v1','terrain':terrain,'body':body,'flow_heading_rad':heading,'origin':origin,'source_dem_sha256':sha(dem),'rate_s':1.,'maximum_consumable_age_s':2.,'body_direction':'Relative wind magnitude along native mesh +X; FRD registration unavailable','source_ownership':'Terrain source geometry; MicroMet boundary; MESA query; DT4 fluid PDE','spin_up':'No physically validated spin-up time; numerical fields unvalidated'};write(out/'SPEC.json',spec)
    return out/'SPEC.json'
