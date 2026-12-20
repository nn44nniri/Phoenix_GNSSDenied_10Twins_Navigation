#!/usr/bin/env python3
import sys,tempfile,pathlib,subprocess,json,csv,math
P=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(P/'tools'));from make_field_fixture import make
exe=pathlib.Path(sys.argv[1]).resolve()
with tempfile.TemporaryDirectory() as t:
    d=pathlib.Path(t);cfg={'nx':'6','ny':'6','nz':'6','dx':'.2','dy':'.2','dz':'.2','wind':'.3','frame':'fixture XYZ','dt':'.02','advection':'UPWIND'};make(cfg,d,10,10.12)
    base=[str(exe),'run'];args=sum((['--'+k,v] for k,v in cfg.items()),[])+['--initial-field',str(d/'initial.csv'),'--boundary-field-file',str(d/'boundary.csv'),'--forcing-field-file',str(d/'forcing.csv')]
    def run(root,extra,success=True,custom=None):
        cmd=base+(args if custom is None else custom)+['--root',str(d/root)]+extra;r=subprocess.run(cmd,cwd=P,capture_output=True,text=True);assert (r.returncode==0)==success,(cmd,r.stdout,r.stderr);return d/root/'verification'
    full=run('full',['--initial-time','10','--duration','.12','--frame-dt','.04']);a=run('part',['--initial-time','10','--duration','.04','--frame-dt','.04']);b=run('resume',['--restart-state',str(a/'checkpoint.state'),'--duration','.08','--frame-dt','.04']);
    def cp(p):return (p/'checkpoint.state').read_text().splitlines()
    vals1=cp(full);vals2=cp(b);assert vals1[0]==vals2[0],(vals1[0],vals2[0]);err=max(abs(float(x)-float(y)) for x,y in zip(vals1[1:],vals2[1:]));assert err<1e-12,err
    f=json.loads((full/'frame_0.json').read_text());assert abs(f['t']-10)<1e-9 and len(f['cells'][0])==49 and f['cells'][0][36]>0 and 0<f['cells'][0][37]<100 and f['cells'][0][39]==.01;assert any(abs(c[1])>1e-5 for c in f['cells']);assert f['diag']['max_div_s_inv']<1e-6
    end=json.loads((full/'frame_3.json').read_text());assert abs(end['t']-10.12)<1e-8 and end['diag']['max_div_s_inv']<1e-6 and end['diag']['upwind_momentum_residual_m_s']<1e-9
    run('expired',['--initial-time','10','--duration','.2','--frame-dt','.04'],False)
    run('changed',['--restart-state',str(a/'checkpoint.state'),'--duration','.04','--rho','1.21'],False)
    for name,mut in [('badframe',lambda s:s.replace('#frame=fixture XYZ','#frame=wrong')),('missing',lambda s:'\n'.join(s.splitlines()[:-1])+'\n'),('badcov',lambda s:s.replace(',0.01,0.02,0.03,0.001,0,0',',0.01,0.02,0.03,0.9,0,0'))]:
        (d/(name+'.csv')).write_text(mut((d/'initial.csv').read_text()));newargs=args.copy();newargs[newargs.index('--initial-field')+1]=str(d/(name+'.csv'));run(name,['--initial-time','10','--duration','.04'],False,custom=newargs)
    # Exercise separate inputs and MicroMet aliases on the same manufactured grid, no spatial guessing.
    lines=(d/'initial.csv').read_text().splitlines();meta=[x for x in lines if x.startswith('#')];rows=list(csv.DictReader(x for x in lines if not x.startswith('#')));groups={'wind':['u_m_s','v_m_s','w_m_s'],'temperature':['temperature_K','background_theta_K'],'pressure':['pressure_Pa'],'density':['density_kg_m3'],'rh':['rh_pct'],'covariance':['cov_uu','cov_vv','cov_ww','cov_uv','cov_uw','cov_vw']};separate=args[:args.index('--initial-field')]
    for key,cols in groups.items():
        path=d/(key+'.csv');names=['i','j','k']+cols
        with path.open('w') as w:w.write('\n'.join(meta)+'\n');wr=csv.DictWriter(w,fieldnames=names,extrasaction='ignore');wr.writeheader();wr.writerows(rows)
        separate+=['--initial-'+key+'-field',str(path)]
    p=run('separate',['--initial-time','10','--duration','.02'],custom=separate);assert len(json.loads((p/'frame_0.json').read_text())['cells'][0])==49
    mm=(d/'initial.csv').read_text().replace('u_m_s,v_m_s,w_m_s','u,v,w').replace('temperature_K,pressure_Pa,density_kg_m3,rh_pct','T_air_K,p_Pa,rho_kg_m3,RH_pct');(d/'micromet.csv').write_text(mm);newargs=args.copy();i=newargs.index('--initial-field');newargs[i:i+2]=['--micromet-input',str(d/'micromet.csv')];run('micromet',['--initial-time','10','--duration','.02'],custom=newargs)
    run('vector',['--bc','closed','--wind','0','--initial-wind-x','.1','--initial-wind-y','.2','--initial-wind-z','.1','--duration','.02'],custom=separate[:separate.index('--initial-wind-field')]);print(json.dumps({'status':'PASS','restart_max_abs_difference':err,'initial_time':f['t'],'fields':len(f['cells'][0]),'max_div':end['diag']['max_div_s_inv'],'momentum_residual':end['diag']['upwind_momentum_residual_m_s'],'rejections':['expired forcing','changed restart config','wrong frame','missing cell','nonPSD covariance'],'separate_fields':True,'indexed_micromet_aliases':True,'initial_vector':True}))
