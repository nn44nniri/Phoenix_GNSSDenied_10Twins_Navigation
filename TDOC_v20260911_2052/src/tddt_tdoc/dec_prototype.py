"""Minimal domain adapters invoked by TDOC's existing realtime loop.

FMUs own physics. This module binds actual source models, SIMULATED electrical
observations, map queries, and explicit reduced assumptions to those FMUs. The
baseline flight controller and sensor-only navigation remain the command path.
"""
from copy import deepcopy
from datetime import datetime
import json
import math
from pathlib import Path
import subprocess
import sys
import time
import uuid

import numpy as np
from pyproj import Geod,Transformer
from scipy.spatial.transform import Rotation

from .dec_build import load_registry,built_artifacts
from .dec_fmi import PersistentFMU,file_hash
from .model_compatibility import digest

_IDENTITIES={}


def enabled(cfg):return cfg.profile=='dec_tddt_10twin' and cfg.get('architecture.mode')=='prototype'


def _stat(p):
    s=p.stat();return s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns


def deployment_identity(cfg):
    """Hash deployed inputs once per file identity; every reuse checks all stats.

    This is a content cache, not approval caching. Writes, replacement, truncation
    and mtime restoration change ctime/inode and force new hashes/model identity.
    """
    pointer=cfg.runtime_root/'prototype/assets_latest.json'
    if not pointer.is_file():return {'schema':'DEC-prototype-deployment-v1','missing':['prototype_assets']}
    assets=Path(json.loads(pointer.read_text())['manifest']);data=json.loads(assets.read_text())
    paths=[pointer,assets,cfg.runtime_root/'dec_build_latest.json',cfg.package_root/'configs/dec_registry.json']
    paths.extend(Path(v['path']) for v in data['dependencies'])
    paths.extend(Path(v['path']) for v in built_artifacts(cfg).values())
    paths=sorted(set(p.resolve(strict=True) for p in paths));stats={str(p):_stat(p) for p in paths}
    key=str(pointer)
    old=_IDENTITIES.get(key)
    if old is not None and old[0]==stats:return deepcopy(old[1])
    result={'schema':'DEC-prototype-deployment-v1','missing':[],
        'assets':str(assets),'files':{str(p):file_hash(p) for p in paths},
        'scope':'minimal prototype; optional calibration/advanced products excluded from readiness'}
    if any(_stat(p)!=stats[str(p)] for p in paths):raise ValueError('Prototype deployment changed during capture')
    result['identity_hash']=digest(result);_IDENTITIES[key]=(stats,deepcopy(result));return result


def defaults(entry,causality):
    result={}
    for p in entry['ports']:
        if p['causality']!=causality:continue
        v=p.get('start')
        if p['type']=='Real':v=None if v in (None,'NaN') else float(v)
        elif p['type']=='Integer':v=int(v or 0)
        elif p['type']=='Boolean':v=v=='true'
        else:v=v or ''
        result[p['name']]=v
    return result


