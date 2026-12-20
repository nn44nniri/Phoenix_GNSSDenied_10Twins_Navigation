# Architecture

```text
Logitech F310
  ├─ Left stick ───────────────┐
  ├─ Right stick ──────────────┤
  ├─ D-pad ── GUI only/default│
  ├─ LT/RT ─ throttle rate ────┤
  └─ A/B/X/Y/LB/RB ───────────┤
                               v
                    src/gui/phoenix_f310_gui.py
                               |
                    pymavlink MANUAL_CONTROL
                    SET_MODE / ARM-DISARM
                               |
                               v
                         ArduPlane SITL
                               |
                     Tailsitter controller
                               |
                         SIM_JSBSim backend
                               |
                               v
                            JSBSim
```

The Environment Adapter remains independent on a different MAVLink output.
