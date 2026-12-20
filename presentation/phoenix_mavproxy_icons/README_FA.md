# Phoenix VTOL display patch on MAVProxy map

This patch only changes the installation and display. The user's original five PNGs without changing the bytes
retained in `assets/`; Drive ID, size and SHA-256
`assets_manifest.json` are registered. The original `orengephoniex.png` name is retained and is referred to
The color `orange` is mapped.

## Complete installation

After loading the TDOC environment and determining the path of the installation archives:

```bash
bash "$TDDT_LAYER6_ROOT/scripts/install_flightstack_with_phoenix_icons.sh" \
  --base-dir "$TDDT_LAYER6_ROOT" --assets-dir "$TDDT_FLIGHTSTACK_ASSETS"
```

This entry first identifies the existing `install_flightstack_rev1.sh` installer with the same
Runs arguments and installs images after success.
And the hash bound model resources have not changed.

## Add a patch on existing PASS installation

```bash
bash "$TDDT_LAYER6_ROOT/scripts/install_flightstack_with_phoenix_icons.sh" \
  --base-dir "$TDDT_LAYER6_ROOT" --icons-only
```

This mode first checks Map/Console dependencies with the previous tool; then
Installs images. does not have reset, tutorial, download, build or modify KStore.
The rerun is idempotent and the matched file is not re-written.

## Map and View Domain

| Color MAVProxy | Original Phoenix file |
| --- | --- |
| red | redphoniex.png |
| green | greenphoniex.png |
| blue | bluephoniex.png |
| purple | purplephoniex.png |
| orange | orengephoniex.png |

For each color, aircraft aliases `plane`, `copter`, `heli`, `singlecopter` and
The `blimp` are fitted with the same image: the 25 alias aircraft and five explicit names
`COLORphoenix.png`. So choose the type of aircraft from HEARTBEAT or fallback
The position display does not return the general shape of the aircraft/quadcopter.
Bundle; other aircraft of a multi-vehicle session will have the same artwork.
HOME, waypoint, markers, car and boat icon do not change.

Existing path `layer6.native_panels` displays physical position with green icon;
`greenplane.png` or alias aircraft type reaches Phoenix green image. Coordinates, rotations
Heading, trail, follow and the meaning of colors are retained. SIM_STATE continues to display
and is evaluation and does not enter into navigation MESA.

## Installation environment and review

In the installed moved, shebang the `bin/mavproxy.py` file to the old environment outside the bundle
The installer just connected the shebang line to Python's native environment.
The launcher body and MAVProxy source do not change.
Native designated or stop with MAVProxy external import.

Review without writing:

```bash
bash "$TDDT_LAYER6_ROOT/scripts/install_flightstack_with_phoenix_icons.sh" \
  --base-dir "$TDDT_LAYER6_ROOT" --check-icons
```

In addition to hash images, the output pixels call the actual `mp_tile.mp_icon` for
Each 25 alias is matched to the source.
No. manifest install in `FlightStack/runtime/phoenix_map_icons/INSTALL_MANIFEST.json`
And the previous bytes of the replaced files in `backups/` are retained the same folder.

## Stability and Reinstallation

The original source and installer are inside the bundle.
does not delete, does not return images. If Native environment deletes or MAVProxy
be reinstalled/upgraded, repeat the installation step of the images.
Automate the step; calling the old installer directly does not.

To maintain the accepted prior, the test does not perform this patch reset or rebuild the model;
There is no claim of a new reset execution. No compiled component has been changed and rebuild
No need for this patch.

## Online Enforcement and Evidence

From the TDOC branch:

```bash
source configs/environment_fixed.sh
"$PYTHON" scripts/run_online_with_reports.py --config configs/tdoc.yaml
```

This input executes the canonical command without redirecting/destination. Reports and
Images of the six panels are recorded in `reports/online/runs/<run-id>/`. Check PNG or
Opening the window, not flying PASS alone; Native result and independent evaluation are recorded separately
Test evidence is patched in `integration_phoenix_icons_20261106/`.