def prepare(cfg):
    """Create only required map/field products from cached real source files."""
    if not enabled(cfg):raise ValueError('Select the DEC prototype profile')
    import rasterio,yaml
    from .climate_forcing import resolve_climate_forcing
    from .storage import read_json_auto
    from .realtime import ClimatePrediction
    forcing=Path(resolve_climate_forcing(cfg.path_value('TDDT_CLIMATE_ROOT'),require_exists=True))
    import pandas as pd
    times=pd.read_csv(forcing,usecols=['time'])['time'];epoch=str(times.iloc[0])
    prior=cfg.runtime_root/'knowledge/handoff/offline_latest.json.gz'
    if prior.is_file() and cfg.get('architecture.prior_scope')!='independent_model_training':
        alignment=(read_json_auto(prior).get('reuse_contract') or {}).get('climate_time_alignment') or {}
        if alignment.get('forcing_file_sha256')==file_hash(forcing):epoch=alignment['effective_climate_epoch']
    root=cfg.runtime_root/'prototype'/('assets-'+uuid.uuid4().hex);root.mkdir(parents=True,exist_ok=False)
    dem=cfg.path_value('TDDT_MAP_ROOT',required=True)/'terrain_obstacles.tif'
    profile=cfg.path_value('TDDT_TWINS_ROOT',required=True)/'config/phoenix_drone_v3.yaml'
    region=json.loads((cfg.package_root/'region/region_v1.geojson').read_text())
    roles={f['properties'].get('feature_role'):f['geometry']['coordinates'] for f in region['features']}
    with rasterio.open(dem) as ds:
        if not ds.crs or not ds.crs.is_projected:raise ValueError('Metric projected DEM required')
        project=Transformer.from_crs('EPSG:4326',ds.crs,always_xy=True)
        e,n=project.transform(*roles['start']);ground=float(next(ds.sample([(e,n)]))[0])
        if not math.isfinite(ground) or ground==ds.nodata:raise ValueError('DEM does not cover surveyed start')
        crs=ds.crs.to_string()
    geometry=yaml.safe_load(profile.read_text())['ground_geometry']
    origin={'longitude_deg':roles['start'][0],'latitude_deg':roles['start'][1],
        'altitude_msl_m':ground+geometry['cg_height_agl_at_reset_m'],'terrain_elevation_msl_m':ground}
    grid=root/'terrain.grid';importer=cfg.path_value('TDDT_TERRAIN_ROOT')/'build/profiles'/cfg.profile/'terrain_import'
    subprocess.run([str(importer),str(dem),'1',str(grid)],check=True,capture_output=True)
    climate=ClimatePrediction.__new__(ClimatePrediction);climate.cfg=cfg;climate.point=(0.,0.,0.,0.)
    climate.binding={'mission_origin':origin,'effective_climate_epoch':epoch,
        'forcing_file':str(forcing),'forcing_file_sha256':file_hash(forcing)}
    climate.calculate();background=climate.value
    entry=next(e for e in load_registry(cfg)['twins'] if e['twin_id']=='DT4')
    params=defaults(entry,'parameter');geod=Geod(ellps='WGS84')
    bearing,_,distance=geod.inv(*roles['start'],*roles['destination'])
    target_ne=[distance*math.cos(math.radians(bearing)),distance*math.sin(math.radians(bearing))]
    heading=math.atan2(background['wind_ned_m_s'][1],background['wind_ned_m_s'][0])
    ca,sa=math.cos(heading),math.sin(heading)
    target=[ca*target_ne[0]+sa*target_ne[1],-sa*target_ne[0]+ca*target_ne[1]]
    wind_speed=math.hypot(*background['wind_ned_m_s'][:2])
    # Grid size and 100-m padding are numerical discretization choices, not
    # calibrated flow parameters. The reduced field is uniform background only.
    params.update(nx=6,ny=6,nz=6,dx=(abs(target[0])+200)/6,dy=(abs(target[1])+200)/6,dz=10.,
        origin_x=min(0.,target[0])-100,origin_y=min(0.,target[1])-100,origin_z=-10.,
        wind_x=wind_speed,initial_wind_x=wind_speed,initial_wind_y=0.,initial_wind_z=0.,
        use_initial_wind_vector=True,rho=background['air_density_kg_m3'],open_x=True,
        frame='FLOW_ALIGNED_XY_UP_m',source='MicroMet cached forcing; reduced uniform background field')
    inputs=defaults(entry,'input');artifact=built_artifacts(cfg)['DT4']
    with PersistentFMU(artifact['path'],parameters=params,initial_inputs=inputs) as host:
        field=host.step(current_time=0.,step_size=.02,inputs=inputs,
            output_names=['u_center','v_center','w_center','div_rms','field_time','field_validated'])
        # Export the existing solver's actual cell values, not a visually
        # fabricated vortex or repetition of one centre value.
        cells=[]
        scalar_ports=['query_theta','query_pressure','query_N2','query_valid','query_input_density','query_input_RH','query_background_pressure','query_input_cov_uu','query_input_cov_vv','query_input_cov_ww','query_input_cov_uv','query_input_cov_uw','query_input_cov_vw']
        scalar_cells={name:[] for name in scalar_ports}
        for k in range(params['nz']):
            for j in range(params['ny']):
                for i in range(params['nx']):
                    host.set_inputs({'query_index_x':i,'query_index_y':j,'query_index_z':k})
                    values=host.read_outputs(['query_u','query_v','query_w']+scalar_ports)
                    cells.append([i,j,k,values['query_u'],values['query_v'],values['query_w']])
                    for name in scalar_ports:scalar_cells[name].append(values[name])
    field_data={'schema':'DEC-prototype-cached-field-v1','source_kind':'MODEL',
        'field':field,'parameters':params,'flow_heading_rad':heading,'cell_velocity_samples':cells,'cell_scalar_samples':scalar_cells,
        'wind_neu_m_s':[ca*field['u_center']-sa*field['v_center'],sa*field['u_center']+ca*field['v_center'],field['w_center']],
        'fmu_sha256':artifact['sha256'],'forcing_sha256':file_hash(forcing),
        'climate_epoch':epoch,'frame':'FLOW_ALIGNED_XY_UP_m','temporal_assumption':'steady horizontal inflow reference; vertical response not represented; no local gust or ground-effect authority',
        'U':None,'Q':None,'V':None,'R':None,'physical_validation':False}
    field_path=root/'ffd_reference.json';field_path.write_text(json.dumps(field_data,indent=2))
    from .ffd_live import prepare_live_assets
    live_spec=prepare_live_assets(cfg,root,dem,origin,target_ne,heading,background)
    live_paths=[p for p in (root/'live').rglob('*') if p.is_file()]
    live_paths += [cfg.path_value('TDDT_FFD_ROOT')/'build/profiles'/cfg.profile/'ffd_live',cfg.path_value('TDDT_FFD_ROOT')/'tools/mission_assets.py']
    dependencies=[{'path':str(p.resolve()),'sha256':file_hash(p)} for p in
        [dem,profile,forcing,grid,field_path,cfg.package_root/'region/region_v1.geojson',*live_paths]]
    manifest={'schema':'DEC-prototype-assets-v1','status':'PASS','run_id':root.name,
        'source_kind':'cached external data and explicitly reduced model products','map_crs':crs,
        'terrain_grid':str(grid),'field_cache':str(field_path),'live_spec':str(live_spec),'dependencies':dependencies,
        'optional_unknown':['battery SoC and 1RC voltage','physical ESC/motor efficiency','TAS calibration','contact damping/friction calibration'],
        'simplifications':['persistent coarse terrain/body FFD; unvalidated mesh FRD registration','terrain datum uncertainty retained',
            'landing: source foot geometry and linear springs, no damping/friction and no plant force',
            'scalar airspeed preserved without claiming IAS/EAS/TAS conversion','pressure health freshness/range only; calibration unknown']}
    path=root/'MANIFEST.json';path.write_text(json.dumps(manifest,indent=2))
    pointer=cfg.runtime_root/'prototype/assets_latest.json';pointer.write_text(json.dumps({'manifest':str(path)},indent=2))
    return {**manifest,'manifest':str(path),'prototype_identity':deployment_identity(cfg)}


