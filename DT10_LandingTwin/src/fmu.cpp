#include "core.hpp"
#include <cstring>
#include <new>
using namespace lt;
// FMI 2.0 CoSimulation subset, no state serialization, no derivatives.
extern "C" {
using C=void*;using R=double;using I=int;using VR=unsigned;using S=const char*;using B=int;using Status=int;
struct Callback {void(*logger)(void*,S,Status,S,S,...);void*(*allocateMemory)(size_t,size_t);void(*freeMemory)(void*);void(*stepFinished)(void*,Status);void* componentEnvironment;};
// Original VR 0..33 preserved. Extra support inputs and outputs use fixed blocks.
constexpr unsigned MAX_SUPPORT=64, COUNT=34, EXTRA_IN=35, OUT=EXTRA_IN+(MAX_SUPPORT-1)*8, TOTAL=OUT+(MAX_SUPPORT-1)*6, SIZE=TOTAL+6;
inline bool input(VR v){return v<28 || (v>=COUNT&&v<OUT);}
struct Model{
 std::array<R,SIZE> x;int stage=0;double t=0;
 Model(){x.fill(unknown_value);double defaults[]={0,0,.09,0,0,-.3,0,0,0,0,1,0,0,.2,.2,.1,10000,1,.2,.3,.01,0,0,0,0,0,1,0};std::copy(std::begin(defaults),std::end(defaults),x.begin());x[COUNT]=1;for(unsigned i=EXTRA_IN;i<OUT;++i)x[i]=0;}
 void eval(){
  Pose a{{x[0],x[1],x[2]},{x[3],x[4],x[5]},{x[6],x[7],x[8]},{x[9],x[10],x[11],x[12]}};
  Plane g{{x[21],x[22],x[23]},{x[24],x[25],x[26]},{},x[27]==1};
  std::fill(x.begin()+28,x.begin()+34,unknown_value);std::fill(x.begin()+OUT,x.end(),unknown_value);
  if(!std::isfinite(x[COUNT])||x[COUNT]<1||x[COUNT]>MAX_SUPPORT||std::floor(x[COUNT])!=x[COUNT])return;
  V f{},tau{};bool all=true;
  for(unsigned i=0;i<static_cast<unsigned>(x[COUNT]);++i){unsigned b=i?EXTRA_IN+(i-1)*8:13;unsigned j=i?OUT+(i-1)*6:28;Params p{{x[b],x[b+1],x[b+2]},x[b+3],x[b+4],x[b+5],x[b+6],x[b+7]};auto o=evaluate(a,p,g);x[j]=o.d;x[j+1]=o.fn;x[j+2]=o.f.x;x[j+3]=o.f.y;x[j+4]=o.f.z;x[j+5]=o.u;if(!o.f.ok())all=false;else{f=f+o.f;tau=tau+o.r.cross(o.f);}}
  if(all){x[TOTAL]=f.x;x[TOTAL+1]=f.y;x[TOTAL+2]=f.z;x[TOTAL+3]=tau.x;x[TOTAL+4]=tau.y;x[TOTAL+5]=tau.z;}
 }
};
const char* fmi2GetTypesPlatform(){return "default";}const char* fmi2GetVersion(){return "2.0";}
C fmi2Instantiate(S name,I type,S guid,S,const Callback*,B,B){if(!name||!guid||type!=1||std::strcmp(guid,"{37dfe356-5314-44c6-9013-f140d13d1020}"))return nullptr;return new(std::nothrow) Model;}
void fmi2FreeInstance(C c){delete static_cast<Model*>(c);}Status fmi2SetDebugLogging(C c,B,size_t,const S*){return c?0:3;}
Status fmi2SetupExperiment(C c,B,R,R start,B,R){if(!c||!std::isfinite(start))return 3;auto&m=*static_cast<Model*>(c);if(m.stage!=0)return 3;m.t=start;return 0;}
Status fmi2EnterInitializationMode(C c){if(!c)return 3;auto&m=*static_cast<Model*>(c);if(m.stage!=0)return 3;m.stage=1;return 0;}Status fmi2ExitInitializationMode(C c){if(!c)return 3;auto&m=*static_cast<Model*>(c);if(m.stage!=1)return 3;m.stage=2;m.eval();return 0;}
Status fmi2Terminate(C c){if(!c)return 3;auto&m=*static_cast<Model*>(c);if(m.stage!=2)return 3;m.stage=3;return 0;}Status fmi2Reset(C c){if(!c)return 3;*static_cast<Model*>(c)=Model{};return 0;}
Status fmi2SetReal(C c,const VR v[],size_t n,const R a[]){if(!c)return 3;auto&m=*static_cast<Model*>(c);if(m.stage==3)return 3;for(size_t i=0;i<n;i++)if(!input(v[i]))return 3;for(size_t i=0;i<n;i++)m.x[v[i]]=a[i];return 0;}
Status fmi2GetReal(C c,const VR v[],size_t n,R a[]){if(!c)return 3;auto&m=*static_cast<Model*>(c);for(size_t i=0;i<n;i++)if(v[i]>=SIZE)return 3;m.eval();for(size_t i=0;i<n;i++)a[i]=m.x[v[i]];return 0;}
Status fmi2DoStep(C c,R current,R step,B){if(!c)return 3;auto&m=*static_cast<Model*>(c);if(m.stage!=2||!std::isfinite(current)||!std::isfinite(step)||step<=0||std::abs(m.t-current)>1e-8*std::max(1.,std::abs(current)))return 3;if(!std::isfinite(current+step))return 3;m.eval();m.t=current+step;return 0;}
Status fmi2GetInteger(C,const VR[],size_t n,I[]){return n?3:0;}Status fmi2SetInteger(C,const VR[],size_t n,const I[]){return n?3:0;}Status fmi2GetBoolean(C,const VR[],size_t n,B[]){return n?3:0;}Status fmi2SetBoolean(C,const VR[],size_t n,const B[]){return n?3:0;}Status fmi2GetString(C,const VR[],size_t n,S[]){return n?3:0;}Status fmi2SetString(C,const VR[],size_t n,const S[]){return n?3:0;}Status fmi2CancelStep(C){return 3;}Status fmi2GetStatus(C,I,Status*){return 3;}Status fmi2GetRealStatus(C c,I kind,R*val){if(!c||kind!=2||!val)return 3;*val=static_cast<Model*>(c)->t;return 0;}Status fmi2GetIntegerStatus(C,I,I*){return 3;}Status fmi2GetBooleanStatus(C,I,B*){return 3;}Status fmi2GetStringStatus(C,I,S*){return 3;}Status fmi2SetRealInputDerivatives(C,const VR[],size_t,const I[],const R[]){return 3;}Status fmi2GetRealOutputDerivatives(C,const VR[],size_t,const I[],R[]){return 3;}
}

// Required FMI 2 entry points for optional unsupported capabilities. Returning
// fmi2Error explicitly does not advertise rollback, serialization or derivatives.
extern "C" {
int fmi2GetFMUstate(void*,void**){return 3;}
int fmi2SetFMUstate(void*,void*){return 3;}
int fmi2FreeFMUstate(void*,void**){return 3;}
int fmi2SerializedFMUstateSize(void*,void*,size_t*){return 3;}
int fmi2SerializeFMUstate(void*,void*,unsigned char*,size_t){return 3;}
int fmi2DeSerializeFMUstate(void*,const unsigned char*,size_t,void**){return 3;}
int fmi2GetDirectionalDerivative(void*,const unsigned*,size_t,const unsigned*,size_t,const double*,double*){return 3;}
}
