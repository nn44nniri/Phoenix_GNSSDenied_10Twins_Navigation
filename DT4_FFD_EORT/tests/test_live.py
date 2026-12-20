"""Controlled numerical protocol tests; not mission or physical evidence."""
import gzip,json,subprocess,tempfile,sys
from pathlib import Path
import numpy as np
exe=Path(sys.argv[1]).resolve()
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);cfg=p/'test.cfg';cfg.write_text('nx=6\nny=5\nnz=4\ndx=2\ndy=3\ndz=4\nwind=1\ndt=0.1\ntheta0=300\nbc=open-x\n')
 out=p/'result';commands='0 0 1 0.2 0 1.5 300\n1 1 1.2 0.3 0 1.7 300\nSTOP\n'
 run=subprocess.run([str(exe),str(cfg),str(cfg),str(out)],input=commands,text=True,capture_output=True,timeout=40)
 assert run.returncode==0,run.stderr
 assert run.stdout.splitlines()[0]=='READY'
 events=[line.split(',') for line in run.stdout.splitlines()[1:]]
 assert sorted((row[0],int(row[1])) for row in events)==[('body',0),('body',1),('terrain',0),('terrain',1)]
 for kind in ('terrain','body'):
  for i in (0,1):
   frame=json.loads(gzip.decompress((out/kind/f'frame_{i}.json.gz').read_bytes()))
   assert abs(frame['t']-i)<1e-9 and len(frame['cells'])==120,(frame['t'],len(frame['cells']))
   assert all(len(c)==49 for c in frame['cells'])
   assert frame['diag']['relative_net_flux']<=1e-5
   assert frame['diag']['max_div_s_inv']<=1e-6
 terrain=json.loads(gzip.decompress((out/'terrain/frame_1.json.gz').read_bytes()))
 tensor=np.fromfile(out/'terrain/query_1.f64',dtype='<f8').reshape(120,12)
 for i,c in enumerate(terrain['cells']):
  np.testing.assert_allclose(tensor[i,:3],c[:3],atol=1e-8,rtol=1e-8)
  if all(v is not None for v in c[13:22]):np.testing.assert_allclose(tensor[i,3:],c[13:22],atol=1e-8,rtol=1e-8)
 bad=subprocess.run([str(exe),str(cfg),str(cfg),str(p/'bad')],input='1 0 1 0 0 1 300\n',text=True,capture_output=True,timeout=20)
 assert bad.returncode!=0 and 'invalid live request' in bad.stderr
 print('PASS: bound grid, persistent protocol, time, raw field/tensor parity and invalid job rejection')
