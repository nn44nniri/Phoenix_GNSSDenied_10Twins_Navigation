"""Body attitude uses the current received-wire projection, never GUI Euler view.

Migrated from the retired body_attitude.py/GUI-local parser to the existing
TelemetryReceiver -> project_status interface. No controller code is changed.
"""
import math
import pytest
from tddt_tdoc.adapters.layer6 import Layer6OnlineAdapter
from layer6.status import project_status
from test_r5_01_telemetry_receivers import wire_message
from test_r5_04_gui_status import make_link, sender


def quaternion(pitch, **changes):
    fields=dict(time_boot_ms=1000,q1=math.cos(pitch/2),q2=0.,q3=math.sin(pitch/2),q4=0.,
                rollspeed=.1,pitchspeed=.2,yawspeed=.3)
    fields.update(changes)
    return wire_message("ATTITUDE_QUATERNION",changes=fields)


def test_body_attitude_keeps_real_pitch_and_body_rates(sender):
    for pitch in (0.,math.radians(89.),math.radians(-89.)):
        state=project_status(make_link(sender,[quaternion(pitch)]))
        a=state["attitude"]
        assert a["pitch"]==pytest.approx(pitch,abs=2e-6)
        assert [a[k] for k in ("roll_rate","pitch_rate","yaw_rate")]==pytest.approx([.1,.2,.3])
        assert a["source"]=="MAVLink/ATTITUDE_QUATERNION"
        assert a["frame"]=="BODY_FRD_TO_NED"
        assert a["display_offset_applied_to_body"] is False


def test_invalid_quaternion_cannot_become_fresh_evidence(sender):
    for bad in (0.,float("nan")):
        state=project_status(make_link(sender,[quaternion(0.,q1=bad)]))
        assert state["attitude"] is None
        assert state["ages"]["ATTITUDE_QUATERNION"] is None


def test_display_attitude_cannot_authorize_native_readiness(sender):
    projection=project_status(make_link(sender))
    adapter=Layer6OnlineAdapter.__new__(Layer6OnlineAdapter)
    adapter._option=lambda key,default=None:True if key=="require_body_attitude_quaternion" else default
    state={"mavlink_connected":projection["connected"],"telemetry_age_s":projection["ages"],
           "attitude":projection["display_attitude"]}
    assert not adapter._fresh(state)
    state["attitude"]=projection["attitude"]
    assert adapter._fresh(state)
    state["telemetry_age_s"]["ATTITUDE_QUATERNION"]=3.
    assert not adapter._fresh(state)


def test_gui_raw_vtol_display_cannot_overwrite_body_state(sender):
    display=wire_message("ATTITUDE",changes={"time_boot_ms":1000,"roll":0.,"pitch":-math.pi/2,"yaw":0.})
    link=make_link(sender,[quaternion(0.),display]);state=project_status(link)
    assert state["attitude"]["pitch"]==0.
    assert state["attitude"]["source"]=="MAVLink/ATTITUDE_QUATERNION"
    assert state["display_attitude"]["pitch"]==pytest.approx(-math.pi/2)
    assert state["metadata"]["ATTITUDE_QUATERNION"]["wire_sha256"]
    assert state["metadata"]["ATTITUDE"]["wire_sha256"]
