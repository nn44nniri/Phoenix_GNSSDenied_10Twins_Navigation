"""Recorded-data visual analyses. No estimator, controller or physical calibration."""
from pathlib import Path
from collections import Counter,defaultdict
import csv,html,json,math
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from scipy.spatial.transform import Rotation
from .provenance import write_json

PAGES={'MISSION_OBJECTIVES_SUMMARY.html':'Mission objectives at a glance',
 'ENERGY_MANEUVER_WIND_REPORT.html':'Energy, manoeuvres, motors, servos and wind',
 'FFD_FLOW_3D_REPORT.html':'FFD volume, body-relative inflow and decision evidence'}
PHASES={'vertical_takeoff':'Vertical takeoff','cruise_vtol':'VTOL translation','vertical_landing':'Vertical descent','landing_flare':'Landing flare','contact_settle':'Contact settling'}
COLORS={'vertical_takeoff':'#40d8f1','cruise_vtol':'#72df8c','vertical_landing':'#e5c75f','landing_flare':'#ff905b','contact_settle':'#e38dff'}

def figure(title,unit=''):
    f=go.Figure();f.update_layout(title=title,template='plotly_dark',height=470,xaxis_title='Mission time [s]',yaxis_title=unit);return f

def bands(fig,frame):
    phases=frame.phase.tolist();times=frame.time_s.tolist();a=0
    for b in range(1,len(phases)+1):
        if b<len(phases) and phases[b]==phases[a]:continue
        fig.add_vrect(x0=times[a],x1=times[b-1],fillcolor=COLORS.get(phases[a],'#777'),opacity=.12,line_width=0)
        a=b

def phase_timeline(frame):
    f=figure('Recorded phases: each contiguous interval is shown separately','Phase');a=0
    phases=frame.phase.tolist();times=frame.time_s.tolist()
    for b in range(1,len(phases)+1):
        if b<len(phases) and phases[b]==phases[a]:continue
        duration=times[b-1]-times[a]
        f.add_trace(go.Bar(x=[max(duration,1e-9)],y=[PHASES.get(phases[a],phases[a])],base=[times[a]],orientation='h',marker_color=COLORS.get(phases[a]),name=PHASES.get(phases[a],phases[a]),text=[f'{times[a]:.2f}–{times[b-1]:.2f} s; {b-a} samples'],textposition='auto',hovertemplate='%{text}<extra>%{fullData.name}</extra>'))
        a=b
    f.update_layout(barmode='overlay',height=440,showlegend=False);return f

def categorical(frame,fields,title,labels=None):
    labels=labels or {};z=[];texts=[]
    for key in fields:
        values=frame[key].tolist() if key in frame else [None]*len(frame)
        mapping=labels.get(key,{})
        z.append([None if v is None or (isinstance(v,float) and not math.isfinite(v)) else (mapping.get(v,v) if isinstance(mapping.get(v,v),(int,float)) else 0) for v in values])
        texts.append([str(v) if v is not None else 'UNKNOWN' for v in values])
    f=figure(title);f.add_trace(go.Heatmap(x=frame.time_s.tolist(),y=fields,z=z,text=texts,hovertemplate='t=%{x:.3f}s<br>%{y}: %{text}<extra></extra>',colorscale=[[0,'#586782'],[.5,'#f0bc60'],[1,'#66cf9d']],zmin=-1,zmax=1,colorbar={'title':'-1 unknown / 0 false / 1 true'}));return f

