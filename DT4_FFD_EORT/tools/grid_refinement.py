#!/usr/bin/env python3
"""Three-grid numerical sensitivity on the SAME existing DEM sample / MSH source.
No new physical data. DEM treated as piecewise constant sample tiles. Phoenix revoxelized
from all triangles. Results are not validation or automatic proof of the asymptotic range.
Requires NumPy/SciPy only for offline mesh preparation and reduction.
"""
import argparse,csv,json,math,pathlib,subprocess,time,shutil,tempfile
import numpy as np
from scipy.ndimage import binary_fill_holes
from field_analysis import gci
from make_field_fixture import config
from geometry_v5 import sha,write
P=pathlib.Path(__file__).resolve().parents[1]
def mask(case,n,spacing,origin,geo):
 nx,ny,nz=n;occ=np.zeros((nz,ny,nx),bool)
 if case=='dem':
  a=np.array(geo['elevation']);oy,ox=a.shape
  # Every refined/coarsened cell covers a physical rectangle of the same DTM tiles.
  for j in range(ny):
   j0=int(math.floor(j*oy/ny));j1=int(math.ceil((j+1)*oy/ny));
   for i in range(nx):
    i0=int(math.floor(i*ox/nx));i1=int(math.ceil((i+1)*ox/nx));z=a[j0:j1,i0:i1].max();occ[:,j,i]=origin[2]+np.arange(nz)*spacing[2]<z
 else:
  v=np.array(geo['vertices']);tri=np.array(geo['triangles']);p=v[tri];lo=np.floor((p.min(1)-origin)/spacing).astype(int);hi=np.floor((p.max(1)-origin)/spacing).astype(int);lo=np.maximum(lo,0);hi=np.minimum(hi,np.array(n)-1)
  for a,b in zip(lo,hi):
   if np.all(a<=b):occ[a[2]:b[2]+1,a[1]:b[1]+1,a[0]:b[0]+1]=True
  occ=binary_fill_holes(occ)
 return occ

def study(case,exe,out,keep):
 cfg=config(P/'configs'/f'{case}.cfg');geo=json.loads((P/'data'/case/'report_geometry.json').read_text());n0=geo['shape'];origin=np.array(geo['origin']);h0=np.array(geo['spacing']);extent=np.array(n0)*h0;duration=1. if case=='dem' else .03;rows=[]
 # Same time step across grids so spatial sensitivity isn't deliberately confounded by dt.
 dt=.25 if case=='dem' else .00375
 for r in [.5,1,2]:
  n=[int(i*r) for i in n0];h=extent/np.array(n);occ=mask(case,n,h,origin,geo);tag=f'{n[0]}x{n[1]}x{n[2]}';d=out/case/tag;d.mkdir(parents=True,exist_ok=True);mp=d/'mask.txt'
  with mp.open('w') as f:
   for k,j,i in np.argwhere(occ):f.write(f'{i} {j} {k}\n')
  write(d/'geometry_binding.json',dict(shape=n,origin=origin.tolist(),spacing=h.tolist(),frame=cfg['frame'],vertical_datum='unknown',physical_transform_verified=False,kind='refinement',source_sha256=geo.get('source_sha256'),mask_sha256=sha(mp),report_geometry_sha256=None,solid_cells=int(occ.sum()),method='revoxelized reference geometry'))
  cf={**cfg,**dict(zip(['nx','ny','nz'],n)),**dict(zip(['dx','dy','dz'],h)), 'mask':str(mp), 'duration':str(duration),'frame-dt':str(duration),'dt':str(dt),'memory-mib':'256','maxiter':'4000'};cp=d/'study.cfg';cp.write_text(''.join(f'{k}={v}\n' for k,v in cf.items()));root=d/'run';cmd=[str(exe),'run','--config',str(cp),'--root',str(root)];start=time.perf_counter();r0=subprocess.run(cmd,cwd=P,capture_output=True,text=True);wall=time.perf_counter()-start;(d/'run.log').write_text(r0.stdout+r0.stderr);ifbad=r0.returncode!=0
  if ifbad: rows.append({'shape':n,'spacing_m':h.tolist(),'status':'FAILED','error':r0.stderr.strip(),'wall_s':wall});continue
  p=root/case;idx=list(csv.DictReader((p/'index.csv').open()));f=json.loads((p/idx[-1]['file']).read_text());m=json.loads((p/'meta.json').read_text());assert len(f['cells'])==np.count_nonzero(~occ);a=np.array([[x if x is not None else np.nan for x in c[:6]] for c in f['cells']]);ijk=np.argwhere(~occ);# common far-above-body/top 1/3 volume (z interval fixed on all grids)
  z=origin[2]+(ijk[:,0]+.5)*h[2];cut=origin[2]+extent[2]*.75;weights=np.clip((z+.5*h[2]-np.maximum(z-.5*h[2],cut))/h[2],0,1);selection=weights>0
  speed=float(np.average(a[selection,3],weights=weights[selection]));w=float(np.average(a[selection,2],weights=weights[selection]));row={'shape':n,'spacing_m':h.tolist(),'status':'NUMERIC_ACCEPTED','fluid_cells':len(a),'solid_cells':int(occ.sum()),'selected_cells':int(selection.sum()),'time_s':f['t'],'mean_speed_upper_quarter_m_s':speed,'mean_w_upper_quarter_m_s':w,'max_div_s_inv':f['diag']['max_div_s_inv'],'rms_div_s_inv':f['diag']['div_rms_s_inv'],'wall_s':wall,'time_step_max_s':dt};rows.append(row);(d/'summary.json').write_text(json.dumps(row,indent=2));
  if not keep:shutil.rmtree(root)
  print(case,tag,row,flush=True)
 result={'case':case,'scope':'same existing geometry; discretization sensitivity, not validation','qoi':'mean speed over upper 1/4 of domain; volume-weighted overlap with identical physical upper-quarter interval','records':rows,'gci':None,'gci_note':'No GCI if runs fail or nonmonotonic/nonconvergent sequence'}
 if len(rows)==3 and all(r['status']=='NUMERIC_ACCEPTED' for r in rows):
  a,b,c=[r['mean_speed_upper_quarter_m_s'] for r in rows];result['gci']=gci(c,b,a,2.);result['gci_note']='Conditional three-grid estimate, does not prove asymptotic convergence' if result['gci'] else 'No valid monotonic positive-order GCI for this quantity'
 return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--exe',default='build/ffd_eort');p.add_argument('--output',default='results/grid_refinement');p.add_argument('--keep-frames',action='store_true');a=p.parse_args();out=(P/a.output).resolve();out.mkdir(parents=True,exist_ok=True);s=[study(c,(P/a.exe).resolve(),out,a.keep_frames) for c in ('dem','phoenix')];(out/'summary.json').write_text(json.dumps(s,indent=2,allow_nan=False)+'\n');print(json.dumps(s,indent=2),flush=True)
