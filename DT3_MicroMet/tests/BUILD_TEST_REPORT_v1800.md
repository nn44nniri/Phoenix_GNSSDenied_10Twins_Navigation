# Build and regression test report — v20260803_1800

## Corrected behavior

The report generator no longer assumes that a requested MSL altitude must exactly equal one of the per-cell MSL values stored in the dataset.

- `--elevation-ground-level 100` selects the 100 m AGL layer exactly.
- `--elevation-sea-level <value>` now constructs a constant MSL plane independently for every cell and time.
- Exact vertical samples are reused.
- Intermediate levels are linearly interpolated per cell and time.
- Values outside sampled levels are linearly extrapolated from the nearest two levels and identified in hover metadata.
- If an MSL plane lies below local terrain, that cell is masked instead of causing a Python traceback.

## Regression tests

1. AGL 100 m: 672 valid rows, 28 cells, 24 times.
2. MSL 250 m: 672 valid rows using per-cell vertical extrapolation/interpolation.
3. MSL 100 m: 0 atmospheric rows are physically valid because every terrain cell is above 100 m MSL; 672 rows are retained as below-ground masks and the complete region polygon is still displayed.

The command that previously failed now completes and creates:

`reports/parameters_3d/micromet_2d_msl_100m.html`

The page explicitly states that the requested plane is below local terrain and marks affected cells.
