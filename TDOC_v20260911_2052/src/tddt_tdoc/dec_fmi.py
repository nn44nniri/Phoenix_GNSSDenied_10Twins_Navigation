"""Persistent FMI 2 CS adapter. No physics, CLI subprocesses or default calibration.

Ports are resolved from the actual modelDescription, including typed parameters.
An experiment must explicitly supply parameters and every input on every step.
The model-specific sample phase remains part of the caller's reviewed contract.
"""
from collections import defaultdict
import hashlib
import math
from pathlib import Path
import tempfile


def file_hash(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()


class PersistentFMU:
    def __init__(self,path,*,parameters,initial_inputs,start_time=0.):
        from fmpy import read_model_description,extract
        from fmpy.fmi2 import FMU2Slave
        self.path=Path(path).resolve();self.sha256=file_hash(self.path)
        self.description=read_model_description(str(self.path),validate=True)
        if self.description.fmiVersion!='2.0' or self.description.coSimulation is None:
            raise ValueError('DEC adapter requires declared FMI 2.0 Co-Simulation')
        self.variables={v.name:v for v in self.description.modelVariables}
        required={v.name for v in self.variables.values() if v.causality=='parameter'}
        if set(parameters)!=required:
            raise ValueError('Explicit parameter contract mismatch: missing='+str(sorted(required-set(parameters)))+
                             ' extra='+str(sorted(set(parameters)-required)))
        self._temp=tempfile.TemporaryDirectory(prefix='tdoc-dec-fmi-')
        self.slave=None;self.initialized=False;self.time=float(start_time)
        if not math.isfinite(self.time):raise ValueError('Nonfinite FMI clock')
        try:
            extract(str(self.path),self._temp.name)
            self.slave=FMU2Slave(guid=self.description.guid,unzipDirectory=self._temp.name,
                modelIdentifier=self.description.coSimulation.modelIdentifier,instanceName='tdoc-dec')
            self.slave.instantiate()
            self.slave.setupExperiment(startTime=self.time)
            self.slave.enterInitializationMode()
            self._set(parameters,'parameter')
            self.set_inputs(initial_inputs)
            self.slave.exitInitializationMode();self.initialized=True
        except BaseException:
            self.close();raise

    def _set(self,values,causality):
        groups=defaultdict(list)
        for name,value in values.items():
            v=self.variables.get(name)
            if v is None or v.causality!=causality:raise ValueError('Undeclared writable port: '+name)
            if v.type=='Real':
                if value is None:value=float('nan') # FMI unknown, never zero
                if isinstance(value,bool) or not isinstance(value,(float,int)):raise ValueError('Real port type: '+name)
            elif v.type in ('Integer','Enumeration'):
                if isinstance(value,bool) or not isinstance(value,int):raise ValueError('Integer port type: '+name)
            elif v.type=='Boolean':
                if not isinstance(value,bool):raise ValueError('Boolean port type: '+name)
            elif v.type=='String':
                if not isinstance(value,str):raise ValueError('String port type: '+name)
            else:raise ValueError('Unsupported FMI scalar type: '+v.type)
            groups['Integer' if v.type=='Enumeration' else v.type].append((v.valueReference,value))
        for typ,items in groups.items():getattr(self.slave,'set'+typ)([i[0] for i in items],[i[1] for i in items])

    def set_inputs(self,values):
        names={v.name for v in self.variables.values() if v.causality=='input'}
        if set(values)!=names:raise ValueError('Complete current input set required: '+str(sorted(names-set(values))))
        self._set(values,'input')

    def read_outputs(self,names=None):
        groups=defaultdict(list);out={}
        if names is not None and set(names)-{v.name for v in self.variables.values() if v.causality=='output'}:
            raise ValueError('Unknown requested FMI output: '+str(sorted(set(names)-{v.name for v in self.variables.values() if v.causality=='output'})))
        for v in self.variables.values():
            if v.causality=='output' and (names is None or v.name in names):groups['Integer' if v.type=='Enumeration' else v.type].append(v)
        for typ,vs in groups.items():
            vals=getattr(self.slave,'get'+typ)([v.valueReference for v in vs])
            for v,value in zip(vs,vals):
                if typ=='String' and isinstance(value,bytes):value=value.decode('utf-8')
                out[v.name]=None if isinstance(value,float) and not math.isfinite(value) else value
        return out

    def step(self,*,current_time,step_size,inputs,output_names=None):
        if not self.initialized:raise RuntimeError('Closed or uninitialized FMI instance')
        if file_hash(self.path)!=self.sha256:raise ValueError('FMU identity changed during run')
        if not (math.isfinite(current_time) and math.isfinite(step_size) and step_size>0
                and abs(current_time-self.time)<=1e-9):raise ValueError('Invalid FMI communication clock')
        self.set_inputs(inputs)
        self.slave.doStep(currentCommunicationPoint=current_time,communicationStepSize=step_size)
        self.time=current_time+step_size
        return self.read_outputs(output_names)

    def close(self):
        slave=getattr(self,'slave',None);self.slave=None
        if slave is not None:
            try:
                if self.initialized:slave.terminate()
            finally:slave.freeInstance()
        self.initialized=False
        temp=getattr(self,'_temp',None)
        if temp is not None:temp.cleanup()

    def __enter__(self):return self
    def __exit__(self,*args):self.close()
