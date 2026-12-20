#include "ffd.hpp"
#include <filesystem>
#include <cassert>
int main(){
 auto path=std::filesystem::temp_directory_path()/"dt4_cached_operator_mask.txt";
 {std::ofstream f(path);f<<"2 2 2\n3 2 2\n";}
 ffd::Config c;c.n={7,6,5};c.h={.2,.3,.4};c.mask=path.string();c.maxiter=2000;
 ffd::Solver s(c);std::vector<double>x(s.theta.a.size()),actual(x.size()),expected(x.size());
 for(int trial=0;trial<5;++trial){
  for(size_t i=0;i<x.size();++i)x[i]=std::sin(double(i)*.41+trial);
  s.op(x,actual);
  s.forcells([&](ffd::I q){size_t i=s.theta.id(q);double sum=0;if(s.isfluid(q))for(int d=0;d<3;++d)for(int sign:{-1,1}){auto b=ffd::add(q,d,sign);double inv=1/(c.h[d]*c.h[d]);if(s.isfluid(b))sum+=(x[i]-x[s.theta.id(b)])*inv;else if(c.open&&d==0&&sign==1&&q[0]==c.n[0]-1)sum+=2*x[i]*inv;}expected[i]=sum;});
  for(size_t i=0;i<x.size();++i)assert(actual[i]==expected[i]);
 }
 std::filesystem::remove(path);
}
