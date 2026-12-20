"""Reporting math and full-episode range; synthetic geometry is not flight evidence."""
from pathlib import Path
import json,copy,sys
import pytest
from scipy.spatial.transform import Rotation
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from online_reports.mission_views import inclination,frame_from,attitude_animation,full_route


def q(pitch):
    a=Rotation.from_euler('y',pitch,degrees=True).as_quat();return [float(a[3]),*map(float,a[:3])]


@pytest.mark.parametrize('pitch,expected',[(0,0),(45,45),(90,90),(-90,-90)])
def test_body_inclination_uses_quaternion_without_euler_singularity(pitch,expected):
    assert inclination(q(pitch))==pytest.approx(expected)


def fixture_rows():
    # Source-only manufactured packets, never recorded flight data.
    original={'L3':{'origin':{'longitude_deg':-105.30,'latitude_deg':40.01,'altitude_msl_m':1600.}},
        'L2':{'navigation':{'position_ned_m':[0.,0.,-10.],'q_wxyz':q(90)}},
        'external_validation_only':{'SIM_STATE':{'data':{'lat_int':400100000,'lon_int':-1053000000,'alt':1610.,'vn':0.,'ve':0.,'vd':0.,'q1':q(90)[0],'q2':q(90)[1],'q3':q(90)[2],'q4':q(90)[3]}}}}
    rows=[]
    for i,t in enumerate((100.,102.,546.)):
        r=copy.deepcopy(original);r['L3']['time_s']=t;r['transaction_id']='synthetic-'+str(i);r['phase']='cruise_vtol';r['L2']['navigation']['time_s']=t
        rows.append(r)
    return rows


def test_plot_slider_uses_whole_episode_not_two_second_prediction_horizon():
    rows=fixture_rows();f=frame_from(rows,{'goal_lonlat':[-105.28,40.02]});animation=attitude_animation(f)
    assert f.time_s.tolist()==[0.,2.,446.]
    assert animation.layout.sliders[0].steps[-1].label=='446.0s'
    assert len(animation.frames)==3


def test_dem_surface_preserves_msl_values_and_does_not_drape_route():
    f=frame_from(fixture_rows(),{'goal_lonlat':[-105.28,40.02]});original=f.altitude_msl_m.tolist()
    surface={'east_m':[0.,1.],'north_m':[0.,1.],'elevation_msl_m':[[1600.,1601.],[1602.,1603.]]}
    plot=full_route(f,surface)
    assert list(map(list,plot.data[0].z))==surface['elevation_msl_m']
    assert list(plot.data[1].z)==original
    assert plot.layout.scene.zaxis.title.text=='MSL [m]'
