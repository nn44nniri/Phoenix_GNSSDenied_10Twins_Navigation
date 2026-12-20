"""TDOC-owned research evidence lane attached to the existing execution routes.

The seven solvers remain in their supplied C++ FMUs. No returned shadow product
is routed to Layer5 commands, the navigation estimator, or simulator forces.
"""
from copy import deepcopy
import json
import math
from pathlib import Path
import queue
import threading
import time
import uuid

from .dec_build import load_registry,built_artifacts,source_identity
from .dec_fmi import PersistentFMU,file_hash
from .model_compatibility import digest


def identity(cfg):
    registry=load_registry(cfg);artifacts={};missing=[]
    for e in registry['twins']:
        root=cfg.path_value(e['root_env'],required=True)
        p=root/e['distributed_fmu']
        artifacts[e['twin_id']]={'distributed_fmu_sha256':file_hash(p),'sources':source_identity(root)}
        tep=root/'resources/tddt_layer2'
        if e['twin_id'] in ('DT1','DT2'):tep=tep/e['model']
        artifacts[e['twin_id']]['external_tep_files']={p.relative_to(tep).as_posix():file_hash(p)
            for p in sorted(tep.rglob('*')) if p.is_file()} if tep.is_dir() else {}
    try:
        built=built_artifacts(cfg)
        for tid,a in built.items():
            if file_hash(a['path'])!=a['sha256']:raise ValueError('Built FMU identity mismatch: '+tid)
        artifacts['built']=built
    except FileNotFoundError:missing.append('source_build_manifest')
    experiment=cfg.get('architecture.experiment_manifest')
    manifest=None
    if experiment:
        p=Path(experiment).expanduser()
        if not p.is_absolute():p=cfg.package_root/p
        manifest={'path':str(p),'sha256':file_hash(p)}
        data=json.loads(p.read_text())
        manifest['dependencies']=check_dependencies(p,data)
    else:missing.append('reviewed_experiment_and_calibration_manifest')
    body={'schema':'DEC-TDDT-identity-v1','profile':cfg.profile,
        'registry_sha256':file_hash(cfg.package_root/'configs/dec_registry.json'),
        'profile_config_sha256':file_hash(cfg.package_root/'configs/profiles'/(cfg.profile+'.yaml')),
        'config_sha256':file_hash(cfg.path),'effective_config_sha256':digest(cfg.data),
        'artifacts':artifacts,'experiment':manifest,'missing':missing}
    body['execution_code']={str(p.relative_to(cfg.package_root)):file_hash(p)
        for p in sorted((cfg.package_root/'src/tddt_tdoc').rglob('*.py'))}
    layer3=cfg.path_value('TDDT_LAYER3_ROOT',required=True)/'src/layer3/dec_evidence.py'
    body['execution_code']['layer3/dec_evidence.py']=file_hash(layer3)
    return {**body,'identity_hash':digest(body)}


def check_dependencies(path,data):
    result={}
    for item in data.get('dependencies',[]):
        p=(path.parent/item['path']).resolve()
        actual=file_hash(p)
        if actual!=item['sha256']:raise ValueError('Experiment dependency identity mismatch: '+str(p))
        if item.get('kind') not in {'data','calibration','forcing','geometry','TEP','map','reference'}:
            raise ValueError('Dependency kind must be declared')
        result[str(p)]={'sha256':actual,'kind':item['kind']}
    return result


