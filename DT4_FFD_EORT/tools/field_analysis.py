#!/usr/bin/env python3
"""Offline reference analysis. Coordinates are in the stored frame, never silently ENU.
Requires numpy only for covariance/metrics; no dependency in C++ core or FMU.
"""
import argparse,csv,json,math,pathlib,hashlib
import numpy as np

def load(root):
    p=pathlib.Path(root); m=json.loads((p/'meta.json').read_text()); rows=list(csv.DictReader((p/'index.csv').open())); return p,m,rows

def query(p,m,row,xyz):
    f=json.loads((p/row['file']).read_text()); n=m['shape']; h=np.array(m['spacing']); x=(np.array(xyz)-m['origin'])/h-.5; lo=np.floor(x).astype(int); w=x-lo
    if np.any(lo<0) or np.any(lo+1>=n): raise ValueError('query outside complete cell-centre stencil')
    solid=set(m['solid']); mapping={j:i for i,j in enumerate(k for k in range(math.prod(n)) if k not in solid)}
    values=[]; weights=[]
    for z in (0,1):
        for y in (0,1):
            for x in (0,1):
                off=np.array([x,y,z]); i,j,k=lo+off; idx=int((k*n[1]+j)*n[0]+i)
                if idx in solid: raise ValueError('invalid solid stencil')
                values.append(f['cells'][mapping[idx]]);weights.append(float(np.prod(np.where(off,w,1-w))))
    def field(indices):
        a=[[v[i] for i in indices] for v in values];return None if any(v is None for r in a for v in r) else (np.array(weights)@np.array(a)).tolist()
    return {'time_s':f['t'],'frame':m['frame'],'xyz_m':xyz,'wind_m_s':field(range(3)),'J_s_inv':field(range(13,22)),'eulerian_derivative_m_s2':field(range(25,28)),'field_sha256':hashlib.sha256((p/row['file']).read_bytes()).hexdigest(),'physical_validity':None,'uncertainty':None}

def welford(samples):
    a=np.array(samples,float); mean=np.zeros(3); M=np.zeros((3,3));n=0
    for v in a:
        n+=1; d=v-mean;mean+=d/n;M+=np.outer(d,v-mean)
    if n<2: return {'samples':n,'mean':mean.tolist() if n else None,'covariance':None,'k_res':None,'TI_res':None}
    C=M/(n-1); rms=math.sqrt(max(0,np.trace(C)/3));speed=np.linalg.norm(mean)
    return {'samples':n,'mean':mean.tolist(),'covariance':C.tolist(),'k_res':float(np.trace(C)/2),'rms':rms,'TI_res':float(rms/speed) if speed>1e-8 else None,'subgrid_covariance':None,'total_turbulence_covariance':None,'interpretation':'resolved temporal variation only; not independently calibrated turbulence; no detrending'}

def matrix(a):
    x=np.asarray(a,float)
    if x.shape!=(3,3) or not np.isfinite(x).all():raise ValueError('expected finite 3x3 matrix')
    return x

def psd(a):
    if not np.allclose(a,a.T,atol=1e-10,rtol=0) or np.linalg.eigvalsh((a+a.T)/2).min()<-1e-10:raise ValueError('covariance not symmetric PSD')

def propagate(F,X,C,J):
    F,X,C,J=map(matrix,(F,X,C,J));psd(np.block([[F,C],[C.T,X]]));Q=F+J@X@J.T+C@J.T+J@C.T;psd(Q);return Q.tolist()

def bounds(eF,Kx,ex,Kt,et):
    if any(not math.isfinite(v) or v<0 for v in (eF,Kx,ex,Kt,et)):raise ValueError('nonnegative finite bounds required')
    return eF+Kx*ex+Kt*et

def gci(f1,f2,f3,r,Fs=1.25):
    d21=f2-f1;d32=f3-f2
    if r<=1 or f1==0 or d21*d32<=0 or abs(d32)<=abs(d21):return None
    p=math.log(abs(d32/d21))/math.log(r);return {'observed_order':p,'GCI12_fraction':Fs*abs(d21)/(abs(f1)*(r**p-1)),'r':r,'scope':'monotonic three-grid estimate; asymptotic range requires further checks'}

