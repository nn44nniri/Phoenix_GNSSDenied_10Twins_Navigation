"""Independent ABI host via ctypes; not a certified FMI host or FMPy."""
import ctypes as c, tempfile,zipfile,sys,csv,math,xml.etree.ElementTree as ET
from pathlib import Path
root=Path(__file__).resolve().parents[1]; fmu=Path(sys.argv[1]) if len(sys.argv)>1 else root/'fmu/EnergyTwin.fmu'
with tempfile.TemporaryDirectory() as t:
 with zipfile.ZipFile(fmu) as z: assert z.testzip() is None;z.extractall(t)
 m=ET.parse(Path(t)/'modelDescription.xml').getroot();assert m.attrib['fmiVersion']=='2.0';lib=c.CDLL(str(Path(t)/'binaries/linux64/EnergyTwin.so'))
 C=c.c_void_p;D=c.c_double;I=c.c_int;U=c.c_uint;S=c.c_char_p;N=c.c_size_t
 def bind(n,rt,*args):fn=getattr(lib,'fmi2'+n);fn.restype=rt;fn.argtypes=args;return fn
 inst=bind('Instantiate',C,S,I,S,S,C,I,I);setup=bind('SetupExperiment',I,C,I,D,D,I,D);enter=bind('EnterInitializationMode',I,C);exit=bind('ExitInitializationMode',I,C);setr=bind('SetReal',I,C,c.POINTER(U),N,c.POINTER(D));getr=bind('GetReal',I,C,c.POINTER(U),N,c.POINTER(D));step=bind('DoStep',I,C,D,D,I);term=bind('Terminate',I,C);reset=bind('Reset',I,C);free=bind('FreeInstance',None,C)
 h=inst(b'test',1,m.attrib['guid'].encode(),None,None,0,0);assert h
 def put(d):assert setr(h,(U*len(d))(*d),len(d),(D*len(d))(*d.values()))==0
 def get(keys):out=(D*len(keys))();assert getr(h,(U*len(keys))(*keys),len(keys),out)==0;return list(out)
 assert setup(h,0,0,0,0,0)==0 and enter(h)==0
 put({11:.9,12:0,13:5,14:.05,15:.03,16:500,17:20,18:9,19:.1,20:293.15,21:1.1,22:0,23:283.15,24:303.15,25:9.6,26:11.4,27:12.6,28:.002,29:.002,30:.002})
 rows=list(csv.DictReader((root/'reports/battery_bench.csv').open()));keys=[8,9,10,31,32,33,34,35,36,37];names=['soc_est','polarization_V','voltage_pred_V','voltage_residual_V','power_observed_W','energy_delivered_Wh','covered_s','coverage','ocv_energy_est_Wh','current_cap_est_A'];prev=0;maxerr=0
 for k,r in enumerate(rows):
  put({0:float(r['current_A']),1:float(r['voltage_V']),2:float(r['temp_K']),3:1,4:1,5:1})
  t0=float(r['time_s']);assert (exit(h) if k==0 else step(h,prev,t0-prev,1))==0;prev=t0
  for got,name in zip(get(keys),names):
   if r[name]=='':assert math.isnan(got),(name,got)
   else:err=abs(got-float(r[name]));maxerr=max(maxerr,err);assert err<1e-10,(name,err)
 assert step(h,prev,0,1)==3;assert term(h)==0;assert reset(h)==0;free(h)
 print(f'PASS independent ctypes host; {len(rows)} samples x {len(keys)} outputs, max abs error {maxerr:g}; lifecycle and invalid step tested')
