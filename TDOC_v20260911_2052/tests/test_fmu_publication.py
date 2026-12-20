"""Test publication with temporary bytes; FMI qualification is separate."""
from hashlib import sha256
import json
from pathlib import Path
from types import SimpleNamespace
import pytest
from tddt_tdoc.dec_build import publish_fmu_aliases


def setup(tmp_path):
    entries=[];rows={};owners={}
    for index in range(1,3):
        tid='DT'+str(index);owner=tmp_path/tid;artifact=owner/'fmus/profiles/test/build-A'/('Model'+str(index)+'.fmu')
        artifact.parent.mkdir(parents=True);payload=('temporary-unit-test-'+tid).encode();artifact.write_bytes(payload)
        owners[tid]=owner;entries.append({'twin_id':tid,'root_env':tid,'model':'Model'+str(index)})
        rows[tid]={'artifact':{'path':str(artifact),'sha256':sha256(payload).hexdigest()}}
    config=tmp_path/'configs';config.mkdir();(config/'dec_registry.json').write_text(json.dumps({'twins':entries}))
    cfg=SimpleNamespace(package_root=tmp_path,get=lambda *args:'configs/dec_registry.json',path_value=lambda key,**kwargs:owners[key])
    return cfg,{'status':'PASS','results':rows}


def test_each_owner_gets_an_independent_atomic_fmu_copy(tmp_path):
    cfg,report=setup(tmp_path);aliases=publish_fmu_aliases(cfg,report)
    for tid,alias in aliases.items():
        alias=Path(alias);original=Path(report['results'][tid]['artifact']['path']);before=original.read_bytes()
        assert alias.parent.name=='fmu' and alias.is_file() and not alias.is_symlink()
        assert alias.read_bytes()==before
        alias.write_bytes(b'rebuilt legacy output')
        assert original.read_bytes()==before


def test_rejects_tampered_artifact_before_publishing_any_alias(tmp_path):
    cfg,report=setup(tmp_path);Path(report['results']['DT2']['artifact']['path']).write_bytes(b'changed')
    with pytest.raises(ValueError,match='identity changed'):publish_fmu_aliases(cfg,report)
    assert not (tmp_path/'DT1/fmu').exists()


def test_failed_build_does_not_replace_previous_published_outputs(tmp_path):
    cfg,report=setup(tmp_path);report['status']='FAIL'
    with pytest.raises(ValueError,match='accepted'):publish_fmu_aliases(cfg,report)
    assert not (tmp_path/'DT1/fmu').exists()
