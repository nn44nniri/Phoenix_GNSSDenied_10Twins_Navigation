"""Manufactured geometry checks only; never flight or model-training evidence."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from online_reports.route_projections import projections
from online_reports.mission_views import full_route


def geometry():
    f=pd.DataFrame({'cycle':range(1,13),'time_s':range(12),
        'phase':['vertical_takeoff']*3+['cruise_vtol']*3+['vertical_landing']*3+['landing_flare']*2+['contact_settle'],
        'east_m':[0,0,0,10,20,30,30,30,30,30,30,30],
        'north_m':[0,0,0,20,40,60,60,60,60,60,60,60],
        'altitude_msl_m':[1600,1605,1610,1610,1610,1610,1608,1605,1602,1601,1600.5,1600.5],
        'goal_distance_m':[70]*12})
    for key in ('east_m','north_m','altitude_msl_m'):f['navigation_'+key]=f[key]
    f.attrs['offline']=True
    return f


def test_all_samples_and_both_endpoints_in_every_full_projection():
    f=geometry();plot=projections(f)
    for projection in ('east_m/north_m','east_m/altitude_msl_m','north_m/altitude_msl_m'):
        traces=[t for t in plot.data if t.meta and t.meta.get('role')=='phase_projection' and t.meta['projection']==projection]
        assert {int(c[0]) for t in traces for c in t.customdata}==set(f.cycle)
        assert sum(t.meta['selected_samples'] for t in traces)==len(f)
        assert {t.meta['phase'] for t in traces}==set(f.phase)
        for t in traces:
            assert np.diff(np.asarray(t.customdata)[:,0]).tolist()==[1]*(len(t.customdata)-1)
    assert plot.layout.meta['resampled'] is False


def test_phase_projections_keep_full_vertical_takeoff_and_complete_landing():
    f=geometry();plot=projections(f,isolated=True)
    takeoff=[t for t in plot.data if t.meta and t.meta.get('role')=='phase_projection' and t.meta['phase']=='vertical_takeoff' and t.meta['projection']=='east_m/altitude_msl_m'][0]
    assert list(takeoff.y)==[1600,1605,1610]
    assert plot.layout.meta['coverage']==[{'selection':'Complete takeoff','recorded_samples':3},{'selection':'Complete landing','recorded_samples':6}]
    landing=[t for t in plot.data if t.meta and t.meta.get('phase')=='contact_settle' and t.meta.get('projection')=='north_m/altitude_msl_m'][0]
    assert landing.customdata[-1][0]==12


def test_dem_and_short_vertical_legs_are_retained_without_altitude_shift():
    f=geometry();before=f.copy(deep=True)
    grid={'east_m':[0,30],'north_m':[0,60],'elevation_msl_m':[[1599,1600],[1601,1602]]}
    plot=full_route(f,grid)
    complete=next(t for t in plot.data if t.meta and t.meta.get('role')=='complete_trajectory')
    assert list(complete.z)==f.altitude_msl_m.tolist()
    assert plot.layout.meta['phase_counts']['vertical_takeoff']==3
    assert plot.layout.meta['phase_counts']['contact_settle']==1
    assert plot.layout.meta['coordinates_modified'] is False
    assert any(b.label=='Trajectory only (hide DEM)' for m in plot.layout.updatemenus for b in m.buttons)
    pd.testing.assert_frame_equal(f,before)
