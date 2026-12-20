#!/usr/bin/env python3
"""Package fresh resources into already compiled FMUs; never invoke a compiler."""
from copy import deepcopy
from datetime import datetime, timezone
import json
from pathlib import Path
import tempfile
import uuid
from zipfile import ZipFile

from fmpy import extract, read_model_description
from fmpy.fmi2 import FMU2Slave
from fmpy.validation import validate_fmu
from tddt_tdoc.config import TDOCConfig
from tddt_tdoc.dec_build import file_hash, load_registry, package_fmu, source_identity, publish_fmu_aliases

root = Path(__file__).resolve().parents[1]
cfg = TDOCConfig.from_yaml(root / "TDOC_v20260911_2052/configs/tdoc.yaml", profile="dec_tddt_10twin")
cfg.activate_profile_environment()
pointer = cfg.runtime_root / "dec_build_latest.json"
previous_path = Path(json.loads(pointer.read_text())["report"])
previous = json.loads(previous_path.read_text())
if previous["status"] != "PASS":
    raise RuntimeError("An accepted pre-download source build is required")
run_id = "build-" + uuid.uuid4().hex
output = cfg.path_value("TDDT_TWINS_ROOT", required=True) / "build/dec_profiles" / cfg.profile / "qualification" / run_id
output.mkdir(parents=True)
report = deepcopy(previous)
report.update(run_id=run_id, started_at=datetime.now(timezone.utc).isoformat(),
              packaging_only=True, compiler_invoked=False, source_build_report=str(previous_path))
for entry in load_registry(cfg)["twins"]:
    tid = entry["twin_id"]
    if tid not in cfg.get("architecture.twin_ids", []):
        continue
    owner = cfg.path_value(entry["root_env"], required=True)
    before = previous["results"][tid]
    current = source_identity(owner)
    changed = {p for p in set(current) | set(before["source_identity"])
               if current.get(p) != before["source_identity"].get(p)}
    forbidden = [p for p in changed if "/tep/" not in p and "/validation/" not in p
                 and not p.startswith("climate_dataset/")]
    if forbidden:
        raise RuntimeError(f"{tid}: source/config changed after compilation: {forbidden}")
    binary = owner / "build/profiles" / cfg.profile / (entry["model_identifier"] + ".so")
    with ZipFile(before["artifact"]["path"]) as archive:
        old_binary = archive.read("binaries/linux64/" + entry["model_identifier"] + ".so")
    if binary.read_bytes() != old_binary:
        raise RuntimeError(f"{tid}: compiled binary changed after the accepted build")
    destination = owner / "fmus/profiles" / cfg.profile / run_id / (entry["model"] + ".fmu")
    destination.parent.mkdir(parents=True)
    row = report["results"][tid]
    row["source_identity"] = package_fmu(entry, owner, binary.parent, destination)
    errors = validate_fmu(str(destination))
    if errors:
        raise RuntimeError(f"{tid}: FMU XSD validation failed: {errors}")
    with tempfile.TemporaryDirectory() as temporary:
        md = read_model_description(str(destination), validate=True)
        extract(str(destination), temporary)
        slave = FMU2Slave(guid=md.guid, unzipDirectory=temporary, modelIdentifier=md.coSimulation.modelIdentifier)
        slave.instantiate()
        slave.freeInstance()
    row["compilation_reused_from"] = str(previous_path)
    row["artifact"] = {"path": str(destination), "sha256": file_hash(destination), "bytes": destination.stat().st_size,
                       "fmi_version": md.fmiVersion, "model_identifier": md.coSimulation.modelIdentifier}
report["scope"] = "Resource packaging, XSD and independent FMI load; compilation/CTest evidence reused from the accepted pre-download build"
publish_fmu_aliases(cfg, report)
(output / "BUILD_REPORT.json").write_text(json.dumps(report, indent=2) + "\n")
pointer.write_text(json.dumps({"report": str(output / "BUILD_REPORT.json"), "run_id": run_id}, indent=2))
print(json.dumps({"status": "PASS", "compiler_invoked": False, "packaged_twins": len(report["results"]), "report": str(output / "BUILD_REPORT.json")}, indent=2))
