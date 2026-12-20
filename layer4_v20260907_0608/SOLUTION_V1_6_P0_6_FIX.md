# Solution v1.6 — P0-6 physical scalar airspeed invariant

## Scope

This patch addresses only solution_v1 P0-6 in Layer4. P0-1 through P0-5 remain preserved. P0-7 and later defects are intentionally unchanged.

## Defect

The reference affine qLPV model represented `airspeed_m_s` as a scalar physical speed but allowed negative propagation through the action row

```text
A[airspeed,airspeed] = 1
Ba[airspeed,:]       = [0.3,0,0,0,0.7]
```

so negative hypothetical `delta_airspeed_m_s` could produce nonphysical negative scalar airspeed inside prediction/objective calculations.

## Controlled fix

1. `QLPVModel.project_physical_state()` enforces the intrinsic domain `airspeed_m_s >= 0` immediately after qLPV propagation.
2. `SquareRootCubatureUQ` applies the same projection to propagated means while retaining conservative covariance propagation.
3. `PeriodicTubeMPC` warm-start forward propagation uses the same state projection.
4. In `transition_forward`, only while entry airspeed is below the existing terminal transition target, the hypothetical Layer4 action bound is narrowed to `delta_airspeed_m_s >= 0`.
5. Negative delta-airspeed authority remains unchanged in other phases and after the transition terminal target is already reached.
6. WingMPET Full-Fidelity verification is unchanged and remains mandatory.
7. The qLPV coefficients remain reference coefficients requiring offline aircraft-specific fit/validation; this patch enforces a physical-domain invariant rather than claiming coefficient calibration.

## Safety boundary

This is a predictor/optimization-domain correction, not a post-hoc feasibility clamp and not an actuator command. Signed vector components `Va_*`, `Vg_*`, and `W_*` remain signed; only the scalar physical magnitude `airspeed_m_s` is projected.
