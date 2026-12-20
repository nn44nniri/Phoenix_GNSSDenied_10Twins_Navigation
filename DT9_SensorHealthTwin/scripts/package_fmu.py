#!/usr/bin/env python3
import sys, pathlib, zipfile, platform, xml.etree.ElementTree as E
build=pathlib.Path(sys.argv[1]); out=pathlib.Path(sys.argv[2]); arch=sys.argv[3] if len(sys.argv)>3 else platform.machine()
root=E.Element('fmiModelDescription',fmiVersion='2.0',modelName='SensorHealthTwin',guid='{9d9a271a-8f33-49d9-bd09-202612080001}',generationTool='DT9 CMake',variableNamingConvention='flat',numberOfEventIndicators='0',version='1.0.0')
E.SubElement(root,'CoSimulation',modelIdentifier='SensorHealthTwin',canHandleVariableCommunicationStepSize='true',canGetAndSetFMUstate='false',canSerializeFMUstate='false',providesDirectionalDerivative='false')
ud=E.SubElement(root,'UnitDefinitions')
for name,attrs in [('s',{'s':'1'}),('Pa',{'kg':'1','m':'-1','s':'-2'}),('Pa2',{'kg':'2','m':'-2','s':'-4'}),('1',{})]: E.SubElement(E.SubElement(ud,'Unit',name=name),'BaseUnit',attrs)
E.SubElement(root,'DefaultExperiment',startTime='0',stepSize='0.02')
mv=E.SubElement(root,'ModelVariables'); outputs=[]
def add(name,vr,typ,caus,start=None,unit=None):
    attrs=dict(name=name,valueReference=str(vr),causality=caus,variability='fixed' if caus=='parameter' else 'continuous' if typ=='Real' and caus=='input' else 'discrete')
    if caus=='parameter':attrs['initial']='exact'
    if caus=='output':attrs['initial']='calculated'
    a=E.SubElement(mv,'ScalarVariable',attrs);b={}
    if start is not None:b['start']=str(start)
    if unit:b['unit']=unit
    E.SubElement(a,typ,b)
    if caus=='output':outputs.append(len(mv))
for i,name in enumerate(['measurement','reference','source_timestamp','receive_timestamp','now','reference_timestamp']):add(name,i,'Real','input','NaN','Pa' if i<2 else 's')
for i,(name,start,unit) in enumerate([('lo','NaN','Pa'),('hi','NaN','Pa'),('max_age','NaN','s'),('max_receive_age','NaN','s'),('var_y','NaN','Pa2'),('var_ref','NaN','Pa2'),('cov','NaN','Pa2'),('k',.5,'1'),('h',8,'1'),('lambda',.2,'1'),('ewma_h',1.5,'1'),('bias0',0,'Pa'),('bias_walk',0,None)],6):add(name,i,'Real','parameter',start,unit)
for i,name in enumerate(['residual','residual_variance','normalized_residual','cusum_positive','cusum_negative','ewma','age','receive_age'],30):add(name,i,'Real','output',unit='Pa' if i==30 else 'Pa2' if i==31 else 's' if i>=36 else '1')
for i,name in enumerate(['sample_id','regime','calibration'],40):add(name,i,'Integer','input',0)
for i,name in enumerate(['status','range_valid','freshness_valid','change_alert','evidence_count','local_count'],43):add(name,i,'Integer','output')
for i,name in enumerate(['present','aligned','reference_independent','frame_ok','saturated','reference_lineage'],50):add(name,i,'Boolean','input','false')
for i,name in enumerate(['use_ewma','calibrated'],56):add(name,i,'Boolean','parameter','false')
for i,name in enumerate(['unique','reset'],58):add(name,i,'Boolean','output')
for i,name in enumerate(['health_reason','health_status'],60):add(name,i,'String','output')
ms=E.SubElement(root,'ModelStructure')
for tag in ['Outputs','InitialUnknowns']:
    el=E.SubElement(ms,tag)
    for idx in outputs:E.SubElement(el,'Unknown',index=str(idx))
E.indent(root);xml=E.tostring(root,encoding='utf-8',xml_declaration=True)
# FMI 2 conventional linux64 path for x86-64; ARM build separate FMU, linux64 is ambiguous on hosts.
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
    z.writestr('modelDescription.xml',xml); z.write(build/'SensorHealthTwin.so','binaries/linux64/SensorHealthTwin.so');z.writestr('resources/README.txt',f'Architecture: {arch}. Pressure channel (Pa). Other units require regenerating XML and host semantic adapter. No TEP calibration. Offline only.\n')
    z.write('include/health.hpp','sources/health.hpp');z.write('src/fmi.cpp','sources/fmi.cpp')
print(out)
