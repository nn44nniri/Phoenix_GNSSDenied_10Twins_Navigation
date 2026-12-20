#!/usr/bin/env python3
"""Independent Python/ctypes FMI 2 host; no C++ header or core link.
Not an FMI certification suite, not FMPy or a TDOC integration test."""
import ctypes as C, pathlib, zipfile, tempfile, xml.etree.ElementTree as E, math, json
P=pathlib.Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as d:
    with zipfile.ZipFile(P/'fmu/FFD_EORT.fmu') as z:
        assert z.testzip() is None
        z.extractall(d)
    root=E.parse(pathlib.Path(d)/'modelDescription.xml').getroot();assert root.attrib['fmiVersion']=='2.0';co=root.find('CoSimulation');assert co is not None
    m={x.attrib['name']:int(x.attrib['valueReference']) for x in root.find('ModelVariables')};l=C.CDLL(str(pathlib.Path(d)/'binaries/linux64'/ (co.attrib['modelIdentifier']+'.so')))
    def fn(n,r,*a):f=getattr(l,'fmi2'+n);f.restype=r;f.argtypes=a;return f
    ptr=C.c_void_p;si=C.c_int;ss=C.c_char_p;rr=C.c_double;sz=C.c_size_t;vr=C.c_uint;pv=C.POINTER(vr);pr=C.POINTER(rr)
    ver=fn('GetVersion',ss);assert ver()==b'2.0';instantiate=fn('Instantiate',ptr,ss,si,ss,ss,ptr,si,si);h=instantiate(b'host',1,root.attrib['guid'].encode(),(pathlib.Path(d)/'resources').as_uri().encode(),None,0,0);assert h
    free=fn('FreeInstance',None,ptr);setup=fn('SetupExperiment',si,ptr,si,rr,rr,si,rr);enter=fn('EnterInitializationMode',si,ptr);exitinit=fn('ExitInitializationMode',si,ptr);step=fn('DoStep',si,ptr,rr,rr,si);get=fn('GetReal',si,ptr,pv,sz,pr);setreal=fn('SetReal',si,ptr,pv,sz,pr);term=fn('Terminate',si,ptr);reset=fn('Reset',si,ptr)
    try:
        assert setup(h,0,0,0,0,0)==0
        assert setreal(h,(vr*2)(m['wind_x'],m['dt_max']),2,(rr*2)(.3,.01))==0
        assert enter(h)==0 and exitinit(h)==0
        optional=['query_input_density','query_input_RH','query_input_cov_uu']
        unknown=(rr*len(optional))()
        assert get(h,(vr*len(optional))(*(m[x] for x in optional)),len(optional),unknown)==0
        assert all(math.isnan(x) for x in unknown), 'unavailable context must remain NaN'
        names=['u_center','v_center','w_center','theta_center','div_rms','net_flux','field_time'];refs=(vr*len(names))(*(m[x] for x in names));v=(rr*len(names))();records=[]
        for t,dt in [(0,.02),(.02,.03),(.05,.025)]:
            assert step(h,t,dt,1)==0
            assert get(h,refs,len(names),v)==0
            assert abs(v[0]-.3)<1e-9 and abs(v[1])+abs(v[2])<1e-9 and abs(v[3]-300)<1e-9 and v[4]<1e-8 and abs(v[6]-t-dt)<1e-10
            records.append(dict(zip(names,list(v))))
        assert step(h,999,.01,1)!=0 and step(h,.075,-.01,1)!=0
        assert get(h,refs,len(names),v)==0 and abs(v[6]-.075)<1e-10
        assert term(h)==0 and reset(h)==0
        assert setup(h,0,0,2,0,0)==0 and enter(h)==0 and exitinit(h)==0 and step(h,2,.02,1)==0
        assert get(h,refs,len(names),v)==0 and abs(v[6]-2.02)<1e-9
        print(json.dumps({'host':'independent ctypes FMI2 ABI host (not certified)','version':ver().decode(),'status':'PASS','records':records,'invalid_step_rejected':True,'reset_test':True},indent=2))
    finally:free(h)
