// Persistent numerical DT4 worker. Reuse the package configuration, PDE and
// 49-column serializer; no flight commands or navigation observations.
#define main ffd_existing_cli_main
#include "main.cpp"
#undef main
#include <thread>
#include <mutex>
#include <condition_variable>
#include <deque>
#include <zlib.h>

Config read_config(std::string file){
 char app[]="ffd_live",cmd[]="run",option[]="--config";char* args[]={app,cmd,option,file.data()};return config(opts(4,args));
}

struct FieldSnapshot {
 Solver solver;std::vector<V> previous;double previous_time,cpu=0;int index;
 std::chrono::steady_clock::time_point started;
 FieldSnapshot(Solver const& s,std::vector<V> const& p,double pt,int i,std::chrono::steady_clock::time_point start):solver(s),previous(p),previous_time(pt),index(i),started(start){
  solver.step_trace=nullptr;
  if(s.bc_data)solver.bc_data=std::make_shared<TimedField>(*s.bc_data);
  if(s.force_data)solver.force_data=std::make_shared<TimedField>(*s.force_data);
 }
};

struct LiveField {
 Solver solver;
 std::vector<V> previous;
 double previous_time=-1;
 std::string root;
 std::shared_ptr<TimedField> boundary;
 std::vector<int> axes;
 std::ofstream trace;
 LiveField(std::string cfg,std::string out,bool body):solver(read_config(cfg)),previous(solver.theta.a.size()),root(out),boundary(std::make_shared<TimedField>()){
  fs::create_directories(out);
  trace.open(out+"/steps.csv");
  trace<<"t0_s,t1_s,dt_s,step_ms,cfl,div_rms_s_inv,max_div_s_inv,net_flux_m3_s,relative_net_flux,poisson_residual_s_inv2,diffusion_iterations,poisson_iterations,sl_partial_stencils,sl_empty_stencils,sl_hybrid_fallbacks,sl_wall_clips,mono_start_s,mono_end_s,accepted\n";
  solver.step_trace=&trace;
  for(int d=0;d<3;++d){solver.bc_slots[d].assign(solver.u[d].a.size(),-1);solver.forarray(solver.u[d],[&](I q){
   if(q[d]!=0&&q[d]!=solver.c.n[d])return;if(d==0&&q[0]==solver.c.n[0])return;if(body&&d!=0)return;
   I cell=q;if(q[d]==solver.c.n[d])--cell[d];if(!solver.isfluid(cell))return;
   solver.bc_slots[d][solver.u[d].id(q)]=int(axes.size());axes.push_back(d);
  });}
  boundary->width=axes.size()*2;boundary->source="Timestamped MicroMet/MESA source jobs; bounded held boundary approximation";
  solver.bc_data=boundary;
 }
 void advance(V wind,double theta,double target){
  if(target<solver.t||!std::isfinite(target))throw std::runtime_error("nonmonotone live job");
  std::vector<double> next(boundary->width);for(size_t i=0;i<axes.size();++i){next[2*i]=wind[axes[i]];next[2*i+1]=theta;}
  // Source data received at target are used only for this completed retrospective
  // interval. The resulting timestamp is retained when consumed later by TDOC.
  auto old=boundary->rows.empty()?next:boundary->rows.back();boundary->times={solver.t,target>solver.t?target:target+1e-6};boundary->rows={old,next};
  solver.boundary();solver.project(solver.c.dt);solver.advance(target);solver.measure();solver.measure_physics();
 }
 std::shared_ptr<FieldSnapshot> capture(int index,std::chrono::steady_clock::time_point start){
  auto result=std::make_shared<FieldSnapshot>(solver,previous,previous_time,index,start);
  solver.forcells([&](I q){if(solver.isfluid(q))previous[solver.theta.id(q)]=solver.centre(q);});previous_time=solver.t;
  return result;
 }
 void publish(FieldSnapshot const& data){
  auto const& state=data.solver;auto const& previous=data.previous;double previous_time=data.previous_time;int index=data.index;
  std::string file=root+"/frame_"+std::to_string(index)+".json.gz";
  std::ostringstream out;frame(state,out,previous_time>=0?&previous:nullptr,previous_time,true);const std::string raw=out.str();
  gzFile zipped=gzopen((file+".tmp").c_str(),"wb1");if(!zipped)throw std::runtime_error("gzip frame open failed");
  int wrote=gzwrite(zipped,raw.data(),unsigned(raw.size()));int status=gzclose(zipped);if(wrote!=int(raw.size())||status!=Z_OK)throw std::runtime_error("gzip frame write failed");fs::rename(file+".tmp",file);
  std::ofstream summary(root+"/summary_"+std::to_string(index)+".json");size_t boundary=raw.find(",\"cells\":");if(boundary==std::string::npos)throw std::runtime_error("source serializer contract changed");summary<<raw.substr(0,boundary)<<"}";summary.close();
  if(root.find("/terrain")!=std::string::npos){
   std::ofstream query(root+"/query_"+std::to_string(index)+".f64",std::ios::binary);
   state.forcells([&](I q){if(!state.isfluid(q))return;auto v=state.centre(q);double values[12];for(int k=0;k<3;++k)values[k]=v[k];double J[3][3]{};bool valid=true;
    for(int d=0;d<3;++d){I a=add(q,d,-1),b=add(q,d,1);if(state.isfluid(a)&&state.isfluid(b)){auto va=state.centre(a),vb=state.centre(b);for(int k=0;k<3;++k)J[k][d]=(vb[k]-va[k])/(2*state.c.h[d]);}else{int sign=state.isfluid(b)?1:state.isfluid(a)?-1:0;I q1=add(q,d,sign),q2=add(q,d,2*sign);if(!sign||!state.isfluid(q1)||!state.isfluid(q2)){valid=false;break;}auto va=state.centre(q1),vb=state.centre(q2);for(int k=0;k<3;++k)J[k][d]=sign*(-3*v[k]+4*va[k]-vb[k])/(2*state.c.h[d]);}}
    for(int a=0;a<3;++a)for(int b=0;b<3;++b)values[3+3*a+b]=valid?J[a][b]:std::numeric_limits<double>::quiet_NaN();query.write(reinterpret_cast<char*>(values),sizeof values);
   });query.close();if(!query)throw std::runtime_error("query tensor write failed");
  }
 }
};

