"""Independent FMI host via ctypes; loads the binary from the packaged FMU.
Python is required only by this test, not by the executable or the FMU."""
import ctypes as C, json, math, tempfile, zipfile, sys
from pathlib import Path
from xml.etree import ElementTree as ET
root=Path(__file__).resolve().parents[1]
archive=Path(sys.argv[1]) if len(sys.argv)>1 else root/'fmu/LandingTwin.fmu'
with tempfile.TemporaryDirectory() as td:
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        md=ET.fromstring(z.read('modelDescription.xml'))
        vs=list(md.find('ModelVariables'))
        byname={v.attrib['name']:int(v.attrib['valueReference']) for v in vs}
        assert len(byname)==len(vs)==len(set(byname.values()))
        outputs=[i+1 for i,v in enumerate(vs) if v.attrib['causality']=='output']
        for tag in ('Outputs','InitialUnknowns'):
            assert [int(x.attrib['index']) for x in md.find('ModelStructure/'+tag)]==outputs
        so=Path(td)/'LandingTwin.so';so.write_bytes(z.read('binaries/linux64/LandingTwin.so'))
    m=C.CDLL(str(so)); ptr=C.c_void_p; U=C.c_uint; D=C.c_double; I=C.c_int
    def f(name,args,result=I):
        o=getattr(m,'fmi2'+name);o.argtypes=args;o.restype=result;return o
    inst=f('Instantiate',[C.c_char_p,I,C.c_char_p,C.c_char_p,ptr,I,I],ptr)
    free=f('FreeInstance',[ptr],None)
    setup=f('SetupExperiment',[ptr,I,D,D,I,D]);enter=f('EnterInitializationMode',[ptr]);exitinit=f('ExitInitializationMode',[ptr]);term=f('Terminate',[ptr]);step=f('DoStep',[ptr,D,D,I]);reset=f('Reset',[ptr]);
    setr=f('SetReal',[ptr,C.POINTER(U),C.c_size_t,C.POINTER(D)]);getr=f('GetReal',[ptr,C.POINTER(U),C.c_size_t,C.POINTER(D)])
    supports=[list(map(float,l.split()[1:])) for l in (root/'config/bench.cfg').read_text().splitlines() if l.startswith('support ')]
    def put(values):
        ids=(U*len(values))(*(byname[k] for k in values)); vals=(D*len(values))(*values.values()); assert setr(c,ids,len(values),vals)==0
    def read(keys):
        ids=(U*len(keys))(*(byname[k] for k in keys)); vals=(D*len(keys))();assert getr(c,ids,len(keys),vals)==0;return list(vals)
    count=0;maxerr=0
    for scenario in ['symmetric','asymmetric','sliding','settling']:
        c=inst(b'parity',1,md.attrib['guid'].encode(),None,None,0,0);assert c
        try:
            assert setup(c,0,0,0,0,0)==0 and enter(c)==0
            v={'surface_valid':1,'support_count':len(supports)}
            for i,s in enumerate(supports):
                pre='' if i==0 else f'p{i+1}_'
                v.update({pre+k:x for k,x in zip(['rx','ry','rz','k','alpha','beta','mu','epsilon'],s)})
            put(v);assert exitinit(c)==0
            t=0
            for line in (root/f'results/{scenario}.jsonl').read_text().splitlines():
                r=json.loads(line); tt=r['t']; keys=['px','py','pz','vx','vy','vz','wx','wy','wz','qw','qx','qy','qz'];put(dict(zip(keys,r['position']+r['velocity']+r['omega_enu']+r['attitude_wxyz'])))
                if tt>t: assert step(c,t,tt-t,1)==0;t=tt
                keys=['total_force_x','total_force_y','total_force_z','total_torque_x','total_torque_y','total_torque_z']; ref=r['force']+r['torque']
                for i,p in enumerate(r['points']):
                    pre='' if i==0 else f'p{i+1}_'; keys.extend(pre+k for k in ['gap','normal_force','force_x','force_y','force_z','elastic_energy']);ref.extend([p['gap'],p['fn']]+p['f']+[p['elastic']])
                for a,b in zip(read(keys),ref):
                    if b is None:assert math.isnan(a)
                    else: assert math.isclose(a,b,rel_tol=1e-10,abs_tol=1e-10),(scenario,tt,a,b);maxerr=max(maxerr,abs(a-b))
                count+=1
            put({'surface_valid':0});assert all(math.isnan(x) for x in read(['total_force_x','gap','p2_gap']))
            assert term(c)==0 and reset(c)==0
        finally:free(c)
    print(f'PASS: {count} recorded CLI snapshots / 4 scenarios; all per-point force, gap, elastic energy and total wrench outputs; max abs error {maxerr:.6g} (mixed SI units); missing surface -> NaN. XML structure checks only (not official XSD).')
