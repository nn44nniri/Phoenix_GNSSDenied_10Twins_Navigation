#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
ROOT="${1:-reproduction_$(date +%Y%m%d_%H%M%S)}"
if [[ -e "$ROOT" ]]; then echo "Refusing to overwrite existing output $ROOT" >&2; exit 1; fi
mkdir -p "$ROOT/extension_runs" "$ROOT/field_runs" "$ROOT/reports"
for c in dem phoenix verification; do
 /usr/bin/time -v -o "$ROOT/${c}_time.log" build/ffd_eort run --config configs/$c.cfg --root "$ROOT" >"$ROOT/${c}_run.log" 2>&1
 build/ffd_eort report --case "$c" --root "$ROOT" --output "$ROOT/reports/$c.html"
done
/usr/bin/time -v -o "$ROOT/extension_runs/dem_time.log" build/ffd_eort run --config configs/dem.cfg --root "$ROOT/extension_runs" --advection UPWIND --surface-heat 30 --roughness .1 --sponge .1 --sponge-width 200 --inlet-amplitude .2 --inlet-period 10 --sound-speed 340 --duration 2 >"$ROOT/extension_runs/dem_run.log" 2>&1
/usr/bin/time -v -o "$ROOT/extension_runs/phoenix_time.log" build/ffd_eort run --config configs/phoenix.cfg --root "$ROOT/extension_runs" --advection UPWIND --sponge 1 --sponge-width .12 --inlet-amplitude .05 --inlet-period 1 --sound-speed 340 >"$ROOT/extension_runs/phoenix_run.log" 2>&1
for c in dem phoenix; do
 /usr/bin/time -v -o "$ROOT/field_runs/${c}_time.log" build/ffd_eort run --config configs/${c}_fields.cfg --root "$ROOT/field_runs" >"$ROOT/field_runs/${c}_run.log" 2>&1
 build/ffd_eort report --case "$c" --root "$ROOT/field_runs" --output "$ROOT/reports/${c}_fields.html"
 build/ffd_eort report --case "$c" --root "$ROOT/extension_runs" --output "$ROOT/reports/${c}_extensions.html"
done