class EvidenceRuntime:
    """Persistent hosts and explicit source clocks for a single experiment/session."""
    def __init__(self,cfg,*,experiment=None):
        if cfg.profile!='dec_tddt_10twin':raise ValueError('DEC evidence requires dec_tddt_10twin')
        self.cfg=cfg;self.registry=load_registry(cfg);self.hosts={};self.models={};self.timings=[]
        self.initial_identity=identity(cfg);self.manifest_hash=self.initial_identity['identity_hash']
        path=experiment or cfg.get('architecture.experiment_manifest');self.experiment={};self.dependencies={}
        if path:
            self.experiment_path=Path(path).resolve();self.experiment=json.loads(self.experiment_path.read_text())
            if self.experiment.get('schema')!='DEC-TDDT-experiment-v1':raise ValueError('Unsupported experiment schema')
            if self.experiment.get('command_influence') is not False:raise ValueError('Only shadow experiments supported')
            self.dependencies=check_dependencies(self.experiment_path,self.experiment)
            self.manifest_hash=digest({'identity':self.manifest_hash,'experiment':file_hash(self.experiment_path),'dependencies':self.dependencies})
        self.experiment_sha256=file_hash(self.experiment_path) if path else None
        self.closed=False;self.last_source={};self.cached={};self.seen_ids={};self.last_input_hash={}

    @staticmethod
    def _lookup(context,path):
        if not isinstance(path,list) or not path or path[0] not in ('observations','navigation','weather','dynamics'):
            raise ValueError('Binding must use an approved observation/model source; truth/evaluation excluded')
        if path[0]=='observations' and (len(path)<2 or path[1] not in ('HIGHRES_IMU','SCALED_IMU','RAW_IMU','SCALED_PRESSURE','SCALED_PRESSURE2','VFR_HUD','WIND')):
            raise ValueError('Binding must use an approved observation channel')
        value=context
        for part in path:value=value[part]
        return deepcopy(value)

    def bind_native(self,record):
        """Reviewed direct port bindings only; no guessed conversions/calibration.

        Each source/receive/sample clock path must be supplied by the experiment.
        Unavailable hardware channels or clock mappings do not acquire defaults.
        """
        context=record.get('approved_context') or {};bound={};errors={}
        for tid,conf in self.experiment.get('twins',{}).items():
            if not conf.get('native_bindings'):continue
            try:
                bindings=conf['native_bindings'];entry=self._entry(tid)
                ports={p['name']:p for p in entry['ports'] if p['causality']=='input'}
                if set(bindings['inputs'])!=set(ports):raise ValueError('All native input ports require explicit bindings')
                inputs={}
                for name,b in bindings['inputs'].items():
                    if ports[name]['unit'] is not None and b.get('unit')!=ports[name]['unit']:
                        raise ValueError('Native binding requires declared unit; use the existing ISO adapter for conversions: '+name)
                    inputs[name]=self._lookup(context,b['path'])
                bound[tid]={'inputs':inputs,'clock_id':record['clock_id'],
                    **{key:self._lookup(context,bindings[key+'_path']) for key in
                       ('source_time_s','receive_time_s','communication_time_s','communication_step_s','sample_ids')},
                    'source_chain':bindings['source_chain'],'correlation_group':bindings['correlation_group'],
                    **{key:None for key in ('U','Q','V','R')}}
            except Exception as exc:errors[tid]={'status':'UNKNOWN','reason':'native_binding_unavailable: '+repr(exc)}
        return {**record,'twins':bound},errors

    def _entry(self,tid):return next(e for e in self.registry['twins'] if e['twin_id']==tid)

    def step(self,record):
        if self.closed:raise RuntimeError('DEC evidence runtime is closed')
        if identity(self.cfg)!=self.initial_identity:raise ValueError('Model/configuration changed during accepted experiment')
        if self.experiment_sha256:
            if file_hash(self.experiment_path)!=self.experiment_sha256:raise ValueError('Experiment changed after acceptance')
            if check_dependencies(self.experiment_path,self.experiment)!=self.dependencies:raise ValueError('Experiment dependency changed')
        from layer3.dec_evidence import evidence_snapshot
        tx=record['transaction_id'];now=record['time_s'];clock=record['clock_id']
        if not tx or not clock or not isinstance(now,(int,float)) or not math.isfinite(now):raise ValueError('Record identity/clock required')
        native_errors={}
        if 'approved_context' in record:record,native_errors=self.bind_native(record)
        packets={};status={};durations={};configured=self.experiment.get('twins',{})
        unknown=set(record.get('twins',{}))-{e['twin_id'] for e in self.registry['twins']}
        if unknown:raise ValueError('Unregistered source: '+str(unknown))
        # Baseline packets are accepted only when their complete envelope is supplied.
        # Realtime's legacy packets remain in its original atomic snapshot.
        packets.update(deepcopy(record.get('baseline_packets',{})))
        for tid in [e['twin_id'] for e in self.registry['twins'][3:]]:
            conf=configured.get(tid);sample=record.get('twins',{}).get(tid)
            if not conf or not sample:
                cached=self.cached.get(tid)
                if (cached and cached['clock_id']==clock and 0<=now-cached['source_time_s']<=cached['max_age_s']):
                    p=deepcopy(cached);p['transaction_id']=tx;p['cached_output']=True;packets[tid]=p
                    status[tid]={'status':'HELD','source_time_s':cached['source_time_s'],'state_reintegrated':False}
                else:status[tid]=native_errors.get(tid,{'status':'UNKNOWN','reason':'missing_reviewed_contract_or_current_inputs'})
                continue
            if tid in self.cached and sample.get('source_time_s')==self.last_source.get(tid):
                if digest(sample)!=self.last_input_hash.get(tid):
                    status[tid]={'status':'INVALID','reason':'same source time with changed sample/metadata'};continue
                p=deepcopy(self.cached[tid]);p['transaction_id']=tx;p['cached_output']=True;packets[tid]=p
                status[tid]={'status':'HELD','source_time_s':p['source_time_s'],'state_reintegrated':False};continue
            try:
                if conf['source_kind']=='VALIDATION_ONLY':raise ValueError('Validation reference excluded from operational evidence')
                if conf['source_kind'] not in {'MEASURED','MODEL','PRIOR','SYNTHETIC','ANALYTIC','SIMULATED'}:raise ValueError('Undeclared data kind')
                if sample.get('clock_id')!=clock:raise ValueError('Foreign source clock')
                source=sample['source_time_s'];age=conf['max_age_s']
                if not all(isinstance(v,(int,float)) and not isinstance(v,bool) and math.isfinite(v) for v in (source,age)):raise ValueError('Invalid source age')
                if age<0 or not 0<=now-source<=age:raise ValueError('Stale or future source')
                if tid in self.last_source and source<=self.last_source[tid]:raise ValueError('Repeated/nonmonotonic source; no reintegration')
                if not sample['sample_ids'] or not sample['source_chain'] or not sample['correlation_group']:raise ValueError('Missing lineage')
                ids={digest(x) for x in sample['sample_ids']}
                if ids & self.seen_ids.get(tid,set()):raise ValueError('Sample identity reused at another source time')
                received=sample['receive_time_s']
                if not isinstance(received,(float,int)) or not math.isfinite(received) or not source<=received<=now:
                    raise ValueError('Source/receive clock ordering')
                e=self._entry(tid);a=built_artifacts(self.cfg)[tid]
                for port in e['ports']:
                    if port['causality']=='parameter' and port['type']=='String' and port['name'].lower().endswith('path'):
                        filename=conf['parameters'].get(port['name'])
                        if filename:
                            p=(self.experiment_path.parent/filename).resolve()
                            if str(p) not in self.dependencies:raise ValueError('File parameter requires hash-bound dependency: '+port['name'])
                if tid not in self.hosts:
                    self.hosts[tid]=PersistentFMU(a['path'],parameters=conf['parameters'],
                        initial_inputs=conf['initial_inputs'],start_time=conf['start_time_s'])
                    self.models[tid]=a['sha256']
                host=self.hosts[tid];phase=conf['sample_phase']
                h=sample['communication_step_s'];t=sample['communication_time_s']
                if phase not in ('start','end'):raise ValueError('Model sample phase required')
                if abs(source-(t if phase=='start' else t+h))>1e-9:raise ValueError('Model sample time mismatch')
                start=time.perf_counter();values=host.step(current_time=t,step_size=h,inputs=sample['inputs'])
                durations[tid]=time.perf_counter()-start;self.last_source[tid]=source
                ports={}
                for name,value in values.items():
                    meta=conf['output_contracts'].get(name)
                    if meta is None:raise ValueError('Missing output metadata: '+name)
                    declared=host.variables[name].unit
                    if declared is not None and meta.get('unit')!=declared:raise ValueError('Output unit mismatch: '+name)
                    ports[name]={**meta,'value':value}
                packets[tid]={'schema':'DEC-TDDT-TwinOutput-v1','twin_id':tid,'source_time_s':source,
                    'clock_id':clock,'transaction_id':tx,'model_sha256':host.sha256,
                    'source_kind':'MODEL' if conf['source_kind'] in ('MEASURED','PRIOR') else conf['source_kind'],
                    'input_source_kind':conf['source_kind'],
                    'receive_time_s':received,
                    'sample_ids':sample['sample_ids'],'source_chain':sample['source_chain'],
                    'correlation_group':sample['correlation_group'],'max_age_s':age,'ports':ports,
                    'U':sample.get('U'),'Q':sample.get('Q'),'V':sample.get('V'),'R':sample.get('R'),
                    'TEP':conf.get('tep_ref'),'fmi_sample_phase':phase,'fmi_time_s':host.time,
                    'produced_transaction_id':tx,
                    'command_influence':False}
                self.cached[tid]=deepcopy(packets[tid])
                self.seen_ids.setdefault(tid,set()).update(ids);self.last_input_hash[tid]=digest(sample)
                status[tid]={'status':'PRODUCED','consumed_by_controller':False}
            except Exception as exc:
                status[tid]={'status':'INVALID','reason':repr(exc)}
                # Failed FMU steps have no rollback guarantee. Drop the instance;
                # never continue from potentially half-mutated model state.
                host=self.hosts.pop(tid,None)
                if host:host.close()
        snapshot=evidence_snapshot(self.registry,packets,now=now,clock_id=clock,transaction_id=tx,
            model_manifest_hash=self.manifest_hash,receipts=record.get('consumption_receipts',()))
        result={'schema':'DEC-TDDT-shadow-cycle-v1','transaction_id':tx,'time_s':now,'clock_id':clock,
            'status':'PARTIAL' if any(s['status']!='PRODUCED' for s in status.values()) else 'PASS',
            'scope':'evidence production only; not integrated mission acceptance','twins':status,'snapshot':snapshot,
            'fmi_exchange_and_step_s':durations,'command_influence':False}
        self.timings.append(durations)
        return result

    def close(self):
        if self.closed:return
        self.closed=True
        for host in self.hosts.values():host.close()
        self.hosts.clear()


