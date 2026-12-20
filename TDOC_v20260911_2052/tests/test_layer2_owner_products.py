"""No domain sources, FMU aliases or profile binaries are owned by the common package."""
import json
from pathlib import Path
from tddt_tdoc.config import TDOCConfig
from tddt_tdoc.dec_build import built_artifacts

ROOT=Path(__file__).resolve().parents[2]


def test_legacy_common_directory_and_domain_aliases_are_absent():
    assert not (ROOT/'twins_layer2_v20260820_1233').exists()
    common=ROOT/'layer2_common'
    assert common.is_dir() and not common.is_symlink()
    assert not (common/'fmus').exists()
    assert not (common/'src/mesa').exists() and not (common/'src/wingmpet').exists()
    assert (common/'src/common/fmi2_runtime.cpp').is_file()


def test_all_profile_fmus_and_build_products_are_in_their_domain_owners():
    cfg=TDOCConfig.from_yaml(ROOT/'TDOC_v20260911_2052/configs/tdoc.yaml',profile='dec_tddt_10twin')
    owners={v['twin_id']:ROOT/v['directory'] for v in json.loads((cfg.package_root/'configs/twin_layout.json').read_text())['twins']}
    artifacts=built_artifacts(cfg)
    assert set(artifacts)==set(owners)
    for twin,artifact in artifacts.items():
        path=Path(artifact['path']).resolve()
        assert path.is_file() and path.is_relative_to(owners[twin]/'fmus/profiles/dec_tddt_10twin')
        assert (owners[twin]/'build/profiles/dec_tddt_10twin/CMakeCache.txt').is_file()
