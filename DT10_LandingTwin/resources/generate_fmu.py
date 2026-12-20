# Build packaging helper, optional Python for packaging only, not runtime.
import xml.etree.ElementTree as E
from pathlib import Path
import zipfile,sys
root=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'fmu'
root.mkdir(parents=True,exist_ok=True)
r=E.Element('fmiModelDescription',fmiVersion='2.0',modelName='LandingTwinMultiPoint',guid='{37dfe356-5314-44c6-9013-f140d13d1020}',generationTool='LandingTwin multi-point research implementation',variableNamingConvention='flat',numberOfEventIndicators='0')
E.SubElement(r,'CoSimulation',modelIdentifier='LandingTwin',canHandleVariableCommunicationStepSize='true')
units=E.SubElement(r,'UnitDefinitions');
for name,dim in [('m',{'m':'1'}),('m/s',{'m':'1','s':'-1'}),('rad/s',{'rad':'1','s':'-1'}),('N',{'kg':'1','m':'1','s':'-2'}),('J',{'kg':'1','m':'2','s':'-2'}),('s/m',{'s':'1','m':'-1'})]:E.SubElement(E.SubElement(units,'Unit',name=name),'BaseUnit',**dim)
E.SubElement(r,'DefaultExperiment',startTime='0',stopTime='1',stepSize='0.001')
vs=E.SubElement(r,'ModelVariables')
names=['px','py','pz','vx','vy','vz','wx','wy','wz','qw','qx','qy','qz','rx','ry','rz','k','alpha','beta','mu','epsilon','sx','sy','sz','nx','ny','nz','surface_valid','gap','normal_force','force_x','force_y','force_z','elastic_energy']
start=[0,0,.09,0,0,-.3,0,0,0,0,1,0,0,.2,.2,.1,10000,1,.2,.3,.01,0,0,0,0,0,1,0]
u=['m']*3+['m/s']*3+['rad/s']*3+[None]*4+['m']*3+[None,None,'s/m',None,'m/s']+['m']*3+[None]*4+['m','N','N','N','N','J']
# VR 34 is active point count, then 63 input blocks, 63 output blocks and wrench.
entries=[(i,n,u[i],i<28,start[i] if i<28 else None) for i,n in enumerate(names)]
entries.append((34,'support_count',None,True,1))
for p in range(2,65):
 for j,(n,unit) in enumerate(zip(['rx','ry','rz','k','alpha','beta','mu','epsilon'],['m','m','m',None,None,'s/m',None,'m/s'])):
  entries.append((35+(p-2)*8+j,f'p{p}_{n}',unit,True,0))
base=35+63*8
for p in range(2,65):
 for j,(n,unit) in enumerate(zip(['gap','normal_force','force_x','force_y','force_z','elastic_energy'],['m','N','N','N','N','J'])):
  entries.append((base+(p-2)*6+j,f'p{p}_{n}',unit,False,None))
for j,n in enumerate(['total_force_x','total_force_y','total_force_z','total_torque_x','total_torque_y','total_torque_z']):
 entries.append((base+63*6+j,n,'N' if j<3 else 'N.m',False,None))
E.SubElement(E.SubElement(units,'Unit',name='N.m'),'BaseUnit',kg='1',m='2',s='-2')
for i,n,unit,is_input,value in entries:
 d=dict(name=n,valueReference=str(i),causality='input' if is_input else 'output',variability='continuous');
 if not is_input:d['initial']='calculated'
 a=E.SubElement(vs,'ScalarVariable',**d);b={}
 if unit:b['unit']=unit
 if is_input:b['start']=str(value)
 E.SubElement(a,'Real',**b)
s=E.SubElement(r,'ModelStructure');
for tag in ['Outputs','InitialUnknowns']:
 a=E.SubElement(s,tag)
 for idx,(_,_,_,is_input,_) in enumerate(entries,1):
  if not is_input:E.SubElement(a,'Unknown',index=str(idx))
E.indent(r);E.ElementTree(r).write(root/'modelDescription.xml',encoding='utf-8',xml_declaration=True)
# Optional legacy helper; CMake is the normal packaging path. Avoid embedding
# the output archive in itself (or accidentally bundling other release files).
binary=root/'binaries/linux64/LandingTwin.so'
if not binary.is_file():
 raise SystemExit(f'Missing {binary}; build with CMake and copy the x86_64 library first')
archive=root/'LandingTwin.fmu'
tmp=root/'LandingTwin.fmu.tmp'
try:
 with zipfile.ZipFile(tmp,'w',zipfile.ZIP_DEFLATED) as z:
  for p in [root/'modelDescription.xml',binary,*sorted((root/'resources').rglob('*'))]:
   if p.is_file():z.write(p,p.relative_to(root))
 with zipfile.ZipFile(tmp) as z:
  assert z.testzip() is None
 tmp.replace(archive)
finally:
 tmp.unlink(missing_ok=True)
print(archive)
