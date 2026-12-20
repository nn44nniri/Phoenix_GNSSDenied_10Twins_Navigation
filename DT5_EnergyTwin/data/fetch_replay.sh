#!/bin/sh
set -eu
cd "$(dirname "$0")"
url='https://raw.githubusercontent.com/nn44nniri/TDDT_phoenixdrone_navigation_GPSdenied/main/TDOC_v20260911_2052/reports/online/runs/20261106_092359_103f0383/mission/ENERGY_HISTORY.csv'
curl --fail --location "$url" -o energy_history_full.csv
actual=$(git hash-object energy_history_full.csv)
[ "$actual" = fac1055714dc6cd4a14e9730e1709f2e2e6d6086 ] || { echo 'Source changed; inspect before reuse' >&2; exit 1; }
python3 generate_fixtures.py energy_history_full.csv
