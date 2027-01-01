#!/usr/bin/env bash
# Complete Phoenix ten-twin workflow, using the existing canonical stage runner.
# Order: reset -> requirements -> source reference -> all ten FMUs ->
# ArduPlane/JSBSim -> Python layers -> internet data/datasets -> resource
# packaging/prototype -> Offline training/reports -> Online guidance/reports.
# All explicit compilation precedes environmental dataset downloads.
#
# Usage:
#   ./run_all.sh                 # Full run; keep generated results and reports.
#   ./run_all.sh --dry-run       # Print the plan without changing the bundle.
#   ./run_all.sh --reset-after   # Full run, followed by factory cleanup.
#   ./run_all.sh --help          # Existing workflow options, including resume.
set -Eeuo pipefail

bundle_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
cd -- "$bundle_dir"
exec "$bundle_dir/tddt" workflow "$@"
