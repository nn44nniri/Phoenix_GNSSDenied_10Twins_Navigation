#!/usr/bin/env python3
"""Recorded-sensor numerical diagnostic; reference pose is evaluation-only.

The initial state is the first recorded ESTIMATE, not simulator ground truth.
No output from this script is an accepted Offline knowledge handoff.
"""
import argparse,json,sys
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
from tddt_tdoc.config import TDOCConfig
from tddt_tdoc.adapters.layer2 import Layer2Adapter
from twins_fmi.realtime import RealtimeTwins,rotation
from online_reports.data import physical,local_xy

class IntegratorExperiment:
    def __init__(self,base,method,previous):self.base=base;self.method=method;self.previous=previous;self.gravity_delta=0.
    def __getattr__(self,key):return getattr(self.base,key)
    def evaluate_operation(self,operation,**kwargs):
        if operation!=5 or self.method in ('baseline','zero_additional_bias_hypothesis','batch_supported_bias'):return self.base.evaluate_operation(operation,**kwargs)
        if self.method=='stationary_gravity_datum':
            result=self.base.evaluate_operation(operation,**kwargs);dt=kwargs['communication_step'];state=self.base.get('rD','vD');self.base.set(rD=state['rD']+.5*dt*dt*self.gravity_delta,vD=state['vD']+dt*self.gravity_delta);return result
        values=self.base.get('rN','rE','rD','vN','vE','vD','qw','qx','qy','qz','imu_gx','imu_gy','imu_gz','imu_ax','imu_ay','imu_az','bgx','bgy','bgz','bfx','bfy','bfz')
        state=np.array([values[k] for k in ['rN','rE','rD','vN','vE','vD']]);q=np.array([values[k] for k in ['qw','qx','qy','qz']]);R=rotation(q);dt=kwargs['communication_step'];current=np.array([values[k] for k in ['imu_gx','imu_gy','imu_gz','imu_ax','imu_ay','imu_az']]);bg=np.array([values[k] for k in ['bgx','bgy','bgz']]);bf=np.array([values[k] for k in ['bfx','bfy','bfz']])
        result=self.base.evaluate_operation(operation,**kwargs)
        qend=self.base.get('qw','qx','qy','qz');end=rotation([qend[k] for k in ['qw','qx','qy','qz']])
        if self.method=='trapezoid_gyro_and_force':
            a=self.previous[:3]-bg;b=current[:3]-bg;theta=.5*dt*(a+b)+dt*dt*np.cross(a,b)/12.;end=R*Rotation.from_rotvec(theta)
            quat=end.as_quat();self.base.set(qw=quat[3],qx=quat[0],qy=quat[1],qz=quat[2])
        a0=R.apply(self.previous[3:]-bf)+[0,0,9.80665];a1=end.apply(current[3:]-bf)+[0,0,9.80665]
        state[:3]+=dt*state[3:]+dt*dt*(2*a0+a1)/6.;state[3:]+=.5*dt*(a0+a1)
        self.base.set(**dict(zip(['rN','rE','rD','vN','vE','vD'],state)));self.previous=current
        return result

