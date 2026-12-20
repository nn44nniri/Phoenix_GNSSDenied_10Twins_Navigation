#!/usr/bin/env python3
"""Create offline content-addressed field descriptors, performance and TwinOutput evidence.
No calibrated U/V/R is inferred from numerical checks."""
import pathlib,json,hashlib,statistics,re,csv,platform,subprocess
P=pathlib.Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,d):p.write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n')
lines=(P/'results/ctest.log').read_text().splitlines();cv=[]
for l in lines:
    m=re.search(r'\b(space|time),(\d+),([0-9.eE+-]+),([0-9.eE+-]+)(?:,([0-9.eE+-]+))?',l)
    if m:cv.append(dict(study=m[1],nz=int(m[2]),dt_s=float(m[3]),rmse_K=float(m[4]),max_speed_m_s=float(m[5]) if m[5] else None))
for mode in ('space','time'):
    vals=[a for a in cv if a['study']==mode]
    for i in range(1,len(vals)):vals[i]['previous_error_ratio']=vals[i-1]['rmse_K']/vals[i]['rmse_K']
write(P/'results/convergence.json',{'scope':'manufactured closed box 1-D thermal diffusion embedded in 3-D MAC; not geometry-specific convergence or experimental validation','records':cv})
for group,case in [('',c) for c in ('dem','phoenix','verification')]+[(g,c) for g in ('extension_runs','field_runs') for c in ('dem','phoenix')]:
    parent=P/'results'/group;p=parent/case;meta=json.loads((p/'meta.json').read_text());run=json.loads((p/'run_summary.json').read_text());tm=(parent/f'{case}_time.log').read_text()
    rows=list(csv.DictReader((p/'index.csv').open()));data=[json.loads((p/r['file']).read_text()) for r in rows];d=[f['diag'] for f in data];lat=[x['step_ms'] for x in d if x['step_ms']>0]
    def regex(pattern):
        a=re.search(pattern,tm);return float(a[1]) if a else None
    perf={**run,'host':platform.platform(),'compiler':subprocess.check_output(['c++','--version'],text=True).splitlines()[0]+', CMake Release','user_cpu_s':regex(r'User time \(seconds\):\s*([\d.]+)'),'system_cpu_s':regex(r'System time \(seconds\):\s*([\d.]+)'),'peak_RSS_KiB':regex(r'Maximum resident set size \(kbytes\):\s*([\d.]+)'),'last_step_per_saved_frame_ms':lat,'mean_last_step_ms':statistics.mean(lat) if lat else None,'max_last_step_ms':max(lat) if lat else None,'latency_note':'Legacy last-step-per-frame samples are separate from internal-step percentile samples; exclude initialization and I/O. RTF includes saved frame I/O, excludes initialization. CPU/RSS cover process.','max_saved_div_rms_s_inv':max(x['div_rms_s_inv'] for x in d),'max_saved_local_div_s_inv':max(x['max_div_s_inv'] for x in d),'max_saved_absolute_flux_m3_s':max(abs(x['net_flux_m3_s']) for x in d),'max_saved_relative_flux':max(x['relative_net_flux'] for x in d),'reference_convergence':cv,'convergence_scope':'manufactured thermal verification; see results/grid_refinement/summary.json for separate geometry sensitivity; no physical validation','numerical_validity':'solver residual checks passed on saved frames; no physical validation or uncertainty calibration'}
    write(p/'performance.json',perf)
    provpath=P/f'data/{case}/provenance.json';provenance=json.loads(provpath.read_text()) if provpath.exists() else {'source':'manufactured controlled numerical case'}
    fields=['u','v','w','speed','theta','pi','div','updraft','downdraft','buoyancy','vertical_shear','vorticity_magnitude','strain_magnitude']+[f'J{i}{j}' for i in range(3) for j in range(3)]+['vorticity_x','vorticity_y','vorticity_z','du_dt','dv_dt','dw_dt']; units=['m/s']*4+['K','m2/s2','1/s','m/s','m/s','m/s2']+['1/s']*15+['m/s2']*3
    fields += ['background_pressure','diagnostic_pressure','air_temperature','N2','local_Ri','wall_distance_lower_bound','sponge_coefficient','surface_theta_source']; units += ['Pa','Pa','K','1/s2','1','m','1/s','K/s']
    fields += ['supplied_background_density','supplied_rh','background_theta','input_cov_uu','input_cov_vv','input_cov_ww','input_cov_uv','input_cov_uw','input_cov_vw','external_ax','external_ay','external_az','external_heat']; units += ['kg/m3','%','K']+['(m/s)^2']*6+['m/s2']*3+['K/s']
    all_lat=[float(r['step_ms']) for r in csv.DictReader((p/'step_latency.csv').open())]; ordered=sorted(all_lat)
    import math
    perf.update({'internal_step_latency_samples':len(ordered),'latency_sampling':'first 100000 committed internal steps, excludes initialization and IO','p50_step_ms':ordered[max(0,math.ceil(.50*len(ordered))-1)] if ordered else None,'p95_step_ms':ordered[max(0,math.ceil(.95*len(ordered))-1)] if ordered else None,'p99_step_ms':ordered[max(0,math.ceil(.99*len(ordered))-1)] if ordered else None});write(p/'performance.json',perf)
    manifest=[]
    for r,f in zip(rows,data):
        h=sha(p/r['file']);assert len(f['cells'])==meta['shape'][0]*meta['shape'][1]*meta['shape'][2]-len(meta['solid']);assert all(len(x)==len(fields) for x in f['cells']);assert abs(float(r['time_s'])-f['t'])<1e-9
        manifest.append({'twin_id':'DT4','value':{'field_ref':r['file'],'field_id':'sha256:'+h,'field_hash':h,'grid_ref':'meta.json'},'unit':dict(zip(fields,units)),'frame':meta['frame'],'timestamp':{'value':f['t'],'unit':'s','time_scale':'simulation_clock','utc':None},'source':meta['source'],'context_id':(group or 'baseline')+'-'+case+'-offline-controlled','stage_id':'offline_verification','transaction_id':None,'uncertainty':None,'uncertainty_type':'unknown','uncertainty_source':None,'quality_score':None,'quality_flag':'NUMERIC_CHECKS_ONLY','quality_reason':f['diag'],'validity_score':None,'validity_reason':'physical domain and features unvalidated; no mission use; partial linear stencils and coarse geometry','reliability_prior':None,'reliability_posterior':None,'reliability_evidence_count':0,'tep_version':None,'tep_cell_id':None,'provenance':{'geometry':provenance,'meta_sha256':sha(p/'meta.json'),'solver_header_sha256':sha(P/'include/ffd.hpp'),'additional_solver_headers':{x.name:sha(x) for x in (P/'include').iterdir() if x.is_file() and x.name!='ffd.hpp'},'config_sha256':sha(P/f'configs/{case}.cfg'),'forcing':meta.get('file_sources') or ['controlled assumed forcing; no independent observations'],'input_sha256':{k:sha(P/v) for k,v in meta.get('input_files',{}).items()},'run_command_log':tm.splitlines()[0] if tm else None,'field_hash':h},'model_version':'DT4-research-partial-0.4.0','evidence_type':'numerical_simulation_not_measurement','lease':None,'validity':{'field':'numerically accepted; physical validity unknown','derivatives':'null if stencil incomplete; otherwise numerical estimates not validated','thermal':'controlled dry model only','wave':'unknown','turbulence':'SGS viscosity is a closure, not measured covariance','subgrid':'unknown','query':'offline strict-stencil query via tools/field_analysis.py'}})
    write(p/'field_manifest.json',manifest)
print('Evidence manifests, content hashes, and performance generated.')
