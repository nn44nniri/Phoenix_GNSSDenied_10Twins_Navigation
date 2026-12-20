# Independent Python ctypes FMI 2 host for comparison against saved CLI CSV.
# Optional test only; no Python dependency in CLI or FMU.
import ctypes as C, csv, pathlib, math, tempfile, zipfile
root=pathlib.Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as temp:
 with zipfile.ZipFile(root/'fmu/AirDataTwin.fmu') as z:z.extractall(temp)
 lib=C.CDLL(str(pathlib.Path(temp)/'binaries/linux64/AirDataTwin.so'))
 libc=C.CDLL(None);libc.calloc.argtypes=[C.c_size_t,C.c_size_t];libc.calloc.restype=C.c_void_p;libc.free.argtypes=[C.c_void_p]
 AL=C.CFUNCTYPE(C.c_void_p,C.c_size_t,C.c_size_t);FR=C.CFUNCTYPE(None,C.c_void_p)
 alloc=AL(libc.calloc);free=FR(libc.free)
 class CB(C.Structure):_fields_=[('logger',C.c_void_p),('allocate',AL),('free',FR),('finish',C.c_void_p),('environment',C.c_void_p)]
 cb=CB(None,alloc,free,None,None)
 def api(name,args,ret=C.c_int):
  f=getattr(lib,'fmi2'+name);f.argtypes=args;f.restype=ret;return f
 P=C.c_void_p;D=C.c_double;I=C.c_int;U=C.c_uint;Z=C.c_size_t;S=C.c_char_p
 instantiate=api('Instantiate',[S,I,S,S,C.POINTER(CB),I,I],P);destroy=api('FreeInstance',[P],None)
 setup=api('SetupExperiment',[P,I,D,D,I,D]);enter=api('EnterInitializationMode',[P]);exit=api('ExitInitializationMode',[P]);end=api('Terminate',[P]);step=api('DoStep',[P,D,D,I]);setr=api('SetReal',[P,C.POINTER(U),Z,C.POINTER(D)]);getr=api('GetReal',[P,C.POINTER(U),Z,C.POINTER(D)])
 def num(v):return math.nan if v=='null' else float(v)
 def set_(inst,params):
  assert setr(inst,(U*len(params))(*params),len(params),(D*len(params))(*params.values()))==0
 def get_(inst,ids):
  vals=(D*len(ids))();assert getr(inst,(U*len(ids))(*ids),len(ids),vals)==0;return list(vals)
 for case in ['pressure_bench','scalar_replay']:
  rows=list(csv.DictReader(open(root/'results'/f'{case}.csv'))); inst=instantiate(b'parity',1,b'{e20657d8-efc9-4ea8-8840-27f7bb74d008}',(pathlib.Path(temp)/'resources').as_uri().encode(),C.byref(cb),0,0);assert inst
  assert setup(inst,0,0,float(rows[0]['time_s']),0,0)==0 and enter(inst)==0
  raw=case=='pressure_bench';set_(inst,{20:0 if raw else 1,21:1.02,22:3,26:1000,27:80000,28:110000,29:250,30:330,31:45,32:.35 if raw else 0,36:1 if raw else 0,38:0});assert exit(inst)==0
  fields=['calibrated_Pa','density_kg_m3','tas_m_s','sigma_m_s','reported_m_s','response_Pa','static_Pa','temp_K']; maxdiff=0.; comparisons=0
  for k,r in enumerate(rows):
   t=float(r['time_s']);h=float(rows[k+1]['time_s'])-t if k+1<len(rows) else .05
   set_(inst,{1:k+1,2:0,3:1 if raw else 0,5:num(r['raw_Pa']),6:num(r['static_Pa']),7:num(r['temp_K']),8:math.nan,9:num(r['reported_m_s']),10:4 if raw else math.nan,11:.0004 if raw else math.nan,12:.01 if raw else math.nan,13:math.nan,14:num(r['reference_Pa'])});assert step(inst,t,h,1)==0
   for name,actual in zip(fields,get_(inst,list(range(40,48)))):
    expected=num(r[name]);assert math.isnan(expected)==math.isnan(actual),(case,k,name,expected,actual)
    if math.isfinite(expected):maxdiff=max(maxdiff,abs(expected-actual));assert math.isclose(expected,actual,rel_tol=1e-12,abs_tol=1e-12),(case,k,name,expected,actual)
    comparisons+=1
  assert end(inst)==0;destroy(inst);print(case, len(rows),'samples',comparisons,'port comparisons; max absolute difference',maxdiff)
