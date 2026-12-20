# Changelog

## v5

- Preserves the v4 controller architecture and calibrated pygame/SDL F310 axis mapping.
- Makes `config/f310_phoenix.yaml` the authoritative source for gamepad/keyboard-to-action bindings.
- Adds configurable `actions` and `bindings` sections while retaining the legacy `modes` section for compatibility.
- Flight mode/action buttons now visually follow their mapped physical inputs:
  - A → QHOVER
  - B → FBWA
  - X → QSTABILIZE
  - Y → QLOITER
  - START/Button 7 → ARM (hold)
  - BACK/Button 6 → DISARM (hold)
- Keyboard 1/2/3/4 now visually activate QSTABILIZE/QHOVER/FBWA/QLOITER.
- Adds an Active input / Mapped function display inside `Flight modes / actions` for sticks, triggers, D-Pad, gamepad buttons, and keyboard inputs.
- Every gamepad button press and keyboard key press is logged to the terminal with the physical input name and YAML-mapped function.
- Axis activation/deactivation is logged on dead-zone crossing without spamming every sample.
- START/BACK gamepad hold actions are now actually implemented in the GUI path, using configured hold times and normal ArduPilot pre-arm/disarm checks.
- Includes the supplied `GUIDE_USING.md` under `docs/` as the operational reference.
