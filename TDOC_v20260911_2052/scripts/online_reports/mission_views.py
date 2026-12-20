"""Full-episode attitude, DEM routes and landing views; no navigation/control writes."""
from pathlib import Path
import csv,html,json,math
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from scipy.spatial.transform import Rotation
from .data import physical,local_xy,GEOD
from .provenance import write_json
from .route_projections import projections, segment_with_boundary
from .route_details import phase_segments, PHASE_COLORS

PAGES={'ATTITUDE_GROUND_REPORT.html':'Aircraft inclination throughout the mission',
       'LANDING_APPROACH_REPORT.html':'Landing, destination error and top/side/vertical views'}
DOMAIN_PAGES={'DT4_FFD_EORT_REPORT.html':('DT4','Local flow field',['wind_neu_m_s','div_rms','query_covered']),
 'DT5_ENERGY_REPORT.html':('DT5','Electrical energy, reserve and route sufficiency',['power_observed_W','energy_delivered_Wh','covered_s','energy_coverage','power_pred_W','balance_W']),
 'DT6_PROPULSION_REPORT.html':('DT6','Propulsion and energy conversion',['shaft_power_model_W','dc_power_pred_W','vehicle_bus_power_W','efficiency']),
 'DT7_TERRAIN_REPORT.html':('DT7','Terrain geometry and validity',['terrain_height_m','slope_rad','normal_E','normal_N','normal_U','coverage_flag']),
 'DT8_AIRDATA_REPORT.html':('DT8','Airspeed semantics and validity',['airspeed_reported_m_s','tas_est_m_s','tas_available','duplicate']),
 'DT9_SENSOR_HEALTH_REPORT.html':('DT9','Sensor-health evidence',['age','freshness_valid','range_valid','health_status','health_reason']),
 'DT10_LANDING_REPORT.html':('DT10','Landing and contact mechanics',['gap','normal_force','elastic_energy','total_force_z'])}
COLORS=dict(PHASE_COLORS)


def inclination(q):
    v=Rotation.from_quat([*q[1:],q[0]]).apply([1.,0.,0.])
    return math.degrees(math.atan2(-v[2],math.hypot(v[0],v[1])))


def frame_from(rows,result):
    if not rows:return pd.DataFrame()
    origin=rows[0]['L3']['origin'];start=rows[0]['L3']['time_s'];goal=result.get('goal_lonlat');az,_,distance=GEOD.inv(origin['longitude_deg'],origin['latitude_deg'],*goal[:2]) if goal else (0,0,0)
    goal_n,goal_e=distance*math.cos(math.radians(az)),distance*math.sin(math.radians(az));out=[];offline=result.get('execution_kind')=='INDEPENDENT_MODEL_SIMULATION'
    for i,r in enumerate(rows,1):
        nav=r['L2']['navigation'];n,e,d=nav['position_ned_m'];p=(r.get('external_validation_only') or {}).get('OFFLINE_MODEL_REFERENCE') if offline else physical(r)
        pn,pe=local_xy(origin,p['longitude_deg'],p['latitude_deg']) if p else (None,None);h=p['altitude_msl_m'] if p else None
        state={'cycle':i,'transaction_id':r['transaction_id'],'time_s':r['L3']['time_s']-start,'phase':r['phase'],
            'north_m':pn,'east_m':pe,'altitude_msl_m':h,'navigation_north_m':n,'navigation_east_m':e,'navigation_altitude_msl_m':origin['altitude_msl_m']-d,
            'height_support_m':h-origin['altitude_msl_m'] if h is not None else None,
            'height_above_contact_plane_m':h-origin['altitude_msl_m']+origin['cg_height_agl_m'] if h is not None and 'cg_height_agl_m' in origin else None,
            'goal_distance_m':math.hypot(pn-goal_n,pe-goal_e) if p else None,'estimated_goal_distance_m':math.hypot(n-goal_n,e-goal_e),
            'horizontal_navigation_error_m':math.hypot(n-pn,e-pe) if p and not offline else None,
            'inclination_deg':inclination(p['q_wxyz']) if p else None,'navigation_inclination_deg':inclination(nav['q_wxyz']),
            'descent_speed_m_s':p['velocity_ned_m_s'][2] if p else None,
            'along_track_m':pn*math.cos(math.radians(az))+pe*math.sin(math.radians(az)) if p else None,
            'navigation_along_track_m':n*math.cos(math.radians(az))+e*math.sin(math.radians(az)),
            'cross_track_m':pe*math.cos(math.radians(az))-pn*math.sin(math.radians(az)) if p else None,
            'navigation_cross_track_m':e*math.cos(math.radians(az))-n*math.sin(math.radians(az)),
            'source_kind':'MODEL' if offline else 'SIM_STATE_EVALUATION_ONLY'}
        spec=r['L3'].get('specialists') or {};budget=spec.get('energy_mission') or {}
        for key in ('remaining_budget_Wh','required_to_goal_Wh','margin_to_goal_Wh','budget_fraction'):state[key]=budget.get(key)
        state['energy_action']=budget.get('policy_action');state['energy_budget_hash']=budget.get('budget_hash')
        out.append(state)
    f=pd.DataFrame(out);f.attrs.update(origin=origin,goal_ne=[goal_n,goal_e],distance_m=distance,offline=offline);return f


