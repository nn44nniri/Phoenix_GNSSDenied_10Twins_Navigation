

After:

```bash
cd /media/p1/DigitalTwin/TDDT_navigation/TDOC/code/chatgpg/reference_v4/TDDT_integrated_fix_v4/TDOC_v20260911_2052
source configs/environment_fixed.sh
```

Install the build backend first:

```bash
$PYTHON -m pip install --upgrade pip setuptools wheel
```

Then install all the components that TDOC uses in preprocessing in **a transaction**:

```bash
$PYTHON -m pip install \
  -r "$TDDT_ORCHESTRATOR_ROOT/requirements.txt" \
  -r "$TDDT_BOULDER_ROOT/requirements.txt" \
  -r "$TDDT_SARG_PACKAGE_ROOT/requirements.txt" \
  -r "$TDDT_CLIMATE_ROOT/requirements.txt" \
  -r "$TDDT_LAYER3_ROOT/requirements.txt" \
  -r "$TDDT_LAYER4_ROOT/requirements.txt" \
  -r "$TDDT_LAYER5_ROOT/requirements.txt" \
  -r "$TDDT_LAYER7_ROOT/requirements.txt"
```

Specifically, the CRP/Map requirements file contains what you currently lack, including:

```text
requests
scikit-learn
scipy
geopandas
osmnx
pystac-client
planetary-computer
rich
```

Then install TDOC:

```bash
python -m pip install -e . --no-deps --no-build-isolation
```

To be sure:

```bash
python - <<'PY'
import setuptools.build_meta
import requests
import sklearn

print("setuptools.build_meta : OK")
print("requests              : OK")
print("scikit-learn          : OK")
PY
```

Then again:

```bash
./scripts/prepare_all.sh
```
Pre-prep with the next hour's 72 climate data instead of the next hour's 24, which is the default:
```bash
./scripts/prepare_all.sh --climate-hours 72
```


And in the end:

```bash
./scripts/prepare_all.sh --no-build
```

And perform it.

In the current version, the default offline tutorial execution is a stateful mission from origin to touchdown:

```bash
$TDDT_ORCHESTRATOR_ROOT/scripts/run_training_workflows.sh --offline
```

`--offline-max-cycles` Only the safety ceiling is the cycles, and the mission in touchdown Valid will terminate immediately. Report `MISSION_MANAGEMENT_DASHBOARD.html` In addition to the mission charts, Panel **Layer2/3/4/5 → TDOC Return Pulse / Error-Behavior** He also has; Each pulse with a cycle number, source, The situation transport, Library Run Time and Behavior payload It will be displayed. Full output of pulses in `EXTERNAL_LAYER_RETURN_PULSES.csv` and `EXTERNAL_LAYER_RETURN_PULSES.json.gz` It is stored.

`prepare_all.sh` makes the default 24 climate forcing clock:

```bash
./scripts/prepare_all.sh
```

For another horizon, for example 72 clock:

```bash
./scripts/prepare_all.sh --climate-hours 72
```

In this case `climate_dataset/openmeteo_72h.csv` is built and `tdoc_active_forcing.json` enables the same file for Layer2 and mission driver.

```bash
source configs/environment.sh
tddt-tdoc --config configs/tdoc.yaml reset
```



```bash
tddt-tdoc --config configs/tdoc.yaml reset \
  --refresh-external
```
There is also the new optional timeout:
```bash
tddt-tdoc --config configs/tdoc.yaml reset \
  --refresh-external \
  --refresh-timeout-s 3600
```
For example, refresh with 72-hour forwarding:

```bash
tddt-tdoc --config configs/tdoc.yaml reset \
  --refresh-external \
  --climate-hours 72
```
New Build FMU Switch

Two new switches have been added to the same CLI:

```bash
tddt-tdoc --config configs/tdoc.yaml reset \
  --refresh-external \
  --build-fmus
``` 
To build and then delete temporary artifacts:

```bash
tddt-tdoc --config configs/tdoc.yaml reset \
  --refresh-external \
  --build-fmus \
  --build-fmus-refresh
```
## Online Training: Cycle against Episode/mission

In version `TDOC_v20260911_2052`, the following option is only a ceiling on the number of consecutive iterations ONLINE_JSBSIM and the number of missions is not complete:

```bash
tddt-tdoc --config configs/tdoc.yaml train-online --online-cycles 100
```

Use the episode to repeat the full origin-to-destination mission:

```bash
tddt-tdoc --config configs/tdoc.yaml train-online \
  --online-episodes 100 \
  --online-max-cycles-per-episode 320
```
```bash
tddt-tdoc --config configs/tdoc.yaml train-online \
  --online-missions 1 \
  --online-max-cycles-per-episode-auto
```
```bash
python -m tddt_tdoc.cli \
  --config configs/tdoc.yaml \
  train-online \
  --reuse-existing-offline-knowledge \
  --online-cycles 100
```

Online training/guidance, no reset/refresh after offline:
```bash
python -m tddt_tdoc.cli \
  --config configs/tdoc.yaml \
  nav-online \
  --reuse-existing-offline-knowledge \
  --online-episodes 1 \
  --online-max-cycles-per-episode-auto
```

```bash
./scripts/run_online_guidance.sh --preflight-only

./scripts/run_online_guidance.sh \
  --online-episodes 1 \
  --online-max-cycles-per-episode-auto
```


--------------------------


$TDDT_INTEGRATED_ROOT/layer6_v20261007_1032/scripts/install_flightstack_rev2.sh --base-dir $TDDT_INTEGRATED_ROOT/layer6_v20261007_1032/ --assets-dir $TDDT_INTEGRATED_ROOT/layer6_v20261007_1032/essential_data/

