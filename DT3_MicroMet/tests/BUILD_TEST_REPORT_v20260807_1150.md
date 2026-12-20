# Build/Test Report — climate_twin_v20260807_1150

## Scope

The climate twin terrain path was aligned with the common TDDT terrain truth. No MicroMet or MicroMet-3DW equation was changed.

## Terrain contract

`terrain_obstacles.tif` is sampled by the Python/FMI adapter:

- elevation from band 1;
- slope from band 2;
- aspect from band 3;
- DEM gradients and curvature from band 1.

The FMU remains native and file-system independent; sampled terrain scalars are passed through FMI.

## Regression checks

1. Point estimate at 100 m AGL using an 8-band projected synthetic terrain fixture:
   - terrain source: shared `terrain_obstacles.tif`;
   - sampled slope: 12.5 deg;
   - sampled aspect: 225 deg;
   - FMU output slope/aspect matched the terrain bands;
   - curvature was non-zero and DEM-derived;
   - `MSL - ground - AGL = 0.0 m`.
2. Evaluation path: 9 points x 6 sampled forecast times x 7 parameters = 378 records; PASS.
3. Dataset builder: shared terrain used for every horizontal cell; 96 output records in smoke configuration; PASS.
4. 3DW report: 25 horizontal points x 3 AGL levels = 75 vectors; slope/aspect sourced from bands 2/3 and curvature non-zero at all 75 records; PASS.
5. 3D report direct-FMU path: shared DEM overrides stale terrain metadata in the input dataset; PASS.
6. 2D report direct-FMU path: shared DEM support and strict terrain policy; PASS.
7. Native FMU SHA-256 is unchanged from the uploaded v20260807_1110 package.

## Compatibility behavior

TDDT-facing CLIs default to `require-dem`. The old Barnes/zero-terrain behavior is retained only when the user explicitly selects `--terrain-policy prefer-dem`.