def lineage(out,rows,frame,summary,page):
    source_sets=defaultdict(set);links=Counter();cumulative=[];seen=set();transfers=Counter();bindings=Counter();direct=Counter()
    for r,t in zip(rows,frame.time_s):
        special=r['L3'].get('specialists') or {};twins=special.get('twins') or {}
        from .twin_schema import packets,ALIASES
        twins={next((k for k,v in ALIASES.items() if v==name),name):p for name,p in packets(r['L3']).items()}
        for tid,p in twins.items():
            source_sets.setdefault(tid,set())
            identifiers=p.get('sample_ids') or [p[k] for k in ('source_wire_sha256','forcing_sha256','climate_input_forcing_sha256') if p.get(k)]
            for sid in identifiers:
                source_sets[tid].add(sid);seen.add(sid)
        receipts={v['edge_id']:v for v in special.get('coupling_receipts',[]) if v.get('consumed')}
        for edge in r['L3'].get('prototype_relations',[]):
            if edge.get('consumed') and edge['edge_id'] not in receipts:receipts[edge['edge_id']]=edge
        for receipt in receipts.values():
            src=receipt['source']+' produced';dst=receipt['target']+' consumed';edge=receipt['edge_id'];links[(src,edge)]+=1;links[(edge,dst)]+=1;transfers[edge]+=1
            bindings['typed_adapter_receipt' if receipt.get('source_packet_hash') else 'snapshot_bound_operator']+=1
            direct[(receipt['source'],receipt['target'])]+=1
        for tid in r['L4'].get('dec_assessment',{}).get('consumed_twins',[]):links[(tid,'L4 assessment')]+=1;links[('L4 assessment','L5 bound packet contributions')]+=1
        cumulative.append(len(seen))
    labels=sorted({n for p in links for n in p});idx={name:i for i,name in enumerate(labels)}
    sankey=go.Figure(go.Sankey(node={'label':labels,'pad':18,'thickness':16},link={'source':[idx[a] for a,b in links],'target':[idx[b] for a,b in links],'value':list(links.values())}));sankey.update_layout(title='Recorded producer → relation → consumer receipts (counts, not independent evidence)',template='plotly_dark',height=680)
    ids=sorted(source_sets,key=lambda name:int(name[2:]) if name.startswith('DT') else 999);overlap=[[len(source_sets[a]&source_sets[b])/len(source_sets[a]|source_sets[b]) if source_sets[a] and source_sets[b] else None for b in ids] for a in ids]
    heat=go.Figure(go.Heatmap(z=overlap,x=ids,y=ids,zmin=0,zmax=1,colorbar={'title':'Shared-ID Jaccard overlap'}));heat.update_layout(title='Shared sample identifiers: provenance dependence, not a statistical correlation estimate',template='plotly_dark',height=600)
    dependencies=go.Figure(go.Heatmap(x=ids,y=ids,z=[[direct[(a,b)] for b in ids] for a in ids],colorbar={'title':'Consumed cycles'},hovertemplate='Producer=%{y}<br>Consumer=%{x}<br>Consumed cycles=%{z}<extra></extra>'));dependencies.update_layout(template='plotly_dark',height=600,title='Recorded direct dependencies: derived state is not independent evidence',xaxis_title='Consumer',yaxis_title='Producer')
    trend=figure('Cumulative distinct source identifiers (dataset references remain shared)','Unique identifiers');trend.add_trace(go.Scatter(x=frame.time_s.tolist(),y=cumulative,name='Distinct recorded identifiers'))
    write_json(out/'EVIDENCE_LINEAGE_VISUALS.json',{'receipt_counts':dict(transfers),'binding_kinds':dict(bindings),'direct_dependencies':[{'producer':a,'consumer':b,'cycles':n} for (a,b),n in direct.items()],'identifier_counts':{k:len(v) for k,v in source_sets.items()},'overlap':overlap,'ids':ids,'statistical_cross_covariance':None,'independence_assumed':False})
    page(out/'EVIDENCE_LINEAGE_REPORT.html','Evidence lineage, consumption and dependence',[sankey,dependencies,heat,trend],summary,'<p>Counts represent recorded consumption, including typed adapter receipts and operators bound by the full snapshot/transaction. They are counted once per relation per cycle. A reused observation, derived MESA pose or forcing file never becomes an independent measurement. Direct dependencies expose model ancestry even when derived packets have different identifiers. Jaccard overlap measures shared explicit identifiers only; blank means no identifiers were recorded, and zero does not establish independence. Numerical covariance and confidence gain remain unknown.</p><a href="EVIDENCE_LINEAGE_VISUALS.json">Binding kinds, dependencies and counts</a> · <a href="RELATION_CONSUMER_RECEIPTS.jsonl">Original typed receipts</a>')