def line(frame,fields,title,unit=''):
    f=go.Figure()
    for key in fields:
        if key in frame:f.add_trace(go.Scatter(x=frame.time_s.tolist(),y=frame[key].tolist(),name=key,mode='lines',connectgaps=False))
    f.update_layout(title=title,xaxis_title='Full-episode time [s]',yaxis_title=unit,template='plotly_dark',height=480)
    return f


def phase_spans(fig,frame):
    values=frame.phase.tolist();times=frame.time_s.tolist();start=0
    for k in range(1,len(values)+1):
        if k<len(values) and values[k]==values[start]:continue
        fig.add_vrect(x0=times[start],x1=times[k-1],fillcolor=COLORS.get(values[start],'#666'),opacity=.1,line_width=0,name=values[start].replace('_',' ').title(),showlegend=True,legendgroup=values[start]);start=k


def terrain_context(out,rows,result,config,frame,evidence):
    from .terrain import build_terrain
    timeline=[]
    for x,r in zip(frame.to_dict('records'),rows):
        source=(r.get('external_validation_only') or {}).get('OFFLINE_MODEL_REFERENCE') if frame.attrs['offline'] else physical(r)
        timeline.append({'cycle':x['cycle'],'flight_elapsed_s':x['time_s'],'phase':x['phase'],'physical_lon_deg':source['longitude_deg'] if source else None,
            'physical_lat_deg':source['latitude_deg'] if source else None,'physical_east_m':x['east_m'],'physical_north_m':x['north_m'],
            'physical_altitude_msl_m':x['altitude_msl_m'],'navigation_east_m':x['navigation_east_m'],'navigation_north_m':x['navigation_north_m'],
            'navigation_down_m':r['L2']['navigation']['position_ned_m'][2]})
    meta,grid,path=build_terrain(out,Path(evidence),timeline,rows,result,config)
    if frame.attrs['offline']:
        meta.update(source_kind='MODEL',physical_path_vertical_reference='Independent model MSL reference, not a Native observation',selection='configured cached DEM; no Online binding read')
        write_json(Path(out)/'TERRAIN_CONTEXT.json',meta)
    return meta,grid,path


def full_route(frame,grid):
    fig=go.Figure()
    if grid:fig.add_trace(go.Surface(x=grid['east_m'],y=grid['north_m'],z=grid['elevation_msl_m'],name='DEM MSL',colorscale='Earth',opacity=.45,showscale=True,colorbar={'title':'DEM MSL [m]','x':1.02,'y':.25,'len':.45,'thickness':14},connectgaps=False))
    phases=frame.phase.tolist();start=0
    for stop in range(1,len(frame)+1):
        if stop<len(frame) and phases[stop]==phases[start]:continue
        phase=phases[start];p=segment_with_boundary(frame,start,stop);start=stop
        fig.add_trace(go.Scatter3d(x=p.east_m.tolist(),y=p.north_m.tolist(),z=p.altitude_msl_m.tolist(),mode='lines+markers',marker={'size':2},line={'width':6,'color':COLORS.get(phase)},name=phase,meta={'role':'trajectory','phase':phase},
            customdata=p[['time_s','goal_distance_m']].values.tolist(),hovertemplate='t=%{customdata[0]:.1f}s<br>distance=%{customdata[1]:.2f}m<extra>%{fullData.name}</extra>'))
    fig.update_layout(template='plotly_dark',height=750,title='Complete route over DEM — elevations without displacement or draping',scene={'xaxis_title':'East [m]','yaxis_title':'North [m]','zaxis_title':'MSL [m]','aspectmode':'auto'},updatemenus=[{'buttons':[{'label':'up','method':'relayout','args':[{'scene.camera':{'eye':{'x':0,'y':0,'z':2.5},'up':{'x':0,'y':1,'z':0}}}]},{'label':'side','method':'relayout','args':[{'scene.camera':{'eye':{'x':2.5,'y':0,'z':.2}}}]},{'label':'3D','method':'relayout','args':[{'scene.camera':{'eye':{'x':1.5,'y':1.5,'z':.8}}}]}]}])
    fig.add_trace(go.Scatter3d(x=frame.east_m.tolist(),y=frame.north_m.tolist(),z=frame.altitude_msl_m.tolist(),mode='lines',line={'width':3,'color':'#ffffff'},name='Complete chronological trajectory',visible='legendonly',connectgaps=False,meta={'role':'complete_trajectory'}))
    buttons=[{'label':'All phases','method':'update','args':[{'visible':[True]*len(fig.data)}]}]
    buttons.append({'label':'Trajectory only (hide DEM)','method':'update','args':[{'visible':[t.type!='surface' for t in fig.data]}]})
    for phase in dict.fromkeys(frame.phase):buttons.append({'label':phase.replace('_',' ').title(),'method':'update','args':[{'visible':[t.type=='surface' or t.name==phase for t in fig.data]}]})
    menus=list(fig.layout.updatemenus);menus.append({'buttons':buttons,'x':.65,'y':1.12,'direction':'down'})
    menus.append({'buttons':[{'label':'Visible vertical extent','method':'relayout','args':[{'scene.aspectmode':'auto'}]},{'label':'Physical aspect ratio','method':'relayout','args':[{'scene.aspectmode':'data'}]}],'x':.35,'y':1.12})
    menus[0].update(x=0.,y=1.12)
    fig.update_layout(title={'text':'Complete trajectory over DEM — unmodified MSL','x':.02,'y':.98},margin={'l':50,'r':260,'t':150,'b':50},legend={'x':1.02,'y':1.,'xanchor':'left','yanchor':'top'},updatemenus=menus,meta={'sample_count':len(frame),'phase_counts':{str(k):int(v) for k,v in frame.phase.value_counts().items()},'coordinates_modified':False,'aspect_note':'Auto aspect emphasizes short vertical legs; physical aspect is selectable'})
    return fig


