# Authoring utility only. Shipped XML can be used without Python.
import xml.etree.ElementTree as E
r=E.Element('fmiModelDescription',fmiVersion='2.0',modelName='AirDataTwin',guid='{e20657d8-efc9-4ea8-8840-27f7bb74d008}',description='Offline analytical air-data research; not field validated',version='0.1.0',variableNamingConvention='flat',numberOfEventIndicators='0')
E.SubElement(r,'CoSimulation',modelIdentifier='AirDataTwin',canHandleVariableCommunicationStepSize='true',canGetAndSetFMUstate='false',canSerializeFMUstate='false')
u=E.SubElement(r,'UnitDefinitions')
for name,d in {'Pa':{'kg':'1','m':'-1','s':'-2'},'K':{'K':'1'},'kg/m3':{'kg':'1','m':'-3'},'m/s':{'m':'1','s':'-1'},'s':{'s':'1'},'Pa2':{'kg':'2','m':'-2','s':'-4'},'rho2':{'kg':'2','m':'-6'},'q_rho':{'kg':'2','m':'-4','s':'-2'},'v2':{'m':'2','s':'-2'},'J/(kg.K)':{'m':'2','s':'-2','K':'-1'}}.items():E.SubElement(E.SubElement(u,'Unit',name=name),'BaseUnit',**d)
vs=E.SubElement(r,'ModelVariables');outputs=[]
inputs={1:('sample_id','',0),2:('airspeed_semantic','',0),3:('sensor_quality','',0),5:('pressure_diff_raw_Pa','Pa',None),6:('pressure_static_Pa','Pa',None),7:('air_temperature_K','K',None),8:('rho_prior_kg_m3','kg/m3',None),9:('airspeed_reported_input_m_s','m/s',None),10:('var_q','Pa2',None),11:('var_rho','rho2',None),12:('cov_q_or_v_rho','',None),13:('var_v','v2',None),14:('reference_pressure_Pa','Pa',None)}
params={20:('profile','',0),21:('pressure_scale','',None),22:('pressure_offset_Pa','Pa',None),23:('rho_reference','kg/m3',1.225),24:('gas_constant','J/(kg.K)',287.05),25:('qmin','Pa',0),26:('qmax','Pa',None),27:('pmin','Pa',None),28:('pmax','Pa',None),29:('tmin','K',None),30:('tmax','K',None),31:('vmax','m/s',None),32:('pneumatic_tau_s','s',0),33:('min_unc_speed','m/s',.5),34:('ias_scale','',None),35:('ias_offset','m/s',None),36:('calibration_verified','',0),37:('prior_allowed','',0),38:('semantic_verified','',0)}
out={40:('dynamic_pressure_cal_Pa','Pa'),41:('air_density_kg_m3','kg/m3'),42:('tas_est_m_s','m/s'),43:('uncertainty_m_s','m/s'),44:('airspeed_reported_m_s','m/s'),45:('pneumatic_response_Pa','Pa'),46:('static_pressure_Pa','Pa'),47:('temperature_K','K'),48:('tas_available',''),49:('duplicate',''),50:('density_source_code',''),51:('pressure_available',''),52:('uncertainty_available','')}
for group,kind in [(inputs,'input'),(params,'parameter'),(out,'output')]:
 for vr,v in group.items():
  name,unit,*start=v; a=dict(name=name,valueReference=str(vr),causality=kind,variability='fixed' if kind=='parameter' else 'continuous');
  if kind=='parameter':a['initial']='exact'
  if kind=='output':a['initial']='calculated';outputs.append(len(vs)+1)
  b=E.SubElement(vs,'ScalarVariable',**a);attrs={'unit':unit} if unit else {}
  if start:attrs['start']='NaN' if start[0] is None else str(start[0])
  E.SubElement(b,'Real',**attrs)
ms=E.SubElement(r,'ModelStructure');o=E.SubElement(ms,'Outputs');i=E.SubElement(ms,'InitialUnknowns')
for ix in outputs:E.SubElement(o,'Unknown',index=str(ix));E.SubElement(i,'Unknown',index=str(ix))
E.indent(r);E.ElementTree(r).write('fmu/modelDescription.xml',encoding='utf-8',xml_declaration=True)
