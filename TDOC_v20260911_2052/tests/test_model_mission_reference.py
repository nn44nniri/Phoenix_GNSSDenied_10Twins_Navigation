"""Coordinate/reference adapter checks; manufactured values are never observations."""
import csv,hashlib
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
import pytest
from pyproj import Transformer,Geod
from tddt_tdoc.online_mission import load_mission_prior


ORIGIN=(-105.30,40.01)
GOAL=(-105.28,40.025)


def fixture(tmp_path,prototype=True,rows=None,legacy=False):
    root=tmp_path/'reports/profiles/test';path=root/'offline/mission/MISSION_TIMELINE.csv';path.parent.mkdir(parents=True)
    fields=['phase','reference_x_m','reference_y_m','reference_z_msl_m'] if legacy else ['phase','model_north_m','model_east_m','model_height_m']
    rows=rows or [('vertical_takeoff',0,0,10),('cruise_vtol',100,200,10),('vertical_landing',100,200,0)]
    with path.open('w',newline='') as f:w=csv.writer(f);w.writerow(fields);w.writerows(rows)
    settings={'architecture.mode':'prototype','architecture.prior_scope':'independent_model_training','tdoc.realtime.enabled':prototype,'layers.layer6.online.transport':'Layer6Client_GUI_MAVLink'}
    cfg=SimpleNamespace(get=lambda k,d=None:settings.get(k,d),path_value=lambda *a,**k:tmp_path/'map')
    return cfg,root,path


class DEM:
    crs='EPSG:32613'
    def __enter__(self):return self
    def __exit__(self,*a):pass


def load(cfg,root):
    with patch('rasterio.open',return_value=DEM()),patch('tddt_tdoc.terrain.sample_bilinear',return_value=100.),patch('tddt_tdoc.phoenix_geometry.initialization_geometry',return_value={'cg_height_agl_m':.2,'revision':'UNIT_GEOMETRY'}):
        return load_mission_prior(cfg,root,ORIGIN,GOAL)


def test_profile_model_coordinates_become_objectives_without_fabricated_ground_evidence(tmp_path):
    cfg,root,path=fixture(tmp_path);before=path.read_bytes();p=load(cfg,root)
    tx=Transformer.from_crs('EPSG:4326','EPSG:32613',always_xy=True);e,n=tx.transform(*ORIGIN)
    assert p['initial_state']['pe']==pytest.approx(e) and p['initial_state']['pn']==pytest.approx(n)
    assert p['initial_state']['pd']==pytest.approx(-100.2)
    assert p['phases']['vertical_takeoff'][0]==pytest.approx([e,n,110.2])
    assert p['source_on_ground_samples']==0 and 'on_ground' not in p['phases']
    assert not p['truth_injection_to_mesa'] and not p['mission_certified']
    assert p['reference_kind']=='MODEL_TRAJECTORY_AS_MISSION_OBJECTIVES'
    assert p['reference_sha256']==hashlib.sha256(before).hexdigest() and path.read_bytes()==before


def test_geodetic_model_offsets_are_projected_and_never_replace_known_initial_state(tmp_path):
    cfg,root,_=fixture(tmp_path,rows=[('vertical_takeoff',100,200,5)])
    p=load(cfg,root);lon,lat,_=Geod(ellps='WGS84').fwd(*ORIGIN,63.43494882292201,223.60679774997897)
    e,n=Transformer.from_crs('EPSG:4326','EPSG:32613',always_xy=True).transform(lon,lat)
    assert p['phases']['vertical_takeoff'][0]==pytest.approx([e,n,105.2])
    assert abs(p['initial_state']['pe']-e)>100


def test_model_only_reference_is_not_silently_accepted_by_other_modes(tmp_path):
    cfg,root,_=fixture(tmp_path,prototype=False)
    with pytest.raises(ValueError,match='realtime prototype'):load(cfg,root)


def test_existing_projected_reference_format_remains_unchanged(tmp_path):
    cfg,root,_=fixture(tmp_path,legacy=True,rows=[('on_ground',123,456,99),('vertical_takeoff',123,456,109)])
    p=load(cfg,root)
    assert p['phases']['vertical_takeoff'][0]==[123.,456.,109.]
    assert p['source_reference_origin']==[123.,456.,99.] and p['source_on_ground_samples']==1


def test_model_reference_with_missing_takeoff_is_an_execution_input_error(tmp_path):
    cfg,root,_=fixture(tmp_path,rows=[('cruise_vtol',1,2,3)])
    with pytest.raises(ValueError,match='required mission-reference phases'):load(cfg,root)