def main():
    p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('--output',type=Path,required=True);p.add_argument('--methods',nargs='+',default=['baseline','trapezoid_force','trapezoid_gyro_and_force']);a=p.parse_args();a.output.mkdir(parents=True,exist_ok=True)
    result=json.loads((a.source/'MISSION_RESULT.json').read_text());cycles=[]
    for line in (a.source/'cycles.jsonl').open():
        r=json.loads(line);cycles.append({'navigation':r['L2']['navigation'],'origin':r['L3']['origin'],'reference':physical(r),'phase':r['phase']})
    first=cycles[0]['navigation'];last=cycles[-1]['navigation']['time_s'];observations=[];byhash={}
    for line in (a.source/'telemetry_wire.jsonl').open():
        r=json.loads(line)
        if r['type']=='HIGHRES_IMU' and r['plant_time_s']<=last:observations.append(r);byhash[r['wire_sha256']]=r
    initial=byhash[first['source_wire_sha256']];calibration=[r for r in observations if result['calibration'].get('start_time_s',-float('inf'))<=r['plant_time_s']<=result['calibration'].get('end_time_s',first['time_s']-5)]
    reports=[]
    for method in a.methods:
        cfg=TDOCConfig.from_yaml(Path(__file__).resolve().parents[1]/'configs/tdoc.yaml',profile='dec_tddt_10twin');adapter=Layer2Adapter(cfg)
        twin=RealtimeTwins(adapter,cycles[0]['origin'],calibration,{'wind_ned_m_s':first['wind_estimate_ned_m_s']});twin.last=first['time_s'];twin.baro0=result['calibration']['baro_initial_m'];twin.initial_ground_support=False;twin.takeoff_requested=True;twin.P=np.array(first['covariance']);twin.wind=np.array(first['wind_estimate_ned_m_s'])
        supported_gyro=twin.gyro_bias.copy();twin.acc_bias=np.array(result['calibration']['accel_bias_m_s2']);twin.gyro_bias=np.array([initial['data'][k]-first['body_rates_rad_s'][i] for i,k in enumerate(['xgyro','ygyro','zgyro'])]);q=first['q_wxyz']
        if method=='batch_supported_bias':twin.gyro_bias=supported_gyro
        if method=='zero_additional_bias_hypothesis':twin.gyro_bias=np.zeros(3)  # diagnostic hypothesis only; never deployed
        twin.mesa.fmu.set(**dict(zip(['rN','rE','rD','vN','vE','vD'],first['position_ned_m']+first['velocity_ned_m_s'])),qw=q[0],qx=q[1],qy=q[2],qz=q[3],**dict(zip(['bgx','bgy','bgz'],twin.gyro_bias)),**dict(zip(['bfx','bfy','bfz'],twin.acc_bias)))
        gravity_delta=float(np.linalg.norm(twin.acc_bias))
        if method=='stationary_gravity_datum':
            twin.acc_bias=np.zeros(3);twin.mesa.fmu.set(bfx=0.,bfy=0.,bfz=0.)
        previous=np.array([initial['data'][k] for k in ['xgyro','ygyro','zgyro','xacc','yacc','zacc']]);twin.mesa.fmu=IntegratorExperiment(twin.mesa.fmu,method,previous);twin.mesa.fmu.gravity_delta=gravity_delta;cursor=0;history=[]
        while cursor<len(observations) and observations[cursor]['plant_time_s']<=twin.last:cursor+=1
        for i,c in enumerate(cycles[1:],1):
            n=c['navigation'];target=n['time_s'];start=cursor
            while cursor<len(observations) and observations[cursor]['plant_time_s']<=target+1e-8:cursor+=1
            batch=observations[start:cursor]
            if not batch:continue
            assert batch[-1]['wire_sha256']==n['source_wire_sha256']
            packet=twin.step({'HIGHRES_IMU':batch[-1]},batch);pn,pe=local_xy(c['origin'],c['reference']['longitude_deg'],c['reference']['latitude_deg']);xy=np.array(packet['position_ned_m'][:2]);error=xy-[pn,pe]
            if i%50==0 or i==len(cycles)-1:history.append({'time_s':target,'phase':c['phase'],'horizontal_error_m':float(np.linalg.norm(error)),'north_error_m':float(error[0]),'east_error_m':float(error[1]),'recorded_estimate_delta_m':float(np.linalg.norm(xy-n['position_ned_m'][:2]))})
        report={'method':method,'scope':'sensor replay; initial recorded estimate; simulator pose evaluation only','history':history,'final':history[-1]};reports.append(report);print(method,report['final'],flush=True);adapter.close()
    (a.output/'NUMERICAL_REPLAY.json').write_text(json.dumps(reports,indent=2))
if __name__=='__main__':main()
