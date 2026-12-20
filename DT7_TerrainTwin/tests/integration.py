"""Separate Python ctypes FMI consumer; no shared terrain code. Python is test-only."""
import ctypes as C, json, pathlib, tempfile, zipfile, subprocess, xml.etree.ElementTree as ET, math
root=pathlib.Path(__file__).resolve().parents[1]
def rows(case): return [json.loads(l) for l in (root/'reports'/case/'samples.jsonl').read_text().splitlines()]
def test():
 with tempfile.TemporaryDirectory() as d:
  with zipfile.ZipFile(root/'build/TerrainTwin.fmu') as z:
   assert z.testzip() is None; z.extractall(d)
  tree=ET.parse(pathlib.Path(d)/'modelDescription.xml').getroot(); assert tree.attrib['fmiVersion']=='2.0'; variables=tree.find('ModelVariables'); vr=[v.attrib['valueReference'] for v in variables]; assert len(vr)==len(set(vr)); assert all(1<=int(u.attrib['index'])<=len(variables) for u in tree.findall('./ModelStructure/Outputs/Unknown'))
  lib=C.CDLL(str(pathlib.Path(d)/'binaries/linux64/TerrainTwin.so'))
  def fn(n,types,rest=C.c_int):
   f=getattr(lib,'fmi2'+n);f.argtypes=types;f.restype=rest;return f
  P=C.c_void_p; I=C.c_int; D=C.c_double; U=C.c_uint; S=C.c_size_t; B=C.c_char_p
  inst=fn('Instantiate',[B,I,B,B,P,I,I],P);setup=fn('SetupExperiment',[P,I,D,D,I,D]);enter=fn('EnterInitializationMode',[P]);exit=fn('ExitInitializationMode',[P]);step=fn('DoStep',[P,D,D,I]);terminate=fn('Terminate',[P]);free=fn('FreeInstance',[P],None)
  setreal=fn('SetReal',[P,C.POINTER(U),S,C.POINTER(D)]);getreal=fn('GetReal',[P,C.POINTER(U),S,C.POINTER(D)]);setint=fn('SetInteger',[P,C.POINTER(U),S,C.POINTER(I)]);setstr=fn('SetString',[P,C.POINTER(U),S,C.POINTER(B)]);getbool=fn('GetBoolean',[P,C.POINTER(U),S,C.POINTER(I)])
  compared=0
  keys=['height','gE','gN','slope','aspect','normalE','normalN','normalU','sigma','AGL','AGL_sigma']
  for case in ['analytic_surface','dem_replay']:
   data=rows(case)
   for mode in sorted(set(r['map'] for r in data)):
    m=inst(b'ctypes',1,tree.attrib['guid'].encode(),None,None,0,0);assert m
    assert setup(m,0,0,0,0,0)==0
    assert setint(m,(U*1)(20),1,(I*1)(mode if case=='analytic_surface' else 3))==0
    if case=='dem_replay':assert setstr(m,(U*1)(30),1,(B*1)(str(root/'data/dem_crop.grid').encode()))==0
    assert enter(m)==exit(m)==0
    t=0
    for r in [r for r in data if r['map']==mode]:
     assert setreal(m,(U*3)(0,1,2),3,(D*3)(r['E'],r['N'],130))==0
     assert step(m,t,1,1)==0;t+=1
     v=(D*11)();assert getreal(m,(U*11)(*range(5,16)),11,v)==0
     for k,x in zip(keys,v):
      if r[k] is None:assert math.isnan(x),(case,k,x)
      else:assert math.isclose(x,r[k],rel_tol=1e-12,abs_tol=1e-12),(case,k,x,r[k])
      compared+=1
     flags=(I*6)();assert getbool(m,(U*6)(*range(22,28)),6,flags)==0
     assert bool(flags[0])==r['coverage'] and bool(flags[1])==r['nodata'] and bool(flags[5])==(r['AGL'] is not None)
    assert terminate(m)==0;free(m)
 print('FMI extracted archive + CLI equivalence:',compared,'scalar comparisons PASS; XML parsed and VR/output indices checked; official XSD not tested')
 required=set('value unit frame timestamp source context_id stage_id uncertainty uncertainty_type uncertainty_source quality_score quality_flag quality_reason validity_score validity_reason reliability_prior reliability_posterior reliability_evidence_count provenance model_version tep_version semantic_type sample_id source_chain applicability_domain source_timestamp receive_timestamp correlation_group'.split())
 for case in ['analytic_surface','dem_replay']:
  p=root/'reports'/case/'twinoutput.jsonl';items=[json.loads(x) for x in p.read_text().splitlines()];assert len(items)==len(rows(case))
  for row in items:
   assert row['twin_id']=='DT7'
   for port,v in row['ports'].items():
    assert required<=v.keys();assert v['semantic_type']=='estimate';assert v['reliability_prior'] is None and v['reliability_posterior'] is None and v['reliability_evidence_count']==0
    if case=='dem_replay': assert v['source_timestamp'] is None;assert v['uncertainty'] is None
   if case=='dem_replay':assert row['ports']['geometric_height_AGL_m']['value'] is None
 print('TwinOutput required fields + missing/reliability semantics PASS (local schema check, not TDOC integration)')
with tempfile.TemporaryDirectory() as out:
 subprocess.run([str(root/'build/terrain_twin'),'run','--case','analytic_surface:','--output',out],cwd=root,check=True)
 subprocess.run([str(root/'build/terrain_twin'),'report','--case','analytic_surface:','--output',out,'--from','10','--to','17'],cwd=root,check=True)
 html=(pathlib.Path(out)/'report.html').read_text();a=html.split(' rows=',1)[1].split(', scenario=',1)[0];r=json.loads(a);assert len(r)==8 and r[0]['t']==10 and r[-1]['t']==17
 bad=subprocess.run([str(root/'build/terrain_twin'),'report','--case','analytic_surface:','--output',out,'--from','90','--to','100'],cwd=root,capture_output=True);assert bad.returncode!=0
 print('Report interval inclusive, empty interval rejected PASS')
test()
