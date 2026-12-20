#pragma once
#include <cmath>
#include <limits>
#include <vector>
#include <array>
#include <string>
#include <algorithm>
#include <stdexcept>
namespace dt6 {
inline constexpr double nan=std::numeric_limits<double>::quiet_NaN(), pi=3.14159265358979323846;
inline bool ok(double x){return std::isfinite(x);}
struct Params { double R=.12, Ke=.025,Kt=.025,I0=.5, floor=1, Tmin=280,Tmax=340,maxAccel=100,maxDI=20,maxGap=1, diameter=.25, rpmMin=1000,rpmMax=12000, rhoMin=1,rhoMax=1.4, maxOblique=0, sTorque=.02,sOmega=2,cov=0,sModel=.03,sI=.1,sV=.1; int chains=1; bool calibrated=false,escCal=false,propCal=false; };
struct Point {double x,a,b;};
using Map=std::vector<Point>;
inline bool lookup(const Map& m,double x,double& a,double& b){if(!ok(x)||m.empty()||x<m.front().x||x>m.back().x)return false;auto it=std::lower_bound(m.begin(),m.end(),x,[](const Point& p,double v){return p.x<v;});if(it==m.end())return false;if(it==m.begin()||it->x==x){a=it->a;b=it->b;return true;}auto l=it-1;double f=(x-l->x)/(it->x-l->x);a=l->a+f*(it->a-l->a);b=l->b+f*(it->b-l->b);return true;}
struct Input {double t=nan,V=nan,I=nan,rpm=nan,torque=nan,T=nan,Im=nan,Vm=nan,Pm=nan,axial=nan,rho=nan,oblique=nan,health=nan,receive=nan,aux=nan,demand=nan,omega=nan;}; // V,I total propulsion bus only; rpm/torque/motor current per identical chain; Pm total independent metered power
struct Output {double dc=nan,shaftObs=nan,shaftEst=nan,tauEst=nan,voltageEst=nan,eta=nan,etaEsc=nan,etaMotor=nan,etaEscPred=nan,loss=nan,energy=0,residual=nan,sigmaObs=nan,sigmaEst=nan,force=nan,propPower=nan,J=nan,ct=nan,cp=nan,sigmaDC=nan,sigmaLoss=nan,voltageResidual=nan,covered=0;int regime=0,reason=0,etaSource=0;};
// reason bits 1 missing/health, 2 calibration, 4 thermal, 8 transient/gap, 16 inconsistent power, 32 first sample, 64 prop outside, 128 invalid covariance
class Model {public: Params p; Map esc,prop; Input last; Output prev; bool has=false; double energy=0,covered=0;
 explicit Model(Params a={}):p(a){};
 Output step(const Input& i){if(!ok(i.t)|| (has && i.t<=last.t)) throw std::runtime_error("non-increasing/nonfinite time"); Output o; double w=ok(i.omega)?i.omega:i.rpm*pi/30, N=p.chains, dt=has?i.t-last.t:nan; bool speedConflict=ok(i.omega)&&ok(i.rpm)&&std::abs(i.omega-i.rpm*pi/30)>1e-6*std::max(1.,std::abs(i.omega));if(speedConflict)w=nan;double rpm=w*30/pi;bool healthy=i.health==1 && ok(i.receive)&&i.receive>=i.t; if(!healthy||speedConflict)o.reason|=1;
 if(healthy&&ok(i.V)&&ok(i.I)&&i.V>=0&&i.I>=0){o.dc=i.V*i.I;o.sigmaDC=std::hypot(i.I*p.sV,i.V*p.sI);}else o.reason|=1;
 if(healthy&&ok(w)&&w>=0&&ok(i.torque)&&i.torque>=0){o.shaftObs=N*i.torque*w;double v=w*w*p.sTorque*p.sTorque+i.torque*i.torque*p.sOmega*p.sOmega+2*i.torque*w*p.cov;if(v>=0&&std::abs(p.cov)<=p.sTorque*p.sOmega)o.sigmaObs=N*std::sqrt(v);else o.reason|=128;}
 bool thermal=ok(i.T)&&i.T>=p.Tmin&&i.T<=p.Tmax; if(!thermal)o.reason|=4;if(!p.calibrated)o.reason|=2;
 bool steady=has&&dt<=p.maxGap&&ok(w)&&ok(ok(last.omega)?last.omega:last.rpm*pi/30)&&std::abs(w-(ok(last.omega)?last.omega:last.rpm*pi/30))/dt<=p.maxAccel&&ok(i.Im)&&ok(last.Im)&&std::abs(i.Im-last.Im)/dt<=p.maxDI&&last.health==1&&ok(last.receive)&&last.receive>=last.t;if(!has)o.reason|=32;else if(!steady)o.reason|=8;
 bool quasi=healthy&&thermal&&p.calibrated&&steady&&w>=0&&i.Im>=p.I0;
 if(quasi){o.regime=1;o.voltageEst=p.Ke*w+p.R*i.Im;o.tauEst=p.Kt*(i.Im-p.I0);o.shaftEst=N*o.tauEst*w;o.sigmaEst=N*std::hypot(w*std::hypot(p.Kt*p.sI,p.sModel),o.tauEst*p.sOmega);if(ok(i.torque)&&i.torque>=0)o.residual=i.torque-o.tauEst;if(ok(i.Vm))o.voltageResidual=i.Vm-o.voltageEst;}
 double sh=ok(o.shaftObs)?o.shaftObs:o.shaftEst, sig=ok(o.shaftObs)?o.sigmaObs:o.sigmaEst;
 if(quasi&&ok(o.dc)&&ok(sh)){o.loss=o.dc-sh;o.sigmaLoss=ok(sig)?o.sigmaDC+sig:nan; // conservative upper bound, unknown cross-correlation
 if(o.loss<0){o.reason|=16;o.regime=2;o.loss=nan;o.sigmaLoss=nan;}else if(o.dc>p.floor&&sh>=0){o.eta=sh/o.dc;o.etaSource=ok(o.shaftObs)?1:2;}}
 if(quasi&&ok(i.Pm)&&i.Pm>p.floor&&o.dc>p.floor&&i.Pm<=o.dc&&ok(sh)&&sh<=i.Pm){o.etaEsc=i.Pm/o.dc;o.etaMotor=sh/i.Pm;}else if(quasi&&ok(i.Pm)&&(i.Pm>o.dc|| (ok(sh)&&sh>i.Pm)))o.reason|=16;
 double a,b;if(quasi&&p.escCal&&lookup(esc,o.dc/N,a,b)&&a>0&&a<=1)o.etaEscPred=a;
 if(p.propCal&&healthy&&ok(w)&&w>0&&rpm>=p.rpmMin&&rpm<=p.rpmMax&&ok(i.rho)&&i.rho>=p.rhoMin&&i.rho<=p.rhoMax&&ok(i.oblique)&&std::abs(i.oblique)<=p.maxOblique&&ok(i.axial)&&p.diameter>0){double n=w/(2*pi);o.J=i.axial/(n*p.diameter);if(lookup(prop,o.J,a,b)&&a>=0&&b>=0){o.ct=a;o.cp=b;o.force=N*a*i.rho*n*n*std::pow(p.diameter,4);o.propPower=N*b*i.rho*n*n*n*std::pow(p.diameter,5);}else o.reason|=64;}else if(p.propCal)o.reason|=64;
 if(has&&ok(prev.loss)&&ok(o.loss)&&dt<=p.maxGap){energy+=(prev.loss+o.loss)*dt/7200;covered+=dt;}o.energy=energy;o.covered=covered;prev=o;last=i;has=true;return o;}
};
inline void validate(const Params& p){if(!(p.R>0&&p.Ke>0&&p.Kt>0&&p.I0>=0&&p.floor>=0&&p.Tmin<p.Tmax&&p.maxAccel>=0&&p.maxDI>=0&&p.maxGap>0&&p.chains>=1&&p.diameter>0&&p.rpmMin>=0&&p.rpmMax>p.rpmMin&&p.rhoMin>0&&p.rhoMax>p.rhoMin&&p.maxOblique>=0&&p.sTorque>=0&&p.sOmega>=0&&p.sModel>=0&&p.sI>=0&&p.sV>=0))throw std::runtime_error("invalid params");}
}
