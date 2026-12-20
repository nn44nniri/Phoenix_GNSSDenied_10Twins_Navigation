#include "airdata.hpp"
#include <algorithm>
#include <array>
#include <cstring>
#include <new>
using namespace ad;
extern "C" {
using C=void*;using R=double;using VR=unsigned int;using I=int;using B=int;using S=const char*;using Status=int;
struct Callbacks{void (*logger)(void*,S,Status,S,S,...);void* (*allocateMemory)(size_t,size_t);void (*freeMemory)(void*);void (*stepFinished)(void*,Status);void* environment;};
}
namespace {
constexpr const char* guid="{e20657d8-efc9-4ea8-8840-27f7bb74d008}";
constexpr unsigned P=20,O=40,N=53;
struct Instance {std::array<R,N> v;Model model;int mode=0;double time=0,stop=NaN;Callbacks cb;Instance(Callbacks a):cb(a){reset();}void reset(){v.fill(NaN);v[1]=0;v[2]=0;v[3]=0;v[4]=0;v[20]=0;v[23]=1.225;v[24]=287.05;v[25]=0;v[32]=0;v[33]=.5;v[36]=0;v[37]=0;v[38]=0;model.reset();mode=0;time=0;stop=NaN;} void calculate(){Config c;c.profile=v[20]==0?Profile::RAW:Profile::SCALAR;c.scale=v[21];c.offset=v[22];c.rho0=v[23];c.rd=v[24];c.qmin=v[25];c.qmax=v[26];c.pmin=v[27];c.pmax=v[28];c.tmin=v[29];c.tmax=v[30];c.vmax=v[31];c.tau=v[32];c.min_unc_speed=v[33];c.ias_scale=v[34];c.ias_offset=v[35];c.calibration=v[36]==1;c.prior_allowed=v[37]==1;c.semantic_verified=v[38]==1;Input i;i.time=time;i.id=ad::finite(v[1])&&v[1]>0&&v[1]<=9007199254740991.&&std::floor(v[1])==v[1]?uint64_t(v[1]):0;i.semantic=v[2]>=0&&v[2]<=3&&std::floor(v[2])==v[2]?Semantic(int(v[2])):Semantic::UNKNOWN;i.quality=v[3]>=0&&v[3]<=3&&std::floor(v[3])==v[3]?Quality(int(v[3])):Quality::UNKNOWN;i.raw=v[5];i.ps=v[6];i.temperature=v[7];i.prior=v[8];i.speed=v[9];i.varq=v[10];i.varrho=v[11];i.cov=v[12];i.varv=v[13];i.refq=v[14];auto o=model.step(c,i);v[40]=o.q;v[41]=o.rho;v[42]=o.tas;v[43]=o.sigma;v[44]=o.reported;v[45]=o.response;v[46]=o.static_p;v[47]=o.temp;v[48]=ad::finite(o.tas)?1:0;v[49]=o.duplicate?1:0;v[50]=std::strcmp(o.density,"dry_ideal_gas")==0?1:std::strcmp(o.density,"external_prior")==0?2:0;v[51]=ad::finite(o.q)?1:0;v[52]=ad::finite(o.sigma)?1:0;}};
Instance* p(C c){return static_cast<Instance*>(c);}bool valid(VR v){return (v>=1&&v<=3)||(v>=5&&v<=14)||(v>=20&&v<=38)||(v>=40&&v<N);}
}
extern "C" {
const char* fmi2GetTypesPlatform(){return "default";}const char* fmi2GetVersion(){return "2.0";}
C fmi2Instantiate(S name,I type,S g,S resource,const Callbacks* cb,B visible,B logging){(void)resource;(void)visible;(void)logging;if(!name||type!=1||!g||std::strcmp(g,guid)||!cb||!cb->allocateMemory||!cb->freeMemory)return nullptr;void* mem=cb->allocateMemory(1,sizeof(Instance));if(!mem)return nullptr;return new(mem)Instance(*cb);}
void fmi2FreeInstance(C c){if(c){auto free=p(c)->cb.freeMemory;p(c)->~Instance();free(c);}}
Status fmi2SetDebugLogging(C c,B,size_t,const S[]){return c?0:3;}
Status fmi2SetupExperiment(C c,B,R,R start,B stopDefined,R stop){if(!c||p(c)->mode!=0||!ad::finite(start)||(stopDefined&&(!ad::finite(stop)||stop<start)))return 3;p(c)->time=start;p(c)->stop=stopDefined?stop:NaN;return 0;}
Status fmi2EnterInitializationMode(C c){if(!c||p(c)->mode!=0)return 3;p(c)->mode=1;return 0;}
Status fmi2ExitInitializationMode(C c){if(!c||p(c)->mode!=1)return 3;p(c)->mode=2;return 0;}
Status fmi2Terminate(C c){if(!c||p(c)->mode!=2)return 3;p(c)->mode=3;return 0;}
Status fmi2Reset(C c){if(!c)return 3;p(c)->reset();return 0;}
Status fmi2SetReal(C c,const VR vr[],size_t n,const R value[]){if(!c||p(c)->mode==3||(!vr&&n)||(!value&&n))return 3;for(size_t i=0;i<n;i++)if(!valid(vr[i])||vr[i]>=O||(vr[i]>=P&&p(c)->mode==2))return 3;for(size_t i=0;i<n;i++)p(c)->v[vr[i]]=value[i];return 0;}
Status fmi2GetReal(C c,const VR vr[],size_t n,R value[]){if(!c||(!vr&&n)||(!value&&n))return 3;for(size_t i=0;i<n;i++)if(!valid(vr[i]))return 3;for(size_t i=0;i<n;i++)value[i]=p(c)->v[vr[i]];return 0;}
Status fmi2DoStep(C c,R current,R h,B){if(!c||p(c)->mode!=2||!ad::finite(current)||!ad::finite(h)||h<=0||std::abs(current-p(c)->time)>1e-9*std::max(1.,std::abs(current))||!ad::finite(current+h)||(ad::finite(p(c)->stop)&&current+h>p(c)->stop+1e-9))return 3;p(c)->calculate();p(c)->time=current+h;return 0;}
#define EMPTY(T,NAME) Status fmi2Get##NAME(C c,const VR[],size_t n,T[]){return c&&!n?0:3;} Status fmi2Set##NAME(C c,const VR[],size_t n,const T[]){return c&&!n?0:3;}
EMPTY(I,Integer) EMPTY(B,Boolean) EMPTY(S,String)
#undef EMPTY
Status fmi2GetFMUstate(C,void**){return 3;}Status fmi2SetFMUstate(C,void*){return 3;}Status fmi2FreeFMUstate(C,void**){return 3;}Status fmi2SerializedFMUstateSize(C,void*,size_t*){return 3;}Status fmi2SerializeFMUstate(C,void*,unsigned char[],size_t){return 3;}Status fmi2DeSerializeFMUstate(C,const unsigned char[],size_t,void**){return 3;}Status fmi2GetDirectionalDerivative(C,const VR[],size_t,const VR[],size_t,const R[],R[]){return 3;}
Status fmi2SetRealInputDerivatives(C,const VR[],size_t,const I[],const R[]){return 3;}Status fmi2GetRealOutputDerivatives(C,const VR[],size_t,const I[],R[]){return 3;}Status fmi2CancelStep(C){return 3;}
Status fmi2GetStatus(C,I,Status*){return 3;}Status fmi2GetRealStatus(C c,I kind,R* r){if(!c||kind!=2||!r)return 3;*r=p(c)->time;return 0;}Status fmi2GetIntegerStatus(C,I,I*){return 3;}Status fmi2GetBooleanStatus(C,I,B*){return 3;}Status fmi2GetStringStatus(C,I,S*){return 3;}
}
