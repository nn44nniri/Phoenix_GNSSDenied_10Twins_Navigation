# Problem 21 fix — Layer4 vertical_takeoff phase normalization

## Scope
This change addresses only issue 1 in `problems_2026_09_15_0910_problem20_fixed_v1.md`: the TDOC mission phase `vertical_takeoff` was not recognized by `VTOLProfile.limits()` and therefore fell through to the fixed-wing/cruise branch with `min_airspeed_m_s = 9.1`.

## Change
`VTOLProfile` now performs an explicit, narrow mission-phase-to-constraint-mode normalization:

- `vertical_takeoff -> takeoff`

The requested mission phase remains visible as `mode=vertical_takeoff`, while `constraint_mode=takeoff` records the aerodynamic constraint family used. This gives vertical takeoff the configured takeoff minimum airspeed (`0.0 m/s`) and hover/takeoff wind envelope instead of the cruise stall floor.

## Safety boundary
No fixed-wing threshold is relaxed. `climb`, `cruise`, `turn`, and `approach` retain the existing `9.1 m/s` stall floor. The known `transition_back` and `vertical_landing` alias defects are intentionally unchanged because they are separate follow-up issues in the problem report.

## Evidence
The problem20_fixed_v1 offline evidence reports vertical-takeoff predicted airspeed approximately `0..0.53 m/s`, which was previously rejected solely because the phase name selected the cruise constraint profile. Regression tests verify the corrected selection and preserve the existing fixed-wing behavior.
