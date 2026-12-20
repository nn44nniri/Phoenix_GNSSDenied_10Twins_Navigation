"""Complete orthographic route views; retain samples, gaps and phase boundaries."""
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from .route_details import phase_segments, PHASE_COLORS, PHASE_LABELS

PROJECTIONS=(('east_m','north_m','Top: East / North','East [m]','North [m]'),
             ('east_m','altitude_msl_m','Side from North: East / altitude','East [m]','MSL [m]'),
             ('north_m','altitude_msl_m','Side from East: North / altitude','North [m]','MSL [m]'))


def segment_with_boundary(frame,start,stop):
    # Keep the edge joining consecutive phases. Never group disjoint occurrences.
    return frame.iloc[max(0,start-1):stop]


def projections(frame, *, isolated=False):
    groups=[('Complete recorded mission',None)] if not isolated else [
        ('Complete takeoff',{'vertical_takeoff','takeoff','hover','transition_forward'}),
        ('Complete landing',{'vertical_landing','landing_flare','contact_settle','transition_back','landing','touchdown'})]
    fig=make_subplots(rows=len(groups),cols=3,subplot_titles=[name+' — '+p[2] for name,_ in groups for p in PROJECTIONS],vertical_spacing=.18)
    label='Independent model' if frame.attrs.get('offline') else 'Simulator evaluation'
    coverage=[]
    for row,(name,selected) in enumerate(groups,1):
        count=sum(1 for phase in frame.phase if selected is None or phase in selected)
        coverage.append({'selection':name,'recorded_samples':count})
        if not count:
            fig.add_annotation(text=name+': no recorded samples; no trajectory fabricated',xref='paper',yref='paper',x=.5,y=1-(row-.5)/len(groups),showarrow=False)
        for start,stop,phase in phase_segments(frame):
            if selected is not None and phase not in selected:continue
            data=segment_with_boundary(frame,start,stop)
            for col,(x,y,_,xt,yt) in enumerate(PROJECTIONS,1):
                custom=data[['cycle','time_s']].values.tolist()
                fig.add_trace(go.Scatter(x=data[x].tolist(),y=data[y].tolist(),mode='lines+markers',
                    marker={'size':4},line={'width':3,'color':PHASE_COLORS.get(phase,'#d6d6d6')},
                    name=label+' — '+PHASE_LABELS.get(phase,phase),legendgroup=phase,showlegend=col==1,
                    connectgaps=False,meta={'role':'phase_projection','phase':phase,'projection':x+'/'+y,'selected_samples':stop-start,'boundary_sample':start>0},
                    customdata=custom,hovertemplate='Cycle %{customdata[0]} · t=%{customdata[1]:.2f}s<br>%{x:.3f}, %{y:.3f}<extra>%{fullData.name}</extra>'),row=row,col=col)
                for prefix,dash in [('navigation_','dash')]:
                    if prefix+x in data and prefix+y in data:
                        fig.add_trace(go.Scatter(x=data[prefix+x].tolist(),y=data[prefix+y].tolist(),mode='lines',
                            name='MESA estimate — '+phase,legendgroup='navigation',showlegend=False,
                            line={'dash':dash,'width':1,'color':'#e2e2e2'},connectgaps=False,
                            meta={'role':'navigation_projection','phase':phase}),row=row,col=col)
        # Chronological endpoints make stationary vertical segments inspectable.
        mask=frame.phase.isin(selected) if selected is not None else np.ones(len(frame),dtype=bool)
        data=frame[mask]
        if not data.empty:
            for col,(x,y,_,xt,yt) in enumerate(PROJECTIONS,1):
                for point,text,symbol in [(data.iloc[0],'First recorded sample','circle-open'),(data.iloc[-1],'Last recorded sample','x')]:
                    fig.add_trace(go.Scatter(x=[point[x]],y=[point[y]],mode='markers',name=name+' — '+text,
                        marker={'size':11,'symbol':symbol,'color':'#ffffff'},showlegend=col==1,
                        customdata=[[point['cycle'],point['time_s']]],hovertemplate=text+' · cycle %{customdata[0]} · t=%{customdata[1]:.2f}s<extra></extra>'),row=row,col=col)
                fig.update_xaxes(title_text=xt,row=row,col=col);fig.update_yaxes(title_text=yt,row=row,col=col)
                if col==1:
                    axis_index=(row-1)*3+col
                    fig.update_yaxes(scaleanchor='x'+(str(axis_index) if axis_index>1 else ''),scaleratio=1,row=row,col=col)
    fig.update_layout(template='plotly_dark',height=520*len(groups),title='Takeoff through landing: complete 2D projections' if not isolated else 'Isolated takeoff and landing: all recorded samples in three 2D projections',
        meta={'role':'complete_route_projections','coverage':coverage,'resampled':False,'altitude_reference':'Unmodified MSL','vertical_axes':'Independent scale for visible vertical flight; no coordinate displacement'})
    return fig