class PrototypeTwins:
    """Persistent specialist instances; no alternate scheduler or command owner."""
    def __init__(self,cfg,origin,clock_id,learned_prior=None):
        import yaml
        self.cfg=cfg;self.origin=origin;self.clock_id=clock_id;self.entries={e['twin_id']:e for e in load_registry(cfg)['twins']}
        self.artifacts=built_artifacts(cfg);self.hosts={};self.last={};self.packets={};self.counts={};self.timings={};self.errors={}
        self.consumed={};self.feedback_version=0;self.feedback_consumed=[];self.power_bias_W=0.
        self.profile=yaml.safe_load((cfg.path_value('TDDT_TWINS_ROOT')/'config/phoenix_drone_v3.yaml').read_text())
        self.deployment=deployment_identity(cfg)
        assets=json.loads(Path(self.deployment['assets']).read_text());self.assets=assets
        self.field=json.loads(Path(assets['field_cache']).read_text())
        self.field_sha256=file_hash(assets['field_cache'])
        self.project=Transformer.from_crs('EPSG:4326',assets['map_crs'],always_xy=True)
        self.live_ffd=None
        self.seen_feedback=set();self.previous_energy=None;self.next_feedback=None
        self.coupling_receipts=[]
        region=json.loads((cfg.package_root/'region/region_v1.geojson').read_text());goal=next(f['geometry']['coordinates'] for f in region['features'] if f['properties'].get('feature_role')=='destination')
        az,_,dist=Geod(ellps='WGS84').inv(origin['longitude_deg'],origin['latitude_deg'],*goal[:2]);self.goal_ne=[dist*math.cos(math.radians(az)),dist*math.sin(math.radians(az))];self.energy_budget=None
        self.learned_prior=deepcopy(learned_prior);self.prior_phases=set();self.prior_receipts=[]
        self.online_phase_updates={}

    def _host(self,tid,key=None,parameters=None,inputs=None):
        name=key or tid
        if name not in self.hosts:
            e=self.entries[tid];p=defaults(e,'parameter');p.update(parameters or {})
            self.hosts[name]=PersistentFMU(self.artifacts[tid]['path'],parameters=p,
                initial_inputs=inputs or defaults(e,'input'))
        return self.hosts[name]

    def _step(self,tid,inputs,*,key=None,parameters=None,outputs=None,dt=.1):
        new=(key or tid) not in self.hosts
        host=self._host(tid,key,parameters,inputs);start=time.perf_counter()
        if tid=='DT5' and new:
            values=host.read_outputs(outputs);self.timings.setdefault(tid,[]).append(time.perf_counter()-start);return values
        values=host.step(current_time=host.time,step_size=max(1e-6,dt),inputs=inputs,output_names=outputs)
        elapsed=time.perf_counter()-start;self.timings.setdefault(tid,[]).append(elapsed)
        return values

    def _packet(self,tid,values,now,samples,*,state='Active',source='MODEL',notes=None):
        packet={'twin_id':tid,'model':self.entries[tid]['model'],'status':state,'time_s':now,
            'clock_id':self.clock_id,'outputs':values,'source_kind':source,'sample_ids':samples,
            'model_sha256':self.artifacts[tid]['sha256'],'U':None,'Q':None,'V':None,'R':None,
            'notes':notes,'feedback_version':self.feedback_version}
        if tid=='DT4' and values.get('runtime_production') and self.live_ffd is not None:
            packet['model_sha256']=self.live_ffd.identity['binary_sha256'];packet['model_artifact_kind']='persistent DT4 source solver; same core as built FMU'
            packet['qualified_fmu_sha256']=self.artifacts[tid]['sha256']
        self.packets[tid]=packet;self.counts[tid]=self.counts.get(tid,0)+1
        return packet

    def ingress(self,measurements,observations,now):
        """Specialist observation semantics precede MESA; raw values are preserved."""
        self.errors={}
        out=deepcopy(measurements)
        air=observations.get('VFR_HUD') or observations.get('AIR_MODEL')
        if air:
            sid=air['wire_sha256']
            if self.last.get('DT8')!=sid:
                inp=defaults(self.entries['DT8'],'input');inp.update(sample_id=float(self.counts.get('DT8',0)+1),
                    airspeed_reported_input_m_s=float(air['data']['airspeed']),airspeed_semantic=0.,sensor_quality=0.)
                try:
                    values=self._step('DT8',inp,parameters={'profile':1.},
                        outputs=['airspeed_reported_m_s','tas_est_m_s','tas_available','duplicate','density_source_code'])
                    self._packet('DT8',values,now,[sid],source=air.get('source_kind','SIMULATED'),
                        notes='SCALAR algebraic reported speed; TAS and calibration remain unknown; same raw observation, not independent evidence')
                    self.last['DT8']=sid
                except Exception as exc:self.errors['DT8']=repr(exc)
            packet=self.packets.get('DT8')
            if packet and packet['sample_ids']==[sid]:
                value=packet['outputs'].get('airspeed_reported_m_s')
                if value is not None:
                    out['AIRSPEED']['airspeed_m_s']=value
                    out['AIRSPEED']['source']='AirDataTwin SCALAR reported speed; no calibrated TAS claim'
                    out['AIRSPEED']['dec_source_packet']=digest(packet)
        imu=observations.get('HIGHRES_IMU') or observations.get('PRESSURE_MODEL')
        if imu and self.last.get('DT9')!=imu['wire_sha256']:
            inp=defaults(self.entries['DT9'],'input');source_time=float(imu['plant_time_s'])
            inp.update(measurement=float(imu['data']['abs_pressure'])*100.,source_timestamp=source_time,
                receive_timestamp=now,now=now,sample_id=self.counts.get('DT9',0)+1,regime=0,calibration=0,
                present=True,aligned=True,reference_independent=False,reference_lineage=False,frame_ok=True,saturated=False)
            try:
                values=self._step('DT9',inp,parameters={'lo':0.,'hi':sys.float_info.max,
                    'max_age':.3,'max_receive_age':.3,'calibrated':False},
                    outputs=['freshness_valid','range_valid','health_status','health_reason','age','receive_age','residual','normalized_residual','change_alert','evidence_count'])
                received=imu.get('received_monotonic')
                values.update(measurement_Pa=inp['measurement'],source_timestamp_s=source_time,
                    receive_timestamp_s=now,snapshot_timestamp_s=now,
                    host_processing_latency_s=max(0.,time.monotonic()-received) if received is not None else None,
                    pressure_value_changed=None if 'DT9_value' not in self.last else inp['measurement']!=self.last['DT9_value'],
                    unique_bundle_count=self.counts.get('DT9',0)+1,
                    independent_pressure_sample_count=None,
                    calibration_available=False,independent_reference_available=False,
                    age_scope='source age in the co-timed snapshot; not host latency',
                    validity_scope='finite positive pressure and timestamp contract; physical sensor range uncalibrated')
                self.last['DT9_value']=inp['measurement']
                self._packet('DT9',values,source_time,[imu['wire_sha256']],source=imu.get('source_kind','SIMULATED'),
                    notes='Pa conversion and existing 0.3-s source deadline; positive finite pressure only, no calibrated sensor-health claim')
                self.last['DT9']=imu['wire_sha256']
                out['PRESSURE_HEALTH']={'wire_sha256':imu['wire_sha256'],'freshness_valid':values.get('freshness_valid'),'source':'SensorHealthTwin pressure freshness; same IMU sample'}
                if values.get('freshness_valid')==0:raise ValueError('SensorHealthTwin reports stale pressure source')
            except Exception as exc:self.errors['DT9']=repr(exc)
        return out

    def step(self,nav,wing,climate,observations,phase,transaction_id,wing_fmu=None):
        now=float(nav['time_s']);p=nav['position_ned_m'];self.coupling_receipts=[]
        # A queued qualified correction owns this tick. Defer the phase seed
        # until a tick where its value reaches the predictor.
        if self.next_feedback is None and self.learned_prior and phase not in self.prior_phases and phase in self.learned_prior['phase_power_bias_W']:
            self.power_bias_W=float(self.learned_prior['phase_power_bias_W'][phase]);self.prior_phases.add(phase)
            self.prior_receipts.append({'phase':phase,'consumer_transaction_id':transaction_id,
                'knowledge_hash':self.learned_prior['knowledge_hash'],'power_bias_W':self.power_bias_W,
                'online_knowledge_hash':(self.learned_prior.get('online_knowledge_consumed') or {}).get('knowledge_hash') if phase in self.learned_prior.get('online_phase_power_names',[]) else None})
        if self.next_feedback is not None:
            f=self.next_feedback;self.next_feedback=None
            if f['feedback_id'] not in self.seen_feedback:
                self.seen_feedback.add(f['feedback_id']);self.power_bias_W=f['power_bias_W'];self.feedback_version+=1
                self.feedback_consumed.append({'feedback_id':f['feedback_id'],'consumer_transaction_id':transaction_id,'version':self.feedback_version})
                self.online_phase_updates[phase]={'power_bias_W':self.power_bias_W, 'feedback_id':f['feedback_id'], 'consumer_transaction_id':transaction_id}
        # Electrical accounting uses a single terminal-bus V/I packet. No SoC,
        # initial state, temperature or electrochemical parameters are invented.
        previous_propulsion=deepcopy(self.packets.get('DT6'))
        battery=observations.get('SYS_STATUS') or observations.get('ELECTRICAL_TERMINAL_MODEL')
        if battery and battery['wire_sha256']!=self.last.get('DT5'):
            d=battery['data'];v=d.get('voltage_battery',65535);i=d.get('current_battery',-1)
            if v!=65535 and v>0 and i>=0 and float(battery.get('reception_plant_time_s',now))<=now:
                t=float(battery.get('reception_plant_time_s',now));dt=max(1e-6,t-self.last.get('DT5_time',t))
                inp=defaults(self.entries['DT5'],'input');inp.update(battery_voltage_V=v*.001,battery_current_A=i*.01,
                    current_quality=1.,voltage_quality=1.,temperature_quality=0.)
                try:
                    demand=(previous_propulsion or {}).get('outputs',{}).get('dc_power_pred_W')
                    if demand is not None:
                        inp.update(predicted_dc_power_W=demand,auxiliary_power_W=0.)
                    values=self._step('DT5',inp,dt=dt,
                        outputs=['power_observed_W','energy_delivered_Wh','covered_s','energy_coverage','soc_est','power_pred_W','balance_W'])
                    values.update(terminal_voltage_V=v*.001,terminal_current_A=i*.01)
                    self._packet('DT5',values,t,[battery['wire_sha256']],source=battery.get('source_kind','SIMULATED'),
                        notes=('WingMPET electrical model terminal reference; simulation clock; SoC unqualified' if battery.get('source_kind')=='MODEL' else 'AP_BattMonitor terminal V/I; reception projected onto IMU plant clock; source timestamp unknown; SoC unknown'))
                    if demand is not None:
                        self.coupling_receipts.append({'edge_id':'R13','source':'DT6','target':'DT5','consumed':True,'source_packet':previous_propulsion,'source_packet_hash':digest(previous_propulsion),'source_time_s':previous_propulsion['time_s'],'source_ports':['dc_power_pred_W'],'target_ports':['predicted_dc_power_W'],'units':['W'],'frame':'PROPULSION_DC_BUS','sample_ids':previous_propulsion['sample_ids'],'consumer_transaction_id':transaction_id,'operator':'previous-cycle source-model DC demand into EnergyTwin prediction port; zero auxiliary load is simulator omission, not hardware measurement','shared_lineage':True})
                    self.last.update(DT5=battery['wire_sha256'],DT5_time=t)
                except Exception as exc:self.errors['DT5']=repr(exc)
        # Mechanical rotor response comes from Wing's source motor law, and the
        # supplied Propulsion FMU performs tau*omega for each unequal rotor.
        bus=None;terminal=self.packets.get('DT5')
        if terminal and 0<=now-terminal.get('time_s',-1e9)<=1.:
            try:
                values=terminal['outputs'];inp=defaults(self.entries['DT6'],'input');bus_host=self._host('DT6','DT6_vehicle_bus')
                inp.update(dc_bus_voltage_V=values['terminal_voltage_V'],dc_bus_current_A=values['terminal_current_A'],sensor_valid=1.,source_timestamp_s=bus_host.time,receive_timestamp_s=bus_host.time)
                bus=self._step('DT6',inp,key='DT6_vehicle_bus',outputs=['dc_power_observed_W'])
                self.coupling_receipts.append({'edge_id':'R12','source':'DT5','target':'DT6','source_packet_hash':digest(terminal),'source_time_s':terminal['time_s'],
                    'source_ports':['terminal_voltage_V','terminal_current_A'],'target_ports':['dc_bus_voltage_V','dc_bus_current_A'],
                    'units':['V','A'],'frame':'SCALAR_VEHICLE_TERMINAL_BUS','sample_ids':terminal['sample_ids'],
                    'consumer_transaction_id':transaction_id,'operator':'single vehicle bus FMI evaluation; no per-rotor bus summation',
                    'consumed':bus['dc_power_observed_W'] is not None,'shared_lineage':True})
            except Exception as exc:self.errors['R12']=repr(exc)
        rotor=wing.get('rotor_model_outputs')
        if rotor:
            try:
                power=0.
                for side in ('left','right'):
                    inp=defaults(self.entries['DT6'],'input');host=self._host('DT6','DT6_'+side)
                    inp.update(source_timestamp_s=host.time,receive_timestamp_s=host.time,sensor_valid=1.,
                        shaft_speed_rad_s=rotor['next_omega_'+side],shaft_torque_Nm=abs(rotor['reaction_torque_'+side]))
                    values=self._step('DT6',inp,key='DT6_'+side,outputs=['shaft_power_observed_W','reason_bits'])
                    if values['shaft_power_observed_W'] is None:raise ValueError('Mechanical model product unavailable')
                    power+=values['shaft_power_observed_W']
                self._packet('DT6',{'shaft_power_model_W':power,'efficiency':None,'vehicle_bus_power_W':bus.get('dc_power_observed_W') if bus else None,'auxiliary_power_W':None,'dc_power_pred_W':power/(self.profile['propulsion']['motor_efficiency']*self.profile['propulsion']['inverter_efficiency']),'conversion_scope':'source-profile estimated constant motor/ESC efficiency; uncalibrated'},now,[transaction_id+':Wing-op28'],
                    notes='Wing model rotor response, not independent torque/RPM observations; uncalibrated motor/ESC efficiency excluded')
            except Exception as exc:self.errors['DT6']=repr(exc)
        if now-self.last.get('DT7_time',-1e9)>=.5:
            try:
                bearing=math.degrees(math.atan2(p[1],p[0]));lon,lat,_=Geod(ellps='WGS84').fwd(
                    self.origin['longitude_deg'],self.origin['latitude_deg'],bearing,math.hypot(*p[:2]))
                e,n=self.project.transform(lon,lat);inp=defaults(self.entries['DT7'],'input')
                inp.update(query_E_m=e,query_N_m=n,query_height_MSL_m=self.origin['altitude_msl_m']-p[2],
                    query_height_variance=None,cross_covariance=None,common_datum=False)
                values=self._step('DT7',inp,parameters={'profile':3,'grid_path':self.assets['terrain_grid']},
                    outputs=['terrain_height_m','slope_rad','normal_E','normal_N','normal_U','coverage_flag','height_available','status'])
                self._packet('DT7',values,now,[self.assets['terrain_grid']],notes='DEM geometry query at estimated position; no navigation anchor and no certified contact datum')
                self.last['DT7_time']=now
            except Exception as exc:self.errors['DT7']=repr(exc)
        field=self.field['field'];params=self.field['parameters']
        angle=self.field['flow_heading_rad'];ca,sa=math.cos(angle),math.sin(angle)
        query=[ca*p[0]+sa*p[1],-sa*p[0]+ca*p[1],-p[2]]
        inside=all(params['origin_'+axis]<=v<=params['origin_'+axis]+params[delta]*params[count]
            for axis,v,delta,count in [('x',query[0],'dx','nx'),('y',query[1],'dy','ny'),('z',query[2],'dz','nz')])
        geometry=self.packets.get('DT7') or {};g=geometry.get('outputs') or {}
        geometry_available=bool(g and 0<=now-geometry.get('time_s',-1e9)<=1.)
        valid_geometry=bool(g.get('coverage_flag') and g.get('height_available') and 0<=now-geometry.get('time_s',-1e9)<=1.)
        inside=bool(inside and valid_geometry)
        self.coupling_receipts.append({'edge_id':'R02','source':'DT7','target':'DT4','source_packet_hash':digest(geometry),
            'source_time_s':geometry.get('time_s'),'source_ports':['coverage_flag','height_available'],
            'target_ports':['query_covered'],'consumer_transaction_id':transaction_id,'sample_ids':geometry.get('sample_ids',[]),
            'units':['1'],'frame':'MAP_QUERY_COVERAGE','operator':'Terrain source DEM binds the persistent PDE solid mask; current TerrainTwin coverage gates queries; roughness uncalibrated',
            'consumed':geometry_available,'shared_lineage':True})
        wing['terrain_context']={'source_packet_hash':digest(geometry),'time_s':geometry.get('time_s'),'coverage':g.get('coverage_flag'),
            'terrain_height_m':g.get('terrain_height_m'),'slope_rad':g.get('slope_rad'),'common_vertical_datum':False,
            'use':'reference geometry context only; clearance/contact constraint remains unqualified'}
        self.coupling_receipts.append({'edge_id':'R34','source':'DT7','target':'DT2','source_packet_hash':digest(geometry),
            'source_time_s':geometry.get('time_s'),'source_ports':['terrain_height_m','slope_rad','coverage_flag'],
            'target_ports':['terrain_context'],'consumer_transaction_id':transaction_id,'sample_ids':geometry.get('sample_ids',[]),
            'units':['m','rad','1'],'frame':'MAP_GRID_DATUM_UNQUALIFIED','operator':'attach reference geometry context; no terrain force or navigation correction',
            'consumed':valid_geometry,'shared_lineage':True})
        cell=[min(params['n'+axis]-1,max(0,int(math.floor((value-params['origin_'+axis])/params['d'+axis])))) for axis,value in zip('xyz',query)]
        samples=self.field.get('cell_velocity_samples')
        selected=samples[(cell[2]*params['ny']+cell[1])*params['nx']+cell[0]][3:] if samples else None
        wind=[ca*selected[0]-sa*selected[1],sa*selected[0]+ca*selected[1],selected[2]] if selected is not None else self.field['wind_neu_m_s']
        if climate.get('wind_ned_m_s') is not None and climate.get('pressure_Pa') and climate.get('air_density_kg_m3') and self.assets.get('live_spec'):
            from .ffd_live import LiveFFD
            if self.live_ffd is None:
                self.live_ffd=LiveFFD(self.cfg,self.assets['live_spec'],self.clock_id,bool(nav.get('model_alignment',{}).get('simulation_only')))
                self.live_ffd.origin_altitude=self.origin['altitude_msl_m']
            tick=time.perf_counter();values=self.live_ffd.sample(nav,climate,digest(geometry),phase,transaction_id)
            self.timings.setdefault('DT4',[]).append(time.perf_counter()-tick)
            values['terrain_query_coverage_valid']=valid_geometry;values['query_covered']=bool(values.get('query_covered') and valid_geometry)
            job=values.pop('boundary_job',None)
            source_time=values.get('source_timestamp_s')
            self._packet('DT4',values,now if source_time is None else source_time,
                [climate.get('forcing_sha256'),values.get('field_sha256')],state=('Active' if values.get('new_field_snapshot') else 'Cached') if values.get('query_covered') else 'Conditional',
                notes='Persistent source PDE fields; original source timestamp retained; MicroMet-correlated model, no independent wind observation or plant force')
            source_climate=job['climate'] if job else climate
            self.coupling_receipts.append({'edge_id':'R03','source':'DT3','target':'DT4','source_packet_hash':digest(source_climate),'source_time_s':source_climate.get('time_s'),'source_ports':['wind_ned_m_s','pressure_Pa','air_density_kg_m3'],'target_ports':['boundary_wind','dry_theta_boundary'],'consumer_transaction_id':transaction_id,'sample_ids':[climate.get('forcing_sha256')],'units':['m/s','Pa','kg/m3'],'frame':'NED to fixed flow-aligned grid','operator':'Persistent 1-Hz boundary jobs with causal source samples; no retimed field output','consumed':bool(job),'shared_lineage':True})
            if values.get('query_covered') and wing_fmu is not None and wing.get('physical_model_inputs'):
                model_inputs=deepcopy(wing['physical_model_inputs']);w=values['wind_neu_m_s'];model_inputs.update(wind_n=w[0],wind_e=w[1],wind_d=-w[2])
                response=wing_fmu.evaluate_operation(27,inputs=model_inputs,communication_step=.01)
                wing['ffd_model_evaluation']={'operation':27,'inputs':model_inputs,'outputs':response,'source_packet_hash':digest(self.packets['DT4']),'field_sha256':values['field_sha256'],'source_time_s':source_time,'role':'aerodynamic model assessment; total local wind replaces background, no additional plant force','uncertainty':None,'physical_validation':False}
                self.coupling_receipts.append({'edge_id':'R07','source':'DT4','target':'DT2','source_packet_hash':digest(self.packets['DT4']),'source_time_s':source_time,'source_ports':['wind_neu_m_s'],'target_ports':['wind_n','wind_e','wind_d'],'units':['m/s'],'frame':'NEU to NED','operator':'Actual WingMPET FMI operation 27 with local FFD wind replacing background for aerodynamic assessment; no plant force summation','consumed':True,'consumer_transaction_id':transaction_id,'sample_ids':self.packets['DT4']['sample_ids'],'shared_lineage':True})
        else:
            self._packet('DT4',{'wind_neu_m_s':wind,
                'div_rms':field['div_rms'],'field_ref':self.assets['field_cache'],'field_sha256':self.field_sha256,
                'query_cell_ijk':cell,'query_flow_aligned_m':query,'query_method':'finite-volume containing-cell average',
                'field_resolution': [params['nx'],params['ny'],params['nz']],
                'field_physics_scope':'steady background-only volume; no body mask or DEM boundary in decision field',
                'query_covered':inside},now,
                [self.field['forcing_sha256']],state='Cached' if inside else 'Conditional',
                notes='Offline FFD steady reference; correlated with MicroMet, never an independent wind observation or ground-effect model')
        near_ground=phase in ('vertical_landing','landing_flare','contact_settle') or -p[2]<1.5
        if near_ground:
            try:
                inp=defaults(self.entries['DT10'],'input');enu=Rotation.from_matrix([[0,1,0],[1,0,0],[0,0,-1]])
                r=enu*Rotation.from_quat([*nav['q_wxyz'][1:],nav['q_wxyz'][0]])
                q=r.as_quat();w=enu.apply(Rotation.from_quat([*nav['q_wxyz'][1:],nav['q_wxyz'][0]]).apply(nav['body_rates_rad_s']))
                inp.update(px=p[1],py=p[0],pz=-p[2],vx=nav['velocity_ned_m_s'][1],vy=nav['velocity_ned_m_s'][0],vz=-nav['velocity_ned_m_s'][2],
                    wx=float(w[0]),wy=float(w[1]),wz=float(w[2]),qw=float(q[3]),qx=float(q[0]),qy=float(q[1]),qz=float(q[2]),
                    sx=0.,sy=0.,sz=-self.origin.get('cg_height_agl_m',self.profile['ground_geometry']['cg_height_agl_at_reset_m']),
                    nx=0.,ny=0.,nz=1.,surface_valid=1.,support_count=4.)
                for index,foot in enumerate(self.profile['ground_geometry']['contacts']):
                    prefix='' if index==0 else 'p'+str(index+1)+'_'
                    for key,value in zip(('rx','ry','rz'),foot['body_frd_m']):inp[prefix+key]=float(value)
                    inp.update({prefix+'k':foot['spring_coeff_lbs_per_ft']*4.4482216152605/.3048,
                        prefix+'alpha':1.,prefix+'beta':0.,prefix+'mu':0.,prefix+'epsilon':1.})
                names=['gap','normal_force','elastic_energy','total_force_z','total_force_x','total_force_y','total_torque_x','total_torque_y','total_torque_z']
                names += [f'p{i}_{field}' for i in (2,3,4) for field in ('gap','normal_force','elastic_energy')]
                values=self._step('DT10',inp,outputs=names)
                gaps=[values['gap']]+[values[f'p{i}_gap'] for i in (2,3,4)]
                values.update(minimum_foot_gap_m=min(gaps) if all(v is not None for v in gaps) else None,
                    sampled_support_count=sum(values[key]>0 for key in ('normal_force','p2_normal_force','p3_normal_force','p4_normal_force') if values.get(key) is not None),
                    body_nose_up_inclination_deg=math.degrees(math.asin(float(np.clip(-Rotation.from_quat([*nav['q_wxyz'][1:],nav['q_wxyz'][0]]).apply([1.,0.,0.])[2],-1,1)))),
                    surface_scope='launch support-plane hypothesis; DEM micro-surface unqualified',
                    damping_scope='linear spring subset; source damping is not substituted for uncalibrated Hunt-Crossley beta')
                self._packet('DT10',values,now,[transaction_id+':MESA',self.profile['ground_geometry']['revision']],
                    state='Conditional',notes='Source Phoenix feet; launch-relative level support-plane hypothesis; linear spring only; no plant forces, no contact authority')
            except Exception as exc:self.errors['DT10']=repr(exc)
        else:self.packets['DT10']={'twin_id':'DT10','status':'Inactive','reason':'airborne contact model not required'}
        for tid in ('DT4','DT5','DT6','DT7','DT8','DT9','DT10'):
            if tid not in self.packets:self.packets[tid]={'twin_id':tid,'status':'Unavailable','reason':self.errors.get(tid,'no current source observation')}
        if self.packets.get('DT5',{}).get('outputs'):
            from .energy_policy import mission_budget
            self.energy_budget=mission_budget(self.profile,self.packets['DT5'],nav,phase,self.goal_ne,float(self.cfg.get('tdoc.realtime.route_speed_m_s',6.)),self.learned_prior)

        body={'schema':'DEC-prototype-snapshot-v1','transaction_id':transaction_id,'time_s':now,'phase':phase,
            'energy_mission':deepcopy(self.energy_budget),
            'coupling_receipts':deepcopy(self.coupling_receipts),
            'twins':{tid:{**deepcopy(packet),'status':'Cached' if packet.get('status')=='Active' and packet.get('time_s',now)<now and not packet.get('outputs',{}).get('runtime_production') else packet.get('status')} for tid,packet in self.packets.items()},'errors':dict(self.errors),'feedback_version':self.feedback_version,'power_bias_W':self.power_bias_W,
            'source_lineage_policy':'shared MESA/MicroMet inputs remain correlated','command_owner':'existing Layer5/Layer6 only'}
        body['snapshot_hash']=digest(body);return body

    def close(self):
        if self.live_ffd is not None:self.live_ffd.close()
        for host in self.hosts.values():host.close()
        self.hosts.clear()

    def summary(self):
        return {'offline_knowledge_consumed':{'knowledge_hash':self.learned_prior.get('knowledge_hash'),'source_run_id':self.learned_prior.get('source_run_id'),'setd_package_id':self.learned_prior.get('setd_package_id'),'phase_receipts':self.prior_receipts} if self.learned_prior else None,
            'online_knowledge_consumed':(self.learned_prior or {}).get('online_knowledge_consumed'),
            'online_phase_updates':self.online_phase_updates,
            'produced_packets':self.counts,'consumed_relations':self.consumed,
            'specialist_feedback_consumed':self.feedback_consumed,'feedback_version':self.feedback_version,
            'FMI_timing_s':{tid:{'samples':len(a),'p50':float(np.percentile(a,50)),
                'p95':float(np.percentile(a,95)),'p99':float(np.percentile(a,99))} for tid,a in self.timings.items()}}