def local_phase_views(frame):
    groups=[('Takeoff',['vertical_takeoff']),('VTOL translation',['cruise_vtol']),('Landing and settling',['vertical_landing','landing_flare','contact_settle'])]
    f=make_subplots(rows=1,cols=3,specs=[[{'type':'scene'}]*3],subplot_titles=[name for name,_ in groups])
    support=frame.attrs['origin']['altitude_msl_m']-frame.attrs['origin'].get('cg_height_agl_m',0.)
    for col,(title,phases) in enumerate(groups,1):
        a=frame[frame.phase.isin(phases)]
        if a.empty:continue
        for phase in phases:
            p=a[a.phase==phase]
            if p.empty:continue
            f.add_trace(go.Scatter3d(x=p.east_m.tolist(),y=p.north_m.tolist(),z=p.altitude_msl_m.tolist(),mode='lines+markers',marker={'size':3,'color':COLORS.get(phase)},line={'width':5,'color':COLORS.get(phase)},name=phase.replace('_',' ').title(),meta={'role':'local_phase_trajectory'},customdata=p[['time_s','goal_distance_m','inclination_deg']].values.tolist(),hovertemplate='t=%{customdata[0]:.2f}s<br>Goal distance=%{customdata[1]:.2f}m<br>Nose-up=%{customdata[2]:.2f}°<extra>%{fullData.name}</extra>'),row=1,col=col)
        xmin,xmax=float(a.east_m.min())-2,float(a.east_m.max())+2;ymin,ymax=float(a.north_m.min())-2,float(a.north_m.max())+2
        if col in (1,3):f.add_trace(go.Surface(x=[xmin,xmax],y=[ymin,ymax],z=[[support,support],[support,support]],name='Declared simulator/model support plane; not DEM',colorscale=[[0,'#67827a'],[1,'#67827a']],showscale=False,opacity=.25),row=1,col=col)
        zmin=min(support,float(a.altitude_msl_m.min())) if col in (1,3) else float(a.altitude_msl_m.min())
        f.update_scenes(xaxis={'title':'East [m]','range':[xmin,xmax]},yaxis={'title':'North [m]','range':[ymin,ymax]},zaxis={'title':'MSL [m]','range':[zmin-1,float(a.altitude_msl_m.max())+1]},aspectmode='data',row=1,col=col)
    f.update_layout(template='plotly_dark',height=730,title='Independent 3D phase views: drag each scene to inspect discrete landing samples')
    return f


