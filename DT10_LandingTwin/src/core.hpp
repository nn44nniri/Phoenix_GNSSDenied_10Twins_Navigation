#pragma once
#include <array>
#include <cmath>
#include <algorithm>
#include <limits>
#include <stdexcept>
#include <vector>
namespace lt {
constexpr double unknown_value=std::numeric_limits<double>::quiet_NaN();
struct V {double x=0,y=0,z=0; V operator+(V b)const{return{x+b.x,y+b.y,z+b.z};} V operator-(V b)const{return{x-b.x,y-b.y,z-b.z};} V operator*(double s)const{return{x*s,y*s,z*s};} double dot(V b)const{return x*b.x+y*b.y+z*b.z;} V cross(V b)const{return{y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x};} double norm()const{return std::sqrt(dot(*this));} bool ok()const{return std::isfinite(x)&&std::isfinite(y)&&std::isfinite(z);} };
struct Q{double w=1,x=0,y=0,z=0; bool ok()const{return std::isfinite(w)&&std::abs(w*w+x*x+y*y+z*z-1)<1e-6;} V rot(V a)const{V b{x,y,z};return a+b.cross(a)*(2*w)+b.cross(b.cross(a))*2;} };
inline V ned_to_enu(V v){return{v.y,v.x,-v.z};}
struct Params{V r;double k=unknown_value,alpha=unknown_value,beta=unknown_value,mu=unknown_value,eps=unknown_value;};
struct Plane{V s,n,vs;bool valid=false; bool ok()const{return valid&&s.ok()&&n.ok()&&vs.ok()&&std::abs(n.norm()-1)<1e-6&&n.z>0;} };
struct Pose{V p,v,w; Q q;bool ok()const{return p.ok()&&v.ok()&&w.ok()&&q.ok();}}; // w ENU
struct Point{V x{unknown_value,unknown_value,unknown_value},r{unknown_value,unknown_value,unknown_value},n{unknown_value,unknown_value,unknown_value},ft{unknown_value,unknown_value,unknown_value},f{unknown_value,unknown_value,unknown_value},vt{unknown_value,unknown_value,unknown_value},s{unknown_value,unknown_value,unknown_value};double d=unknown_value,vn=unknown_value,delta=unknown_value,fn=unknown_value,u=unknown_value,power=unknown_value,pd=unknown_value,pf=unknown_value;bool clipped=false;};
inline Point evaluate(const Pose&a,const Params&b,const Plane&g){Point o;if(!a.ok()||!g.ok()||!b.r.ok())return o;o.r=a.q.rot(b.r);o.x=a.p+o.r;o.n=g.n;o.d=g.n.dot(o.x-g.s);o.s=o.x-g.n*o.d;V v=a.v+a.w.cross(o.r)-g.vs;o.vn=g.n.dot(v);o.vt=v-g.n*o.vn;o.delta=std::max(0.,-o.d);if(o.d>=0){o.fn=o.u=o.power=o.pd=o.pf=0;o.ft=o.f={};return o;}if(!(std::isfinite(b.k)&&b.k>0&&std::isfinite(b.alpha)&&b.alpha>0&&std::isfinite(b.beta)&&b.beta>=0))return o;double f=b.k*std::pow(o.delta,b.alpha),mult=1-b.beta*o.vn;if(!std::isfinite(f)||!std::isfinite(mult)||!std::isfinite(f*mult))return o;o.clipped=mult<0;o.fn=std::max(0.,f*mult);o.u=f*o.delta/(b.alpha+1);if(!o.clipped)o.pd=f*b.beta*o.vn*o.vn;if(!(std::isfinite(b.mu)&&b.mu>=0&&std::isfinite(b.eps)&&b.eps>0))return o;o.ft=o.vt*(-b.mu*o.fn/std::hypot(o.vt.norm(),b.eps));o.f=o.n*o.fn+o.ft;o.power=o.f.dot(v);o.pf=-o.ft.dot(o.vt);return o;}
// Geometry and observations are deliberately separate. No controller flag can prove contact.
struct Evidence{double source=unknown_value,now=unknown_value,max_age=unknown_value; bool independent=false,healthy=false,contact=false;};
inline bool fresh(const Evidence& e){return std::isfinite(e.source)&&std::isfinite(e.now)&&std::isfinite(e.max_age)&&e.max_age>=0&&e.now>=e.source&&e.now-e.source<=e.max_age;}
inline const char* observed(const Evidence&e){return fresh(e)&&e.healthy&&e.independent&&e.contact?"CONTACT":"UNKNOWN";}
// Joint covariance supplied by caller; no diagonal/independence assumption.
template<size_t N> double variance(const std::array<double,N>& j,const std::array<double,N*N>& cov){double s=0;for(size_t a=0;a<N;++a)for(size_t b=0;b<N;++b){if(!std::isfinite(j[a])||!std::isfinite(cov[a*N+b])||std::abs(cov[a*N+b]-cov[b*N+a])>1e-10)return unknown_value;s+=j[a]*cov[a*N+b]*j[b];}return std::isfinite(s)&&s>=0?s:unknown_value;}
inline double force_variance(const Params& b,const Point&p,const std::array<double,25>& c){if(p.clipped||!(p.delta>0)||!std::isfinite(p.fn)||!(b.k>0)||!(b.alpha>0))return unknown_value;const double d=p.delta,v=-p.vn,pa=std::pow(d,b.alpha);return variance<5>({b.alpha*p.fn/d,b.k*pa*b.beta,p.fn/b.k,p.fn*std::log(d),b.k*pa*v},c);}
// Eq.20: specific force at COM, only for time-aligned and qualified inputs.
inline V residual(const Pose&a,V imu,V external,V contact,double mass,bool qualified){if(!qualified||!a.ok()||!imu.ok()||!external.ok()||!contact.ok()||!std::isfinite(mass)||mass<=0)return{unknown_value,unknown_value,unknown_value};Q inverse{a.q.w,-a.q.x,-a.q.y,-a.q.z};return imu-inverse.rot((external+contact)*(1/mass));}
struct Event{double last=unknown_value,prevF=unknown_value,prevP=unknown_value,j=0,ed=0,peak=unknown_value;bool complete=true;unsigned long count=0;void update(double t,const Point&p,double maxgap){if(!std::isfinite(t)||!std::isfinite(p.fn)){complete=false;last=unknown_value;return;}if(std::isfinite(last)&&t<=last){complete=false;return;}double power=p.pd+p.pf;if(std::isfinite(last)){double dt=t-last;if(dt<=maxgap){j+=dt*(prevF+p.fn)*.5;if(std::isfinite(power)&&std::isfinite(prevP))ed+=dt*(power+prevP)*.5;else complete=false;}else complete=false;}last=t;prevF=p.fn;prevP=power;peak=std::isfinite(peak)?std::max(peak,p.fn):p.fn;++count;}};
// Event windows on recorded/internal samples. Contact transition time is bracketed, not interpolated.
struct ContactWindow {
 double last=unknown_value, last_force=unknown_value, last_power=unknown_value;
 double start_lo=unknown_value,start_hi=unknown_value,end_lo=unknown_value,end_hi=unknown_value;
 double impulse=0,energy=0,peak=unknown_value; bool active=false,coverage=true,energy_coverage=true;
 unsigned events=0,samples=0;
 void update(double t,const Point& p,double maxgap){
  if(!std::isfinite(t)||!std::isfinite(p.d)||!std::isfinite(p.fn)|| (std::isfinite(last)&&t<=last)) {coverage=energy_coverage=false;return;}
  bool contiguous=std::isfinite(last)&&t-last<=maxgap;double power=p.pd+p.pf;
  if(p.d<0&&!active){active=true;++events;samples=0;start_lo=contiguous?last:unknown_value;start_hi=t;end_lo=end_hi=unknown_value;impulse=energy=0;peak=unknown_value;coverage=contiguous;energy_coverage=contiguous;}
  if(active){if(contiguous){impulse+=(t-last)*(last_force+p.fn)*.5;if(std::isfinite(power)&&std::isfinite(last_power))energy+=(t-last)*(last_power+power)*.5;else energy_coverage=false;}else coverage=energy_coverage=false;
   if(p.d<0){++samples;peak=std::isfinite(peak)?std::max(peak,p.fn):p.fn;}else{active=false;end_lo=contiguous?last:unknown_value;end_hi=t;}}
  last=t;last_force=p.fn;last_power=power;
 }
};
struct P2{double x,y;};inline double cross(P2 a,P2 b,P2 c){return(b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x);}
inline double margin(const Pose&a,const Plane&g,const std::vector<Point>&p,bool quasi){if(!quasi||!g.ok()||std::abs(g.n.z)<1e-8||g.vs.norm()>1e-9)return unknown_value;V e=V{1,0,0}-g.n*g.n.x;if(e.norm()<1e-8)e=V{0,1,0}-g.n*g.n.y;e=e*(1/e.norm());V f=g.n.cross(e);auto project=[&](V v){v=v-g.s;return P2{v.dot(e),v.dot(f)};};std::vector<P2> v;for(auto& i:p)if(std::isfinite(i.fn)&&i.fn>0)v.push_back(project(i.s));if(v.size()<3)return unknown_value;std::sort(v.begin(),v.end(),[](auto x,auto y){return x.x<y.x||(x.x==y.x&&x.y<y.y);});std::vector<P2> h;for(auto x:v){while(h.size()>=2&&cross(h[h.size()-2],h.back(),x)<=1e-12)h.pop_back();h.push_back(x);}size_t k=h.size();for(int i=int(v.size())-2;i>=0;--i){auto x=v[i];while(h.size()>k&&cross(h[h.size()-2],h.back(),x)<=1e-12)h.pop_back();h.push_back(x);}if(h.size()<4)return unknown_value;h.pop_back();V y=a.p+V{0,0,-1}*(g.n.dot(a.p-g.s)/g.n.z);P2 yy=project(y);double m=1e99;for(size_t i=0;i<h.size();i++){auto b=h[i],c=h[(i+1)%h.size()];m=std::min(m,cross(b,c,yy)/std::hypot(c.x-b.x,c.y-b.y));}return m;}
inline V total(const std::vector<Point>&p,bool torque=false){V r;for(auto i:p){if(!i.f.ok())return{unknown_value,unknown_value,unknown_value};r=r+(torque?i.r.cross(i.f):i.f);}return r;}
} // namespace
