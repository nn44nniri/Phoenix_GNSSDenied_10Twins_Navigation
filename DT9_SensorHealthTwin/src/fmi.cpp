#include "health.hpp"
#include <new>
#include <cstring>
using namespace dt9;
using C=void*;using VR=unsigned;using B=int;using I=int;using R=double;using S=const char*;using ST=int;
struct Instance {Config c;Sample s;Health h;Result r;double time=0;int mode=0;};
static Instance* p(C c){return static_cast<Instance*>(c);}static constexpr const char* guid="{9d9a271a-8f33-49d9-bd09-202612080001}";
static double* real(Instance& i,VR v){switch(v){case 0:return &i.s.y;case 1:return &i.s.ref;case 2:return &i.s.source;case 3:return &i.s.receive;case 4:return &i.s.now;case 5:return &i.s.ref_time;case 6:return &i.c.lo;case 7:return &i.c.hi;case 8:return &i.c.max_age;case 9:return &i.c.max_receive_age;case 10:return &i.c.var_y;case 11:return &i.c.var_ref;case 12:return &i.c.cov;case 13:return &i.c.k;case 14:return &i.c.h;case 15:return &i.c.lambda;case 16:return &i.c.ewma_h;case 17:return &i.c.bias0;case 18:return &i.c.bias_walk;case 30:return &i.r.residual;case 31:return &i.r.S;case 32:return &i.r.e;case 33:return &i.r.cp;case 34:return &i.r.cm;case 35:return &i.r.z;case 36:return &i.r.age;case 37:return &i.r.receive_age;default:return nullptr;}}
extern "C" {
S fmi2GetVersion(){return "2.0";} S fmi2GetTypesPlatform(){return "default";}
C fmi2Instantiate(S,int type,S g,S,const void*,B,B){return type==1&&g&&strcmp(g,guid)==0?new(std::nothrow) Instance:nullptr;}
void fmi2FreeInstance(C c){delete p(c);} ST fmi2SetDebugLogging(C c,B,size_t,const S[]){return c?0:3;}
ST fmi2SetupExperiment(C c,B,R,R start,B,R){if(!c||p(c)->mode!=0||!std::isfinite(start))return 3;p(c)->time=start;return 0;}
ST fmi2EnterInitializationMode(C c){if(!c||p(c)->mode!=0)return 3;p(c)->mode=1;return 0;}
ST fmi2ExitInitializationMode(C c){if(!c||p(c)->mode!=1||!p(c)->c.valid())return 3;p(c)->mode=2;return 0;}
ST fmi2Terminate(C c){if(!c||p(c)->mode!=2)return 3;p(c)->mode=3;return 0;}
ST fmi2Reset(C c){if(!c)return 3;*p(c)=Instance{};return 0;}
ST fmi2DoStep(C c,R current,R step,B){if(!c||p(c)->mode!=2||!std::isfinite(step)||step<=0||!std::isfinite(current)||std::abs(current-p(c)->time)>1e-8*std::max(1.,std::abs(current)))return 3;auto&i=*p(c);i.r=i.h.step(i.c,i.s);i.time=current+step;return 0;}
ST fmi2SetReal(C c,const VR v[],size_t n,const R x[]){if(!c||p(c)->mode==3)return 3;for(size_t j=0;j<n;j++){if(v[j]>18||(v[j]>=6&&p(c)->mode==2)||!real(*p(c),v[j]))return 3;}for(size_t j=0;j<n;j++)*real(*p(c),v[j])=x[j];return 0;}
ST fmi2GetReal(C c,const VR v[],size_t n,R x[]){if(!c)return 3;for(size_t j=0;j<n;j++){auto a=real(*p(c),v[j]);if(!a)return 3;x[j]=*a;}return 0;}
ST fmi2SetInteger(C c,const VR v[],size_t n,const I x[]){if(!c||p(c)->mode==3)return 3;auto&i=*p(c);for(size_t j=0;j<n;j++){if(x[j]<0||v[j]<40||v[j]>42)return 3;}for(size_t j=0;j<n;j++){if(v[j]==40)i.s.id=x[j];else if(v[j]==41)i.s.regime=x[j];else i.s.calibration=x[j];}return 0;}
ST fmi2GetInteger(C c,const VR v[],size_t n,I x[]){if(!c)return 3;auto&i=*p(c);for(size_t j=0;j<n;j++){switch(v[j]){case 40:x[j]=i.s.id;break;case 41:x[j]=i.s.regime;break;case 42:x[j]=i.s.calibration;break;case 43:x[j]=i.r.status;break;case 44:x[j]=i.r.range;break;case 45:x[j]=i.r.fresh;break;case 46:x[j]=i.r.alert;break;case 47:if(i.r.count>2147483647)return 3;x[j]=i.r.count;break;case 48:if(i.r.local_count>2147483647)return 3;x[j]=i.r.local_count;break;default:return 3;}}return 0;}
static bool* boolean(Instance&i,VR v){switch(v){case 50:return &i.s.present;case 51:return &i.s.aligned;case 52:return &i.s.reference_independent;case 53:return &i.s.frame_ok;case 54:return &i.s.saturated;case 55:return &i.s.reference_lineage;case 56:return &i.c.ewma;case 57:return &i.c.calibrated;case 58:return &i.r.unique;case 59:return &i.r.reset;default:return nullptr;}}
ST fmi2SetBoolean(C c,const VR v[],size_t n,const B x[]){if(!c||p(c)->mode==3)return 3;for(size_t j=0;j<n;j++){if(v[j]>57||!boolean(*p(c),v[j])||(v[j]>=56&&p(c)->mode==2)||(x[j]!=0&&x[j]!=1))return 3;}for(size_t j=0;j<n;j++)*boolean(*p(c),v[j])=x[j];return 0;}
ST fmi2GetBoolean(C c,const VR v[],size_t n,B x[]){if(!c)return 3;for(size_t j=0;j<n;j++){auto a=boolean(*p(c),v[j]);if(!a)return 3;x[j]=*a;}return 0;}
ST fmi2GetString(C c,const VR v[],size_t n,S x[]){if(!c)return 3;for(size_t j=0;j<n;j++){if(v[j]==60)x[j]=p(c)->r.reason;else if(v[j]==61)x[j]=status(p(c)->r.status);else return 3;}return 0;}
ST fmi2SetString(C,const VR[],size_t n,const S[]){return n?3:0;}
ST fmi2GetFMUstate(C,void**){return 3;}ST fmi2SetFMUstate(C,void*){return 3;}ST fmi2FreeFMUstate(C,void**){return 3;}ST fmi2SerializedFMUstateSize(C,void*,size_t*){return 3;}ST fmi2SerializeFMUstate(C,void*,char*,size_t){return 3;}ST fmi2DeSerializeFMUstate(C,const char*,size_t,void**){return 3;}ST fmi2GetDirectionalDerivative(C,const VR[],size_t,const VR[],size_t,const R[],R[]){return 3;}
ST fmi2SetRealInputDerivatives(C,const VR[],size_t,const I[],const R[]){return 3;}ST fmi2GetRealOutputDerivatives(C,const VR[],size_t,const I[],R[]){return 3;}ST fmi2CancelStep(C){return 3;}ST fmi2GetStatus(C,int,ST*){return 3;}ST fmi2GetRealStatus(C c,int k,R* x){if(c&&k==2){*x=p(c)->time;return 0;}return 3;}ST fmi2GetIntegerStatus(C,int,I*){return 3;}ST fmi2GetBooleanStatus(C c,int k,B*x){if(c&&k==3){*x=p(c)->mode==3;return 0;}return 3;}ST fmi2GetStringStatus(C,int,S*){return 3;}
}
