#include "terrain.hpp"
#include <cstring>
#include <memory>
using namespace tt;
// FMI 2.0 C ABI. FMI types: Real double; Integer/Boolean/Status int; VR unsigned; String const char*.
struct Callbacks{void(*logger)(void*,const char*,int,const char*,const char*,...);void*(*allocateMemory)(size_t,size_t);void(*freeMemory)(void*);void(*stepFinished)(void*,int);void* componentEnvironment;};
struct Model{int state=0,mode=1;double t=0,e=10,n=10,height=130,hvar=1,cross=0;bool common=true;std::string path;Grid grid;Cov c;Result r;};
constexpr char guid[]="{dd421a2d-6d5e-4d61-b5a1-cb85c7d35ac7}";
#define API extern "C" __attribute__((visibility("default")))
API const char* fmi2GetTypesPlatform(){return "default";} API const char* fmi2GetVersion(){return "2.0";}
API void* fmi2Instantiate(const char*,int type,const char* g,const char*,const Callbacks*,int,int){if(type!=1||!g||std::strcmp(g,guid))return nullptr;try{return new Model;}catch(...){return nullptr;}}
API void fmi2FreeInstance(Model*m){delete m;}
API int fmi2SetDebugLogging(Model*m,int,size_t,const char*const*){return m?0:3;}
API int fmi2SetupExperiment(Model*m,int,double,double start,int,double){if(!m||m->state||!ok(start))return 3;m->t=start;return 0;}
API int fmi2EnterInitializationMode(Model*m){if(!m||m->state!=0)return 3;m->state=1;return 0;}
void evaluate(Model*m){m->r=query(m->grid,m->e,m->n,m->c,m->height,m->common,m->hvar,m->cross);}
API int fmi2ExitInitializationMode(Model*m){if(!m||m->state!=1)return 3;try{if(m->mode==3){m->grid=Grid::load(m->path);m->common=false;m->c={};}else{if(m->mode<0||m->mode>2)return 3;m->grid=analytic(m->mode);m->c=synthetic_cov();}evaluate(m);m->state=2;return 0;}catch(...){return 3;}}
API int fmi2DoStep(Model*m,double t,double step,int){if(!m||m->state!=2||!ok(t)||!ok(step)||step<=0||std::abs(m->t-t)>1e-8||!ok(t+step))return 3;evaluate(m);m->t=t+step;return 0;}
API int fmi2Terminate(Model*m){if(!m||m->state!=2)return 3;m->state=3;return 0;}
API int fmi2Reset(Model*m){if(!m)return 3;*m=Model{};return 0;}
API int fmi2SetReal(Model*m,const unsigned vr[],size_t n,const double v[]){if(!m||m->state>2)return 3;for(size_t i=0;i<n;i++)if(vr[i]>4)return 3;for(size_t i=0;i<n;i++){double*p[]={&m->e,&m->n,&m->height,&m->hvar,&m->cross};*p[vr[i]]=v[i];}return 0;}
API int fmi2GetReal(Model*m,const unsigned vr[],size_t n,double v[]){if(!m||m->state==3)return 3;auto&r=m->r;double a[]={m->e,m->n,m->height,m->hvar,m->cross,r.h,r.ge,r.gn,r.slope,r.aspect,r.ne,r.nn,r.nu,r.sigma,r.agl,r.agl_sigma};for(size_t i=0;i<n;i++){if(vr[i]>=sizeof(a)/sizeof(*a))return 3;v[i]=a[vr[i]];}return 0;}
API int fmi2SetInteger(Model*m,const unsigned vr[],size_t n,const int v[]){if(!m||m->state>1)return 3;for(size_t i=0;i<n;i++){if(vr[i]!=20||v[i]<0||v[i]>3)return 3;m->mode=v[i];}return 0;}
API int fmi2GetInteger(Model*m,const unsigned vr[],size_t n,int v[]){if(!m)return 3;for(size_t i=0;i<n;i++){if(vr[i]!=20)return 3;v[i]=m->mode;}return 0;}
API int fmi2SetBoolean(Model*m,const unsigned vr[],size_t n,const int v[]){if(!m||m->state>2)return 3;for(size_t i=0;i<n;i++){if(vr[i]!=21)return 3;m->common=v[i]!=0;}return 0;}
API int fmi2GetBoolean(Model*m,const unsigned vr[],size_t n,int v[]){if(!m)return 3;for(size_t i=0;i<n;i++){switch(vr[i]){case 21:v[i]=m->common;break;case 22:v[i]=m->r.coverage;break;case 23:v[i]=m->r.nodata;break;case 24:v[i]=ok(m->r.h);break;case 25:v[i]=ok(m->r.aspect);break;case 26:v[i]=ok(m->r.sigma);break;case 27:v[i]=ok(m->r.agl);break;default:return 3;}}return 0;}
API int fmi2SetString(Model*m,const unsigned vr[],size_t n,const char*const v[]){if(!m||m->state>1)return 3;for(size_t i=0;i<n;i++){if(vr[i]!=30||!v[i])return 3;m->path=v[i];}return 0;}
API int fmi2GetString(Model*m,const unsigned vr[],size_t n,const char*v[]){if(!m)return 3;for(size_t i=0;i<n;i++){if(vr[i]==30)v[i]=m->path.c_str();else if(vr[i]==31)v[i]=m->r.status.c_str();else return 3;}return 0;}
API int fmi2CancelStep(Model*){return 3;} API int fmi2GetStatus(Model*,int,int*){return 3;} API int fmi2GetRealStatus(Model*m,int kind,double*v){if(m&&kind==2&&v){*v=m->t;return 0;}return 3;} API int fmi2GetIntegerStatus(Model*,int,int*){return 3;} API int fmi2GetBooleanStatus(Model*m,int kind,int*v){if(m&&kind==3&&v){*v=m->state==3;return 0;}return 3;} API int fmi2GetStringStatus(Model*,int,const char**){return 3;}
API int fmi2SetRealInputDerivatives(Model*,const unsigned*,size_t,const int*,const double*){return 3;} API int fmi2GetRealOutputDerivatives(Model*,const unsigned*,size_t,const int*,double*){return 3;}
API int fmi2GetFMUstate(Model*,void**){return 3;} API int fmi2SetFMUstate(Model*,void*){return 3;} API int fmi2FreeFMUstate(Model*,void**){return 3;} API int fmi2SerializedFMUstateSize(Model*,void*,size_t*){return 3;} API int fmi2SerializeFMUstate(Model*,void*,unsigned char*,size_t){return 3;} API int fmi2DeSerializeFMUstate(Model*,const unsigned char*,size_t,void**){return 3;} API int fmi2GetDirectionalDerivative(Model*,const unsigned*,size_t,const unsigned*,size_t,const double*,double*){return 3;}