def health(out,rows,frame,summary,page,result=None):
    data=[]
    for r,t in zip(rows,frame.time_s):
        p=(r['L3'].get('specialists') or {}).get('twins',{}).get('DT9',{});v=p.get('outputs') or {};n=r['L2']['navigation'];bar=n.get('sensor_updates',{}).get('barometer',{})
        data.append({'time_s':t,**v,'MESA_barometer_residual_m':bar.get('residual'),'MESA_barometer_NIS':bar.get('nis'),'MESA_barometer_accepted':bar.get('accepted'),'packet_age_s':r['L3']['time_s']-p['time_s'] if p.get('time_s') is not None else None})
    d=pd.DataFrame(data);d.to_csv(out/'SENSOR_HEALTH_DETAIL.csv',index=False)
    f=figure('Pressure samples presented to the Health FMU','Pa')
    if 'measurement_Pa' in d:f.add_trace(go.Scatter(x=d.time_s.tolist(),y=d.measurement_Pa.tolist(),name='Recorded pressure (Pa)'))
    latency=figure('Different clock domains are kept separate','s')
    for name in ('age','receive_age','host_processing_latency_s','packet_age_s'):
        if name in d:latency.add_trace(go.Scatter(x=d.time_s.tolist(),y=d[name].tolist(),name=name,connectgaps=False))
    flags=categorical(d,['range_valid','freshness_valid','pressure_value_changed'],'Contract checks and value changes; constant pass is not a fault detector')
    health_states=go.Figure(go.Heatmap(x=d.time_s.tolist(),y=['Health state'],z=[[{'unknown':0,'nominal_evidence':1,'suspect':2,'invalid':3}.get(str(v)) for v in d.health_status]],text=[[str(v) for v in d.health_status]],zmin=0,zmax=3,colorscale=[[0,'#65718a'],[.25,'#79cf9f'],[.6,'#e8be6c'],[1,'#df736b']],colorbar={'tickvals':[0,1,2,3],'ticktext':['UNKNOWN','NOMINAL EVIDENCE','SUSPECT','INVALID']},hovertemplate='t=%{x:.2f}s<br>%{text}<extra></extra>'))
    health_states.update_layout(template='plotly_dark',height=330,title='Categorical health applicability; codes are not numerical confidence',xaxis_title='Mission time [s]')
    counts=Counter(str(v.get('health_reason','not recorded')) for v in data)
    reasons=go.Figure(go.Bar(x=list(counts),y=list(counts.values()),name='Recorded reason counts'));reasons.update_layout(title='Health applicability: why status is UNKNOWN, SUSPECT or INVALID',template='plotly_dark',yaxis_title='Cycles')
    diag=make_subplots(rows=2,cols=1,shared_xaxes=True,subplot_titles=('MESA barometer residual [m]','MESA normalised innovation squared [1]'))
    for name in ('MESA_barometer_residual_m','MESA_barometer_NIS'):
        diag.add_trace(go.Scatter(x=d.time_s.tolist(),y=d[name].tolist(),name=name,connectgaps=False),row=1 if name.endswith('_m') else 2,col=1)
    diag.update_layout(template='plotly_dark',height=650,title='Correlated estimator diagnostics; not an independent sensor-health reference');diag.update_yaxes(title_text='m',row=1,col=1);diag.update_yaxes(title_text='1',row=2,col=1);diag.update_xaxes(title_text='Mission time [s]',row=2,col=1)
    figures=[f,latency,flags,health_states,reasons,diag];calibration=(result or {}).get('calibration')
    if calibration:
        write_json(out/'NAVIGATION_CALIBRATION.json',calibration)
        bias=go.Figure(go.Bar(x=['Body X','Body Y','Body Z'],y=calibration.get('gyro_measured_mean_rad_s',calibration['gyro_bias_rad_s']),error_y={'type':'data','array':calibration.get('gyro_batch_mean_standard_error_rad_s'),'visible':calibration.get('gyro_batch_mean_standard_error_rad_s') is not None},name='Measured residual gyro mean'))
        bias.add_trace(go.Bar(x=['Body X','Body Y','Body Z'],y=calibration['gyro_bias_rad_s'],name='Applied additional residual compensation'))
        bias.update_layout(template='plotly_dark',title='Initialization: measured gyro residual ± batch standard error, and applied compensation',barmode='group',yaxis_title='rad/s',height=460);figures.append(bias)
    page(out/'DT9_SENSOR_HEALTH_REPORT.html','DT9 Sensor-health evidence',figures,summary,'<p>Zero source age means a co-timed snapshot; it is not zero transport latency. Freshness/range pass flags may legitimately stay constant. UNKNOWN health is categorical, not zero confidence. Pressure-health calibration, independent reference, covariance, and independent pressure sample rate are unavailable. The estimator has consumed the same pressure observation, so its innovation cannot be reused as independent CUSUM evidence.</p><p>The separate navigation-initialization chart, when present, describes a measured DISARMED gyro window. Its error bars are empirical sampling standard errors, not calibrated sensor-health confidence or an independent position anchor.</p><a href="SENSOR_HEALTH_DETAIL.csv">Detailed evidence</a>'+(' · <a href="NAVIGATION_CALIBRATION.json">Measured initialization window and assumptions</a>' if calibration else ''))