def side_panels(frame,terrain):
    offline=frame.attrs['offline'];gn,ge=frame.attrs['goal_ne'];dist=frame.attrs['distance_m'];zoom=frame[(frame.goal_distance_m<=100)|frame.phase.isin(['vertical_landing','landing_flare','contact_settle'])]
    fig=make_subplots(rows=2,cols=2,subplot_titles=('A — Full route: top view','B — Destination approach: top view','C — Side view: along-track/height MSL','D — landing relative to surface support model/simulator'))
    for data,col in [(frame,1),(zoom,2)]:
        for x,y,name in [('east_m','north_m','model' if offline else 'JSBSim assessment'),('navigation_east_m','navigation_north_m','MESA model aligned' if offline else 'MESA estimate')]:
            fig.add_trace(go.Scatter(x=data[x].tolist(),y=data[y].tolist(),mode='lines',name=name,showlegend=col==1),row=1,col=col)
        fig.add_trace(go.Scatter(x=[ge],y=[gn],mode='markers',marker={'symbol':'x','size':12},name='Destination',showlegend=col==1),row=1,col=col)
        if col==2:
            a=np.linspace(0,2*math.pi,100);fig.add_trace(go.Scatter(x=(ge+25*np.cos(a)).tolist(),y=(gn+25*np.sin(a)).tolist(),mode='lines',line={'dash':'dot'},name='25 m horizontal tolerance'),row=1,col=col)
    reference_label='Independent model reference' if offline else 'JSBSim evaluation'
    fig.add_trace(go.Scatter(x=frame.along_track_m.tolist(),y=frame.altitude_msl_m.tolist(),name=reference_label+' CG MSL',meta={'role':'reference_side_evaluation'}),row=2,col=1)
    fig.add_trace(go.Scatter(x=frame.navigation_along_track_m.tolist(),y=frame.navigation_altitude_msl_m.tolist(),name='MESA estimated CG MSL',line={'dash':'dash'}),row=2,col=1)
    if len(terrain)==len(frame):fig.add_trace(go.Scatter(x=frame.along_track_m.tolist(),y=terrain.terrain_elevation_msl_m.tolist(),name='DEM MSL; not simulator contact plane'),row=2,col=1)
    if frame.height_above_contact_plane_m.notna().any():
        fig.add_trace(go.Scatter(x=zoom.time_s.tolist(),y=zoom.height_above_contact_plane_m.tolist(),name='CG above model contact plane [m]'),row=2,col=2)
        fig.add_hline(y=0,row=2,col=2,line_dash='dot',annotation_text='Model ground plane; CG stays above it')
    else:fig.add_trace(go.Scatter(x=zoom.time_s.tolist(),y=zoom.height_support_m.tolist(),name='CG relative to launch CG [m]'),row=2,col=2)
    if 'cg_height_agl_m' in frame.attrs['origin']:fig.add_hline(y=frame.attrs['origin']['altitude_msl_m']-frame.attrs['origin']['cg_height_agl_m'],row=2,col=1,line_dash='dot',annotation_text='Model contact plane MSL; distinct from DEM')
    fig.update_yaxes(scaleanchor='x',scaleratio=1,row=1,col=1);fig.update_yaxes(scaleanchor='x2',scaleratio=1,row=1,col=2)
    fig.update_xaxes(title_text='East [m]',row=1);fig.update_yaxes(title_text='North [m]',row=1)
    fig.update_xaxes(title_text='Along track [m]',row=2,col=1);fig.update_yaxes(title_text='MSL [m]',row=2,col=1)
    fig.update_xaxes(title_text='Mission time [s]',row=2,col=2);fig.update_yaxes(title_text='Height above support [m]',row=2,col=2)
    fig.update_layout(template='plotly_dark',height=1050,title='Route, destination and landing: top, side and vertical views')
    return fig


def landing_side_view(frame):
    land=frame[frame.phase.isin(['vertical_landing','landing_flare','contact_settle'])]
    f=make_subplots(rows=1,cols=2,subplot_titles=('Landing side view: remaining along-track distance','Landing front view: cross-track displacement'))
    name='Independent model reference' if frame.attrs['offline'] else 'JSBSim evaluation only'
    plane=frame.attrs['origin']['altitude_msl_m']-frame.attrs['origin'].get('cg_height_agl_m',0.)
    for phase in dict.fromkeys(land.phase):
        a=land[land.phase==phase];color=COLORS.get(phase);label=phase.replace('_',' ').title()
        for col,actual,estimate in [(1,frame.attrs['distance_m']-a.along_track_m,frame.attrs['distance_m']-a.navigation_along_track_m),(2,a.cross_track_m,a.navigation_cross_track_m)]:
            f.add_trace(go.Scatter(x=actual.tolist(),y=(a.altitude_msl_m-plane).tolist(),mode='lines+markers',marker={'size':3},line={'color':color},name=name+' — '+label,legendgroup=phase,showlegend=col==1,meta={'role':'independent_landing_side_evaluation','phase':phase},customdata=a[['time_s','goal_distance_m']].values.tolist(),hovertemplate='t=%{customdata[0]:.2f}s<br>height=%{y:.3f}m<br>destination distance=%{customdata[1]:.3f}m<extra>%{fullData.name}</extra>'),row=1,col=col)
            f.add_trace(go.Scatter(x=estimate.tolist(),y=(a.navigation_altitude_msl_m-plane).tolist(),line={'color':color,'dash':'dash'},name='MESA estimate — '+label,legendgroup=phase,showlegend=col==1),row=1,col=col)
    for col in (1,2):f.add_hline(y=0,line_dash='dot',row=1,col=col)
    f.update_xaxes(title_text='Remaining along track [m]',row=1,col=1);f.update_xaxes(title_text='Cross track [m]',row=1,col=2);f.update_yaxes(title_text='CG height above declared support plane [m]')
    f.update_layout(template='plotly_dark',height=730,title='Isolated landing profiles: independent evaluation and navigation estimate, without post-run alignment')
    return f


