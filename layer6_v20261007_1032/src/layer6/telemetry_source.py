"""Pinned local sender semantics for R5.03; no remote-peer attestation."""
import hashlib
import json
import os
import tempfile
from pathlib import Path

PINS={'libraries/GCS_MAVLink/GCS_Common.cpp': '6a2240bb47b287abab6c1b2b16356dc5bdd26e8a06e07db7f0761f57472118e8', 'ArduPlane/GCS_MAVLink_Plane.cpp': '6613576d08aacd6751e338f384ab39b875658be86023ed766ab2423d7033a09f', 'libraries/AP_AHRS/AP_AHRS.cpp': '5d7299be22da98843a7927d29ec6a5c4106c1630217c331204272dcf27a58c5c', 'libraries/AP_AHRS/AP_AHRS_View.cpp': 'f3be05925b889d027fbff2dfe3a5c2fbfa71e2a79bce1f615579d585b845ce5a', 'libraries/AP_Math/quaternion.cpp': '86f59857f0a1c7e853b19fe473340297ba271d2831d6da7496126fa73948c276', 'libraries/AP_NavEKF3/AP_NavEKF3_Outputs.cpp': 'f2214b959f986c39cf0ccf12def9601f169b33a6ba75c80802a4ca1787e62ca3', 'libraries/AP_InertialSensor/AP_InertialSensor_Backend.cpp': '9618e915e155b8f17c7ef2ede4d779c308fb49a000cf47465c499e21c0ac1987', 'modules/mavlink/message_definitions/v1.0/common.xml': 'fbac92d0689c9b1bc03b49ebc5cdf989f3fc23026c3c856f7224e4b9af1b5f53', 'modules/mavlink/message_definitions/v1.0/ardupilotmega.xml': '8cff0bf2ae5bec60d16118bf37e1ec6e9f55f54aecc486df0b18f89977479047', 'build/sitl/bin/arduplane': '10a83f766e0f709239b9dba312af7c596437652f64165552e54bd41bfd2df2b1', 'libraries/AP_AHRS/AP_AHRS_SIM.cpp': 'b5530729f799b277f38bdd6dc451edaf7b24ec1208ecd8e9feb4e2e1cf3d5ad4', 'libraries/AP_AHRS/AP_AHRS_Backend.h': 'dae52844052c38d068f4ec6476d5037affaadbd62fc872f43bbb8055df5f2535', 'ArduPlane/tailsitter.cpp': '6a6023cfbcd456f56d19c7d22fd2d5e1d3b056a3804640df96455ab434b57467', 'ArduPlane/quadplane.cpp': '4bf1946ed0c211da57be85a432116d4f1923d4240705bf3922723957ff00d99a', 'Tools/autotest/default_params/phoenix_v3.parm': 'e030ab28268e4fe33451b73ca64b6dcbec44a7732e0854e67eaecf153c90d4cc', 'libraries/SITL/SIM_JSBSim.cpp': 'be722fd9ca0842468af5442e273bc35214800427fad1467176a0ca0522452118', 'libraries/SITL/SIM_JSBSim.h': '265ac98833293b696989aea2990c226244d48c928a42d9ec77e9a4c262c47005', 'libraries/SITL/SIM_JSBSimBodyRates.h': '756e5dbc0a7b8501ed02555c5283a0bc49e07d359b78daa5c210687b8f55164e'}


BINARY = 'build/sitl/bin/arduplane'
BUILD_RECEIPT = 'build/sitl/phoenix_source_build.json'


def record_source_build(root=None):
    """Record a successful local Waf build against unchanged sender source pins.

    Call only after Waf returns success. This is local build provenance, not
    remote attestation or flight qualification. Reset deletes this build receipt.
    """
    root = Path(root or os.environ.get('TDDT_LAYER6_ROOT') or Path(__file__).resolve().parents[2])
    ap = root / 'FlightStack/ardupilot'
    sources = {name: expected for name, expected in PINS.items() if name != BINARY}
    for name, expected in sources.items():
        if hashlib.sha256((ap / name).read_bytes()).hexdigest() != expected:
            raise ValueError('Native sender source differs from declared semantics: ' + name)
    raw = (ap / BINARY).read_bytes()
    if not raw.startswith(b'\x7fELF'):
        raise ValueError('Native build did not produce an ELF executable')
    receipt = {'schema': 'Phoenix-local-native-source-build-v1',
               'source_sha256': sources, 'binary_path': BINARY,
               'binary_sha256': hashlib.sha256(raw).hexdigest(),
               'build_command': 'waf plane', 'peer_attested': False}
    target = ap / BUILD_RECEIPT
    fd, temporary = tempfile.mkstemp(prefix='.phoenix-build-', dir=target.parent)
    try:
        with os.fdopen(fd, 'w') as stream:
            json.dump(receipt, stream, indent=2); stream.write('\n')
        os.replace(temporary, target)
    finally:
        if os.path.exists(temporary): os.unlink(temporary)
    return receipt


def _matches_local_build(ap, actual):
    try:
        receipt = json.loads((ap / BUILD_RECEIPT).read_text())
        sources = {name: expected for name, expected in PINS.items() if name != BINARY}
        return (receipt.get('schema') == 'Phoenix-local-native-source-build-v1'
                and receipt.get('source_sha256') == sources
                and all(actual.get(name) == expected for name, expected in sources.items())
                and receipt.get('binary_path') == BINARY
                and actual.get(BINARY) is not None
                and receipt.get('binary_sha256') == actual[BINARY])
    except (OSError, ValueError, TypeError, AttributeError):
        return False


def native_source_contract(root=None):
    root=Path(root or os.environ.get('TDDT_LAYER6_ROOT') or Path(__file__).resolve().parents[2])
    ap=root/'FlightStack/ardupilot';actual={};errors=[]
    for name,expected in PINS.items():
        try:value=hashlib.sha256((ap/name).read_bytes()).hexdigest()
        except OSError:value=None
        actual[name]=value
        if value!=expected:errors.append(name)
    local_build = _matches_local_build(ap, actual)
    if local_build and BINARY in errors: errors.remove(BINARY)
    identity_pins = {**PINS, BINARY: actual[BINARY]} if local_build else PINS
    identity=hashlib.sha256(json.dumps(identity_pins,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    return {'schema':'Layer6-local-sender-contract-r5.03-v1','contract_id':identity,
        'deployment_verified':not errors,'mismatched_files':errors,'observed_sha256':actual,
        'build_provenance':'local_source_build_receipt' if local_build else 'legacy_pinned_binary',
        'default_AHRS_EKF_TYPE':3,'default_backend':'AP_NavEKF3 (configuration; health requires runtime evidence)','GNSS_denied_estimator_verified':False,
        'scope':'pinned_local_ArduPilot_sender_semantics','peer_attested':False,
        'imu_frame':'BODY_FRD','attitude_frame':'BODY_FRD_TO_NED',
        'quaternion_order':'wxyz','display_offset_applied_to_body':False,
        'body_rate_transport':'JSBSim SOCKET native p/q/r v1 matched to FlightGear frame; no Euler inversion',
        'electrical_model_revision':'Phoenix-electrical-v2-source-profile; simulator only, not hardware qualification',
        'body_rate_frame':'BODY_FRD','body_rate_unit':'rad/s'}


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description='Record provenance after a successful local Native source build')
    parser.add_argument('--record-build', action='store_true', required=True)
    parser.parse_args()
    print(json.dumps(record_source_build(), indent=2))
