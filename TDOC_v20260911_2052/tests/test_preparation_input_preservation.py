"""Shared TEP directory aliases must not disappear from input snapshots."""
import importlib.util
from pathlib import Path
import pytest


def test_directory_aliases_are_materialized_and_cycles_do_not_recurse(tmp_path):
    script=Path(__file__).parents[1]/"scripts/preserve_preparation_inputs.py"
    spec=importlib.util.spec_from_file_location("preserve_inputs",script)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    module.ROOT=tmp_path;module.INPUTS=("shared/resources",)
    source=tmp_path/"shared/resources";source.mkdir(parents=True)
    owner=tmp_path/"DT1/resources";owner.mkdir(parents=True)
    (owner/"knowledge.json").write_text('{"measured": true}')
    (source/"MESA_NAV").symlink_to(owner,target_is_directory=True)
    (owner/"cycle").symlink_to(source,target_is_directory=True)
    destination=tmp_path/"reports/inputs_before"
    module.preserve(destination)
    saved=destination/"shared/resources/MESA_NAV/knowledge.json"
    assert saved.is_file() and not saved.is_symlink()
    (owner/"knowledge.json").write_text('{"changed": true}')
    assert saved.read_text()=='{"measured": true}'
    with pytest.raises(FileExistsError):module.preserve(destination)
