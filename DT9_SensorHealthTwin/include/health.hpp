#pragma once
#include <cmath>
#include <cstdint>
#include <limits>
#include <algorithm>
namespace dt9 {
constexpr double missing=std::numeric_limits<double>::quiet_NaN();
enum Status { unknown, nominal_evidence, suspect, invalid };
struct Config {
 double lo=missing,hi=missing,max_age=missing,max_receive_age=missing,var_y=missing,var_ref=missing,cov=missing,k=.5,h=8,lambda=.2,ewma_h=1.5,bias0=0,bias_walk=0;
 bool ewma=false,calibrated=false;
 bool valid() const {return std::isfinite(lo)&&std::isfinite(hi)&&lo<hi&&std::isfinite(max_age)&&max_age>=0&&std::isfinite(max_receive_age)&&max_receive_age>=0&&std::isfinite(k)&&k>=0&&std::isfinite(h)&&h>0&&lambda>0&&lambda<=1&&std::isfinite(ewma_h)&&ewma_h>0&&std::isfinite(bias0)&&std::isfinite(bias_walk)&&bias_walk>=0;}
};
struct Sample {
 uint64_t id=0,regime=0,calibration=0;
 double y=missing,ref=missing,source=missing,receive=missing,now=missing,ref_time=missing;
 bool present=false,aligned=false,reference_independent=false,frame_ok=false,saturated=false,reference_lineage=false;
};
struct Result {
 Status status=unknown; const char* reason="no_evidence";
 int range=-1,fresh=-1,alert=-1; bool unique=false,reset=false;
 double age=missing,receive_age=missing,residual=missing,S=missing,e=missing,cp=missing,cm=missing,z=missing;
 uint64_t count=0,local_count=0;
};
class Health {
 uint64_t last=0,reg=0,cal=0,n=0,local=0; bool seen=false; double last_time=missing,cp=0,cm=0,z=0;
public:
 Result step(const Config& c,const Sample& s){
  Result r; auto finish=[&](Status a,const char* why){r.status=a;r.reason=why;r.count=n;r.local_count=local;return r;};
  if(!c.valid())return finish(unknown,"configuration_missing_or_invalid");
  if(!s.present)return finish(unknown,"missing_sample");
  if(!std::isfinite(s.y))return finish(invalid,"nonfinite_measurement");
  r.range=(s.y>=c.lo&&s.y<=c.hi&&!s.saturated)?1:0;
  if(s.aligned&&std::isfinite(s.source)&&std::isfinite(s.receive)&&std::isfinite(s.now)){
   r.age=s.now-s.source;r.receive_age=s.now-s.receive;
   r.fresh=(r.age>=0&&r.receive_age>=0&&s.receive>=s.source&&r.age<=c.max_age&&r.receive_age<=c.max_receive_age)?1:0;
  }
  if(!s.frame_ok)return finish(invalid,"frame_mismatch");
  if(r.range==0)return finish(invalid,"range_or_saturation");
  if(r.fresh==0)return finish(invalid,"timestamp_or_stale");
  if(seen&&s.id<=last)return finish(s.id==last?unknown:invalid,s.id==last?"duplicate":"out_of_order_id");
  if(seen&&std::isfinite(last_time)&&std::isfinite(s.source)&&s.source<last_time)return finish(invalid,"reversed_source_time");
  if(r.fresh<0)return finish(unknown,"unaligned_timebase");
  if(!c.calibrated)return finish(unknown,"uncalibrated_profile");
  if(seen&&(reg!=s.regime||cal!=s.calibration)){cp=cm=z=0;r.reset=true;}
  seen=true;last=s.id;reg=s.regime;cal=s.calibration;last_time=s.source;++local;r.unique=true;
  if(!s.reference_independent||!s.reference_lineage||!std::isfinite(s.ref))return finish(unknown,"reference_missing_or_dependent");
  if(!std::isfinite(s.ref_time)||std::abs(s.ref_time-s.source)>c.max_age)return finish(unknown,"reference_time_mismatch");
  if(!std::isfinite(c.var_y)||!std::isfinite(c.var_ref)||!std::isfinite(c.cov)||c.var_y<0||c.var_ref<0||std::abs(c.cov)>std::sqrt(c.var_y)*std::sqrt(c.var_ref))return finish(unknown,"invalid_covariance");
  double S=c.var_y+c.var_ref-2*c.cov;
  if(!std::isfinite(S)||S<=0)return finish(unknown,"nonpositive_residual_variance");
  double residual=s.y-s.ref,e=residual/std::sqrt(S);
  if(!std::isfinite(e))return finish(unknown,"nonfinite_residual");
  r.residual=residual;r.S=S;r.e=e;++n;
  if(c.ewma){z=c.lambda*e+(1-c.lambda)*z;r.z=z;r.alert=std::abs(z)>=c.ewma_h;}
  else {cp=std::max(0.,cp+e-c.k);cm=std::max(0.,cm-e-c.k);r.cp=cp;r.cm=cm;r.alert=std::max(cp,cm)>=c.h;}
  return finish(r.alert?suspect:nominal_evidence,r.alert?"statistical_change":"no_change_detected");
 }
};
inline const char* status(Status s){switch(s){case nominal_evidence:return "nominal_evidence";case suspect:return "suspect";case invalid:return "invalid";default:return "unknown";}}
// S1 generative model; externally supplied independent noise increments; no online bias attribution.
inline double measurement(double truth,double bias,double noise){return truth+bias+noise;}
inline double bias_next(double bias,double increment){return bias+increment;}
}
