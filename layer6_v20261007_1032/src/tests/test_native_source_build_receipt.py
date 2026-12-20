"""A rebuilt Native executable must match its local source-build receipt."""
import hashlib
import json
import pytest
from layer6 import telemetry_source as sender


def make_source(tmp_path, monkeypatch):
    root = tmp_path / 'native'
    ap = root / 'FlightStack/ardupilot'
    source = ap / 'libraries/sender.cpp'
    source.parent.mkdir(parents=True)
    source.write_bytes(b'CONTROLLED_TEST_SENDER_SOURCE')
    binary = ap / sender.BINARY
    binary.parent.mkdir(parents=True)
    binary.write_bytes(b'\x7fELFCONTROLLED_TEST_EXECUTABLE_BYTES')
    monkeypatch.setattr(sender, 'PINS', {
        'libraries/sender.cpp': hashlib.sha256(source.read_bytes()).hexdigest(),
        sender.BINARY: '0' * 64,
    })
    return root, ap, source, binary


def test_fresh_build_is_verified_without_pin_to_another_machines_binary(tmp_path, monkeypatch):
    root, ap, _, _ = make_source(tmp_path, monkeypatch)
    assert not sender.native_source_contract(root)['deployment_verified']
    sender.record_source_build(root)
    result = sender.native_source_contract(root)
    assert result['deployment_verified']
    assert result['build_provenance'] == 'local_source_build_receipt'
    assert not result['peer_attested'] and not result['GNSS_denied_estimator_verified']


def test_changed_binary_does_not_reuse_build_receipt(tmp_path, monkeypatch):
    root, _, _, binary = make_source(tmp_path, monkeypatch)
    sender.record_source_build(root)
    binary.write_bytes(b'\x7fELFCHANGED_TEST_BINARY')
    assert not sender.native_source_contract(root)['deployment_verified']


def test_changed_sender_source_is_rejected_even_with_existing_receipt(tmp_path, monkeypatch):
    root, _, source, _ = make_source(tmp_path, monkeypatch)
    sender.record_source_build(root)
    source.write_bytes(b'CHANGED_TEST_SENDER')
    assert not sender.native_source_contract(root)['deployment_verified']
    with pytest.raises(ValueError, match='source differs'):
        sender.record_source_build(root)


def test_invalid_or_deleted_receipt_cannot_qualify_a_rebuilt_binary(tmp_path, monkeypatch):
    root, ap, _, _ = make_source(tmp_path, monkeypatch)
    sender.record_source_build(root)
    receipt = ap / sender.BUILD_RECEIPT
    receipt.write_text('{invalid')
    assert not sender.native_source_contract(root)['deployment_verified']
    receipt.unlink()
    assert not sender.native_source_contract(root)['deployment_verified']
