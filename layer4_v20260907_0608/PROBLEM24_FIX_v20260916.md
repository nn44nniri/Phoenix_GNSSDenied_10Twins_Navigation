# Problem 24 Fix — Vertical Landing Terminal Corridor

`vertical_landing` is a ground-referenced VTOL terminal phase. The previous generic 30 m en-route terrain-clearance floor made a valid descent toward touchdown impossible in full-fidelity verification.

The fix maps `vertical_landing` to the Layer-4 `landing` constraint family and replaces the generic terrain floor only for this phase with a terminal corridor: AGL must remain at or above 0 m and must not rise more than 1 m above the AGL at entry to the current Layer-4 invocation. Obstacle clearance remains active. Other phases retain the 30 m terrain floor unchanged.

The short Layer-4 verification horizon is not required to reach touchdown in one invocation; touchdown is achieved across successive mission cycles. Negative AGL and excessive upward excursion remain fail-closed.
