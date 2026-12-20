"""The selected profile must apply executable policy, without changing baseline."""
from pathlib import Path
from tddt_tdoc.config import TDOCConfig

CONFIG = Path(__file__).parents[1] / "configs/tdoc.yaml"


def test_profile_stationary_calibration_and_storage_are_independent(monkeypatch):
    monkeypatch.delenv("TDDT_PROFILE", raising=False)
    legacy = TDOCConfig.from_yaml(CONFIG, profile="legacy")
    dec = TDOCConfig.from_yaml(CONFIG, profile="dec_tddt_10twin")
    baseline = TDOCConfig.from_yaml(CONFIG, profile="baseline_3twin")
    assert dec.get("tdoc.realtime.stationary_calibration_s") == 300.0
    assert dec.get("tdoc.realtime.additional_gyro_bias_policy") == "statistically_supported_residual"
    assert baseline.get("tdoc.realtime.additional_gyro_bias_policy", "measured_mean") == "measured_mean"
    assert baseline.get("tdoc.realtime.stationary_calibration_s") == legacy.get("tdoc.realtime.stationary_calibration_s") == 60.0
    assert dec.runtime_root != baseline.runtime_root
    assert dec.reports_root != baseline.reports_root
    assert dec.get("tdoc.realtime.gps_enabled", False) is False
    assert "TDDT_PROFILE" not in __import__("os").environ
