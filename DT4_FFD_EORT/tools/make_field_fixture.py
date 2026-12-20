#!/usr/bin/env python3
"""Explicit manufactured test data (not measured, not a MicroMet observation)."""
import argparse,pathlib,math,csv

def config(path):
    return dict(s.strip().split('=',1) for s in pathlib.Path(path).read_text().splitlines() if s.strip() and not s.startswith('#'))
def make(cfg,out,epoch=0,end=1):
    out=pathlib.Path(out);out.mkdir(parents=True,exist_ok=True)
    n=[int(cfg['n'+a]) for a in 'xyz'];h=[float(cfg['d'+a]) for a in 'xyz'];o=[float(cfg.get('origin-'+a,v)) for a,v in zip('xyz',[-.6,-.5,-.4])];frame=cfg.get('frame','local Cartesian');rho=float(cfg.get('rho',1.2));wind=float(cfg.get('wind',.3));solid=set()
    if cfg.get('mask'):solid={tuple(map(int,l.split())) for l in pathlib.Path(cfg['mask']).read_text().splitlines() if l.strip()}
    cells=[(i,j,k) for k in range(n[2]) for j in range(n[1]) for i in range(n[0]) if (i,j,k) not in solid]
    def header(f):
        f.write('#schema=FFD_FIELD_V1\n#frame='+frame+'\n#shape='+','.join(map(str,n))+'\n#spacing_m='+','.join(map(str,h))+'\n#origin_m='+','.join(map(str,o))+'\n#source=Manufactured numerical fixture; not measured or calibrated\n#time_s='+str(epoch)+'\n');return csv.writer(f,lineterminator='\n')
    with (out/'initial.csv').open('w') as f:
        w=header(f);w.writerow(['i','j','k','u_m_s','v_m_s','w_m_s','temperature_K','pressure_Pa','density_kg_m3','rh_pct','background_theta_K','cov_uu','cov_vv','cov_ww','cov_uv','cov_uw','cov_vw'])
        for i,j,k in cells:
            z=(k+.5)*h[2];p=100000-rho*9.80665*z;theta=300+.001*z;T=(theta+.01*math.sin(2*math.pi*(i+.5)/n[0]))*(p/100000)**(287.05/1004.)
            w.writerow([i,j,k,wind*(1+.04*math.sin(2*math.pi*(j+.5)/n[1])),.02*wind*math.sin(2*math.pi*(i+.5)/n[0]),.01*wind*math.sin(2*math.pi*(j+.5)/n[1]),T,p,rho*(1-.002*(k+.5)/n[2]),45+5*(k+.5)/n[2],theta,.01,.02,.03,.001,0,0])
    with (out/'boundary.csv').open('w') as f:
        w=header(f);w.writerow(['time_s','axis','i','j','k','velocity_m_s','theta_K'])
        for t in (epoch,end):
            for i,j,k in cells:
                if i==0:w.writerow([t,0,0,j,k,wind*(1+.02*(t-epoch)/(end-epoch)+.01*math.sin(2*math.pi*(j+.5)/n[1])),300+.001*(k+.5)*h[2]])
                # A small positive y-low inflow exercises another boundary axis; X+ balances mass.
                if j==0:w.writerow([t,1,i,0,k,.005*wind*(t-epoch)/(end-epoch),300+.001*(k+.5)*h[2]])
    with (out/'forcing.csv').open('w') as f:
        w=header(f);w.writerow(['time_s','i','j','k','ax_m_s2','ay_m_s2','az_m_s2','heat_K_s'])
        for t in (epoch,end):
            for i,j,k in cells:w.writerow([t,i,j,k,0,0,.0001*(1+t-epoch)*math.sin(2*math.pi*(i+.5)/n[0]),.001*math.sin(2*math.pi*(j+.5)/n[1])])
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--config',required=True);p.add_argument('--output',required=True);p.add_argument('--epoch',type=float,default=0);p.add_argument('--end',type=float,required=True);a=p.parse_args();make(config(a.config),a.output,a.epoch,a.end)
