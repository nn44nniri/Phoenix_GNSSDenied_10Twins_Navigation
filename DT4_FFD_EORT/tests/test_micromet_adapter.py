import pathlib, tempfile, csv, subprocess, sys,json
P=pathlib.Path(__file__).resolve().parents[1];exe=sys.argv[1]
with tempfile.TemporaryDirectory() as t:
 p=pathlib.Path(t);cfg=p/'case.cfg';cfg.write_text('nx=3\nny=3\nnz=3\ndx=.2\ndy=.2\ndz=.2\nframe=fixture XYZ\nwind=.3\n')
 src=p/'native.csv';mp=p/'mapping.csv'
 with src.open('w') as f,mp.open('w') as g:
  w=csv.writer(f);v=csv.writer(g);w.writerow(['time','lat','lon','h_AGL_m','u','v','w','T_air_C','p_Pa','rho_kg_m3','RH_pct']);v.writerow(['i','j','k','source_row']);r=0
  for k in range(3):
   for j in range(3):
    for i in range(3):r+=1;w.writerow(['fixture-epoch',40+j*.0001,-105+i*.0001,k*.2,.3,0,0,26.85,100000,1.2,50]);v.writerow([i,j,k,r])
 out=p/'field.csv';cmd=[sys.executable,str(P/'tools/adapt_micromet.py'),'--input',str(src),'--mapping',str(mp),'--config',str(cfg),'--output',str(out),'--source-time-column','time','--source-time','fixture-epoch','--initial-time','7','--mapping-provenance','manufactured index map, no real CRS transformation'];subprocess.run(cmd,cwd=P,check=True,capture_output=True)
 subprocess.run([exe,'run','--config',str(cfg),'--root',str(p/'out'),'--micromet-input',str(out),'--initial-time','7','--duration','.02','--frame-dt','.02'],cwd=P,check=True,capture_output=True)
 f=json.loads((p/'out/verification/frame_0.json').read_text());assert f['t']==7 and abs(f['cells'][0][4]-300)<1e-8 and f['cells'][0][37]==50
 bad=cmd.copy();bad[bad.index('fixture-epoch')]='other';assert subprocess.run(bad,cwd=P,capture_output=True).returncode!=0
 print('PASS: exact time, native column mapping, full coverage, CLI integration, wrong source time rejected')