def energy_frame(rows,frame,out):
    extra=[]
    for r,t in zip(rows,frame.time_s):
        n=r['L2']['navigation'];w=r['L2']['climate']['wind_ned_m_s'];v=n['velocity_ned_m_s'];rot=r['L2']['wing'].get('rotor_model_outputs') or {};cmd=r['L5'].get('u_cmd') or [None]*4
        s=r['L3'].get('specialists') or {};p=(s.get('twins',{}).get('DT5',{}).get('outputs') or {});q=Rotation.from_quat([*n['q_wxyz'][1:],n['q_wxyz'][0]]);relative=q.inv().apply(np.array(w)-np.array(v));speed=math.hypot(*v[:2]);along=float(np.dot(w[:2],v[:2])/speed) if speed>1e-6 else None
        row={'time_s':t,'phase':r['phase'],'power_W':p.get('power_observed_W'),'energy_Wh':p.get('energy_delivered_Wh'),'ground_speed_m_s':speed,
            'heading_rad':math.atan2(v[1],v[0]) if speed>1e-6 else None,'command_roll':cmd[0],'command_pitch':cmd[1],'command_throttle':cmd[2],'command_yaw':cmd[3],
            'left_rotor_model_rpm':rot.get('next_omega_left')*60/(2*math.pi) if rot.get('next_omega_left') is not None else None,'right_rotor_model_rpm':rot.get('next_omega_right')*60/(2*math.pi) if rot.get('next_omega_right') is not None else None,
            'wind_N_m_s':w[0],'wind_E_m_s':w[1],'wind_D_m_s':w[2],'wind_along_track_m_s':along,'wind_cross_track_m_s':math.sqrt(max(0.,np.dot(w[:2],w[:2])-along**2)) if along is not None else None,
            'relative_inflow_body_X_m_s':relative[0],'relative_inflow_body_Y_m_s':relative[1],'relative_inflow_body_Z_m_s':relative[2],
            'body_rate_norm_rad_s':float(np.linalg.norm(n['body_rates_rad_s'])),'obstacle_avoidance_event':None,'servo_electrical_power_W':None}
        extra.append(row)
    d=pd.DataFrame(extra);dt=d.time_s.diff();hd=d.heading_rad.to_numpy(dtype=float);unwrapped=np.full(len(hd),np.nan);valid=np.isfinite(hd);unwrapped[valid]=np.unwrap(hd[valid]);d['course_rate_rad_s']=pd.Series(unwrapped).diff()/dt
    d['energy_increment_Wh']=d.energy_Wh.diff();d['distance_increment_m']=d.ground_speed_m_s*dt;d['Wh_per_m']=d.energy_increment_Wh/d.distance_increment_m.where(d.distance_increment_m>1e-6)
    d['Wh_per_turn_rad']=d.energy_increment_Wh/(d.course_rate_rad_s.abs()*dt).where(d.course_rate_rad_s.abs()*dt>1e-6)
    timeline=out/'MISSION_TIMELINE.csv'
    if timeline.is_file():
        native=pd.read_csv(timeline)
        for key in native:
            if ('servo' in key.lower() and ('raw' in key.lower() or 'pwm' in key.lower())) and len(native)==len(d):d[key]=native[key].values
    d.replace([np.inf,-np.inf],np.nan,inplace=True);d.to_csv(out/'ENERGY_MANEUVER_WIND.csv',index=False);return d

