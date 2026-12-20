import sys,pathlib,numpy as np
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'tools'))
from field_analysis import *
assert np.allclose(welford([[1,2,3],[3,4,5]])['covariance'],np.ones((3,3))*2)
assert welford([[1,0,0]])['covariance'] is None
assert welford([[-1,0,0],[1,0,0]])['TI_res'] is None
I=np.eye(3);Z=np.zeros((3,3));assert np.allclose(propagate(I,I,Z,2*I),5*I)
assert np.allclose(propagate(I,I,.5*I,2*I),7*I)
try:propagate(I,I,2*I,I);raise AssertionError('invalid joint covariance accepted')
except ValueError:pass
assert abs(bounds(1,2,3,4,5)-27)<1e-12
assert abs(gci(1.01,1.04,1.16,2)['observed_order']-2)<1e-12
assert gci(1,2,1,2) is None
r=reference_metrics([[1,2,3],[1,2,-2]],[[2,2,3],[1,3,2]],.1,[[0,0,0],[0,0,-3]],[[3,3,4],[3,3,0]])
assert r['vertical_sign_agreement']==.5 and r['interval_coverage'][2]==.5
assert abs(wave(.02,1,1)-.1)<1e-12
print('Welford, covariance with cross terms, PSD rejection, error bound, GCI, reference metrics and theoretical wave relation passed (synthetic fixtures only).')

assert np.allclose(ou_step([1,2,3],[0,0,0],[1,1,1],1,[0,0,0]),np.array([1,2,3])/math.e)
assert ages(3,2,10,8)=={'field_age_s':1,'receive_age_s':2,'lease':None}
try:ages(1,2);raise AssertionError('future field accepted')
except ValueError:pass
print('Optional local OU transition and age arithmetic: PASS (synthetic, no calibration or runtime lease).')