def attitude_animation(frame):
    indices=sorted(set(np.linspace(0,len(frame)-1,min(160,len(frame)),dtype=int).tolist()+[0,len(frame)-1]))
    def trace(i):
        a=math.radians(frame.iloc[i].inclination_deg);return go.Scatter(x=[-.6*math.cos(a),.6*math.cos(a)],y=[-.6*math.sin(a),.6*math.sin(a)],mode='lines+markers',line={'width':12,'color':'#40d8f1'},marker={'size':[7,16]},name='Tail → nose; schematic, not geometric scale')
    fig=go.Figure(data=[trace(0)],frames=[go.Frame(name=str(i),data=[trace(i)],layout={'title':f"t={frame.iloc[i].time_s:.1f}s — {frame.iloc[i].phase} — inclination={frame.iloc[i].inclination_deg:.2f}°"}) for i in indices])
    fig.update_layout(title='Body inclination over the complete episode: 90° vertical, 0° horizontal',template='plotly_dark',height=500,xaxis={'range':[-1,1],'title':'Horizontal schematic'},yaxis={'range':[-1,1],'scaleanchor':'x','title':'Up schematic'},
        sliders=[{'steps':[{'label':f'{frame.iloc[i].time_s:.1f}s','method':'animate','args':[[str(i)],{'mode':'immediate','frame':{'duration':0,'redraw':True},'transition':{'duration':0}}]} for i in indices]}],
        updatemenus=[{'type':'buttons','buttons':[{'label':'Play mission','method':'animate','args':[None,{'frame':{'duration':100,'redraw':True},'fromcurrent':True}]}]}])
    return fig


