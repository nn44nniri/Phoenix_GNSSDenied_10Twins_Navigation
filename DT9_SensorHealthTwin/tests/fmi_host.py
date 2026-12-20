"""Independent ctypes FMI 2 CS master, driven by saved CLI inputs. No C++ core import."""
import ctypes as C, json, pathlib, tempfile, zipfile, xml.etree.ElementTree as ET, math
ROOT=pathlib.Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as td:
    with zipfile.ZipFile(ROOT/'fmu/SensorHealthTwin.fmu') as z:
        assert z.testzip() is None;z.extractall(td)
    root=ET.parse(pathlib.Path(td)/'modelDescription.xml').getroot(); assert root.attrib['fmiVersion']=='2.0'
    vm={v.attrib['name']:int(v.attrib['valueReference']) for v in root.find('ModelVariables')}; assert len(vm)==len(root.find('ModelVariables'))
    lib=C.CDLL(str(pathlib.Path(td)/'binaries/linux64/SensorHealthTwin.so'))
    P=C.c_void_p; I=C.c_int; U=C.c_uint; D=C.c_double; SZ=C.c_size_t; S=C.c_char_p
    def bind(n,args,ret=I):
        f=getattr(lib,'fmi2'+n); f.argtypes=args;f.restype=ret;return f
    inst=bind('Instantiate',[S,I,S,S,P,I,I],P); f=inst(b'dt9',1,root.attrib['guid'].encode(),None,None,0,0); assert f
    setup=bind('SetupExperiment',[P,I,D,D,I,D]);enter=bind('EnterInitializationMode',[P]);exit_=bind('ExitInitializationMode',[P]);step=bind('DoStep',[P,D,D,I]);term=bind('Terminate',[P]);reset=bind('Reset',[P]);free=bind('FreeInstance',[P],None)
    setters={k:bind('Set'+k,[P,C.POINTER(U),SZ,C.POINTER(t)]) for k,t in [('Real',D),('Integer',I),('Boolean',I)]};getters={k:bind('Get'+k,[P,C.POINTER(U),SZ,C.POINTER(t)]) for k,t in [('Real',D),('Integer',I),('Boolean',I),('String',S)]}
    def set_(k,d):
        t=D if k=='Real' else I;n=len(d);assert setters[k](f,(U*n)(*[vm[x] for x in d]),n,(t*n)(*d.values()))==0
    def get_(k,names):
        t=D if k=='Real' else S if k=='String' else I;n=len(names);v=(t*n)();assert getters[k](f,(U*n)(*[vm[x] for x in names]),n,v)==0;return list(v)
    assert step(f,0,.02,1)!=0;assert setup(f,0,0,0,0,0)==0;assert enter(f)==0
    set_('Real',dict(lo=60000,hi=110000,max_age=.2,max_receive_age=.2,var_y=4,var_ref=1,cov=0,k=.5,h=8,lambda_=.2) | {}) if False else None
    set_('Real',{'lo':60000,'hi':110000,'max_age':.2,'max_receive_age':.2,'var_y':4,'var_ref':1,'cov':0,'k':.5,'h':8,'lambda':.2,'ewma_h':1.5})
    set_('Boolean',{'calibrated':1,'use_ewma':0});assert exit_(f)==0
    def nan(v):return float('nan') if v is None else v
    real_names=['residual','residual_variance','normalized_residual','cusum_positive','cusum_negative','ewma','age','receive_age'];n=0
    for l in (ROOT/'reports/fault_injection.jsonl').open():
        r=json.loads(l);t=r['time'];set_('Real',dict(measurement=nan(r['measurement']),reference=nan(r['reference']),source_timestamp=r['source_timestamp'],receive_timestamp=r['receive_timestamp'],now=t,reference_timestamp=t));set_('Integer',dict(sample_id=r['sample_id'],regime=int(t/10),calibration=0));set_('Boolean',dict(present=int(r['measurement'] is not None),aligned=1,reference_independent=1,frame_ok=1,saturated=0,reference_lineage=1));assert step(f,t,.02,1)==0
        for k,v in zip(real_names,get_('Real',real_names)):
            assert (r[k] is None and math.isnan(v)) or (r[k] is not None and math.isclose(v,r[k],rel_tol=1e-12,abs_tol=1e-12)),(n,k,v,r[k])
        assert get_('String',['health_status','health_reason'])==[r['health_status'].encode(),r['health_reason'].encode()]
        assert get_('Integer',['evidence_count','local_count'])==[r['evidence_count'],r['local_count']]
        assert get_('Boolean',['unique','reset'])==[int(r['unique']),int(r['reset'])];n+=1
    assert term(f)==0;assert step(f,n*.02,.02,1)!=0;assert reset(f)==0;assert setup(f,0,0,0,0,0)==0;free(f)
    print(f'Independent FMI 2 ctypes master: {n} CLI/FMU rows equal; lifecycle negative checks and reset passed. XML parsed; no official XSD validation.')
