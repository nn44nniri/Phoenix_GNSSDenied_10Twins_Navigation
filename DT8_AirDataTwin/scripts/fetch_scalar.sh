#!/bin/sh
# Optional acquisition; uses curl, git and Python 3, not required for runtime.
set -eu
cd "$(dirname "$0")/.."
tmp=$(mktemp); trap 'rm -f "$tmp"' EXIT
url=https://raw.githubusercontent.com/nn44nniri/TDDT_phoenixdrone_navigation_GPSdenied/main/integration_realtime_20261104_1855/attempt20_full_route/native_session/origin_bootstrap_wire.jsonl
curl --fail --location --silent --show-error "$url" -o "$tmp"
[ "$(git hash-object "$tmp")" = e7762bdf372fde5936154d515d6078016f757d07 ] || { echo 'Source blob changed; refusing replay' >&2; exit 1; }
python3 - "$tmp" <<'PY'
import csv,json,sys,hashlib
with open(sys.argv[1]) as src,open('data/scalar_replay.downloaded.csv','w',newline='') as dst:
 w=csv.writer(dst);w.writerow(['receive_monotonic_s','airspeed_reported_m_s','wire_sha256'])
 for line in src:
  r=json.loads(line)
  if r['type']=='VFR_HUD':
   assert hashlib.sha256(bytes.fromhex(r['wire_hex'])).hexdigest()==r['wire_sha256']
   w.writerow([r['received_monotonic'],r['data']['airspeed'],r['wire_sha256']])
PY
