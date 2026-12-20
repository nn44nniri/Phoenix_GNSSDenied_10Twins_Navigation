#include "core.hpp"
#include <memory>
#include <cstring>
#include <cstdint>
using namespace energy;
// FMI 2.0 Co-Simulation, scalar Real interface. No state serialization.
extern "C" {
using C=void*;using R=double;using VR=unsigned int;using B=int;using S=const char*;using Status=int;
struct Callbacks{void(*logger)(void*,S,Status,S,S,...);void*(*allocateMemory)(size_t,size_t);void(*freeMemory)(void*);void(*stepFinished)(void*,Status);void* componentEnvironment;};
struct Instance{std::array<double,44> x; std::unique_ptr<Core> core; double t=0; long id=0; int phase=0; Instance(){x.fill(na());x[0]=0;x[1]=na();x[2]=na();x[3]=x[4]=x[5]=0;x[21]=1;x[22]=0;x[34]=0;x[35]=0;x[36]=0;x[37]=0;}};
static Instance* get(C c){return static_cast<Instance*>(c);}
static Params params(Instance*a){auto&x=a->x;Params p;p.soc=x[11];p.vp=x[12];p.q=x[13];p.r0=x[14];p.r1=x[15];p.c1=x[16];p.imax=x[17];p.vmin=x[18];p.smin=x[19];p.tref=x[20];p.gap=x[21];p.imin=x[22];p.tmin=x[23];p.tmax=x[24];p.n=3;p.z={0,.5,1};p.u={x[25],x[26],x[27]};p.du={x[28],x[29],x[30]};p.sv=x[41];p.si=x[42];p.cov=x[43];return p;}
static void sample(Instance*a){auto&x=a->x;Sample s;s.t=a->t;s.id=++a->id;s.i=x[0];s.v=x[1];s.temp=x[2];s.qi=x[3]==1;s.qv=x[4]==1;s.qt=x[5]==1;s.demand=x[6];s.aux=x[7];auto o=a->core->step(s);x[8]=o.soc;x[9]=o.vp;x[10]=o.vhat;x[31]=o.res;x[32]=o.p;x[33]=o.e;x[34]=o.covered;x[35]=o.coverage;x[36]=o.oc;x[37]=o.cap;x[38]=o.pred;x[39]=o.sigma;x[40]=o.balance;}
const char* fmi2GetTypesPlatform(){return "default";}const char* fmi2GetVersion(){return "2.0";}
C fmi2Instantiate(S,int type,S guid,S,const Callbacks*,B,B){if(type!=1||!guid||std::strcmp(guid,"{c198c5e1-28e1-4397-92d5-44737dc5db05}"))return nullptr;try{return new Instance;}catch(...){return nullptr;}}
void fmi2FreeInstance(C c){delete get(c);} Status fmi2SetDebugLogging(C c,B,size_t,const S*){return c?0:3;}
Status fmi2SetupExperiment(C c,B,R,R start,B,R){if(!c||get(c)->phase!=0||!f(start))return 3;get(c)->t=start;return 0;}
Status fmi2EnterInitializationMode(C c){if(!c||get(c)->phase!=0)return 3;get(c)->phase=1;return 0;}
Status fmi2ExitInitializationMode(C c){if(!c||get(c)->phase!=1)return 3;auto*a=get(c);try{a->core=std::make_unique<Core>(params(a));sample(a);a->phase=2;return 0;}catch(...){return 3;}}
Status fmi2DoStep(C c,R t,R dt,B){if(!c||get(c)->phase!=2||!f(t)||!f(dt)||dt<=0||std::abs(t-get(c)->t)>1e-9)return 3;auto*a=get(c);a->t+=dt;sample(a);return 0;}
Status fmi2Terminate(C c){if(!c||get(c)->phase!=2)return 3;get(c)->phase=3;return 0;}
Status fmi2Reset(C c){if(!c)return 3;*get(c)=Instance{};return 0;}
Status fmi2GetReal(C c,const VR vr[],size_t n,R v[]){if(!c)return 3;for(size_t j=0;j<n;j++){if(vr[j]>=44)return 3;v[j]=get(c)->x[vr[j]];}return 0;}
Status fmi2SetReal(C c,const VR vr[],size_t n,const R v[]){if(!c)return 3;auto*a=get(c);for(size_t j=0;j<n;j++){auto k=vr[j];if(!(k<8||((k>=11&&k<=30||k>=41&&k<=43)&&a->phase<2)))return 3;}for(size_t j=0;j<n;j++)a->x[vr[j]]=v[j];return 0;}
#define UNUSED(T,N) Status fmi2Get##N(C,const VR*,size_t n,T*){return n?3:0;} Status fmi2Set##N(C,const VR*,size_t n,const T*){return n?3:0;}
UNUSED(int,Integer) UNUSED(B,Boolean) UNUSED(S,String)
Status fmi2GetFMUstate(C,void**){return 3;} Status fmi2SetFMUstate(C,void*){return 3;} Status fmi2FreeFMUstate(C,void**){return 3;} Status fmi2SerializedFMUstateSize(C,void*,size_t*){return 3;} Status fmi2SerializeFMUstate(C,void*,unsigned char*,size_t){return 3;} Status fmi2DeSerializeFMUstate(C,const unsigned char*,size_t,void**){return 3;} Status fmi2GetDirectionalDerivative(C,const VR*,size_t,const VR*,size_t,const R*,R*){return 3;} Status fmi2SetRealInputDerivatives(C,const VR*,size_t,const int*,const R*){return 3;} Status fmi2GetRealOutputDerivatives(C,const VR*,size_t,const int*,R*){return 3;} Status fmi2CancelStep(C){return 3;}
Status fmi2GetStatus(C,int,Status*){return 3;} Status fmi2GetRealStatus(C,int,R*){return 3;} Status fmi2GetIntegerStatus(C,int,int*){return 3;} Status fmi2GetBooleanStatus(C,int,B*){return 3;} Status fmi2GetStringStatus(C,int,S*){return 3;}
}
