"""A second gyro correction must be supported by ground measurements."""
import numpy as np
import pytest
from twins_fmi.realtime import gyro_residual_support


def fixture_data(offset):
    times=np.arange(10000)/100.
    batch_noise=np.repeat(np.tile([-1.,1.],50),100)*1e-5
    samples=np.tile(np.asarray(offset,float),(len(times),1))+batch_noise[:,None]
    return samples,times


def test_uncertain_filtered_residual_is_not_treated_as_known_bias():
    samples,times=fixture_data([2e-7,-3e-7,1e-7])
    mean,se,supported,count=gyro_residual_support(samples,times)
    assert count==100 and np.all(np.abs(mean)<3*se)
    assert not supported.any()


def test_supported_nonzero_offset_is_retained():
    samples,times=fixture_data([.003,-.004,.002])
    mean,se,supported,count=gyro_residual_support(samples,times)
    assert supported.all()
    np.testing.assert_allclose(mean,[.003,-.004,.002],atol=1e-12)


def test_too_few_batches_do_not_claim_independent_support():
    samples,times=fixture_data([.003,-.004,.002])
    assert not gyro_residual_support(samples[:300],times[:300])[2].any()


def test_unqualified_support_threshold_is_rejected():
    samples,times=fixture_data([0,0,0])
    with pytest.raises(ValueError):gyro_residual_support(samples,times,support_sigma=0)
