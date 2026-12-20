"""Restore a tiny synthetic archive; never exercise rollback against project data."""
import hashlib
import io
import json
import shutil
import subprocess
import tarfile
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parents[2]
RESTORE = ROOT / "docs/dec_tddt_10/bundle_optimization/restore_history.py"


@pytest.mark.parametrize("case", ["absent", "occupied", "corrupt", "relocated"])
def test_history_restore_verifies_archive_and_refuses_overwrite(tmp_path, case):
    (tmp_path / "TDOC_v20260911_2052").mkdir()
    script = tmp_path / "docs/restore_history.py"
    script.parent.mkdir()
    shutil.copy2(RESTORE, script)
    content = b"synthetic restoration fixture\n"
    tree = "integration_dec_tddt_10/prior_archives/fixture" if case == "relocated" else "integration_fixture"
    name = tree + "/data.txt"
    destination = "docs/dec_tddt_10/prior_archives/fixture/data.txt" if case == "relocated" else name
    tar_bytes = io.BytesIO()
    with tarfile.open(fileobj=tar_bytes, mode="w") as tar:
        item = tarfile.TarInfo(name)
        item.size = len(content)
        tar.addfile(item, io.BytesIO(content))
    compressed = subprocess.run(["zstd", "-q", "-c"], input=tar_bytes.getvalue(), capture_output=True, check=True).stdout
    archive = tmp_path / "fixture.tar.zst"
    archive.write_bytes(compressed)
    manifest = {"archive": archive.name, "archive_sha256": hashlib.sha256(compressed).hexdigest(),
                "original_tree": tree, "members": {name: {"sha256": hashlib.sha256(content).hexdigest()}}}
    (tmp_path / "manifest.json").write_text(json.dumps(manifest))
    if case == "occupied":
        (tmp_path / "integration_fixture").mkdir()
        (tmp_path / name).write_bytes(b"user data")
    if case == "corrupt":
        archive.write_bytes(compressed + b"corruption")
    outcome = subprocess.run([__import__("sys").executable, str(script), "manifest.json"], cwd=tmp_path, capture_output=True)
    if case in ("absent", "relocated"):
        assert outcome.returncode == 0, outcome.stderr
        assert (tmp_path / destination).read_bytes() == content
        if case == "relocated": assert not (tmp_path / "integration_dec_tddt_10").exists()
    else:
        assert outcome.returncode != 0
        if case == "occupied":
            assert (tmp_path / name).read_bytes() == b"user data"
        else:
            assert not (tmp_path / "integration_fixture").exists()
