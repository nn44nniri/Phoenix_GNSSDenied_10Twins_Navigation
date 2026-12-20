"""Canonical ownership and unchanged pre-migration domain physics."""
from pathlib import Path
from zipfile import ZipFile
import json,os,hashlib
import pytest
ROOT=Path(__file__).resolve().parents[2]
LAYOUT=json.loads((ROOT/'TDOC_v20260911_2052/configs/twin_layout.json').read_text())

@pytest.mark.parametrize('entry',LAYOUT['twins'],ids=lambda e:e['twin_id'])
def test_each_twin_has_a_real_source_directory_and_matching_environment_root(entry):
    path=ROOT/entry['directory'];assert path.is_dir() and not path.is_symlink()
    assert path.name.startswith(entry['twin_id']+'_') and (path/'CMakeLists.txt').is_file()
    assert Path(os.environ[entry['root_env']]).resolve()==path.resolve()
    assert list(path.rglob('*.cpp'))

@pytest.mark.parametrize('folder,model,old_domain',[('DT1_MESA_NAV','MESA_NAV','mesa'),('DT2_WingMPET','WingMPET','wingmpet')])
def test_domain_equations_match_pre_migration_build_and_distributed_fmu(folder,model,old_domain):
    with ZipFile(ROOT/folder/'fmus'/(model+'.fmu')) as z:
        assert z.read('sources/src/model.cpp')==(ROOT/folder/'src/model.cpp').read_bytes()
    before=json.loads((ROOT/'docs/dec_tddt_10/bundle_optimization/PRE_MIGRATION_SOURCE_IDENTITY.json').read_text())
    assert hashlib.sha256((ROOT/folder/'src/model.cpp').read_bytes()).hexdigest()==before['domain_cpp_sha256'][model]
    assert hashlib.sha256((ROOT/'layer2_common/src/common/fmi2_runtime.cpp').read_bytes()).hexdigest()==before['common_fmi_runtime_sha256']


def test_obsolete_root_twin_aliases_are_absent():
    aliases = ("DT9", "ffd_eort", "energy_twin", "PropulsionTwin", "terrain_twin", "airdata_twin", "landing_twin", "climate_twin_v20260911_0922")
    assert not [name for name in aliases if __import__("os").path.lexists(ROOT / name)]
    assert not list(ROOT.glob("integration_*"))
    assert (ROOT / "docs/dec_tddt_10").is_dir()