def build(out,rows,result,summary,config,page,evidence):
    if not rows:return
    out=Path(out);frame=frame_from(rows,result);frame.to_csv(out/'FULL_EPISODE_HISTORY.csv',index=False)
    summary.setdefault('report_pages',{}).update(PAGES)
    summary['report_pages'].update({name:title for name,(_,title,_) in DOMAIN_PAGES.items()})
    layout_html=''
    if config is not None and (config.package_root/'configs/twin_layout.json').is_file():
        layout=json.loads((config.package_root/'configs/twin_layout.json').read_text())
        for twin in layout['twins']:
            directory=config.package_root.parent/twin['directory']
            twin['canonical_directory_exists']=directory.is_dir() and not directory.is_symlink()
        summary['bundle_layout']=layout;write_json(out/'BUNDLE_LAYOUT.json',layout)
        layout_html='<section id="canonical-layout"><h2>Canonical directories of the ten specialist twins</h2><table dir="ltr"><tr><th>ID</th><th>Model</th><th>Canonical directory</th></tr>'+''.join('<tr><td>'+html.escape(t['twin_id'])+'</td><td>'+html.escape(t['model'])+'</td><td>'+html.escape(t['directory'])+'</td></tr>' for t in layout['twins'])+'</table><p>Each specialist domain has its own canonical source directory. Shared FMI/Python infrastructure and DT1/DT2 configuration remain in the shared package. Redundant specialist root aliases have been removed.</p><a href="BUNDLE_LAYOUT.json">structure and status actual directories</a></section>'
    meta,grid,terrain=terrain_context(out,rows,result,config,frame,evidence);route=full_route(frame,grid)
    if frame.height_above_contact_plane_m.isna().all() and config is not None:
        import yaml
        profile=yaml.safe_load((config.path_value('TDDT_TWINS_ROOT')/'config/phoenix_drone_v3.yaml').read_text())
        cg=profile['ground_geometry']['cg_height_agl_at_reset_m'];frame.attrs['origin']={**frame.attrs['origin'],'cg_height_agl_m':cg};frame['height_above_contact_plane_m']=frame.height_support_m+cg
    info={'full_episode_duration_s':float(frame.time_s.iloc[-1]),'samples':len(frame),'phase_counts':{str(k):int(v) for k,v in frame.phase.value_counts().items()},'model_goal_error_m':result.get('model_goal_error_m'),
        'physical_goal_error_m':result.get('actual_goal_error_m'),'angle_definition':'BODY_FRD +X nose inclination above local horizontal: 90 vertical, 0 horizontal',
        'horizontal_wing_borne_cruise_observed':bool((frame[frame.phase=='cruise_vtol'].inclination_deg.abs()<15).any()),
        'transition_scope':'existing QHOVER VTOL translation; horizontal fixed-wing transition is not implemented',
        'DEM_contact_surface_qualified':False,'origin_CG_reference_MSL_m':frame.attrs['origin']['altitude_msl_m'],
        'contact_plane_MSL_m':frame.attrs['origin']['altitude_msl_m']-frame.attrs['origin'].get('cg_height_agl_m',0.),
        'goal_DEM_msl_m':meta.get('goal_terrain_elevation_msl_m')}
    write_json(out/'ROUTE_VIEW_COVERAGE.json',{'schema':'TDOC-route-view-coverage-v1',
        'recorded_samples':len(frame),'first_time_s':float(frame.time_s.iloc[0]),'last_time_s':float(frame.time_s.iloc[-1]),
        'phase_counts':info['phase_counts'],'full_2d_projections':['East/North','East/MSL','North/MSL'],
        'isolated_2d_views':['takeoff','landing'],'coordinates_modified':False,'route_draped_to_DEM':False,
        'boundary_edges_preserved':True,'missing_required_phases':[p for p in ('vertical_takeoff','cruise_vtol','vertical_landing','landing_flare','contact_settle') if p not in info['phase_counts']],
        'scope':'All recorded samples; mission completion remains governed by qualification, not plot coverage'})
    write_json(out/'FULL_EPISODE_SUMMARY.json',info)
    warning='<p class="badge">DEM provides map context. Its destination elevation differs from the current simulator support plane. Raw trajectory elevations are retained. LandingTwin contact predictions are conditional on the declared launch support plane; DEM contact registration remains unqualified.</p>'
    header='<p>Complete episode: '+str(len(frame))+' samples over 0 to '+f'{frame.time_s.iloc[-1]:.1f}'+' seconds. The 2-second Layer 4 prediction horizon is not the training duration.</p>'
    phases=[]
    for name,data in frame.groupby('phase',sort=False):phases.append({'phase':name,'start_s':data.time_s.iloc[0],'end_s':data.time_s.iloc[-1],'inclination_min_deg':data.inclination_deg.min(),'inclination_max_deg':data.inclination_deg.max(),'final_distance_m':data.goal_distance_m.iloc[-1]})
    pd.DataFrame(phases).to_csv(out/'ATTITUDE_PHASE_SUMMARY.csv',index=False)
    attitude=line(frame,['inclination_deg'] if frame.attrs['offline'] else ['inclination_deg','navigation_inclination_deg'],'Tail-to-nose inclination above the horizontal plane, by flight phase','deg');attitude.add_hline(y=90,line_dash='dot',annotation_text='Vertical');attitude.add_hline(y=0,line_dash='dot',annotation_text='Horizontal');phase_spans(attitude,frame)
    page(out/'ATTITUDE_GROUND_REPORT.html',PAGES['ATTITUDE_GROUND_REPORT.html'],[attitude,attitude_animation(frame)],summary,header+'<p>cruise_vtol denotes VTOL translation. A nose-up inclination near 90 degrees remains vertical; this profile does not perform a fixed-wing transition to horizontal cruise.</p>')
    side=side_panels(frame,terrain);errors=line(frame,['goal_distance_m','estimated_goal_distance_m','horizontal_navigation_error_m'],'Destination distance and horizontal navigation error; no post-run alignment','m');phase_spans(errors,frame)
    landing=frame[frame.phase.isin(['vertical_landing','landing_flare','contact_settle'])]
    page(out/'LANDING_APPROACH_REPORT.html',PAGES['LANDING_APPROACH_REPORT.html'],[side,landing_side_view(frame),errors,line(landing,['height_above_contact_plane_m'],'CG height above the declared contact plane during landing','m'),line(landing,['descent_speed_m_s'],'Descent speed during landing; positive downward','m/s')],summary,header+warning)
    page(out/'MISSION_ROUTE_3D.html','Complete route over DEM, full orthographic projections, takeoff and landing',[route,projections(frame),projections(frame,isolated=True),local_phase_views(frame),side,errors],summary,header+warning)
    page(out/'MISSION_MANAGEMENT_DASHBOARD.html','Full-episode ten-twin mission dashboard',[route,line(frame,['height_support_m','goal_distance_m'],'Mission progress over the complete episode','m'),attitude,line(frame,['remaining_budget_Wh','required_to_goal_Wh','margin_to_goal_Wh'],'Remaining energy, destination requirement and decision margin','Wh')],summary,header+warning+layout_html+'<p><a href="FULL_EPISODE_HISTORY.csv">data all cycles</a> · <a href="FULL_EPISODE_SUMMARY.json">domain and metrics</a></p>')
    for filename,(tid,title,fields) in DOMAIN_PAGES.items():
        data=[];port_records=[]
        for r,t in zip(rows,frame.time_s):
            p=(r['L3'].get('specialists') or {}).get('twins',{}).get(tid,{})
            values=p.get('outputs') or {};entry={'time_s':t,'phase':r['phase'],'state':p.get('status'),'source_kind':p.get('source_kind'),'source_time_s':p.get('time_s'),'age_s':r['L3']['time_s']-p['time_s'] if p.get('time_s') is not None else None}
            for field in fields:
                value=values.get(field)
                if isinstance(value,list):
                    for j,x in enumerate(value):entry[field+'_'+str(j)]=x
                else:entry[field]=value
            if tid=='DT5':
                budget=(r['L3'].get('specialists') or {}).get('energy_mission') or {}
                for key in ('remaining_budget_Wh','required_to_goal_Wh','margin_to_goal_Wh','budget_fraction','policy_action','accounting_covered'):entry[key]=budget.get(key)
            entry.update({key:p.get(key) for key in ('model_sha256','U','Q','V','R')});data.append(entry)
            port_records.append({'transaction_id':r['transaction_id'],'packet':p,
                'energy_policy':r['L5'].get('energy_policy') if tid=='DT5' else None,
                'previous_cycle_energy_policy_consumed':r.get('energy_policy_consumed') if tid=='DT5' else None})
        df=pd.DataFrame(data);df.to_csv(out/(tid+'_DOMAIN_HISTORY.csv'),index=False)
        with (out/(tid+'_DOMAIN_PACKETS.jsonl')).open('w') as stream:
            for item in port_records:stream.write(json.dumps(item,separators=(',',':'))+'\n')
        numeric=[c for c in df.columns if c not in ('time_s','phase','source_time_s') and pd.api.types.is_numeric_dtype(df[c]) and df[c].notna().any()]
        figs=[line(df,numeric[:4],tid+' — products specialist; unit each series in TWIN_OUTPUTS.csv')]
        if len(numeric)>4:figs.append(line(df,numeric[4:],tid+' — validity, coverage and evidence supplementary'))
        if tid=='DT5':figs=[line(df,['power_observed_W','power_pred_W'],'power terminal and prediction; two reference model/observation declared','W'),line(df,['energy_delivered_Wh','remaining_budget_Wh','required_to_goal_Wh','margin_to_goal_Wh'],'Energy reserve and destination requirement','Wh')]
        if tid=='DT4':figs=[line(df,[c for c in df if c.startswith('wind_neu_m_s_')],'field cache in frame NEU','m/s'),line(df,['div_rms'],'Field divergence residual; not a certificate of CFD complete','1/s'),line(df,['query_covered','age_s'],'coverage query and age cache; unit in name series')]
        if tid=='DT6':figs=[line(df,['shaft_power_model_W','dc_power_pred_W','vehicle_bus_power_W'],'shaft, conversion model and bus; without sum repeated two boundary','W')]
        if tid=='DT7':figs=[line(df,['terrain_height_m'],'height DEM in position query','m'),line(df,['slope_rad'],'slope surface','rad'),line(df,['normal_E','normal_N','normal_U','coverage_flag'],'normal ENU and coverage','1')]
        if tid=='DT8':figs=[line(df,['airspeed_reported_m_s','tas_est_m_s'],'airspeed scalar; TAS only in case validity','m/s'),line(df,['tas_available','duplicate'],'availability and sample duplicate','1')]
        if tid=='DT9':figs=[line(df,['age'],'age observation source','s'),line(df,['freshness_valid','range_valid'],'evidence freshness/domain; health unknown to meaning healthy is not','1')]
        if tid=='DT10':figs=[line(df,['gap'],'distance contact hypothetical','m'),line(df,['normal_force','total_force_z'],'load contact modelled; to plant application is not','N'),line(df,['elastic_energy'],'Conditional contact elastic energy','J')]
        if tid=='DT10':figs.extend([side,line(landing,['descent_speed_m_s'],'speed descent in landing','m/s'),line(landing,['inclination_deg'],'angle body in landing','deg')])
        page(out/filename,title,figs,summary,header+('<p>Calibrated SoC/OCV are unavailable. Layer 5 consumes the energy-budget assessment; a shortfall requests landing through the existing Layer 6 path.</p>' if tid=='DT5' else '')+(warning if tid in ('DT7','DT10') else '')+f'<p><a href="{tid}_DOMAIN_HISTORY.csv">Full domain history</a> · <a href="{tid}_DOMAIN_PACKETS.jsonl">Packets, provenance and U/Q/V/R</a></p>')
    modeled=[(r['L3'].get('specialists') or {}).get('twins',{}).get('DT10',{}).get('outputs',{}) for r in rows if r['phase'] in ('vertical_landing','landing_flare','contact_settle')]
    peaks={field:max([p[field] for p in modeled if isinstance(p.get(field),(int,float))] or [float('nan')]) for field in ('normal_force','elastic_energy')}
    support_peaks={}
    for prefix,name in [('', 'Foot 1'),('p2_', 'Foot 2'),('p3_', 'Foot 3'),('p4_', 'Foot 4')]:
        support_peaks[name]={field: max([p[prefix+field] for p in modeled if isinstance(p.get(prefix+field),(int,float))],default=None) for field in ('normal_force','elastic_energy')}
    total_reactions=[sum(p[prefix+'normal_force'] for prefix in ('','p2_','p3_','p4_')) for p in modeled if all(isinstance(p.get(prefix+'normal_force'),(int,float)) for prefix in ('','p2_','p3_','p4_'))]
    quality={'mode':summary['mode'],'source_reference':'MODEL' if frame.attrs['offline'] else 'SIM_STATE evaluation only','contact_phase_reached':bool((frame.phase=='contact_settle').any()),
        'final_goal_distance_m':float(frame.goal_distance_m.iloc[-1]),'horizontal_navigation_error_m':None if frame.attrs['offline'] else float(frame.horizontal_navigation_error_m.iloc[-1]),
        'maximum_descent_speed_during_landing_m_s':float(landing.descent_speed_m_s.max()) if len(landing) else None,
        'contact_phase_entry_descent_speed_m_s':float(frame[frame.phase=='contact_settle'].descent_speed_m_s.iloc[0]) if (frame.phase=='contact_settle').any() else None,
        'model_peak_normal_force_N':None if not math.isfinite(peaks['normal_force']) else peaks['normal_force'],
        'model_peak_elastic_energy_J':None if not math.isfinite(peaks['elastic_energy']) else peaks['elastic_energy'],
        'legacy_peak_scope':'first source-defined foot; all four supports are reported separately below',
        'per_foot_sampled_peaks':support_peaks,'per_foot_peak_units':{'normal_force':'N','elastic_energy':'J'},
        'maximum_sampled_total_normal_reaction_N':max(total_reactions,default=None),
        'physical_upright_after_landing':summary['qualification'].get('checks',{}).get('upright_after_landing'),
        'impact_validation':None,'model_impulse_N_s':None,'contact_force_applied_to_plant':False,'common_DEM_contact_datum_qualified':False,
        'support_plane_MSL_m':frame.attrs['origin']['altitude_msl_m']-frame.attrs['origin'].get('cg_height_agl_m',0.),
        'goal_DEM_MSL_m':meta.get('goal_terrain_elevation_msl_m'),'scope':'conditional LandingTwin response on declared reference plane; no calibrated impact or DEM-ground-contact claim'}
    write_json(out/'LANDING_QUALITY.json',quality)
    if layout_html and (out/'LAYER2_TWINS_REPORT.html').is_file():
        import re
        target=out/'LAYER2_TWINS_REPORT.html'
        text=re.sub(r'<section id="canonical-layout">.*?</section>','',target.read_text(),flags=re.S)
        target.write_text(text.replace('</html>',layout_html+'</html>'))
    frame.to_csv(out/'FULL_EPISODE_HISTORY.csv',index=False)
    summary['full_episode']=info
    from .insights import build as build_insights
    build_insights(out,rows,result,summary,config,page,frame,grid,side,evidence)


