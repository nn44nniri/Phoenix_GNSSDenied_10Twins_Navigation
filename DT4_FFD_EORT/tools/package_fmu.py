#!/usr/bin/env python3
import argparse,pathlib,zipfile,xml.etree.ElementTree as E,struct,json
P=pathlib.Path(__file__).resolve().parents[1]
a=argparse.ArgumentParser();a.add_argument('--build',default='build');a.add_argument('--arm64-build');a.add_argument('--output',default='fmu/FFD_EORT.fmu');args=a.parse_args()
root=E.Element('fmiModelDescription',fmiVersion='2.0',modelName='FFD_EORT',guid='{e0346b34-4986-427e-910d-c6a4e9eb9ba4}',generationTool='FFD-EORT research 0.5.0',variableNamingConvention='flat',numberOfEventIndicators='0')
E.SubElement(root,'CoSimulation',modelIdentifier='FFD_EORT',canHandleVariableCommunicationStepSize='true',canNotUseMemoryManagementFunctions='true',needsExecutionTool='false')
units=E.SubElement(root,'UnitDefinitions')
for name,dim in {'m':{'m':'1'},'s':{'s':'1'},'m/s':{'m':'1','s':'-1'},'m2/s':{'m':'2','s':'-1'},'K':{'K':'1'},'K/m':{'K':'1','m':'-1'},'K/s':{'K':'1','s':'-1'},'kg/m3':{'kg':'1','m':'-3'},'m2/s2':{'m':'2','s':'-2'},'1/s':{'s':'-1'},'1/s2':{'s':'-2'},'m3/s':{'m':'3','s':'-1'},'ms':{'s':'1','factor':'0.001'},'Pa':{'kg':'1','m':'-1','s':'-2'},'W/m2':{'kg':'1','s':'-3'},'1':{},'m/s2':{'m':'1','s':'-2'},'%':{'factor':'0.01'}}.items():E.SubElement(E.SubElement(units,'Unit',name=name),'BaseUnit',**dim)
E.SubElement(root,'DefaultExperiment',startTime='0',stopTime='0.1',stepSize='0.02')
mv=E.SubElement(root,'ModelVariables');out=[]
def var(name,vr,kind,unit=None,start=None,input_=False):
    isout=start is None;ca='output' if isout else ('input' if input_ else 'parameter');vari=('continuous' if kind=='Real' else 'discrete') if isout else ('discrete' if input_ else 'fixed');att=dict(name=name,valueReference=str(vr),causality=ca,variability=vari,initial='calculated' if isout else 'exact');
    if input_:att.pop('initial')
    v=E.SubElement(mv,'ScalarVariable',**att);ta={};
    if unit:ta['unit']=unit
    if start is not None:ta['start']=str(start)
    E.SubElement(v,kind,**ta)
    if isout:out.append(len(mv))