class ShadowLane:
    """One bounded background lane; overload is recorded, never blocks control."""
    def __init__(self,cfg,out):
        self.runtime=EvidenceRuntime(cfg);self.out=Path(out);self.out.mkdir(parents=True,exist_ok=True)
        self.queue=queue.Queue(maxsize=1);self.dropped=0;self.count=0;self.error=None
        self.stopping=threading.Event();self.thread=threading.Thread(target=self._run,name='TDOC-DEC-shadow',daemon=True)
        self.thread.start()

    def submit(self,record):
        if self.stopping.is_set():raise RuntimeError('Shadow lane closed')
        try:self.queue.put_nowait(deepcopy(record));accepted=True
        except queue.Full:self.dropped+=1;accepted=False
        return {'submitted':accepted,'dropped':self.dropped,'completed':self.count,'last_error':self.error,
                'command_influence':False,'evidence_file':str(self.out/'shadow_cycles.jsonl')}

    def _run(self):
        try:
            with (self.out/'shadow_cycles.jsonl').open('x') as f:
                while not self.stopping.is_set() or not self.queue.empty():
                    try:record=self.queue.get(timeout=.1)
                    except queue.Empty:continue
                    try:
                        result=self.runtime.step(record);f.write(json.dumps(result,allow_nan=False)+'\n');f.flush();self.count+=1
                    except Exception as exc:self.error=repr(exc)
                    finally:self.queue.task_done()
        except Exception as exc:self.error=repr(exc)
        finally:
            self.runtime.close()
            (self.out/'SHADOW_STATUS.json').write_text(json.dumps({'status':'FAIL' if self.error else 'PARTIAL',
                'completed':self.count,'dropped':self.dropped,'error':self.error,'command_influence':False},indent=2))

    def close(self):
        self.stopping.set();self.thread.join(timeout=5)
        if self.thread.is_alive():raise RuntimeError('Shadow worker still running; evidence incomplete')


