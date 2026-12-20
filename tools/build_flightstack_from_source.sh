#!/usr/bin/env bash
# Build the delivered, already aligned sources; do not replace them with archives.
set -Eeuo pipefail
[[ "${TDDT_COMPILATION_ALLOWED:-1}" != 0 ]] || { printf 'Compilation is closed after the build phase.\n' >&2; exit 2; }
bundle="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
layer6="$bundle/layer6_v20261007_1032"
fs="$layer6/FlightStack"
system_python="${TDDT_BOOTSTRAP_PYTHON:-/usr/bin/python3}"
jobs="${TDDT_BUILD_JOBS:-4}"
for command in git cmake make g++ pkg-config xterm; do
    command -v "$command" >/dev/null || { printf 'Missing system prerequisite: %s\n' "$command" >&2; exit 2; }
done
"$system_python" -c 'import wx; print("System wxPython:", wx.version())'
native="$fs/ardupilot/venv-ardupilot-debian13"
"$system_python" -m venv "$native"
np="$native/bin/python"
"$np" -m pip install --upgrade pip setuptools wheel
if [[ -f "$bundle/tools/requirements-native-tested.txt" ]]; then
    "$np" -m pip install -r "$bundle/tools/requirements-native-tested.txt"
else
    "$np" -m pip install numpy lxml pyserial MAVProxy geocoder 'empy==3.3.4' \
        pexpect ptyprocess dronecan intelhex opencv-python Pillow \
        -r "$fs/phoenix_controller/requirements.txt"
fi
system_wx="$("$system_python" -c 'from pathlib import Path; import wx; print(Path(wx.__file__).parent)')"
native_site="$("$np" -c 'import site; print(site.getsitepackages()[0])')"
[[ -e "$native_site/wx" ]] || ln -s "$system_wx" "$native_site/wx"
"$np" -m pip check
"$system_python" -B "$bundle/tools/prepare_source_checkout.py" "$fs/ardupilot"
(
    cd "$fs/ardupilot"
    export PYTHON="$np"
    export PATH="$native/bin:$PATH"
    "$np" -B ./waf configure --board sitl --no-submodule-update
    "$np" -B ./waf plane -j "$jobs"
)
PYTHONPATH="$layer6/src" "$np" -B -m layer6.telemetry_source --record-build
cmake -S "$fs/jsbsim" -B "$fs/jsbsim/build" -DCMAKE_BUILD_TYPE=Release
cmake --build "$fs/jsbsim/build" -j "$jobs"
"$fs/jsbsim/build/src/JSBSim" --version
env_python="$fs/phoenix_environment_adapter_v2/.venv/bin/python"
"$system_python" -m venv "$fs/phoenix_environment_adapter_v2/.venv"
"$env_python" -m pip install -r "$fs/phoenix_environment_adapter_v2/requirements.txt"
"$env_python" -m pip install -e "$fs/phoenix_environment_adapter_v2"
PYTHONPATH="$layer6/src" "$np" -B -m layer6.replay_map --check-dependencies
"$np" -B "$bundle/presentation/phoenix_mavproxy_icons/install.py" --flightstack-dir "$fs"
printf 'FlightStack source builds and native map dependency check completed.\n'
