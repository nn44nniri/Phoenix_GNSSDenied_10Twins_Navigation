#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
for OWNER in DT1_MESA_NAV DT2_WingMPET; do
    cmake -S "$ROOT/../$OWNER" -B "$ROOT/../$OWNER/build/native" -DCMAKE_BUILD_TYPE=Release
    cmake --build "$ROOT/../$OWNER/build/native" -j2
done
"${PYTHON:-python3}" "$ROOT/scripts/package_fmus.py"
