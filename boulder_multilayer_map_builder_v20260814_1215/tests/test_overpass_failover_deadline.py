"""Controlled transport stubs only; these geometries are not application inputs."""
from pathlib import Path
from types import SimpleNamespace
import sys,time
from unittest.mock import patch
import geopandas as gpd
from shapely.geometry import Point
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import build_regional_map as builder


def retry_forever(*args,**kwargs):
    while True:
        try:time.sleep(.2)
        except Exception:continue


def region():
    return SimpleNamespace(west=0.,south=0.,east=1.,north=1.,crs='EPSG:4326')


def test_internal_retry_cancellation_reaches_next_endpoint_and_restores_settings():
    previous=(builder.ox.settings.overpass_url,builder.ox.settings.requests_timeout)
    def controlled(**kwargs):
        if builder.ox.settings.overpass_url.endswith('/blocked'):return retry_forever()
        return gpd.GeoDataFrame({'kind':['unit-only']},geometry=[Point(.5,.5)],crs='EPSG:4326')
    with patch.object(builder.ox,'features_from_bbox',side_effect=controlled):
        frame,metadata=builder.download_osm_layer_strict({},region(),['https://unit.invalid/blocked','https://unit.invalid/available'],retries_per_endpoint=1,timeout=.03,endpoint_cooldown=0)
    assert len(frame)==1 and frame.iloc[0]['kind']=='unit-only'
    assert [a['status'] for a in metadata['overpass_attempts']]==['failed','ok']
    assert metadata['overpass_endpoint'].endswith('/available')
    assert 'complete' in metadata['overpass_attempts'][0]['error']
    assert previous==(builder.ox.settings.overpass_url,builder.ox.settings.requests_timeout)


def test_all_unresponsive_endpoints_fail_instead_of_fabricating_an_empty_layer():
    with patch.object(builder.ox,'features_from_bbox',side_effect=retry_forever):
        with pytest.raises(RuntimeError,match='OSM download failed across 2'):
            builder.download_osm_layer_strict({},region(),['https://unit.invalid/a','https://unit.invalid/b'],retries_per_endpoint=1,timeout=.02,endpoint_cooldown=0)
