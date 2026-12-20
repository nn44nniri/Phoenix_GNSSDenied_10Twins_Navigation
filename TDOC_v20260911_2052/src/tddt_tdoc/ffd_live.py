"""Persistent DT4 transport: physical equations remain in the source C++ twin."""
from pathlib import Path
from copy import deepcopy
from collections import deque
import importlib.util,json,math,subprocess,sys,threading,queue,time,uuid,shutil,gzip,hashlib
import numpy as np
from .dec_fmi import file_hash


def prepare_live_assets(cfg,root,dem,origin,target,heading,background):
    package=cfg.path_value('TDDT_FFD_ROOT');tools=package/'tools';sys.path.insert(0,str(tools))
    try:
        spec=importlib.util.spec_from_file_location('dt4_mission_assets',tools/'mission_assets.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
        return module.prepare(root/'live',dem,origin,target,heading,background,package)
    finally:sys.path.remove(str(tools))


class LiveFFD:
    def __init__(self,cfg,spec_path,clock_id,blocking):
        self.cfg=cfg;self.spec_path=Path(spec_path);self.spec=json.loads(self.spec_path.read_text());self.clock_id=clock_id;self.blocking=blocking
        self.root=cfg.package_root/'reports/ffd_runtime'/cfg.profile/('field-'+uuid.uuid4().hex);self.root.mkdir(parents=True)
        package=cfg.path_value('TDDT_FFD_ROOT');binary=package/'build/profiles'/cfg.profile/'ffd_live'
        self.by_kind={'terrain':{},'body':{}};self.queue=queue.Queue();self.records=[];self.requests=[];self.latest=None;self.samples=deque(maxlen=40);self.start=None;self.next_t=0.;self.closed=False
        self.metadata={}
        for kind in ('terrain','body'):
            folder=self.root/kind;folder.mkdir();self.metadata[kind]=json.loads(Path(self.spec[kind]['metadata']).read_text())
            for source,dest in [('metadata','meta.json'),('geometry','report_geometry.json'),('binding','geometry_binding.json')]:shutil.copy2(self.spec[kind][source],folder/dest)
        meta=self.metadata['terrain'];self.fluid_index=np.full(math.prod(meta['shape']),-1,dtype=np.int32)
        fluid=np.ones(len(self.fluid_index),dtype=bool);fluid[meta['solid']]=False;self.fluid_index[fluid]=np.arange(int(fluid.sum()),dtype=np.int32)
        self.log=(self.root/'worker.log').open('w');self.proc=subprocess.Popen([str(binary),self.spec['terrain']['config'],self.spec['body']['config'],str(self.root)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=self.log,text=True,bufsize=1,cwd=package)
        self.identity={'binary':str(binary),'binary_sha256':file_hash(binary),'assets':str(self.spec_path),'assets_sha256':file_hash(self.spec_path),'clock_id':clock_id,'blocking_offline':blocking,'status':'RUNNING','reporting_only':False}
        (self.root/'RUN.json').write_text(json.dumps(self.identity,indent=2))
        def read():
            # File verification and tensor loading never block the guidance thread.
            paired={'terrain':{},'body':{}};next_index=0
            try:
                for line in self.proc.stdout:
                    line=line.strip()
                    if line=='READY':continue
                    kind,index,info,values=self.prepare_delivery(line)
                    if index in paired[kind]:raise ValueError('Duplicate DT4 source acknowledgement')
                    paired[kind][index]=info
                    with (self.root/(kind+'_DELIVERIES.jsonl')).open('a') as f:f.write(json.dumps({'index':index,**info},allow_nan=False)+'\n')
                    self.queue.put((kind,index,info,values))
                    while next_index in paired['terrain'] and next_index in paired['body']:
                        item=self.pair_record(next_index,paired['terrain'][next_index],paired['body'][next_index])
                        with (self.root/'INDEX.jsonl').open('a') as f:f.write(json.dumps(item,allow_nan=False)+'\n')
                        next_index+=1
            except Exception as exc:self.queue.put(('ERROR',repr(exc)))
            finally:self.queue.put('EXIT')
        self.thread=threading.Thread(target=read,daemon=True);self.thread.start()

    @staticmethod
    def pair_record(index,terrain,body):
        return {'index':index,'field_time_s':terrain['field_time_s'],'source_request_index':index,'received_monotonic_s':max(terrain['received_monotonic_s'],body['received_monotonic_s']),'worker_wall_s':max(terrain['worker_wall_s'],body['worker_wall_s']),'worker_CPU_s':terrain['worker_CPU_s']+body['worker_CPU_s'],'worker_peak_RSS_KiB':max(terrain['worker_peak_RSS_KiB'],body['worker_peak_RSS_KiB']),'terrain':terrain,'body':body}

    def prepare_delivery(self,line):
        kind,index,stamp,wall,cpu,rss=line.split(',');index=int(index);stamp=float(stamp)
        if kind not in self.by_kind:raise ValueError('Unknown DT4 field kind')
        p=self.root/kind/f'frame_{index}.json.gz';d=json.loads((p.parent/f'summary_{index}.json').read_text())
        if abs(d['t']-stamp)>1e-8:raise ValueError('DT4 acknowledged a different field time')
        expected=math.prod(self.metadata[kind]['shape'])-len(self.metadata[kind]['solid'])
        info={'path':str(p),'sha256':file_hash(p),'diag':d['diag'],'cells':expected,'field_time_s':stamp,'received_monotonic_s':time.monotonic(),'worker_wall_s':float(wall),'worker_CPU_s':float(cpu),'worker_peak_RSS_KiB':int(rss)}
        values=None
        if kind=='terrain':
            query=p.parent/f'query_{index}.f64';values=np.fromfile(query,dtype='<f8')
            if values.size!=expected*12:raise ValueError('DT4 query grid differs from bound metadata')
            values=values.reshape(expected,12);values.flags.writeable=False
            info['query_tensor_sha256']=file_hash(query);info['query_tensor_path']=str(query)
        return kind,index,info,values

    def submit(self,target,sample):
        index=len(self.requests);c=sample['climate'];nav=sample['nav'];w=np.array(c['wind_ned_m_s'],float);v=np.array(nav['velocity_ned_m_s'],float)
        a=self.spec['flow_heading_rad'];ca,sa=math.cos(a),math.sin(a);wind=[ca*w[0]+sa*w[1],-sa*w[0]+ca*w[1],-w[2]]
        rho=c['air_density_kg_m3'];p=c['pressure_Pa'];theta=p/(287.05*rho)*(100000/p)**(287.05/1004.)
        previous=self.query(nav) if self.latest is not None else {}
        local=previous.get('wind_neu_m_s') if previous.get('query_covered') else None
        inflow=w if local is None else np.array([local[0],local[1],-local[2]])
        relative=float(np.linalg.norm(inflow-v))
        request={**sample,'index':index,'field_time_s':target,'source_elapsed_s':sample['elapsed_s'],'boundary_wind_flow_m_s':wind,'relative_inflow_m_s':relative,'relative_inflow_source':'MicroMet boundary fallback' if local is None else 'Previous valid DT4 local field','relative_inflow_field_sha256':previous.get('field_sha256') if local is not None else None,'theta_dry_K':theta,'density_kg_m3':rho,'pressure_Pa':p,'source_clock_s':nav['time_s'],'request_monotonic_s':time.monotonic(),'source_policy':'as-of source sample, never future input; linear boundary interpolation between accepted source jobs'}
        self.requests.append(request)
        with (self.root/'REQUESTS.jsonl').open('a') as f:f.write(json.dumps(request,allow_nan=False)+'\n')
        self.proc.stdin.write(' '.join(map(str,[index,target,*wind,relative,theta]))+'\n');self.proc.stdin.flush()

    def poll(self,wait=False):
        while True:
            try:line=self.queue.get(timeout=30. if wait and len(self.records)<len(self.requests) else .00001)
            except queue.Empty:
                if wait and len(self.records)<len(self.requests):raise RuntimeError('DT4 worker made no progress for 30 seconds')
                break
            if line=='EXIT':
                if len(self.records)<len(self.requests):raise RuntimeError('DT4 worker exited before all field deliveries')
                break
            if isinstance(line,tuple) and line[0]=='ERROR':raise RuntimeError('DT4 delivery failed: '+line[1])
            kind,index,info,values=line
            if index in self.by_kind[kind]:raise ValueError('Duplicate DT4 field delivery')
            if kind=='terrain':
                self.terrain_data=values;self.latest={'index':index,'field_time_s':info['field_time_s'],'terrain':info}
            self.by_kind[kind][index]=info
            while len(self.records) in self.by_kind['terrain'] and len(self.records) in self.by_kind['body']:
                n=len(self.records);self.records.append(self.pair_record(n,self.by_kind['terrain'][n],self.by_kind['body'][n]))
            if not wait or len(self.records)>=len(self.requests):
                if wait:break

    def sample(self,nav,climate,geometry,phase,transaction_id):
        now=float(nav['time_s'])
        if self.start is None:self.start=now
        elapsed=max(0.,now-self.start);sample={'nav':deepcopy(nav),'climate':deepcopy(climate),'geometry_packet_hash':geometry,'phase':phase,'transaction_id':transaction_id,'elapsed_s':elapsed}
        self.samples.append(sample);self.poll()
        old_requests=len(self.requests)
        while self.next_t<=elapsed+1e-8:
            eligible=[s for s in self.samples if s['elapsed_s']<=self.next_t+1e-8]
            if not eligible:raise ValueError('No causal FFD source sample for scheduled field time')
            self.submit(self.next_t,eligible[-1]);self.next_t+=1.
        if self.blocking:self.poll(wait=True)
        self.last_sample=sample
        value=self.query(nav);value['boundary_job_submitted']=len(self.requests)>old_requests;value['boundary_job']=deepcopy(self.requests[-1]) if len(self.requests)>old_requests else None;index=value.get('field_index');value['new_field_snapshot']=index is not None and index!=getattr(self,'last_reported_index',None);self.last_reported_index=index
        return value

    def query(self,nav):
        base={'live_root':str(self.root),'live_spec':str(self.spec_path),'runtime_production':True,'body_frame_registration':None,'maximum_field_age_s':self.spec['maximum_consumable_age_s']}
        if self.latest is None:return {**base,'query_covered':False,'reason':'initial field solve pending','field_ref':None,'field_sha256':None,'field_time_s':None,'source_timestamp_s':None}
        item=self.latest;body=self.by_kind['body'].get(item['index'],{});ref=item['terrain'];frame=self.terrain_data;m=self.metadata['terrain'];a=self.spec['flow_heading_rad'];ca,sa=math.cos(a),math.sin(a);n,e,d=nav['position_ned_m'];q=[ca*n+sa*e,-sa*n+ca*e,self.origin_altitude-d]
        ijk=[math.floor((v-o)/h) for v,o,h in zip(q,m['origin'],m['spacing'])];covered=all(0<=v<size for v,size in zip(ijk,m['shape']));idx=(ijk[2]*m['shape'][1]+ijk[1])*m['shape'][0]+ijk[0];fluid_id=int(self.fluid_index[idx]) if covered else -1;covered=covered and fluid_id>=0
        cell=frame[fluid_id] if covered else None
        age=float(nav['time_s'])-(self.start+item['field_time_s']);fresh=0<=age<=self.spec['maximum_consumable_age_s'];valid=bool(covered and fresh)
        gradient=None
        if cell is not None and all(x is not None and math.isfinite(x) for x in cell[3:12]):
            transform=np.array([[ca,sa,0],[-sa,ca,0],[0,0,-1.]])
            gradient=(transform.T@np.array(cell[3:12]).reshape(3,3)@transform).tolist()
        wind=None if cell is None else [ca*cell[0]-sa*cell[1],sa*cell[0]+ca*cell[1],cell[2]]
        return {**base,'field_ref':ref['path'],'field_sha256':ref['sha256'],'query_velocity_tensor_sha256':ref.get('query_tensor_sha256'),'field_index':item['index'],'field_time_s':item['field_time_s'],'source_timestamp_s':self.start+item['field_time_s'],'field_age_s':age,'source_request_transaction_id':self.requests[item['index']]['transaction_id'],'body_field_ref':body.get('path'),'body_field_sha256':body.get('sha256'),'body_same_epoch_available':bool(body),'wind_neu_m_s':wind,'wind_gradient_ned_s_inv':gradient,'grid_spacing_m':m['spacing'],'flow_heading_rad':a,'div_rms':ref['diag']['div_rms_s_inv'],'diagnostics':ref['diag'],'query_cell_ijk':ijk,'query_flow_aligned_m':q,'query_covered':valid,'query_spatially_covered':bool(covered),'fresh':fresh,'query_method':'Actual evolving MAC containing fluid-cell average','field_resolution':m['shape'],'field_physics_scope':'Persistent 3D terrain-masked Smagorinsky FFD; source boundary jobs; coarse unvalidated prototype','reason':None if valid else 'outside fluid grid or stale field; no substituted wind'}

    def close(self):
        if self.closed:return
        try:
            self.poll(wait=True)
            if hasattr(self,'last_sample') and self.last_sample['elapsed_s']>self.requests[-1]['field_time_s']+1e-6:
                self.submit(self.last_sample['elapsed_s'],self.last_sample);self.poll(wait=True)
            self.proc.stdin.write('STOP\n');self.proc.stdin.flush();code=self.proc.wait(timeout=30)
            self.identity.update(status='PASS' if code==0 else 'FAIL',returncode=code,frames=len(self.records),requests=len(self.requests),start_source_clock_s=self.start,final_time_s=self.records[-1]['field_time_s'] if self.records else None)
            if code:raise RuntimeError('DT4 worker failed')
        finally:
            if self.identity['status']=='RUNNING':self.identity['status']='FAIL'
            if self.proc.poll() is None:self.proc.terminate();self.proc.wait(timeout=10)
            self.thread.join(timeout=10)
            (self.root/'RUN.json').write_text(json.dumps(self.identity,indent=2));self.log.close();self.closed=True