def reference_metrics(pred,truth,threshold,lower=None,upper=None):
    a,b=np.array(pred,float),np.array(truth,float)
    if a.shape!=b.shape or a.ndim!=2 or a.shape[1]!=3 or not len(a) or not np.isfinite(a).all() or not np.isfinite(b).all() or threshold<0:raise ValueError('invalid matched reference vectors')
    r=b-a;sel=np.abs(b[:,2])>threshold
    out={'n':len(a),'residual_obs_minus_model':r.tolist(),'rmse':np.sqrt(np.mean(r*r,axis=0)).tolist(),'bias_model_minus_obs':(-r.mean(0)).tolist(),'vertical_sign_n':int(sel.sum()),'vertical_sign_agreement':float(np.mean(np.sign(a[sel,2])==np.sign(b[sel,2]))) if sel.any() else None,'interval_coverage':None}
    if lower is not None and upper is not None:
        l,u=np.array(lower,float),np.array(upper,float)
        if l.shape!=a.shape or u.shape!=a.shape or not np.isfinite(l).all() or not np.isfinite(u).all() or np.any(l>u):raise ValueError('invalid interval')
        out['interval_coverage']=np.mean((b>=l)&(b<=u),axis=0).tolist()
    return out

def wave(N2,kh,kz):
    if N2<=0 or kh<0 or kh*kh+kz*kz==0:raise ValueError('stable nonzero wavenumber required')
    return math.sqrt(N2*kh*kh/(kh*kh+kz*kz))

def ou_step(previous,sigma,tau,dt,epsilon):
    """Optional local synthetic sampling; does not enter PDE or generate observations."""
    v,s,t,e=map(lambda x:np.asarray(x,float),(previous,sigma,tau,epsilon))
    if any(x.shape!=(3,) or not np.isfinite(x).all() for x in (v,s,t,e)) or np.any(s<0) or np.any(t<=0) or not math.isfinite(dt) or dt<=0:raise ValueError('invalid OU inputs')
    a=np.exp(-dt/t);return (a*v+s*np.sqrt(-np.expm1(-2*dt/t))*e).tolist()

def ages(query_time,field_time,mono_now=None,mono_recv=None):
    if not all(math.isfinite(t) for t in (query_time,field_time)) or query_time<field_time:raise ValueError('inconsistent simulation clock')
    if (mono_now is None)!=(mono_recv is None):raise ValueError('monotonic pair required')
    if mono_now is not None and (not math.isfinite(mono_now) or not math.isfinite(mono_recv) or mono_now<mono_recv):raise ValueError('inconsistent receive clock')
    return {'field_age_s':query_time-field_time,'receive_age_s':None if mono_now is None else mono_now-mono_recv,'lease':None}

def main():
    a=argparse.ArgumentParser();a.add_argument('root');a.add_argument('--xyz',nargs=3,type=float,required=True);a.add_argument('--from',dest='start',type=float,default=0);a.add_argument('--to',type=float,default=math.inf);a.add_argument('--covariance-json');a.add_argument('--output');args=a.parse_args();p,m,rows=load(args.root);q=[query(p,m,r,args.xyz) for r in rows if args.start<=float(r['time_s'])<=args.to];
    if not q:raise ValueError('empty interval')
    dt=np.diff([v['time_s'] for v in q]);stat=welford([v['wind_m_s'] for v in q]) if not len(dt) or np.allclose(dt,dt[0],rtol=1e-8,atol=1e-10) else {'status':'unknown: irregular interval; select uniform frames'}
    if args.covariance_json:
        u=json.loads(pathlib.Path(args.covariance_json).read_text());
        for v in q:
            if v['J_s_inv'] is not None:v['uncertainty']={'covariance':propagate(u['field'],u['position'],u['cross'],np.reshape(v['J_s_inv'],(3,3))), 'source':args.covariance_json,'calibrated':False}
    out={'queries':q,'resolved_statistics':stat};s=json.dumps(out,indent=2,allow_nan=False);print(s) if not args.output else pathlib.Path(args.output).write_text(s+'\n')
if __name__=='__main__':main()