struct Job {int index;double target;V wind;double relative,theta;};
template<typename T,size_t Capacity=0> struct Channel {
 std::mutex mutex;std::condition_variable ready;std::deque<T> jobs;bool finished=false;
 void push(T j){std::unique_lock<std::mutex> lock(mutex);ready.wait(lock,[&]{return finished||Capacity==0||jobs.size()<Capacity;});if(finished)throw std::runtime_error("closed source queue");jobs.push_back(std::move(j));ready.notify_all();}
 bool pop(T& j){std::unique_lock<std::mutex> lock(mutex);ready.wait(lock,[&]{return finished||!jobs.empty();});if(jobs.empty())return false;j=std::move(jobs.front());jobs.pop_front();ready.notify_all();return true;}
 void finish(){std::lock_guard<std::mutex> lock(mutex);finished=true;ready.notify_all();}
};
double thread_cpu(){timespec t{};if(clock_gettime(CLOCK_THREAD_CPUTIME_ID,&t))throw std::runtime_error("thread CPU clock unavailable");return t.tv_sec+t.tv_nsec*1e-9;}
int main(int argc,char** argv){
 try{
  if(argc!=4)throw std::runtime_error("Usage: ffd_live TERRAIN_CFG BODY_CFG OUTPUT");
  std::string root=argv[3];fs::create_directories(root+"/terrain");fs::create_directories(root+"/body");
  LiveField terrain(argv[1],root+"/terrain",false),body(argv[2],root+"/body",true);
  std::cout<<"READY"<<std::endl;
  Channel<Job> terrain_jobs,body_jobs;
  Channel<std::shared_ptr<FieldSnapshot>,2> terrain_frames,body_frames;std::mutex publisher;
  auto fail=[](const char* name,std::exception const& e){std::string message=std::string("FFD ")+name+": "+e.what()+"\n";::write(STDERR_FILENO,message.data(),message.size());std::_Exit(1);};
  auto solve=[&](LiveField& field,Channel<Job>& jobs,Channel<std::shared_ptr<FieldSnapshot>,2>& frames,const char* name){
   try{Job j;while(jobs.pop(j)){
    auto start=std::chrono::steady_clock::now();double cpu=thread_cpu();
    field.advance(std::string(name)=="terrain"?j.wind:V{j.relative,0,0},j.theta,j.target);
    auto state=field.capture(j.index,start);state->cpu=thread_cpu()-cpu;frames.push(std::move(state));
   }frames.finish();}catch(std::exception const& e){fail(name,e);}
  };
  auto publish=[&](LiveField& field,Channel<std::shared_ptr<FieldSnapshot>,2>& frames,const char* name){
   try{std::shared_ptr<FieldSnapshot> state;while(frames.pop(state)){
    double cpu=thread_cpu();field.publish(*state);cpu=state->cpu+thread_cpu()-cpu;
    double wall=std::chrono::duration<double>(std::chrono::steady_clock::now()-state->started).count();struct rusage usage{};getrusage(RUSAGE_SELF,&usage);
    std::lock_guard<std::mutex> lock(publisher);std::cout<<name<<','<<state->index<<','<<std::setprecision(17)<<state->solver.t<<','<<wall<<','<<cpu<<','<<usage.ru_maxrss<<std::endl;
   }}catch(std::exception const& e){fail(name,e);}
  };
  std::thread terrain_writer(publish,std::ref(terrain),std::ref(terrain_frames),"terrain");
  std::thread body_writer(publish,std::ref(body),std::ref(body_frames),"body");
  std::thread terrain_thread(solve,std::ref(terrain),std::ref(terrain_jobs),std::ref(terrain_frames),"terrain");
  std::thread body_thread(solve,std::ref(body),std::ref(body_jobs),std::ref(body_frames),"body");
  std::string line,error;int previous=-1;double last=-1;
  while(std::getline(std::cin,line)){
   if(line=="STOP")break;std::istringstream in(line);Job j;
   if(!(in>>j.index>>j.target>>j.wind[0]>>j.wind[1]>>j.wind[2]>>j.relative>>j.theta)||j.index!=previous+1||j.relative<0||j.theta<=0||!std::isfinite(j.target)||!std::isfinite(j.relative)||!std::isfinite(j.theta)||(previous>=0&&j.target<=last)||!std::all_of(j.wind.begin(),j.wind.end(),[](double x){return std::isfinite(x);})){error="invalid live request";break;}
   terrain_jobs.push(j);body_jobs.push(j);previous=j.index;last=j.target;
  }
  terrain_jobs.finish();body_jobs.finish();terrain_thread.join();body_thread.join();terrain_writer.join();body_writer.join();if(!error.empty())throw std::runtime_error(error);return 0;
 }catch(std::exception const& e){std::cerr<<"FFD live: "<<e.what()<<std::endl;return 1;}
}
