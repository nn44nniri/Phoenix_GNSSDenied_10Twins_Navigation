#pragma once
#include <cmath>
#include <cstdint>
#include <limits>
namespace ad {
inline constexpr double NaN=std::numeric_limits<double>::quiet_NaN();
inline bool finite(double x){return std::isfinite(x);}
enum class Profile{RAW,SCALAR}; enum class Semantic{UNKNOWN,IAS,EAS,TAS}; enum class Quality{UNKNOWN,NOMINAL,SUSPECT,INVALID};
struct Config {Profile profile=Profile::RAW; double scale=NaN, offset=NaN, rho0=1.225, rd=287.05, qmin=0,qmax=NaN,tmin=NaN,tmax=NaN,pmin=NaN,pmax=NaN, vmax=NaN, tau=0, min_unc_speed=0.5, ias_scale=NaN,ias_offset=NaN; bool calibration=false, prior_allowed=false, semantic_verified=false;};
struct Input {double time=NaN, raw=NaN, ps=NaN, temperature=NaN, prior=NaN, speed=NaN, varq=NaN,varrho=NaN,cov=NaN,varv=NaN, refq=NaN; uint64_t id=0; Semantic semantic=Semantic::UNKNOWN; Quality quality=Quality::UNKNOWN;};
struct Output {double q=NaN,rho=NaN,tas=NaN,sigma=NaN,reported=NaN,response=NaN,static_p=NaN,temp=NaN; const char* density="unknown"; const char* reason="unknown"; const char* uncertainty="unknown"; bool duplicate=false;};
inline bool range(double v,double lo,double hi){return finite(v)&&finite(lo)&&finite(hi)&&lo<=hi&&v>=lo&&v<=hi;}
inline bool psd(double a,double b,double c){return finite(a)&&finite(b)&&finite(c)&&a>=0&&b>=0&&std::abs(c)<=std::sqrt(a)*std::sqrt(b);}
inline double sigma2(double j,double k,double a,double b,double c){if(!psd(a,b,c))return NaN; double v=j*j*a+k*k*b+2*j*k*c;return finite(v)&&v>=0?std::sqrt(v):NaN;}
class Model {double last=NaN, state=NaN, last_ref=NaN;uint64_t last_id=0;bool seen=false; public:
 void reset(){*this=Model{};}
 Output step(const Config& c,const Input& i){Output o;
  if(!finite(i.time)||!i.id){o.reason="missing_time_or_id";return o;}
  if(seen&&(i.time<=last||i.id<=last_id)){o.duplicate=true;o.reason="duplicate_or_nonmonotonic";return o;}
  const double dt=seen?i.time-last:0; last=i.time;last_id=i.id;seen=true;
  // A3: independent reference-only ZOH prediction, never filter observation.
  if(c.profile==Profile::RAW&&finite(c.tau)&&c.tau>0&&finite(i.refq)&&i.refq>=0){if(finite(state)&&finite(last_ref))state+=-std::expm1(-dt/c.tau)*(last_ref-state);else state=i.refq;last_ref=i.refq;o.response=state;}else{state=last_ref=NaN;}
  if(range(i.ps,c.pmin,c.pmax)&&i.ps>0)o.static_p=i.ps;
  if(range(i.temperature,c.tmin,c.tmax)&&i.temperature>0)o.temp=i.temperature;
  if(finite(o.static_p)&&finite(o.temp)&&finite(c.rd)&&c.rd>0){o.rho=o.static_p/(c.rd*o.temp);o.density="dry_ideal_gas";}
  else if(c.prior_allowed&&finite(i.prior)&&i.prior>0){o.rho=i.prior;o.density="external_prior";}
  if(c.profile==Profile::SCALAR&&finite(i.speed)&&i.speed>=0)o.reported=i.speed;
  if((c.profile==Profile::RAW&&finite(i.speed))||(c.profile==Profile::SCALAR&&finite(i.raw))){o.reason="profile_conflict";return o;}
  if(i.quality!=Quality::NOMINAL){o.reason=i.quality==Quality::INVALID?"sensor_invalid":i.quality==Quality::SUSPECT?"sensor_suspect":(c.profile==Profile::SCALAR&&(!c.semantic_verified||i.semantic==Semantic::UNKNOWN)?"sensor_quality_and_semantic_unknown":"sensor_quality_unknown");return o;}
  if(c.profile==Profile::RAW){
   if(!c.calibration||!finite(c.scale)||c.scale<=0||!finite(c.offset)){o.reason="calibration_unknown";return o;}
   if(!finite(i.raw)){o.reason="missing_raw";return o;}
   double q=c.scale*(i.raw-c.offset); if(!range(q,c.qmin,c.qmax)||q<0){o.reason="pressure_out_of_domain";return o;}o.q=q;
   if(!finite(o.rho)||o.rho<=0){o.reason="density_unknown";return o;}
   double v=std::sqrt(2*q/o.rho);if(!range(v,0,c.vmax)){o.reason="speed_out_of_domain";return o;}o.tas=v;
   if(v>=c.min_unc_speed&&v>0)o.sigma=sigma2(1/(o.rho*v),-v/(2*o.rho),i.varq,i.varrho,i.cov);
  }else{
   if(!finite(o.reported)){o.reason="missing_or_negative_scalar";return o;}
   if(!c.semantic_verified||i.semantic==Semantic::UNKNOWN){o.reason="semantic_unknown";return o;}
   double v=i.speed, j=1,k=0;
   if(i.semantic==Semantic::IAS){if(!finite(c.ias_scale)||c.ias_scale<=0||!finite(c.ias_offset)){o.reason="IAS_to_EAS_uncalibrated";return o;}v=c.ias_scale*(v-c.ias_offset);j=c.ias_scale;}
   if(i.semantic!=Semantic::TAS){if(!finite(o.rho)||o.rho<=0||!finite(c.rho0)||c.rho0<=0||v<0){o.reason="density_or_conversion_unknown";return o;}double f=std::sqrt(c.rho0/o.rho);v*=f;j*=f;k=-v/(2*o.rho);}
   if(!range(v,0,c.vmax)){o.reason="speed_out_of_domain";return o;}o.tas=v;
   if(i.semantic==Semantic::TAS&&finite(i.varv)&&i.varv>=0)o.sigma=std::sqrt(i.varv);else if(i.semantic!=Semantic::IAS)o.sigma=sigma2(j,k,i.varv,i.varrho,i.cov);
  }
  o.reason="within_configured_domain";if(finite(o.sigma))o.uncertainty="linear_covariance";return o;
 }
};
}
