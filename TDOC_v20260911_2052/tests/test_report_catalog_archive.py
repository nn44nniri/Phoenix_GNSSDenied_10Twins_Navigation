"""Synthetic filesystem migration; no mission or physical performance evidence."""
from pathlib import Path
from types import SimpleNamespace
import json,sys
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from online_reports.catalog import publish_default
from online_reports.provenance import file_hash

@pytest.mark.parametrize('mode',['offline','online'])
def test_default_report_promotion_keeps_legacy_run_relative_archive_resolvable(tmp_path,mode):
    root=tmp_path/'reports';old=root/mode/'runs/legacy/mission';old.mkdir(parents=True)
    (old/'MISSION_TIMELINE.csv').write_text('synthetic,test\n1,2\n')
    (old/'A.html').write_text('synthetic historical content')
    old_hashes={p.name:file_hash(p) for p in old.iterdir()}
    alias=root/mode/'mission';alias.symlink_to('runs/legacy/mission',target_is_directory=True)
    new=root/'profiles/dec_tddt_10twin'/mode/'new';new.mkdir(parents=True);(new/'A.html').write_text('synthetic new view')
    cfg=SimpleNamespace(package_root=tmp_path,profile='dec_tddt_10twin')
    summary={'report_pages':{'A.html':'Synthetic test page'},'run_id':'SYNTHETIC_UI_TEST'}
    publish_default(cfg,mode,new,summary)
    preservation=json.loads(next((root/'archives').glob('*/PRESERVATION.json')).read_text())
    archived=Path(preservation['archived_directory'])
    assert archived.is_dir() and archived.resolve()==old.resolve()
    assert all(file_hash(archived/name)==value for name,value in old_hashes.items())
    assert preservation['files']==old_hashes
    assert not alias.is_symlink()
    assert Path(json.loads((alias/'ACTIVE_REPORT_VIEW.json').read_text())['source_report_directory'])==new
    if mode=='offline':assert (alias/'MISSION_TIMELINE.csv').read_bytes()==(old/'MISSION_TIMELINE.csv').read_bytes()
