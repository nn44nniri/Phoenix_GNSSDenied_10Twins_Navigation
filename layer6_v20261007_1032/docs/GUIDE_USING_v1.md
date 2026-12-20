For the current Phoenix scenario in SITL, consider this guide as **Conservative Test Flight Profile**; not valid envelope for the actual flight. The direct route of the current mission from origin to destination is about **2.384 km**. I consider the following altitudes to be **Local AGL**, not simply `relative_alt` relative to Home.

### Complete order of direction from origin to destination

| Stage | Position of interest | Height of target | Gamepad Performance | Equivalent to MAVProxy/MAVLink |
|---|---:|---:|---|---|
| Preparation | 0 m from origin | 0 m | **THROTTLE ZERO**, then **A/QHOVER** | `mode qhover` then `rc 3 1000` |
| ARM | 0 m | 0 m | *Start*, the throttle must be zero. | `arm throttle` |
| Vertical takeoff | 0–5 m from origin | 0 → 10 m | **RT** increase slowly; stick in the middle | `rc 3 1600` and gradual up to about `1700` if needed |
| Hover Stabilization | Maximum 10 m from origin | 10 m | Set **RT/LT** so that the climb stops; Roll/Pitch/Yaw neutral | `mode qhover` and `rc 3 1500` as starting points |
| Start horizontal movement in VTOL | 10–50 m from origin | 10–15 m | **A/QHOVER**; Pitch forward with left stick | `mode qhover` and `rc 2 1400` are almost |
| Transition to the Plane | About 50 m from origin | Minimum 15 m | **B/FBWA**; keep the throttle | `mode fbwa` |
| Climbing Cruise Altitude | 50–150 m from origin | 15 → 30 m AGL | **RT** and gentle pitch | `mode fbwa`; `rc 3 1600`; `rc 2` Fits Ascent |
| Early Cruise | 150–500 m from origin | 30 m AGL | **B/FBWA**; Heading Keep Track | `mode fbwa` |
| Middle Cruise | 500–1880 m from origin | 30 m AGL | **B/FBWA**; Modify Roll/Pitch with left stick and heading with yaw if needed | `mode fbwa` + `rc 1/2/3/4` |
| Early Approach | 500 m Remaining to destination | 30 m AGL | Slow down/throttle gradually; continue **B/FBWA** | `mode fbwa`; gradual decline of `rc 3` |
| Return to Transition | 250 m Remaining to destination | 25 m AGL | Ready to switch to VTOL; relax attitude | `mode fbwa` up to appropriate attitude |
| Transition to Hover | 150 m Remaining to destination | 20 m AGL | **A / QHOVER** | `mode qhover` |
| Approaching VTOL | 150 → 50 m residual | 20 → 10 m AGL | Pitch gentle for moving destination; **LT** for lowering altitude | `mode qhover`; `rc 2` for movement and `rc 3 < 1500` for descent |
| Hover at the landing point. | Max 10 m from destination | 8–10 m AGL | **A/QHOVER**; Center Roll/Pitch/Yaw | `mode qhover`; `rc 3 1500` approximate |
| Early descent | Max 5 m from destination | 10 → 3 m AGL | **LT** Quiet | The `rc 3 1400` is almost |
| Final descent | Max 2 m from destination | 3 → 0.5 m AGL | **LT** Very quiet; steady heading | `rc 3 1450` or the amount necessary for slow descent |
| Touchdown | Approximately 0 m from destination | 0 m | After Ground Call **THROTTLE ZERO** | `rc 3 1000` |
| DISARM | 0 m from Destination | 0 m | Hold on to **BACK** | `disarm` |

