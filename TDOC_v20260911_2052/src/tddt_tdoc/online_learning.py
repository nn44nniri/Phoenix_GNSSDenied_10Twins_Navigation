"""Versioned model-only learning across Online episodes; Offline is immutable."""
from copy import deepcopy
import json
import math
from pathlib import Path
from .model_compatibility import digest


def context(prior, binding):
    return {"offline_knowledge_hash": prior["knowledge_hash"],
            "model_id": binding["model_id"], "forcing_sha256": binding["forcing_file_sha256"]}


def load(runtime, identity):
    path = Path(runtime)/"knowledge/online/latest.json"
    if not path.exists(): return None
    value = json.loads(path.read_text())
    if digest({k:v for k,v in value.items() if k!="knowledge_hash"}) != value.get("knowledge_hash"):
        raise ValueError("Online learned-state hash mismatch")
    if value["context"] != identity: return None
    if any(not math.isfinite(float(v)) for v in value["phase_power_bias_W"].values()):
        raise ValueError("Nonfinite Online learned state")
    for vector in value.get("phase_disturbance_ned_m_s2", {}).values():
        if len(vector)!=3 or any(not math.isfinite(float(v)) or abs(float(v))>2. for v in vector):
            raise ValueError("Invalid bounded motion-model prior")
    return value


def apply(prior, state):
    result = deepcopy(prior)
    if state:
        result["phase_power_bias_W"].update(state["phase_power_bias_W"])
        result["online_phase_power_names"] = list(state["phase_power_bias_W"])
        result["online_knowledge_consumed"] = {k:state[k] for k in ("knowledge_hash","run_id","generation")}
    return result


def seed_motion_prior(model, state, seeded, phase):
    """Warm-start once; qualified live feedback keeps ownership thereafter."""
    if not state or seeded or model.get('feedback_version',0)>0:return
    vector=state.get('phase_disturbance_ned_m_s2',{}).get(phase)
    if vector is not None:model['disturbance_ned_m_s2']=list(vector)
    seeded.add(phase)


def save(runtime, identity, parent, run_id, updates, mission_status, motion_updates=None):
    # Only values actually consumed from qualified Layer7 feedback are accepted.
    if not updates and not motion_updates: return None
    motion = dict((parent or {}).get("phase_disturbance_ned_m_s2", {}))
    motion.update({phase:item["disturbance_ned_m_s2"] for phase,item in (motion_updates or {}).items()})
    for value in motion.values():
        if len(value)!=3 or any(not math.isfinite(float(v)) or abs(float(v))>2. for v in value):
            raise ValueError("Invalid bounded motion-model update")
    phases = dict((parent or {}).get("phase_power_bias_W", {}))
    phases.update({phase:float(item["power_bias_W"]) for phase,item in updates.items()})
    if any(not math.isfinite(v) for v in phases.values()): raise ValueError("Nonfinite Online update")
    value = {"schema":"DEC-online-model-learning-v1", "context":identity,
             "run_id":run_id, "generation":(parent or {}).get("generation",0)+1,
             "parent_hash":(parent or {}).get("knowledge_hash"), "mission_status":mission_status,
             "phase_power_bias_W":phases, "qualified_consumed_feedback":deepcopy(updates),
             "phase_disturbance_ned_m_s2":motion, "qualified_consumed_motion_feedback":deepcopy(motion_updates or {}),
             "scope":"Electrical hold bias and bounded sensor-only disturbance model; no navigation truth, actuation authority or Offline rewrite"}
    value["knowledge_hash"] = digest(value)
    folder = Path(runtime)/"knowledge/online"; folder.mkdir(parents=True,exist_ok=True)
    runs = folder/"runs"; runs.mkdir(exist_ok=True)
    text = json.dumps(value,indent=2,allow_nan=False)+"\n"
    with (runs/(run_id+".json")).open("x") as stream: stream.write(text)
    latest = folder/"latest.json"; temp = folder/"latest.json.tmp"
    temp.write_text(text);temp.replace(latest)
    return value
