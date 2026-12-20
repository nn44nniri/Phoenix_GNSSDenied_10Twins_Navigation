# GUI v4 input semantics

The GUI separates physical controls from pilot-command state.

- Left stick: raw/processed Roll and Pitch.
- Right stick: raw/processed X and Y, with X used as Yaw.
- D-pad: separate hat visualization; no default flight-control action.
- LT and RT: separate 0..100% spring-return analog displays.
- Commanded throttle: persistent 0..1000 integrator changed by RT/LT and LB/RB.
- Digital buttons: live indicators sampled on every control tick.

This separation avoids the v2 ambiguity where triggers and throttle looked like one control and D-pad/right-stick input could not be distinguished visually.

## v5 input/action feedback

The `Flight modes / actions` group now mirrors the mapped physical input. Mode buttons flash/press for A/B/X/Y and keyboard 1/2/3/4. ARM/DISARM stay visually down while START/BACK are physically held. Two status fields show the current active physical input and the function resolved from `f310_phoenix.yaml`.

Bindings are resolved from `actions` and `bindings`; changing those mappings changes the runtime association without rewriting the GUI action logic.
