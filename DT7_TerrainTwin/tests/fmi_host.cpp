// Separate executable, no terrain core/header or link dependency. Loads FMI C ABI at runtime.
#include <dlfcn.h>
#include <cmath>
#include <iostream>
#include <stdexcept>
#include <cstdlib>
void req(bool b){if(!b)throw std::runtime_error("FMI host check");}
template<typename T>T sym(void*h,const char*n){auto f=reinterpret_cast<T>(dlsym(h,n));req(f!=nullptr);return f;}
int main(int argc,char**argv){try{req(argc==2);void*h=dlopen(argv[1],RTLD_NOW|RTLD_LOCAL);req(h!=nullptr);
 auto inst=sym<void*(*)(const char*,int,const char*,const char*,const void*,int,int)>(h,"fmi2Instantiate");auto setup=sym<int(*)(void*,int,double,double,int,double)>(h,"fmi2SetupExperiment");auto enter=sym<int(*)(void*)>(h,"fmi2EnterInitializationMode");auto exit=sym<int(*)(void*)>(h,"fmi2ExitInitializationMode");auto set=sym<int(*)(void*,const unsigned*,size_t,const double*)>(h,"fmi2SetReal");auto get=sym<int(*)(void*,const unsigned*,size_t,double*)>(h,"fmi2GetReal");auto step=sym<int(*)(void*,double,double,int)>(h,"fmi2DoStep");auto term=sym<int(*)(void*)>(h,"fmi2Terminate");auto reset=sym<int(*)(void*)>(h,"fmi2Reset");auto release=sym<void(*)(void*)>(h,"fmi2FreeInstance");void*m=inst("host",1,"{dd421a2d-6d5e-4d61-b5a1-cb85c7d35ac7}",nullptr,nullptr,0,0);req(m);req(step(m,0,1,1)!=0);req(setup(m,0,0,0,0,0)==0);req(enter(m)==0);req(exit(m)==0);unsigned in[]={0,1,2},out[]={5,6,7,14};double v[]={11,13,130},r[4];req(set(m,in,3,v)==0);req(step(m,0,.25,1)==0);req(get(m,out,4,r)==0);req(std::abs(r[0]-100.9)<1e-10&&std::abs(r[1]-.2)<1e-10&&std::abs(r[2]+.1)<1e-10&&std::abs(r[3]-29.1)<1e-10);req(step(m,0,.25,1)!=0);req(term(m)==0);req(reset(m)==0);req(enter(m)==0&&exit(m)==0);req(term(m)==0);release(m);dlclose(h);std::cout<<"Independent dynamic FMI host: lifecycle + numeric reference PASS\n";return 0;}catch(const std::exception&e){std::cerr<<e.what()<<'\n';return 1;}}