def replay(cfg,*,experiment,records):
    import resource
    run_id='replay-'+uuid.uuid4().hex;out=cfg.runtime_root/'dec_replay'/run_id;out.mkdir(parents=True,exist_ok=False)
    runtime=EvidenceRuntime(cfg,experiment=experiment);count=0;durations=[];cpu0=time.process_time();wall=time.perf_counter();states=[];failure=None
    try:
        with Path(records).open() as source,(out/'cycles.jsonl').open('x') as dest:
            for line in source:
                start=time.perf_counter();r=runtime.step(json.loads(line));durations.append(time.perf_counter()-start)
                states.append(r['status']);dest.write(json.dumps(r,allow_nan=False)+'\n');count+=1
    except Exception as exc:failure=repr(exc)
    finally:runtime.close()
    def quantile(v,q):
        if not v:return None
        a=sorted(v);x=(len(a)-1)*q;lo=int(x);hi=min(lo+1,len(a)-1);return a[lo]+(a[hi]-a[lo])*(x-lo)
    times={tid:{'samples':len(v),'p50_s':quantile(v,.5),'p95_s':quantile(v,.95),'p99_s':quantile(v,.99)}
        for tid in [e['twin_id'] for e in runtime.registry['twins'][3:]]
        for v in [[x[tid] for x in runtime.timings if tid in x]]}
    result={'schema':'DEC-TDDT-replay-result-v1','run_id':run_id,'status':'FAIL' if failure else 'PASS' if count and all(s=='PASS' for s in states) else 'PARTIAL',
        'error':failure,
        'scope':'bounded evidence replay; no full mission, training or SITL qualification','cycles':count,
        'records_sha256':file_hash(records),'experiment_sha256':file_hash(experiment),'identity_hash':runtime.manifest_hash,
        'wall_s':time.perf_counter()-wall,'cpu_s':time.process_time()-cpu0,'peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        'cycle_latency_s':{'p50':quantile(durations,.5),'p95':quantile(durations,.95),'p99':quantile(durations,.99)},
        'twins_fmi_exchange_and_step':times,'deadline_misses':None,'deadline_reason':'no calibrated per-twin deadline policy supplied',
        'output':str(out),'command_influence':False,'ARM64_qualified':False}
    (out/'REPLAY_RESULT.json').write_text(json.dumps(result,indent=2));return result
