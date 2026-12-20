#!/usr/bin/env python3
"""Query only a committed stored field, reject future/stale or incomplete stencil."""
import sys,json,math,pathlib
import numpy as np
from field_analysis import load,query,welford,propagate,ages
from run_evidence_v5 import verify
p,m,rows=load(sys.argv[1]);verify(p);xyz=[float(a) for a in sys.argv[2:5]];t,maxage=map(float,sys.argv[5:7]);covpath=sys.argv[7];window=float(sys.argv[8]);detrend=sys.argv[9]=='1'
if not all(map(math.isfinite,xyz+[t,maxage,window])) or min(t,maxage,window)<0:raise ValueError('invalid query coordinates/time')
sel=[r for r in rows if float(r['time_s'])<=t+1e-10]
if not sel:raise ValueError('query before first stored field')
r=sel[-1];field_t=float(r['time_s']);age=max(0.,t-field_t)
if age>maxage+1e-10:raise ValueError('stale field; max-age exceeded')
q=query(p,m,r,xyz);q.update({'query_time_s':t,'field_age_s':age,'timebase':'simulation_seconds','semantic_type':'prediction','operational_validity':None,'lease':None,'reliability':None,'uncertainty':None})
if covpath:
    a=json.loads(pathlib.Path(covpath).read_text())
    if q['J_s_inv'] is not None:q['uncertainty']={'covariance':propagate(a['field'],a['position'],a['cross'],np.reshape(q['J_s_inv'],(3,3))),'type':'conditional supplied-error propagation, not PDE evolution','source':covpath,'calibrated':False}
if window>0:
    seq=[query(p,m,r,xyz) for r in sel if field_t-window-1e-10<=float(r['time_s'])];times=np.array([v['time_s'] for v in seq]);d=np.diff(times);a=np.array([v['wind_m_s'] for v in seq]);stat=None
    if len(seq)>=2 and np.allclose(d,d[0],rtol=1e-8,atol=1e-10):
        if detrend:
            x=times-times.mean();slope=(x[:,None]*a).sum(0)/(x*x).sum();a=a-x[:,None]*slope
        stat=welford(a);stat['detrended']=detrend;stat['window_s']=[float(times[0]),float(times[-1])];stat['interpretation']='resolved variation, not calibrated turbulence'
    q['resolved_statistics']=stat
print(json.dumps(q,allow_nan=False,indent=2))
