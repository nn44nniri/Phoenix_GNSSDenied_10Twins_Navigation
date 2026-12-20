# Connection to ArduPilot-embedded JSBSim

## No-patch mode (implemented by this package)

The adapter deliberately does **not** open JSBSim's TCP control port. ArduPilot's current `libraries/SITL/SIM_JSBSim.cpp` owns that connection. It launches `JSBSim` as a child process, creates a TCP input/control port (`5505 + 10*instance`) and a UDP FlightGear-FDM output port (`5504 + 10*instance`).

Runtime path:

```
ERA5 + current aircraft lat/lon/time
        |
        v
phoenix-env runtime
        |
        | MAVLink PARAM_SET: SIM_WIND_SPD / SIM_WIND_DIR
        v
ArduPilot SITL
        |
        | sitl_input.wind
        v
SIM_JSBSim.cpp
        |
        | existing owned TCP control socket
        | set atmosphere/psiw-rad
        | set atmosphere/wind-mag-fps
        v
JSBSim child process
```

This avoids two writers competing for the same JSBSim TCP input stream.

## DEM behavior

The current ArduPilot JSBSim backend does not read the supplied Copernicus raster. In this no-patch package the DEM is used for deterministic HOME MSL altitude, destination terrain altitude, boundary/safety monitoring and mission generation. It is **not claimed** to alter JSBSim physical ground contact dynamically.

JSBSim itself exposes writable terrain elevation (`position/terrain-elevation-asl-ft`), but ArduPilot's stock `SIM_JSBSim.cpp` does not forward a custom DEM value to that property. A source-level backend extension would be required for true moving-terrain ground contact.

## Temperature / humidity behavior

ERA5 temperature and relative humidity are interpolated and exported to `runtime_environment.json` and runtime telemetry. The stock ArduPilot JSBSim connector does not currently forward these values. JSBSim has atmosphere setters/overrides, but using them in embedded mode requires extending `SIM_JSBSim.cpp` or moving to an externally controlled JSBSim process.

## Why not connect directly to port 5505?

Because `SIM_JSBSim.cpp` already owns the TCP control connection and sends actuator plus wind commands every integration step. A second writer is unsafe and can interleave commands. The supported no-patch bridge is therefore Adapter -> ArduPilot SITL -> existing SIM_JSBSim socket -> JSBSim.

## v2 runtime verification

The runtime adapter now treats `PARAM_SET` as incomplete until ArduPilot echoes the requested `SIM_WIND_SPD` / `SIM_WIND_DIR` through `PARAM_VALUE`. If this verification fails, runtime exits rather than continuing to print ERA5 values that are not actually active in SITL.

For the Phoenix multi-endpoint launcher, a dedicated bidirectional MAVLink endpoint such as `udpin:0.0.0.0:14551` is preferred over sharing MAVProxy's master TCP connection.
