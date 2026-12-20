#include "io.hpp"
#include <cstring>
#include <memory>
// FMI 2.0 C ABI, CoSimulation, no model-exchange/state serialization capability.
extern "C" {
using C=void*; using R=double; using I=int; using B=int; using VR=unsigned; using S=const char*; using Status=int;
struct Callbacks {void(*logger)(void*,S,Status,S,S,...);void*(*allocateMemory)(size_t,size_t);void(*freeMemory)(void*);void(*stepFinished)(void*,Status);void* environment;};
}
namespace {using namespace dt6;struct Instance {Params p; Input in; Output out; std::unique_ptr<Model> model; std::string esc,prop; int state=0; double time=0; bool stopDefined=false;double stop=0;};constexpr int OK=0,ERR=3; constexpr auto NI=std::size(inPtrs),NO=std::size(outPtrs),NP=std::size(parPtrs);constexpr const char* GUID="{9a933595-5c47-46b9-a66b-73bd3171c206}";}
extern "C" {
S fmi2GetTypesPlatform(){return "default";} S fmi2GetVersion(){return "2.0";}
C fmi2Instantiate(S name,I type,S guid,S,const Callbacks*,B,B){if(!name||!*name||type!=1||!guid||std::strcmp(guid,GUID))return nullptr;try{return new Instance;}catch(...){return nullptr;}}
void fmi2FreeInstance(C c){delete static_cast<Instance*>(c);} Status fmi2SetDebugLogging(C c,B,size_t,const S[]){return c?OK:ERR;}
Status fmi2SetupExperiment(C c,B,R,R start,B defined,R stop){auto*s=static_cast<Instance*>(c);if(!s||s->state!=0||!ok(start)||(defined&&(!ok(stop)||stop<start)))return ERR;s->time=start;s->stopDefined=defined;s->stop=stop;return OK;}
Status fmi2EnterInitializationMode(C c){auto*s=static_cast<Instance*>(c);if(!s||s->state!=0)return ERR;s->state=1;return OK;}
Status fmi2ExitInitializationMode(C c){auto*s=static_cast<Instance*>(c);if(!s||s->state!=1)return ERR;try{validate(s->p);s->model=std::make_unique<Model>(s->p);if(s->p.escCal)s->model->esc=loadMap(s->esc,false);if(s->p.propCal)s->model->prop=loadMap(s->prop,true);s->state=2;return OK;}catch(...){return ERR;}}
Status fmi2Terminate(C c){auto*s=static_cast<Instance*>(c);if(!s||s->state!=2)return ERR;s->state=3;return OK;} Status fmi2Reset(C c){auto*s=static_cast<Instance*>(c);if(!s)return ERR;*s=Instance{};return OK;}
Status fmi2SetReal(C c,const VR vr[],size_t n,const R values[]){auto*s=static_cast<Instance*>(c);if(!s||s->state==3)return ERR;for(size_t j=0;j<n;j++){auto v=vr[j];if(v<NI)s->in.*inPtrs[v]=values[j];else if(v>=200&&v<200+NP&&s->state<2&&ok(values[j]))s->p.*parPtrs[v-200]=values[j];else return ERR;}return OK;}
Status fmi2GetReal(C c,const VR vr[],size_t n,R values[]){auto*s=static_cast<Instance*>(c);if(!s)return ERR;for(size_t j=0;j<n;j++){auto v=vr[j];if(v<NI)values[j]=s->in.*inPtrs[v];else if(v>=100&&v<100+NO)values[j]=s->out.*outPtrs[v-100];else if(v>=200&&v<200+NP)values[j]=s->p.*parPtrs[v-200];else return ERR;}return OK;}
Status fmi2SetInteger(C c,const VR vr[],size_t n,const I values[]){auto*s=static_cast<Instance*>(c);if(!s||s->state>=2)return ERR;for(size_t j=0;j<n;j++){if(vr[j]!=300||values[j]<1||values[j]>10000)return ERR;s->p.chains=values[j];}return OK;}
Status fmi2GetInteger(C c,const VR vr[],size_t n,I values[]){auto*s=static_cast<Instance*>(c);if(!s)return ERR;for(size_t j=0;j<n;j++){switch(vr[j]){case 300:values[j]=s->p.chains;break;case 310:values[j]=s->out.regime;break;case 311:values[j]=s->out.reason;break;case 312:values[j]=s->out.etaSource;break;default:return ERR;}}return OK;}
Status fmi2SetBoolean(C c,const VR vr[],size_t n,const B values[]){auto*s=static_cast<Instance*>(c);if(!s||s->state>=2)return ERR;for(size_t j=0;j<n;j++){switch(vr[j]){case 301:s->p.calibrated=values[j];break;case 302:s->p.escCal=values[j];break;case 303:s->p.propCal=values[j];break;default:return ERR;}}return OK;}
Status fmi2GetBoolean(C c,const VR vr[],size_t n,B values[]){auto*s=static_cast<Instance*>(c);if(!s)return ERR;for(size_t j=0;j<n;j++){switch(vr[j]){case 301:values[j]=s->p.calibrated;break;case 302:values[j]=s->p.escCal;break;case 303:values[j]=s->p.propCal;break;default:return ERR;}}return OK;}
Status fmi2SetString(C c,const VR vr[],size_t n,const S values[]){auto*s=static_cast<Instance*>(c);if(!s||s->state>=2)return ERR;for(size_t j=0;j<n;j++){if(!values[j])return ERR;if(vr[j]==304)s->esc=values[j];else if(vr[j]==305)s->prop=values[j];else return ERR;}return OK;}
Status fmi2GetString(C c,const VR vr[],size_t n,S values[]){auto*s=static_cast<Instance*>(c);if(!s)return ERR;for(size_t j=0;j<n;j++){if(vr[j]==304)values[j]=s->esc.c_str();else if(vr[j]==305)values[j]=s->prop.c_str();else return ERR;}return OK;}
Status fmi2DoStep(C c,R current,R step,B){auto*s=static_cast<Instance*>(c);if(!s||s->state!=2||!ok(current)||!ok(step)||step<=0||std::abs(current-s->time)>1e-8*std::max(1.,std::abs(current))||(s->stopDefined&&current+step>s->stop+1e-9))return ERR;try{ // sample source timestamp must be at communication point; outputs correspond to sample, no synthetic integration into future
 if(!ok(s->in.t)||std::abs(s->in.t-current)>1e-8*std::max(1.,std::abs(current)))return ERR;s->out=s->model->step(s->in);s->time=current+step;return OK;}catch(...){return ERR;}}
Status fmi2CancelStep(C){return ERR;}
Status fmi2GetStatus(C,I,Status*){return ERR;} Status fmi2GetRealStatus(C c,I kind,R* out){auto*s=static_cast<Instance*>(c);if(!s||kind!=2||!out)return ERR;*out=s->time;return OK;} Status fmi2GetIntegerStatus(C,I,I*){return ERR;} Status fmi2GetBooleanStatus(C,I,B*){return ERR;} Status fmi2GetStringStatus(C,I,S*){return ERR;}
Status fmi2GetFMUstate(C,void**){return ERR;} Status fmi2SetFMUstate(C,void*){return ERR;} Status fmi2FreeFMUstate(C,void**){return ERR;} Status fmi2SerializedFMUstateSize(C,void*,size_t*){return ERR;} Status fmi2SerializeFMUstate(C,void*,unsigned char*,size_t){return ERR;} Status fmi2DeSerializeFMUstate(C,const unsigned char*,size_t,void**){return ERR;} Status fmi2GetDirectionalDerivative(C,const VR[],size_t,const VR[],size_t,const R[],R[]){return ERR;} Status fmi2SetRealInputDerivatives(C,const VR[],size_t,const I[],const R[]){return ERR;} Status fmi2GetRealOutputDerivatives(C,const VR[],size_t,const I[],R[]){return ERR;}
}