def maneuvers(out,rows,frame,summary,page):
    d=energy_frame(rows,frame,out);f=make_subplots(rows=5,cols=1,shared_xaxes=True,vertical_spacing=.04,specs=[[{'secondary_y':True}]]*5,subplot_titles=('Terminal power [W]','Ground speed [m/s] and turn rate [rad/s]','Model rotor RPM and pilot throttle [0..1]','Recorded servo PWM [us]; unavailable Offline','Along-track assistance and crosswind [m/s]'))
    groups=[('power_W',),('ground_speed_m_s','course_rate_rad_s'),('left_rotor_model_rpm','right_rotor_model_rpm','command_throttle'),tuple(k for k in d if 'servo' in k),('wind_along_track_m_s','wind_cross_track_m_s')]
    for i,fields in enumerate(groups,1):
        for key in fields:f.add_trace(go.Scatter(x=d.time_s.tolist(),y=d[key].tolist(),name=key,connectgaps=False),row=i,col=1,secondary_y=key in ('course_rate_rad_s','command_throttle'))
    for i,unit in enumerate(('W','m/s','RPM','us','m/s'),1):f.update_yaxes(title_text=unit,row=i,col=1,secondary_y=False)
    f.update_yaxes(title_text='rad/s',row=2,col=1,secondary_y=True);f.update_yaxes(title_text='Throttle [0..1]',row=3,col=1,secondary_y=True)
    f.update_layout(height=1350,template='plotly_dark',title='Energy demand and recorded manoeuvre / environmental context');f.update_xaxes(title_text='Mission time [s]',row=5,col=1)
    scatter=go.Figure()
    for phase in dict.fromkeys(d.phase):
        a=d[d.phase==phase];scatter.add_trace(go.Scatter(x=a.ground_speed_m_s.tolist(),y=a.power_W.tolist(),mode='markers',name=PHASES.get(phase,phase),marker={'size':5,'color':COLORS.get(phase)},customdata=a[['time_s','course_rate_rad_s','wind_along_track_m_s']].values.tolist(),hovertemplate='speed=%{x:.2f}m/s<br>P=%{y:.2f}W<br>t=%{customdata[0]:.2f}s<br>turn=%{customdata[1]:.3f}rad/s<br>tailwind=%{customdata[2]:.2f}m/s<extra>%{fullData.name}</extra>'))
    scatter.update_layout(title='Observed association by phase: not a causal energy saving experiment',template='plotly_dark',xaxis_title='Ground speed [m/s]',yaxis_title='Terminal power [W]')
    ratios=figure('Incremental energy per travelled metre; stationary samples remain undefined','Wh/m');ratios.add_trace(go.Scatter(x=d.time_s.tolist(),y=d.Wh_per_m.tolist(),name='Wh per metre',connectgaps=False));bands(ratios,frame)
    phase=[]
    for name,a in d.groupby('phase',sort=False):phase.append({'phase':name,'duration_s':float(a.time_s.iloc[-1]-a.time_s.iloc[0]),'energy_increment_Wh':float(a.energy_increment_Wh.sum(min_count=1)),'distance_m':float(a.distance_increment_m.sum()),'absolute_course_change_rad':float((a.course_rate_rad_s.abs()*a.time_s.diff()).sum()),'mean_tailwind_m_s':None if a.wind_along_track_m_s.isna().all() else float(a.wind_along_track_m_s.mean())})
    write_json(out/'ENERGY_MANEUVER_PHASES.json',{'phases':phase,'rotor_RPM_source':'WingMPET model, not an independent tachometer','wind_source':'MicroMet / FFD model; positive along-track component assists ground-track motion','causal_energy_change':None,'servo_electrical_energy_Wh':None,'accounting_scope':'source propulsion electrical bus; auxiliary and servo electrical loads unavailable','obstacle_avoidance_energy':None,'obstacle_scope':'No obstacle-triggered avoidance event is recorded by this control profile; terrain context is not proof of obstacle avoidance'})
    page(out/'ENERGY_MANEUVER_WIND_REPORT.html',PAGES['ENERGY_MANEUVER_WIND_REPORT.html'],[f,scatter,ratios],summary,'<p>Power, RPM, throttle, measured servo PWM and wind retain their distinct units. RPM is a model product; servo PWM is a recorded actuator output when available. Pilot throttle is a QHOVER climb input, not direct motor throttle. The simulated bus accounts for propulsion; servo and auxiliary electrical draw are unavailable. PWM is not converted into invented servo energy. Wind assistance is a signed projection, not a counterfactual efficiency claim. Wh/m and Wh/rad are undefined during zero travel or zero course change. Obstacle-triggered manoeuvres are not implemented in this profile and are not fabricated.</p><a href="ENERGY_MANEUVER_WIND.csv">Full combined history</a> · <a href="ENERGY_MANEUVER_PHASES.json">Phase aggregates and limitations</a>')
    return d