In QHOVER, the throttle is practically the command **Rate of Climbing/Removing**, and around mid-stick it must hold altitude; climb above mid-stick and descend below. This is the official behavior of QHOVER. [ArduPilot Shop](https://shop.ardupilot.org/plane/docs/qhover-mode.html?utm_source=chatgpt.com) In QSTABILIZE Conversely, the pilot must adjust the throttle constantly to maintain altitude.[ArduPilot](https://www.ardupilot.ardupilot.org/plane/docs/qstabilize-mode.html?utm_source=chatgpt.com)

### The main control points of the route.

For the current 2.384 km mission, the proposed checkpoints are:

```text
Start           0 m       AGL 0 m
VTOL climb      0–10 m    AGL 10 m
Transition      50 m      AGL 15 m
Cruise entry    150 m     AGL 30 m
Mid-route       1192 m    AGL 30 m
Approach start  1884 m    AGL 30 m   (500 m to destination)
VTOL prep       2134 m    AGL 25 m   (250 m remaining)
QHOVER entry    2234 m    AGL 20 m   (150 m remaining)
Final hover     2374 m    AGL 8–10 m
Landing         2384 m    AGL 0 m
```

Because the terrain of your Boulder route is steep, measure AGL by the local height of the ground, not by `relative_alt` relative to Home**. For simultaneous control in MAVProxy, the best messages are:

```text
watch GLOBAL_POSITION_INT
watch LOCAL_POSITION_NED
watch ATTITUDE
watch RC_CHANNELS
watch SERVO_OUTPUT_RAW
```

### Full equivalent of manual control in the terminal

MAVProxy allows applying RC input directly with `rc channel PWM`; this override remains until zero value is given for release.[Disucs](https://disucss.ardupilot.org/mavproxy/docs/uav_configuration/system.html?utm_source=chatgpt.com)

```text
ARM:
arm throttle

DISARM:
disarm

QSTABILIZE:
mode qstabilize

QHOVER:
mode qhover

FBWA:
mode fbwa

QLOITER:
mode qloiter

Roll neutral:
rc 1 1500

Roll left:
rc 1 1400

Roll right:
rc 1 1600

Pitch neutral:
rc 2 1500

Pitch forward:
rc 2 1400

Pitch backward:
rc 2 1600

Throttle minimum:
rc 3 1000

Approx. QHOVER neutral:
rc 3 1500

Climb:
rc 3 1600
Or as needed 1700

Descend:
rc 3 1400

Yaw neutral:
rc 4 1500

Yaw left:
rc 4 1400

Yaw right:
rc 4 1600

Release all overrides:
rc all 0
```

`1000–2000 µs` values are the common domain of RC override, and channel 3 is the same throttle. [Copter](https://copter.m.ardupilot.org/dev/docs/mavlink-rcinput.html?utm_source=chatgpt.com)

For your tailsitter, `Q_TAILSIT_ENABLE=1` and `Q_TAILSIT_MOTMX=0` make roll/pitch/yaw/thrust commands route to control levels and forward motors; the same architecture allows QSTABILIZE, QHOVER, and QLOITER for dual-motor tailsitter.[ArduPilot.org](https://ardupilot.org/plane/docs/guide-tailsitter.html?utm_source=chatgpt.com)

### Define each flight stage

**Ground preparation:** The stage is when the drone is on the ground, throttle zero, in VTOL mode and ARM ready.

**ARM:** This is the stage where ArduPilot activates the output of the actuators, but the drone should not be separated from the ground yet.

**Vertical takeoff:** The step is to increase thrust in VTOL mode until complete detachment from the ground and reach the initial safe altitude.

**Hover stabilization:** This is the stage where height, heading, roll, and pitch are stabilized before horizontal movement.

**VTOL translation:**Limited horizontal movement is constant in a nearly vertical position before entering wing flight.

**Forward transition:** The gradual conversion of the tailsitter from hover position is almost vertical to fixed wing flight.

**Climb to cruise:** The step is to increase altitude after transition until you reach cruising altitude.

**Cruise:** The main course movement in FBWA is almost constant with height and heading.

**Initial approach:** The phase is gradual energy reduction and preparing to return from fixed wing flight to VTOL.

**Back-transition:** Converts fixed wing posture to nearly vertical posture for VTOL landing.

**VTOL approach:** Slow horizontal and descending motion is towards the landing point at QHOVER.

**Final hover:** Stop almost completely above the landing point before the final descent.

**Final descent:** The descent is slow and controlled from the last few meters to contact the ground.

**Touchdown:** The moment is Phoenix's sustained contact with the ground level and getting the throttle to zero.

**DISARM:** The step is to disable the actuators after they have stopped completely on the ground.

### Introducing Each Gamepad Key

**A/Button 0** Selects **QHOVER** mode; height is controlled by throttle and attitude stays stable.

**B/Button 1** Selects **FBWA** mode for fixed wing flight and cruising.

**X/Button 2** Enables **QSTABILIZE** mode; roll and pitch are stable, but throttle is fully piloted.

**Y/Button 3** Enables **QLOITER** mode; its use requires a valid position estimate and should not be relied upon without proper GPS or navigation alternatives.

**START/Button 7** sends the command **ARM** and should be used only when the throttle is zero/neutral.

**BACK/Button 6** Sends command **DISARM** and is used only after touchdown.

**RT/Axis 5** Increases the throttle persistent value.

**LT/Axis 2** Reduces the amount of persistent throttle.

**LB/Button 4** Reduces the throttle by one rung.

**RB/Button 5** Raises the throttle one rung.

**Left Stick X** Apply the Roll command.

**Left Stick Y** Apply the Pitch command.

**Right Stick X** applies the Yaw command.

**D-Pad** is available for navigation/auxiliary GUI in the current version and is not part of the original four-axis flight control.

**THROTTLE ZERO** Brings the persistent throttle value to zero and should be used before ARM and immediately after touchdown.

**NEUTRAL ATTITUDE** Returns the roll/pitch/yaw command to neutral.

An important practical note: for this current Phoenix, **before using QLOITER in GNSS-denied mode should replace your position estimate really active and healthy**; QSTABILIZE and QHOVER are more suitable for initial testing, while QLOITER relies on a valid position estimate. [ArduPilot](https://www.ardupilot.ardupilot.org/plane/docs/qstabilize-mode.html?utm_source=chatgpt.com)