def report_page(path,title,figures,summary,extra='',**kwargs):
    """Standalone writer for draft view refresh; execution mode stays explicit."""
    import plotly.io as pio
    mode='training independent model' if summary.get('mode')=='OFFLINE_SE' else 'guidance SITL; reference physical only assessment'
    links=' · '.join('<a href="'+n+'">'+html.escape(t)+'</a>' for n,t in summary['report_pages'].items())
    plots=''.join(pio.to_html(f,full_html=False,include_plotlyjs=False,auto_play=False) for f in figures)
    Path(path).write_text('<!doctype html><html lang="en" dir="ltr"><meta charset="utf-8"><title>'+html.escape(title)+'</title><style>body{font:15px/1.9 Tahoma;margin:24px;background:#101923;color:#e2ebf5}a{color:#7acbff}nav{background:#1d2a39;padding:14px}.badge{border:1px solid #d5b256;padding:12px}</style><script src="assets/plotly.min.js"></script><h1>'+html.escape(title)+'</h1><nav>'+links+'</nav><p>'+mode+' — qualification: '+summary['qualification']['status']+'</p><p dir="ltr">'+str(summary.get('execution_run_id',summary.get('run_id')))+' | '+str(summary.get('model_id'))+'</p>'+extra+plots+'</html>')