def objectives(out,rows,frame,summary,page,d):
    budget=rows[-1]['L3'].get('specialists',{}).get('energy_mission') or {};offline=frame.attrs['offline'];q=summary['qualification'];error=None if offline else float(frame.horizontal_navigation_error_m.iloc[-1]);distance=float(frame.goal_distance_m.iloc[-1]);duration=float(frame.time_s.iloc[-1]);energy=budget.get('delivered_Wh');remaining=budget.get('remaining_budget_Wh');timing=np.array([r.get('cycle_wall_s',np.nan) for r in rows],float)
    metrics={'duration_s':duration,'terminal_energy_Wh':energy,'remaining_usable_budget_Wh':remaining,'final_destination_distance_m':distance,'final_navigation_error_m':error,'peak_sampled_descent_speed_m_s':float(frame[frame.phase.isin(['vertical_landing','landing_flare','contact_settle'])].descent_speed_m_s.max()),'cycle_p95_ms':float(np.nanpercentile(timing,95)*1000) if np.isfinite(timing).any() else None,'mission_qualification':q['status'],'model_or_navigation_scope':'independent model scenario; estimator accuracy unavailable' if offline else 'independent SIM_STATE evaluation; never navigation input','improvement_vs_baseline':None}
    write_json(out/'MISSION_OBJECTIVES_SUMMARY.json',metrics)
    titles=['Duration [s]','Terminal energy [Wh]','Remaining budget [Wh]','Final goal distance [m]','Navigation error [m]','Cycle P95 [ms]'];values=[duration,energy,remaining,distance,error,metrics['cycle_p95_ms']];f=make_subplots(rows=2,cols=3,specs=[[{'type':'indicator'}]*3]*2)
    for i,(title,value) in enumerate(zip(titles,values)):
        if value is not None:f.add_trace(go.Indicator(mode='number',value=value,title={'text':title},number={'valueformat':'.3f'}),row=i//3+1,col=i%3+1)
    f.update_layout(template='plotly_dark',height=620,title='Mission objectives: independent units, no uncalibrated combined score')
    flags=q.get('checks',{});g=go.Figure(go.Heatmap(z=[[1 if value is True else 0 if value is False else None] for value in flags.values()],x=['Recorded acceptance'],y=list(flags),zmin=0,zmax=1,colorscale=[[0,'#e47f71'],[1,'#69d7a4']],hovertemplate='%{y}: %{z}<extra></extra>'));g.update_layout(title='Acceptance evidence: green PASS, red FAIL, blank UNKNOWN',template='plotly_dark',height=max(550,len(flags)*24))
    page(out/'MISSION_OBJECTIVES_SUMMARY.html',PAGES['MISSION_OBJECTIVES_SUMMARY.html'],[f,g,phase_timeline(frame)],summary,'<p>Every objective retains its own unit and validity. Offline state alignment is not navigation validation. Contact, safe landing, destination arrival and model execution are separate checks. Blank values are unavailable rather than zero. No performance improvement is inferred from adding twins or plots.</p><a href="MISSION_OBJECTIVES_SUMMARY.json">Exact metrics and scope</a>')

def landing(out,rows,frame,summary,page,side):
    land=frame[frame.phase.isin(['vertical_landing','landing_flare','contact_settle'])];g=figure('Per-foot signed gap to the declared support plane','m');force=figure('Conditional per-foot spring reactions; not applied to the plant','N');table=[]
    for r,t in zip(rows,frame.time_s):
        v=((r['L3'].get('specialists') or {}).get('twins',{}).get('DT10',{}).get('outputs') or {})
        if v:table.append({'time_s':t,'phase':r['phase'],**v})
    a=pd.DataFrame(table)
    if not a.empty:
        for prefix,label in [('', 'Foot 1'),('p2_','Foot 2'),('p3_','Foot 3'),('p4_','Foot 4')]:
            if prefix+'gap' in a:g.add_trace(go.Scatter(x=a.time_s.tolist(),y=a[prefix+'gap'].tolist(),name=label,connectgaps=False))
            if prefix+'normal_force' in a:force.add_trace(go.Scatter(x=a.time_s.tolist(),y=a[prefix+'normal_force'].tolist(),name=label,connectgaps=False))
        a.to_csv(out/'LANDING_FOOT_HISTORY.csv',index=False)
    tilt=figure('Body orientation and sampled descent during landing','Body inclination [deg]');tilt.add_trace(go.Scatter(x=land.time_s.tolist(),y=land.inclination_deg.tolist(),name='Nose-up inclination'));tilt.add_hline(y=90,line_dash='dot');tilt.add_hline(y=-90,line_dash='dot')
    page(out/'DT10_LANDING_REPORT.html','DT10: multi-foot geometry, contact and landing validity',[side,g,force,tilt],summary,'<p>Signed gaps and reactions are computed by the existing LandingTwin FMU at all four source-defined feet. A zero reaction may mean no authorised foot contact, not a safe landing. An inverted nose-down touchdown is not foot support. Damping, friction, independent impact observations and DEM micro-surface qualification are not available. A 10 Hz sampled peak cannot certify the true impact peak.</p><a href="LANDING_FOOT_HISTORY.csv">Per-foot outputs</a>')
    ph=phase_timeline(frame);height=figure('Height and destination distance by phase','m')
    for name in dict.fromkeys(frame.phase):
        a=frame[frame.phase==name];height.add_trace(go.Scatter(x=a.time_s.tolist(),y=a.height_above_contact_plane_m.tolist(),name=PHASES.get(name,name),line={'color':COLORS.get(name)},connectgaps=False))
    page(out/'VTOL_PHASE_DASHBOARD.html','VTOL phases and completion evidence',[ph,height,tilt],summary,'<p>Every recorded phase interval is explicitly separated. The profile performs VTOL translation, not wing-borne horizontal cruise. Contact flags, stationary support, upright orientation, disarm and destination acceptance are assessed separately.</p>')

def build(out,rows,result,summary,config,page,frame,grid,side,evidence):
    out=Path(out);summary['report_pages'].update(PAGES)
    lineage(out,rows,frame,summary,page);health(out,rows,frame,summary,page,result)
    d=maneuvers(out,rows,frame,summary,page);objectives(out,rows,frame,summary,page,d);landing(out,rows,frame,summary,page,side)
    from .flow_views import build as flow
    flow(out,rows,result,summary,config,page,frame,grid,d,evidence)
    from .evidence_views import build as build_evidence_views
    build_evidence_views(out,rows,result,frame,summary,page)
    complete_layer_graphs(out,rows,frame,summary,page)


def complete_layer_graphs(out,rows,frame,summary,page):
    """Give metadata-only layer pages a source-backed visual without invented metrics."""
    import re,plotly.io as pio
    from .twin_schema import packets,ALIASES
    ids=['DT'+str(i) for i in range(1,11)];states=defaultdict(Counter)
    for r in rows:
        for name,p in packets(r['L3']).items():
            tid=next((k for k,v in ALIASES.items() if v==name),name);states[tid][p.get('status','Active')]+=1
    statefig=go.Figure()
    for state in ('Active','Conditional','Cached','Shadow','Inactive','Unavailable'):
        statefig.add_trace(go.Bar(x=ids,y=[states[tid][state] for tid in ids],name=state))
    statefig.update_layout(template='plotly_dark',barmode='stack',title='Recorded packet state counts by twin (counts are not independent evidence)',xaxis_title='Twin',yaxis_title='Cycles',height=520)
    command=figure('Layer 5 selected velocity reference / command components','See source command semantics')
    for i in range(4):command.add_trace(go.Scatter(x=frame.time_s.tolist(),y=[(r['L5'].get('u_cmd') or [None]*4)[i] for r in rows],name='Command component '+str(i)))
    execution=figure('Current proposal executed through the recorded Layer 6 path','0 false / 1 true')
    execution.add_trace(go.Scatter(x=frame.time_s.tolist(),y=[int(bool(r['L6'].get('current_proposal_executed',True))) for r in rows],name='Execution receipt'))
    extras={'LAYER2_TWINS_REPORT.html':statefig,'LAYER5_DECISION_REPORT.html':command,'LAYER6_EXECUTION_REPORT.html':execution}
    counts=Counter('source '+Path(k).suffix for k in (rows and summary.get('offline_training',{}).get('source_manifest',{}) or {}))
    q=summary.get('qualification',{}).get('checks',{})
    acceptance=go.Figure(go.Bar(x=list(q),y=[1 if v is True else 0 if v is False else None for v in q.values()],name='Recorded acceptance'));acceptance.update_layout(template='plotly_dark',title='Run acceptance checks (unknown remains blank)',yaxis={'title':'0 FAIL / 1 PASS','range':[-.1,1.1]},height=600)
    for name,title in summary['report_pages'].items():
        target=out/name
        if not target.is_file():continue
        content=target.read_text()
        # Plotly tables are data presentation, not a graph. Existing SVG network
        # visualisations count as graphs and retain their own interaction logic.
        from .evidence_views import has_graph as actual_graph
        has_graph=actual_graph(content)
        if not has_graph:
            graph=extras.get(name,acceptance)
            block='<section id="recorded-evidence-graph">'+pio.to_html(graph,full_html=False,include_plotlyjs=False,auto_play=False)+'</section>'
            content=re.sub(r'<section id="recorded-evidence-graph">.*?</section>','',content,flags=re.S)
            target.write_text(content.replace('</html>',block+'</html>'))
        from .english import localize_page
        localize_page(target)
