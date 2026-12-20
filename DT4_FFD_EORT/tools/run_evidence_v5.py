#!/usr/bin/env python3
"""Per-run evidence. No calibrated reliability or physical validity is fabricated."""
import csv,hashlib,json,math,pathlib,sys,statistics,os,datetime
from geometry_v5 import sha,write,cfg
P=pathlib.Path

def verify(p):
    m=json.loads((p/'run_manifest.json').read_text())
    if not m.get('complete'):raise ValueError('incomplete run manifest')
    for name,digest in m['files'].items():
        f=p/name
        if not f.is_file() or sha(f)!=digest:raise ValueError('run artifact mismatch: '+name)
    return m

def percentile(a,q):
    if not a:return None
    a=sorted(a);i=(len(a)-1)*q;k=int(i);return a[k]+(a[min(k+1,len(a)-1)]-a[k])*(i-k)

def mac_check(path,meta,frame):
    with path.open() as f:
        header=f.readline().split();assert header[0]=='FFD_RESTART_V1' and abs(float(header[1])-frame['t'])<1e-9
        arr=[]
        for _ in range(5):
            n=int(f.readline());arr.append([float(f.readline()) for i in range(n)])
    nx,ny,nz=meta['shape'];dx,dy,dz=meta['spacing'];solid=set(meta['solid']);u,v,w=arr[2:];assert [len(x) for x in arr]==[nx*ny*nz,nx*ny*nz,(nx+1)*ny*nz,nx*(ny+1)*nz,nx*ny*(nz+1)]
    err=[];div=[];flux=0;vol=dx*dy*dz;cell=0
    for k in range(nz):
      for j in range(ny):
       for i in range(nx):
        idx=(k*ny+j)*nx+i
        if idx in solid:continue
        a=(k*ny+j)*(nx+1)+i;b=(k*(ny+1)+j)*nx+i;c=(k*ny+j)*nx+i
        d=(u[a+1]-u[a])/dx+(v[b+nx]-v[b])/dy+(w[c+nx*ny]-w[c])/dz
        err.append(abs(d-frame['cells'][cell][6]));div.append(d);flux+=d*vol;cell+=1
    rms=math.sqrt(sum(x*x for x in div)/len(div));mx=max(err)
    if mx>1e-8:raise ValueError('MAC/cell divergence mismatch')
    return {'time_s':frame['t'],'max_cell_divergence_reconstruction_error_s_inv':mx,'rms_s_inv':rms,'net_flux_from_volume_integral_m3_s':flux,'scope':'discrete mass reconstruction, not full momentum/energy balance'}

