#!/usr/bin/env python3
"""Independent FMI ABI host (stdlib only). Loads actual zipped FMU, not C++ internals."""
import ctypes as C,csv,math, pathlib, tempfile,zipfile,xml.etree.ElementTree as ET
root=pathlib.Path(__file__).resolve().parents[1]; D=C.c_double; I=C.c_int; U=C.c_uint; P=C.c_void_p; S=C.c_char_p; Z=C.c_size_t
with tempfile.TemporaryDirectory() as d:
    with zipfile.ZipFile(root/'fmu/PropulsionTwin.fmu') as z:z.extractall(d)
    md=ET.parse(pathlib.Path(d)/'modelDescription.xml').getroot(); vs=md.find('ModelVariables'); ports={v.attrib['name']:(int(v.attrib['valueReference']),v.attrib['causality'],v[0].tag) for v in vs}; assert len({v[0] for v in ports.values()})==len(ports)
    for group in ('Outputs','InitialUnknowns'):
        assert {int(n.attrib['index']) for n in md.find('ModelStructure').find(group)}=={j+1 for j,v in enumerate(vs) if v.attrib['causality']=='output'}
    units={v.attrib['name'] for v in md.find('UnitDefinitions')};assert all(v[0].attrib.get('unit') in units for v in vs if v[0].tag=='Real')
    lib=C.CDLL(str(pathlib.Path(d)/'binaries/linux64/PropulsionTwin.so'))
    def fn(n,ret,*args):
        x=getattr(lib,'fmi2'+n);x.restype=ret;x.argtypes=args;return x
    instantiate=fn('Instantiate',P,S,I,S,S,P,I,I); setup=fn('SetupExperiment',I,P,I,D,D,I,D); enter=fn('EnterInitializationMode',I,P); exit=fn('ExitInitializationMode',I,P); do=fn('DoStep',I,P,D,D,I); term=fn('Terminate',I,P); free=fn('FreeInstance',None,P); reset=fn('Reset',I,P)
    setreal=fn('SetReal',I,P,C.POINTER(U),Z,C.POINTER(D));getreal=fn('GetReal',I,P,C.POINTER(U),Z,C.POINTER(D));setint=fn('SetInteger',I,P,C.POINTER(U),Z,C.POINTER(I));setbool=fn('SetBoolean',I,P,C.POINTER(U),Z,C.POINTER(I));getint=fn('GetInteger',I,P,C.POINTER(U),Z,C.POINTER(I))
    def check(status):assert status==0,status
    def arr(a,t):return (t*len(a))(*a)
    def f(x):return float('nan') if x in ('','null') else float(x)
    for case,chains in [('motor_bench',1),('powertrain_replay',2)]:
        with (root/'data'/f'{case}.csv').open() as f1, (root/'reports'/case/'results.csv').open() as f2:inputs=list(csv.DictReader(f1));expected=list(csv.DictReader(f2))
        c=instantiate(b'test',1,md.attrib['guid'].encode(),None,None,0,0);assert c
        check(setup(c,0,0,0,0,0));check(setbool(c,arr([301],U),1,arr([1],I)));check(setint(c,arr([300],U),1,arr([chains],I)));check(enter(c));check(exit(c));
        assert do(c,1,.1,1)!=0 # incorrect communication point must reject
        ins=[n for n,p in ports.items() if p[1]=='input'];outs=[n for n,p in ports.items() if p[1]=='output' and p[2]=='Real']; ints=[n for n,p in ports.items() if p[1]=='output' and p[2]=='Integer'];iv=arr([ports[n][0] for n in ins],U);ov=arr([ports[n][0] for n in outs],U);gv=arr([ports[n][0] for n in ints],U);data=(D*len(outs))();integers=(I*len(ints))(); comparisons=0
        for row,ref in zip(inputs,expected,strict=True):
            t=float(row['source_timestamp_s']);check(setreal(c,iv,len(ins),arr([f(row.get(n,"")) for n in ins],D)));check(do(c,t,.1,1));check(getreal(c,ov,len(outs),data));check(getint(c,gv,len(ints),integers))
            for n,v in zip(outs,data):
                exp=f(ref[n]);assert (math.isnan(exp) and math.isnan(v)) or math.isclose(exp,v,abs_tol=1e-10,rel_tol=1e-12),(case,t,n,exp,v);comparisons+=1
            for n,v in zip(ints,integers):assert int(ref[n])==v,(n,v)
        check(term(c));assert do(c,0,.1,1)!=0;check(reset(c));free(c)
        print(f'PASS {case}: {len(inputs)} FMU steps, {comparisons} real comparisons + discrete values, lifecycle and bad time rejection')
print('PASS XML internal references and unit definitions (NOT external XSD validation)')