for n,vr,u,s in [('wind_x',1,'m/s',.8),('dt_max',2,'s',.02),('nu',3,'m2/s',1.5e-5),('kappa',4,'m2/s',2.1e-5),('theta0',5,'K',300),('dx',6,'m',.05),('dy',7,'m',.05),('dz',8,'m',.05),('theta_gradient',9,'K/m',0),('heat',10,'K/s',0),('rho',11,'kg/m3',1.2),('poisson_tol',12,'1/s2',1e-7),('mass_tol',13,'1/s',1e-6)]:var(n,vr,'Real',u,s)
for n,vr,s in [('nx',20,24),('ny',21,20),('nz',22,16),('maxiter',23,1500)]:var(n,vr,'Integer',start=s)
var('p0',14,'Real','Pa',100000)
var('surface_heat',15,'Real','W/m2',0)
var('roughness',16,'Real','m',0)
var('sponge',17,'Real','1/s',0)
var('sponge_width',18,'Real','m',0)
var('inlet_amplitude',19,'Real','m/s',0)
var('inlet_period',31,'Real','s',1)
var('sound_speed',32,'Real','m/s',0)
var('density_deviation',33,'Real','1',-1)
var('displacement',34,'Real','m',0)
var('air_temperature',35,'Real','K',0)
var('external_x',36,'Real','m/s2',0)
var('external_y',37,'Real','m/s2',0)
var('external_z',38,'Real','m/s2',0)
for k,vr in zip('xyz',range(40,43)):var('query_index_'+k,vr,'Integer',start=-1,input_=True)
for n,vr,v in [('mask_path',50,''),('advection',51,'SL_LINEAR'),('closure',52,'laminar')]:var(n,vr,'String',start=v)
var('open_x',30,'Boolean',start='true')
for k,vr in zip('xyz',range(60,63)):var('initial_wind_'+k,vr,'Real','m/s',0)
for k,vr,v in zip('xyz',range(63,66),[-.6,-.5,-.4]):var('origin_'+k,vr,'Real','m',v)
var('use_initial_wind_vector',66,'Boolean',start='false')
for n,vr in [('initial_field_path',70),('initial_wind_field_path',71),('initial_temperature_field_path',72),('initial_pressure_field_path',73),('initial_density_field_path',74),('initial_rh_field_path',75),('initial_covariance_field_path',76),('micromet_input_path',77),('boundary_field_path',78),('forcing_field_path',79),('restart_state_path',80),('frame',81),('source',82)]:var(n,vr,'String',start={'frame':'local Cartesian','source':'controlled numerical scenario'}.get(n,''))
for n,vr,u in [('u_center',100,'m/s'),('v_center',101,'m/s'),('w_center',102,'m/s'),('theta_center',103,'K'),('pi_center',104,'m2/s2'),('div_rms',105,'1/s'),('net_flux',106,'m3/s'),('field_time',107,'s'),('poisson_residual',108,'1/s2'),('step_ms',109,'ms')]:var(n,vr,'Real',u)
for n,vr,u in [('query_u',120,'m/s'),('query_v',121,'m/s'),('query_w',122,'m/s'),('query_theta',123,'K'),('query_pressure',124,'Pa'),('query_N2',125,'1/s2')]:var(n,vr,'Real',u)
var('query_valid',126,'Boolean')
for n,vr,u in [('query_input_density',127,'kg/m3'),('query_input_RH',128,'%'),('query_background_pressure',129,'Pa'),('query_input_cov_uu',130,'m2/s2'),('query_input_cov_vv',131,'m2/s2'),('query_input_cov_ww',132,'m2/s2'),('query_input_cov_uv',133,'m2/s2'),('query_input_cov_uw',134,'m2/s2'),('query_input_cov_vw',135,'m2/s2'),('input_epoch',136,'s')]:var(n,vr,'Real',u)
for n,vr in [('input_density_available',137),('input_RH_available',138),('input_covariance_available',139)]:var(n,vr,'Boolean')
var('iterations',110,'Integer');var('field_validated',111,'Boolean');var('status',112,'String');var('last_error',113,'String')
ms=E.SubElement(root,'ModelStructure');o=E.SubElement(ms,'Outputs');i=E.SubElement(ms,'InitialUnknowns');
for x in out:E.SubElement(o,'Unknown',index=str(x));E.SubElement(i,'Unknown',index=str(x))
E.indent(root);xml=E.tostring(root,encoding='utf-8',xml_declaration=True);dest=P/args.output;dest.parent.mkdir(exist_ok=True,parents=True)
def arch(binary):
    b=binary.read_bytes()[:20]
    if len(b)<20 or b[:4]!=b'\x7fELF' or b[4]!=2 or b[5]!=1:raise ValueError('expected 64-bit little-endian ELF')
    machine=struct.unpack('<H',b[18:20])[0]
    if machine not in (62,183):raise ValueError('unsupported ELF e_machine '+str(machine))
    return {62:'x86_64',183:'aarch64'}[machine]
def package(binary,destination,expected=None):
    a=arch(binary)
    if expected and a!=expected:raise ValueError('binary architecture mismatch: '+a+' expected '+expected)
    with zipfile.ZipFile(destination,'w',zipfile.ZIP_DEFLATED) as z:
        z.writestr('modelDescription.xml',xml);z.write(binary,'binaries/linux64/FFD_EORT.so')
        z.writestr('resources/platform.json',json.dumps({'os':'Linux','architecture':a,'fmi2_platform_dir':'linux64','separate_archive_per_architecture':True}))
        z.writestr('resources/README.txt','Host supplies file-backed FFD_FIELD_V1 inputs and checkpoint paths, indexed field query; no native FMI array port. Unknown validation status. Linux '+a+' binary. No TDOC integration. FMI2 linux64 is ambiguous: select archive matching architecture.')
    print(destination,a)
package(P/args.build/'FFD_EORT.so',dest)
(P/'fmu/modelDescription.xml').write_bytes(xml)
if args.arm64_build:package(P/args.arm64_build/'FFD_EORT.so',dest.with_name(dest.stem+'_arm64.fmu'),'aarch64')
