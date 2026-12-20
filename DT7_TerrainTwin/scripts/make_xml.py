# Packaging helper only; C++ runtime does not need Python.
import xml.etree.ElementTree as E
from pathlib import Path
root=E.Element('fmiModelDescription',fmiVersion='2.0',modelName='TerrainTwin',guid='{dd421a2d-6d5e-4d61-b5a1-cb85c7d35ac7}',generationTool='TerrainTwin C++17',variableNamingConvention='flat',numberOfEventIndicators='0')
E.SubElement(root,'CoSimulation',modelIdentifier='TerrainTwin',canHandleVariableCommunicationStepSize='true',canNotUseMemoryManagementFunctions='true')
u=E.SubElement(root,'UnitDefinitions')
for name,base in [('m',{'m':'1'}),('m2',{'m':'2'}),('rad',{'rad':'1'}),('1',{})]:E.SubElement(E.SubElement(u,'Unit',name=name),'BaseUnit',base)
vs=E.SubElement(root,'ModelVariables');outputs=[]
def var(name,vr,typ,caus,variability,start=None,unit=None):
    a=dict(name=name,valueReference=str(vr),causality=caus,variability=variability)
    if caus=='parameter':a['initial']='exact'
    if caus=='output':a['initial']='calculated';outputs.append(len(vs)+1)
    v=E.SubElement(vs,'ScalarVariable',a);b={}
    if start is not None:b['start']=str(start)
    if unit:b['unit']=unit
    E.SubElement(v,typ,b)
for i,(n,s,u) in enumerate([('query_E_m',10,'m'),('query_N_m',10,'m'),('query_height_MSL_m',130,'m'),('query_height_variance',1,'m2'),('cross_covariance',0,'m2')]):var(n,i,'Real','input','continuous',s,u)
for i,(n,u) in enumerate([('terrain_height_m','m'),('gradient_E','1'),('gradient_N','1'),('slope_rad','rad'),('aspect_rad','rad'),('normal_E','1'),('normal_N','1'),('normal_U','1'),('height_uncertainty_m','m'),('geometric_height_AGL_m','m'),('AGL_uncertainty_m','m')],5):var(n,i,'Real','output','continuous',unit=u)
var('profile',20,'Integer','parameter','fixed',1);var('common_datum',21,'Boolean','input','discrete','true')
for i,n in enumerate(['coverage_flag','nodata_flag','height_available','aspect_available','uncertainty_available','AGL_available'],22):var(n,i,'Boolean','output','discrete')
var('grid_path',30,'String','parameter','fixed','');var('status',31,'String','output','discrete')
ms=E.SubElement(root,'ModelStructure');outs=E.SubElement(ms,'Outputs');ini=E.SubElement(ms,'InitialUnknowns')
for i in outputs:E.SubElement(outs,'Unknown',index=str(i));E.SubElement(ini,'Unknown',index=str(i))
E.indent(root);E.ElementTree(root).write(Path(__file__).resolve().parents[1]/'fmu/modelDescription.xml',encoding='utf-8',xml_declaration=True)
