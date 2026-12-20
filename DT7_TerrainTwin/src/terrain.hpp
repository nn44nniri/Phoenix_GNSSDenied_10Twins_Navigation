#pragma once
#include <array>
#include <cmath>
#include <fstream>
#include <iomanip>
#include <limits>
#include <map>
#include <stdexcept>
#include <string>
#include <sstream>
#include <vector>
#include <algorithm>
namespace tt {
inline const double NA=std::numeric_limits<double>::quiet_NaN();
inline bool ok(double x){return std::isfinite(x);}
inline void require(bool b,const char* s){if(!b)throw std::runtime_error(s);}
struct Grid {
 size_t nx=0,ny=0; double e0=0,n0=0,de=1,dn=1; std::vector<double> z,ge,gn;
 double at(size_t i,size_t j)const{return z[j*nx+i];}
 void prepare(){require(nx>=2&&ny>=2&&nx<=10000&&ny<=10000&&nx*ny<=4000000&&z.size()==nx*ny&&ok(e0)&&ok(n0)&&ok(de)&&ok(dn)&&de>0&&dn>0,"bad grid");ge.assign(z.size(),NA);gn=ge;
 for(size_t j=1;j+1<ny;j++)for(size_t i=1;i+1<nx;i++){bool valid=true;for(int dy=-1;dy<=1;dy++)for(int dx=-1;dx<=1;dx++)valid &= ok(at(i+dx,j+dy));if(!valid)continue;
 auto a=[&](int dx,int dy){return at(i+dx,j+dy);};ge[j*nx+i]=(a(1,1)+2*a(1,0)+a(1,-1)-a(-1,1)-2*a(-1,0)-a(-1,-1))/(8*de);gn[j*nx+i]=(a(-1,1)+2*a(0,1)+a(1,1)-a(-1,-1)-2*a(0,-1)-a(1,-1))/(8*dn);}}
 static Grid load(const std::string& p){std::ifstream f(p);Grid g;require(bool(f>>g.nx>>g.ny>>g.e0>>g.n0>>g.de>>g.dn),"grid header");require(g.nx>=2&&g.ny>=2&&g.nx<=10000&&g.ny<=10000&&g.nx*g.ny<=4000000,"grid size");std::string s;for(size_t i=0;i<g.nx*g.ny;i++){require(bool(f>>s),"short grid");size_t used=0;double v= s=="null"?NA:std::stod(s,&used);require(s=="null"||used==s.size(),"invalid grid value");g.z.push_back(v);}require(!(f>>s),"extra grid cells");g.prepare();return g;}
};
struct Cov { std::array<double,16> a{}; double repr=NA; bool known=false;
 bool valid()const{if(!known||!ok(repr)||repr<0)return false; double l[4][4]{};for(int i=0;i<4;i++)for(int j=0;j<=i;j++){if(!ok(a[4*i+j])||!ok(a[4*j+i])||std::abs(a[4*i+j]-a[4*j+i])>1e-10)return false;double s=a[4*i+j];for(int k=0;k<j;k++)s-=l[i][k]*l[j][k];if(i==j){if(s<-1e-10)return false;l[i][j]=std::sqrt(std::max(0.,s));}else if(l[j][j]>1e-12)l[i][j]=s/l[j][j];else if(std::abs(s)>1e-10)return false;}return true;}
};
struct Result {double h=NA,ge=NA,gn=NA,slope=NA,aspect=NA,ne=NA,nn=NA,nu=NA,sigma=NA,agl=NA,agl_sigma=NA;bool coverage=false,nodata=false;std::string status="outside";};
inline Result query(const Grid& g,double e,double n,const Cov& c={},double height=NA,bool common_datum=false,double height_var=NA,double cross_cov=NA,double flat_eps=1e-12){Result r;if(!ok(e)||!ok(n)){r.status="invalid_query";return r;} double x=(e-g.e0)/g.de,y=(n-g.n0)/g.dn;if(x<0||y<0||x>double(g.nx-1)||y>double(g.ny-1))return r;r.coverage=true;size_t i=std::min(size_t(x),g.nx-2),j=std::min(size_t(y),g.ny-2);double u=x-i,v=y-j;std::array<double,4>w={(1-u)*(1-v),u*(1-v),(1-u)*v,u*v};std::array<size_t,4> idx={j*g.nx+i,j*g.nx+i+1,(j+1)*g.nx+i,(j+1)*g.nx+i+1};auto interp=[&](const std::vector<double>& a){double s=0;for(int k=0;k<4;k++){if(!ok(a[idx[k]]))return NA;s+=w[k]*a[idx[k]];}return s;};r.h=interp(g.z);if(!ok(r.h)){r.nodata=true;r.status="nodata";return r;}r.status="ok";r.ge=interp(g.ge);r.gn=interp(g.gn);if(ok(r.ge)&&ok(r.gn)){double mag=std::hypot(r.ge,r.gn),norm=std::hypot(1.,mag);r.slope=std::atan(mag);r.ne=-r.ge/norm;r.nn=-r.gn/norm;r.nu=1/norm;if(mag>flat_eps){r.aspect=std::atan2(-r.ge,-r.gn);if(r.aspect<0)r.aspect+=2*std::acos(-1.);}}if(c.valid()){double var=c.repr;for(int k=0;k<4;k++)for(int l=0;l<4;l++)var+=w[k]*c.a[k*4+l]*w[l];r.sigma=std::sqrt(std::max(0.,var));}if(common_datum&&ok(height)){r.agl=height-r.h;if(ok(r.sigma)&&ok(height_var)&&height_var>=0&&ok(cross_cov)&&std::abs(cross_cov)<=std::sqrt(height_var)*r.sigma+1e-12)r.agl_sigma=std::sqrt(std::max(0.,height_var+r.sigma*r.sigma-2*cross_cov));}return r;}
inline Grid analytic(int mode){Grid g;g.nx=g.ny=21;g.de=g.dn=2;for(size_t j=0;j<g.ny;j++)for(size_t i=0;i<g.nx;i++){double x=i*g.de,y=j*g.dn;g.z.push_back(mode==0?100:mode==1?100+.2*x-.1*y:100+.2*x-.1*y+.003*x*y);}g.prepare();return g;}
inline Cov synthetic_cov(){Cov c;c.known=true;c.repr=.25;for(int i=0;i<4;i++)for(int j=0;j<4;j++)c.a[i*4+j]=i==j?4:2;return c;}
inline std::string num(double x){if(!ok(x))return "null";std::ostringstream s;s<<std::setprecision(17)<<x;return s.str();}
inline std::string quote(const std::string& v){std::string o="\"";for(unsigned char c:v){if(c=='"'||c=='\\')o+='\\';if(c=='\n')o+="\\n";else if(c=='\r')o+="\\r";else if(c=='\t')o+="\\t";else if(c<32)throw std::runtime_error("control in string");else o+=c;}return o+'"';}
}
