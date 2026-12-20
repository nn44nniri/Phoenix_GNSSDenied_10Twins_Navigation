#pragma once
#include <map>
#include <set>
#include <sstream>
#include <memory>
#include <functional>
#include <cstring>
namespace ffd {
inline std::vector<std::string> split(const std::string& s,char delimiter=','){std::vector<std::string> v;std::stringstream st(s);std::string x;while(std::getline(st,x,delimiter))v.push_back(x);if(!s.empty()&&s.back()==delimiter)v.push_back("");return v;}
inline double parse_finite(const std::string&s){size_t n=0;double v=std::stod(s,&n);if(n!=s.size()||!std::isfinite(v))throw std::runtime_error("invalid finite numeric field: "+s);return v;}
inline int parse_idx(const std::string&s){double x=parse_finite(s);if(x<0||x>512||std::floor(x)!=x)throw std::runtime_error("invalid index");return int(x);}
inline bool close_num(double a,double b){return std::abs(a-b)<=1e-9*std::max({1.,std::abs(a),std::abs(b)});}
// Strict unquoted numeric CSV, explicit frame/grid/source contract; bounded streaming read.
struct FieldCSV {
 std::ifstream in;std::map<std::string,std::string> meta;std::map<std::string,size_t> col;std::string path;
 explicit FieldCSV(std::string p):in(p),path(p){if(!in)throw std::runtime_error("missing field file: "+p);std::string l;while(std::getline(in,l)){if(!l.empty()&&l.back()=='\r')l.pop_back();if(l.empty())continue;if(l[0]=='#'){auto k=l.find('=');if(k==std::string::npos||k<2||!meta.emplace(l.substr(1,k-1),l.substr(k+1)).second)throw std::runtime_error("bad/duplicate field metadata");continue;}auto a=split(l);for(size_t j=0;j<a.size();++j)if(a[j].empty()||!col.emplace(a[j],j).second)throw std::runtime_error("duplicate/empty CSV column");break;}if(col.empty())throw std::runtime_error("missing CSV header");}
 std::string m(const std::string& k)const{auto it=meta.find(k);if(it==meta.end()||it->second.empty())throw std::runtime_error("missing field metadata: "+k+" in "+path);return it->second;}
 bool has(const std::string&k)const{return col.count(k)>0;}
 double value(const std::vector<std::string>&a,const std::string&k)const{auto it=col.find(k);if(it==col.end())throw std::runtime_error("missing column: "+k);return parse_finite(a[it->second]);}
 bool next(std::vector<std::string>&a){std::string l;while(std::getline(in,l)){if(!l.empty()&&l.back()=='\r')l.pop_back();if(l.empty())continue;a=split(l);if(a.size()!=col.size())throw std::runtime_error("bad CSV row width: "+path);return true;}if(!in.eof())throw std::runtime_error("field read failure");return false;}
 void grid(I n,V h,V origin,const std::string&frame)const{if(m("schema")!="FFD_FIELD_V1"||m("frame")!=frame)throw std::runtime_error("field schema/frame mismatch");(void)m("source");for(auto k:{"shape","spacing_m","origin_m"}){auto a=split(m(k));if(a.size()!=3)throw std::runtime_error("invalid grid metadata");for(int d=0;d<3;++d){double v=k==std::string("shape")?n[d]:k==std::string("spacing_m")?h[d]:origin[d];if(!close_num(parse_finite(a[d]),v))throw std::runtime_error("field grid mismatch: "+std::string(k));}}}
 I cell(const std::vector<std::string>&a)const{return {parse_idx(a.at(col.at("i"))),parse_idx(a.at(col.at("j"))),parse_idx(a.at(col.at("k")))};}
};
inline uint64_t fnv_update(uint64_t h,const char*p,size_t n){for(size_t i=0;i<n;++i){h^=static_cast<unsigned char>(p[i]);h*=1099511628211ULL;}return h;}
inline uint64_t fnv_file(uint64_t h,const std::string&p){if(p.empty())return fnv_update(h,"-",1);std::ifstream f(p,std::ios::binary);if(!f)throw std::runtime_error("cannot hash input: "+p);char b[8192];while(f.read(b,sizeof b)||f.gcount())h=fnv_update(h,b,size_t(f.gcount()));if(!f.eof())throw std::runtime_error("hash read failure");return h;}
inline bool psd3(const std::array<double,6>&a){double scale=0;for(double x:a){if(!std::isfinite(x))return false;scale=std::max(scale,std::abs(x));}if(scale==0)return true;auto b=a;for(auto& x:b)x/=scale;double x=b[0],y=b[1],z=b[2],xy=b[3],xz=b[4],yz=b[5],e=1e-12;return x>=0&&y>=0&&z>=0&&x*y-xy*xy>=-e&&x*z-xz*xz>=-e&&y*z-yz*yz>=-e&&x*y*z+2*xy*xz*yz-x*yz*yz-y*xz*xz-z*xy*xy>=-e;}
struct TimedField {std::vector<double> times;std::vector<std::vector<double>> rows;size_t width=0;std::string source;double at(double t,size_t i)const{if(times.empty()||i>=width||t<times.front()-1e-10||t>times.back()+1e-10)throw std::runtime_error("forcing time outside supplied coverage");auto it=std::lower_bound(times.begin(),times.end(),t);size_t b=it-times.begin();if(b==0)return rows.front()[i];if(b==times.size())return rows.back()[i];double w=(t-times[b-1])/(times[b]-times[b-1]);return (1-w)*rows[b-1][i]+w*rows[b][i];}};
}
