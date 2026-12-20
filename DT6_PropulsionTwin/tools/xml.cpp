#include "schema.hpp"
#include <iostream>
#include <map>
using namespace dt6;
int main(){std::cout<<R"(<?xml version="1.0" encoding="UTF-8"?>
<fmiModelDescription fmiVersion="2.0" modelName="PropulsionTwin" guid="{9a933595-5c47-46b9-a66b-73bd3171c206}" generationTool="DT6 research C++" variableNamingConvention="flat" numberOfEventIndicators="0">
<CoSimulation modelIdentifier="PropulsionTwin" canHandleVariableCommunicationStepSize="true" canGetAndSetFMUstate="false" canSerializeFMUstate="false" providesDirectionalDerivative="false"/>
<UnitDefinitions>
)";std::map<std::string,std::string> units={{"s","s=\"1\""},{"V","kg=\"1\" m=\"2\" s=\"-3\" A=\"-1\""},{"A","A=\"1\""},{"rpm","s=\"-1\" rad=\"1\" factor=\"0.10471975511965977\""},{"N.m","kg=\"1\" m=\"2\" s=\"-2\""},{"K","K=\"1\""},{"W","kg=\"1\" m=\"2\" s=\"-3\""},{"Wh","kg=\"1\" m=\"2\" s=\"-2\" factor=\"3600\""},{"m/s","m=\"1\" s=\"-1\""},{"kg/m3","kg=\"1\" m=\"-3\""},{"deg","rad=\"1\" factor=\"0.017453292519943295\""},{"1",""},{"N","kg=\"1\" m=\"1\" s=\"-2\""},{"Ohm","kg=\"1\" m=\"2\" s=\"-3\" A=\"-2\""},{"V.s/rad","kg=\"1\" m=\"2\" s=\"-2\" A=\"-1\" rad=\"-1\""},{"N.m/A","kg=\"1\" m=\"2\" s=\"-2\" A=\"-1\""},{"rad/s2","rad=\"1\" s=\"-2\""},{"A/s","A=\"1\" s=\"-1\""},{"m","m=\"1\""},{"rad/s","rad=\"1\" s=\"-1\""},{"N.m.rad/s","kg=\"1\" m=\"2\" s=\"-3\" rad=\"1\""}};for(auto&[k,v]:units)std::cout<<"<Unit name=\""<<k<<"\"><BaseUnit "<<v<<"/></Unit>\n";std::cout<<"</UnitDefinitions>\n<ModelVariables>\n";Params p;for(size_t j=0;j<std::size(inPtrs);j++)std::cout<<"<ScalarVariable name=\""<<inNames[j]<<"\" valueReference=\""<<j<<"\" causality=\"input\" variability=\"continuous\"><Real unit=\""<<inUnits[j]<<"\" start=\"NaN\"/></ScalarVariable>\n";for(size_t j=0;j<std::size(outPtrs);j++)std::cout<<"<ScalarVariable name=\""<<outNames[j]<<"\" valueReference=\""<<100+j<<"\" causality=\"output\" variability=\"continuous\" initial=\"calculated\"><Real unit=\""<<outUnits[j]<<"\"/></ScalarVariable>\n";for(size_t j=0;j<std::size(parPtrs);j++)std::cout<<"<ScalarVariable name=\""<<parNames[j]<<"\" valueReference=\""<<200+j<<"\" causality=\"parameter\" variability=\"fixed\" initial=\"exact\"><Real unit=\""<<parUnits[j]<<"\" start=\""<<p.*parPtrs[j]<<"\"/></ScalarVariable>\n";std::cout<<R"(<ScalarVariable name="chains" valueReference="300" causality="parameter" variability="fixed" initial="exact"><Integer start="1"/></ScalarVariable>
<ScalarVariable name="calibrated" valueReference="301" causality="parameter" variability="fixed" initial="exact"><Boolean start="false"/></ScalarVariable>
<ScalarVariable name="escCal" valueReference="302" causality="parameter" variability="fixed" initial="exact"><Boolean start="false"/></ScalarVariable>
<ScalarVariable name="propCal" valueReference="303" causality="parameter" variability="fixed" initial="exact"><Boolean start="false"/></ScalarVariable>
<ScalarVariable name="escMapPath" valueReference="304" causality="parameter" variability="fixed" initial="exact"><String start=""/></ScalarVariable>
<ScalarVariable name="propMapPath" valueReference="305" causality="parameter" variability="fixed" initial="exact"><String start=""/></ScalarVariable>
<ScalarVariable name="regime" valueReference="310" causality="output" variability="discrete" initial="calculated"><Integer/></ScalarVariable>
<ScalarVariable name="reason_bits" valueReference="311" causality="output" variability="discrete" initial="calculated"><Integer/></ScalarVariable>
<ScalarVariable name="efficiency_source" valueReference="312" causality="output" variability="discrete" initial="calculated"><Integer/></ScalarVariable>
</ModelVariables>
<ModelStructure>
<Outputs>
)";auto emit=[](){for(size_t j=0;j<std::size(outPtrs);j++)std::cout<<"<Unknown index=\""<<std::size(inPtrs)+j+1<<"\"/>\n";for(int j=0;j<3;j++)std::cout<<"<Unknown index=\""<<std::size(inPtrs)+std::size(outPtrs)+std::size(parPtrs)+7+j<<"\"/>\n";};emit();std::cout<<"</Outputs>\n<InitialUnknowns>\n";emit();std::cout<<"</InitialUnknowns>\n</ModelStructure>\n</fmiModelDescription>\n";}