def finalize(p,exe):
    meta=json.loads((p/'meta.json').read_text());c=cfg(p/'effective.cfg');geo=json.loads((p/'geometry_binding.json').read_text());rows=list(csv.DictReader((p/'index.csv').open()));steps=list(csv.DictReader((p/'step_timeline.csv').open()));s=json.loads((p/'summary_pending.json').read_text());input_hashes=json.loads((p/'input_hashes.json').read_text());
    for item in input_hashes.values():
        if sha(item['path'])!=item['sha256']:raise ValueError('input changed during run: '+item['path'])
    if not rows or len(rows)!=s['frames']:raise ValueError('incomplete frames')
    if len(steps)!=s['steps']:raise ValueError('incomplete step log')
    lat=[float(r['step_ms']) for r in steps];prev=float(rows[0]['time_s']);maxima={k:0. for k in ['div_rms_s_inv','max_div_s_inv','relative_net_flux','poisson_residual_s_inv2','cfl']}
    for r in steps:
        t0,t1,dt=[float(r[k]) for k in ('t0_s','t1_s','dt_s')]
        if not math.isclose(t0,prev,abs_tol=1e-9) or not math.isclose(t1-t0,dt,abs_tol=1e-9) or dt<=0 or r['accepted']!='1':raise ValueError('invalid step chronology')
        prev=t1
        for k in maxima:maxima[k]=max(maxima[k],abs(float(r[k])))
    if not math.isclose(prev,float(rows[-1]['time_s']),abs_tol=1e-9):raise ValueError('final step/frame mismatch')
    records=[];cover=[];mac_checks=[];forcing_hash=hashlib.sha256(json.dumps({'inputs':input_hashes,'effective_config':c},sort_keys=True).encode()).hexdigest();geom_hash=sha(p/'geometry_binding.json');config_hash=sha(p/'effective.cfg');binary_hash=sha(exe)
    for i,r in enumerate(rows):
        f=p/r['file'];d=json.loads(f.read_text());t=float(r['time_s']);cells=d['cells'];
        if abs(d['t']-t)>1e-9 or len(cells)!=math.prod(meta['shape'])-len(meta['solid']) or any(len(x)!=49 or any(y is not None and not math.isfinite(y) for y in x) for x in cells):raise ValueError('invalid frame')
        if i and t<=float(rows[i-1]['time_s']):raise ValueError('nonmonotone frames')
        if (p/f'mac_{i}.state').exists():mac_checks.append(mac_check(p/f'mac_{i}.state',meta,d))
        n=len(cells);g=sum(all(x[j] is not None for j in range(13,22)) for x in cells);td=sum(all(x[j] is not None for j in range(25,28)) for x in cells);cover.append({'time_s':t,'gradient_fraction':g/n,'temporal_fraction':td/n})
        dt=max((float(x['dt_s']) for x in steps if float(x['t1_s'])<=t+1e-10 and (i==0 or float(x['t1_s'])>float(rows[i-1]['time_s'])+1e-10)),default=None)
        fl=float(c.get('feature-length',0));ft=float(c.get('feature-time',0));ratios={'space': [fl/h for h in meta['spacing']] if fl>0 else None,'time':ft/dt if ft>0 and dt else None}
        fid=sha(f);feature={k:{'status':'unvalidated','reason':'no independent feature acceptance evidence'} for k in ['mean','updraft','downdraft','thermal','wave','turbulence']};feature['gradient']={'status':'unvalidated' if g else 'unknown','coverage':g/n,'method':c.get('gradient-mode','centered')};feature['eulerian_dt']={'status':'unvalidated' if td else 'unknown','coverage':td/n,'method':'saved-frame finite difference'}
        records.append({'value':{'field_ref':r['file'],'field_hash':fid},'field_ref':r['file'],'field_hash':fid,'field_id':fid,'unit':'SI per field schema','frame':meta['frame'],'timestamp':t,'timebase':'simulation_seconds','valid_from':None,'valid_until':None,'source_timestamp':c.get('source-timestamp'),'source_timebase':c.get('source-timebase'),'receive_timestamp':None,'semantic_type':'prediction','sample_id':fid,'source':meta['source'],'source_chain':input_hashes,'context_id':c.get('context-id'),'stage_id':c.get('stage-id'),'transaction_id':c.get('transaction-id'),'correlation_group':forcing_hash,'model_version':'0.5.0','tep_version':None,'uncertainty':None,'uncertainty_type':None,'uncertainty_source':None,'quality_score':None,'quality_flag':'NUMERICAL_OUTPUT_ONLY','quality_reason':'accepted numerical step; physical error not calibrated','validity_score':None,'validity_reason':'no independent physical acceptance; frame/datum may be unverified','reliability_prior':None,'reliability_posterior':None,'reliability_evidence_count':0,'feature_validity':feature,'feature_resolution_ratios':ratios,'geometry_hash':geom_hash,'forcing_hash':forcing_hash,'grid_spec':{k:meta[k] for k in ['shape','origin','spacing']},'solver_mode':meta['advection'],'closure_id':meta['closure'],'provenance':{'config_sha256':config_hash,'binary_sha256':binary_hash,'geometry':geo},'applicability_domain':'dry Boussinesq research; operational applicability unestablished'})
    perf={'step_count':len(steps),'latency_ms':{k:percentile(lat,q) for k,q in [('p50',.5),('p95',.95),('p99',.99)]},'numerical_maxima':maxima,'coverage':cover,'mac_mass_checks':mac_checks,'sl_counts':{k:sum(int(r[k]) for r in steps) for k in ('sl_partial_stencils','sl_empty_stencils','sl_hybrid_fallbacks','sl_wall_clips')},'cpu_s':s['cpu_s'],'peak_rss_kib':s['peak_rss_kib'],'wall_s_including_io':s['wall_s_including_io'],'rtf_including_io':s['rtf_including_io'],'deadline_misses':None,'latency_scope':'solver accepted steps; not end-to-end deadline'}
    write(p/'field_manifest.json',records);write(p/'performance.json',perf);write(p/'tep_numerical_evidence.json',{'kind':'uncalibrated numerical evidence, not operational TEP','model_version':'0.5.0','field_manifest_sha256':sha(p/'field_manifest.json'),'independent_reference_count':0,'rmse':None,'bias':None,'coverage_probability':None,'calibrated_uncertainty':None,'reliability':None,'numerical_metrics':perf})
    s['completed']=True;write(p/'run_summary.json',s);(p/'summary_pending.json').unlink()
    write(p/'run_manifest.json',{'schema':'FFD_RUN_MANIFEST_V1','model_version':'0.5.0','files':{str(f.relative_to(p)):sha(f) for f in sorted(p.rglob('*')) if f.is_file() and f.name not in ('run_manifest.json','report_inventory.json') and f.suffix!='.html'},'complete':True})

def main():
    mode=sys.argv[1];p=P(sys.argv[2]);
    if mode=='snapshot':
        c=cfg(p/'effective.cfg');keys=['config','mask','mesh','dem','initial-field','initial-wind-field','initial-temperature-field','initial-pressure-field','initial-density-field','initial-rh-field','initial-covariance-field','micromet-input','boundary-field-file','forcing-field-file','restart-state'];write(p/'input_hashes.json',{k:{'path':str(P(c[k]).resolve()),'sha256':sha(c[k])} for k in keys if c.get(k)})
    elif mode=='finalize':
        try:finalize(p,sys.argv[3])
        except Exception:
            (p/'run_summary.json').unlink(missing_ok=True);raise
    elif mode in ('verify','verify-all'):
        verify(p)
        if mode=='verify-all' and (p/'report_inventory.json').exists():
            for name,item in json.loads((p/'report_inventory.json').read_text()).items():
                if sha(p/name)!=item['sha256'] or sha(p/'run_manifest.json')!=item['run_manifest_sha256']:raise ValueError('report inventory mismatch: '+name)
        if len(sys.argv)>3 and sys.argv[3]:
            g=json.loads((p/'geometry_binding.json').read_text());
            if sha(sys.argv[3])!=g.get('report_geometry_sha256'):raise ValueError('report geometry not bound to run')
    elif mode=='report':
        verify(p);out=P(sys.argv[3]).resolve();inventory=p/'report_inventory.json';d=json.loads(inventory.read_text()) if inventory.exists() else {};d[os.path.relpath(out,p.resolve())]={'sha256':sha(out),'run_manifest_sha256':sha(p/'run_manifest.json')};write(inventory,d)
    else:raise ValueError('unknown mode')
if __name__=='__main__':
    try:main()
    except Exception as e:sys.exit('evidence: '+str(e))
