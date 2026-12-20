#pragma once
#include <cmath>
#include <algorithm>
#include <array>
#include <limits>
#include <stdexcept>
#include <string>
namespace energy {
inline double na(){return std::numeric_limits<double>::quiet_NaN();}
inline bool f(double x){return std::isfinite(x);}
struct Params {
 double soc=na(),vp=na(),q=na(),r0=na(),r1=na(),c1=na(),imin=0,imax=na(),vmin=na(),vmax=na(),smin=na(),tmin=na(),tmax=na(),gap=1,sv=na(),si=na(),cov=na();
 std::array<double,64> z{},u{},du{}; size_t n=0; double tref=na(); bool numerical=false;
 bool model()const { if(!(f(soc)&&soc>=0&&soc<=1&&f(vp)&&q>0&&r0>0&&r1>0&&c1>0&&f(q)&&f(r0)&&f(r1)&&f(c1)&&n>=2&&n<=64&&f(tref)&&f(tmin)&&f(tmax)&&tmin<=tmax&&tref>=tmin&&tref<=tmax))return false;for(size_t j=0;j<n;j++)if(!f(z[j])||!f(u[j])||!f(du[j])||u[j]<=0||z[j]<0||z[j]>1||(j&&z[j]<=z[j-1]))return false;return soc>=z[0]&&soc<=z[n-1]; }
 double ocv(double s,double t)const {if(!model()||!f(s)||!f(t)||t<tmin||t>tmax||s<z[0]||s>z[n-1])return na();size_t j=1;while(j+1<n&&s>z[j])++j;double w=(s-z[j-1])/(z[j]-z[j-1]);return (1-w)*(u[j-1]+du[j-1]*(t-tref))+w*(u[j]+du[j]*(t-tref));}
 double theoretical(double s,double t)const {if(!f(smin)||s<smin||!f(ocv(s,t))||!f(ocv(smin,t)))return na();double a=smin, e=0;for(size_t j=0;j<n&&a<s;j++){if(z[j]<=a)continue;double b=std::min(s,z[j]);e+=(b-a)*(ocv(a,t)+ocv(b,t))*0.5;a=b;}return q*e;}
};
struct Sample {double t=na(),i=na(),v=na(),temp=na(),demand=na(),aux=na(),recv=na(); long id=0; bool qi=false,qv=false,qt=false;};
struct Out { double soc=na(),vp=na(),vhat=na(),res=na(),p=na(),e=na(),oc=na(),cap=na(),pred=na(),sigma=na(),covered=0,coverage=na(),balance=na(); const char* reason="unknown";};
class Core {
 Params p; Sample prev; bool started=false,alive=false; double s=na(),vp=na(),e=0,covered=0,t0=na();
 bool current(const Sample&a)const{return a.qi&&f(a.i)&&a.i>=0;}
 bool temp(const Sample&a)const{return a.qt&&f(a.temp)&&a.temp>=p.tmin&&a.temp<=p.tmax;}
 bool obs(const Sample&a)const{return current(a)&&a.qv&&f(a.v)&&a.v>0;}
 bool domain(const Sample&a)const{return current(a)&&temp(a)&&f(p.imax)&&a.i<=p.imax&&a.i>=p.imin;}
 public: explicit Core(Params a):p(a),alive(a.model()),s(a.soc),vp(a.vp){}
 Out step(Sample a){Out o; if(!f(a.t)||a.id<=0||(started&&(a.t<=prev.t||a.id<=prev.id))){o.reason="duplicate_or_nonmonotonic";return o;}
 if(!started)t0=a.t;else{double dt=a.t-prev.t;bool span=f(p.gap)&&p.gap>0&&dt<=p.gap;if(span&&obs(prev)&&obs(a)){e+=(prev.i*prev.v+a.i*a.v)*dt/7200;covered+=dt;}if(alive&&span&&domain(prev)){double b=-std::expm1(-dt/(p.r1*p.c1));s-=prev.i*dt/(3600*p.q);vp+=(p.r1*prev.i-vp)*b;if(!f(s)||s<0||s>1||s<p.z[0]||s>p.z[p.n-1])alive=false;}else alive=false;}
 if(obs(a)){o.p=a.v*a.i;if(f(p.sv)&&p.sv>=0&&f(p.si)&&p.si>=0){if(f(p.cov)&&std::abs(p.cov)<=p.sv*p.si)o.sigma=std::sqrt(std::max(0.0,a.i*a.i*p.sv*p.sv+a.v*a.v*p.si*p.si+2*a.i*a.v*p.cov));else if(!f(p.cov))o.sigma=std::abs(a.i)*p.sv+std::abs(a.v)*p.si;}}
 o.covered=covered;if(a.t>t0)o.coverage=covered/(a.t-t0);if(covered>0)o.e=e;
 if(alive){o.soc=s;o.vp=vp;if(domain(a)){double u=p.ocv(s,a.temp);if(f(u)){o.vhat=u-p.r0*a.i-vp;if(obs(a))o.res=a.v-o.vhat;o.oc=p.theoretical(s,a.temp);if(f(p.vmin)&&f(p.smin)&&s>=p.smin&&p.vmin>0&&p.imax>=0)o.cap=std::max(0.0,std::min(p.imax,(u-vp-p.vmin)/p.r0));o.reason="model_domain";}}}if(!f(o.vhat))o.reason=alive?"missing_or_outside_domain":"state_unknown_or_gap";
 if(f(a.demand)&&a.demand>=0&&f(a.aux)&&a.aux>=0){o.pred=a.demand+a.aux;if(f(o.p))o.balance=o.p-o.pred;}
 prev=a;started=true;return o;}
};
}