# Separate geometry and indexed query regression with a controlled one-voxel obstacle.
with tempfile.TemporaryDirectory() as d:
    d=pathlib.Path(d)
    with zipfile.ZipFile(P/'fmu/FFD_EORT.fmu') as z:z.extractall(d)
    root=E.parse(d/'modelDescription.xml').getroot();l=C.CDLL(str(d/'binaries/linux64/FFD_EORT.so'))
    m={x.attrib['name']:int(x.attrib['valueReference']) for x in root.find('ModelVariables')}
    instantiate=fn('Instantiate',ptr,ss,si,ss,ss,ptr,si,si);free=fn('FreeInstance',None,ptr);enter=fn('EnterInitializationMode',si,ptr);exitinit=fn('ExitInitializationMode',si,ptr);step=fn('DoStep',si,ptr,rr,rr,si);get=fn('GetReal',si,ptr,pv,sz,pr)
    setinteger=fn('SetInteger',si,ptr,pv,sz,C.POINTER(si));setstring=fn('SetString',si,ptr,pv,sz,C.POINTER(ss));getbool=fn('GetBoolean',si,ptr,pv,sz,C.POINTER(si));setreal=fn('SetReal',si,ptr,pv,sz,pr)
    mask=d/'mask.txt';mask.write_text('2 2 2\n');h=instantiate(b'geometry',1,root.attrib['guid'].encode(),(d/'resources').as_uri().encode(),None,0,0);assert h
    try:
        assert setinteger(h,(vr*3)(m['nx'],m['ny'],m['nz']),3,(si*3)(6,6,6))==0
        assert setstring(h,(vr*2)(m['mask_path'],m['advection']),2,(ss*2)(str(mask).encode(),b'UPWIND'))==0
        assert setreal(h,(vr*2)(m['wind_x'],m['inlet_amplitude']),2,(rr*2)(.2,.01))==0
        assert enter(h)==0 and exitinit(h)==0 and step(h,0,.01,1)==0
        q=(vr*3)(m['query_index_x'],m['query_index_y'],m['query_index_z']);v=(rr*1)();b=(si*1)();r=(vr*1)(m['query_u']);br=(vr*1)(m['query_valid'])
        assert setinteger(h,q,3,(si*3)(2,2,2))==0 and getbool(h,br,1,b)==0 and b[0]==0 and get(h,r,1,v)!=0
        assert setinteger(h,q,3,(si*3)(1,1,1))==0 and getbool(h,br,1,b)==0 and b[0]==1 and get(h,r,1,v)==0 and math.isfinite(v[0])
        print(json.dumps({'geometry_indexed_query':'PASS','solid_query_rejected':True,'fluid_query_u':v[0],'upwind_and_timed_inlet':'executed'}))
    finally:free(h)
# File-backed host input and nonzero epoch on the same core (manufactured, not real MicroMet).
with tempfile.TemporaryDirectory() as d:
    import sys
    sys.path.insert(0,str(P/'tools'));from make_field_fixture import make
    d=pathlib.Path(d);make({'nx':'6','ny':'6','nz':'6','dx':'.2','dy':'.2','dz':'.2','wind':'.3','frame':'fixture XYZ'},d,10,10.12)
    with zipfile.ZipFile(P/'fmu/FFD_EORT.fmu') as z:z.extractall(d)
    root=E.parse(d/'modelDescription.xml').getroot();l=C.CDLL(str(d/'binaries/linux64/FFD_EORT.so'));m={x.attrib['name']:int(x.attrib['valueReference']) for x in root.find('ModelVariables')}
    instantiate=fn('Instantiate',ptr,ss,si,ss,ss,ptr,si,si);free=fn('FreeInstance',None,ptr);setup=fn('SetupExperiment',si,ptr,si,rr,rr,si,rr);enter=fn('EnterInitializationMode',si,ptr);exitinit=fn('ExitInitializationMode',si,ptr);step=fn('DoStep',si,ptr,rr,rr,si);get=fn('GetReal',si,ptr,pv,sz,pr);setinteger=fn('SetInteger',si,ptr,pv,sz,C.POINTER(si));setstring=fn('SetString',si,ptr,pv,sz,C.POINTER(ss));setreal=fn('SetReal',si,ptr,pv,sz,pr)
    h=instantiate(b'field_host',1,root.attrib['guid'].encode(),(d/'resources').as_uri().encode(),None,0,0);assert h
    try:
        assert setup(h,0,0,10,0,0)==0
        assert setinteger(h,(vr*3)(m['nx'],m['ny'],m['nz']),3,(si*3)(6,6,6))==0
        keys=['dx','dy','dz','wind_x','dt_max'];assert setreal(h,(vr*len(keys))(*(m[k] for k in keys)),len(keys),(rr*len(keys))(.2,.2,.2,.3,.02))==0
        keys=['initial_field_path','boundary_field_path','forcing_field_path','frame','advection'];vals=[str(d/'initial.csv'),str(d/'boundary.csv'),str(d/'forcing.csv'),'fixture XYZ','UPWIND'];assert setstring(h,(vr*len(keys))(*(m[k] for k in keys)),len(keys),(ss*len(keys))(*(s.encode() for s in vals)))==0
        assert enter(h)==0 and exitinit(h)==0 and step(h,10,.04,1)==0
        keys=['field_time','query_u','query_v','query_w','query_theta','query_pressure','div_rms'];v=(rr*len(keys))();assert get(h,(vr*len(keys))(*(m[k] for k in keys)),len(keys),v)==0 and abs(v[0]-10.04)<1e-8 and v[-1]<1e-6
        assert step(h,10.04,.2,1)!=0 and get(h,(vr*len(keys))(*(m[k] for k in keys)),len(keys),v)==0 and abs(v[0]-10.04)<1e-8
        r=(vr*4)(m['query_input_density'],m['query_input_RH'],m['query_input_cov_uu'],m['input_epoch']);ctx=(rr*4)();assert get(h,r,4,ctx)==0 and ctx[0]>0 and 0<ctx[1]<100 and abs(ctx[2]-.01)<1e-12 and ctx[3]==10
        print(json.dumps({'input_context_query':'PASS','file_backed_initial_boundary_forcing':'PASS','time_s':v[0],'expired_forcing_rejected_transactionally':True,'query':dict(zip(keys,v))}))
    finally:free(h)
