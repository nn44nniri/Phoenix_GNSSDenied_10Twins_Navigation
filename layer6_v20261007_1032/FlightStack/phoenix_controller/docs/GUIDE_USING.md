After selecting `Connect MAVLink`, controlling the Phoenix drone by Logitech F310 is best done exactly with the following sequence. In the following description I assume mapping the version of `phoenix_f310_controller_v3` is the same as the current default setting.

### Step 1 – Check the connection and initial status.

First, at the top of the window, make sure the `MAVLink` status is changed from `FAILED` to connected state, and `Mode` status and `Arm` status are received from ArduPilot.

Then without `ARM` out, test all controls once to make sure the GUI view is the same as Gamepad.

The main control table looks like this:

| Performance | Control of the F310 |
|---|---|
| Control of Roll | Horizontal movement of left stick |
| Pitch Control | Vertical movement Left Stick |
| Yaw Control | Horizontal Right Stick Movement |
| Throttle's Continuous Rise | Pressing RT |
| Continuous Throttle Reduction | Pressing the LT |
| Stepped Throttle Rise | The RB button |
| Throttle Stair Reduction | The LB button |
| The choice of QHOVER | Button A |
| Select FBWA | Button B |
| Select the QSTABILIZE | The X button |
| Select the QLOITER | The Y button |
| ARM | Keeping START |
| DISARM | Keeping the Back |

Importantly, the vertical axis of the Right Stick is only displayed in the current version and does not have an independent flight command by default.

Another point is that the D-Pad is also displayed in a separate GUI, but it is not used in the current mapping to guide the bird unless you define a function for it later in the settings file.

---

### Step 2: Ground Control Check

First, press the `X` button to state:

```text
QSTABILIZE
```

to be chosen.

Then, without `ARM` off, move the Left Stick slowly in four directions.

When moving the Left Stick horizontally the `Roll` command should be changed.

When moving Left Stick vertically the `Pitch` command should be changed.

Then move the Right Stick left and right and check the `Yaw` change.

At this point, you need to make sure that the directions displayed match your hand’s movement; if, for example, you cut the Stick to the right but the Roll value becomes negative, the direction of that axis in the settings file must be corrected before flying.

---

### Step 3 – Select Vertical Takeoff (VTOL Takeoff Preparation)

For Phoenix you takeoff should be done from VTOL mode, not from `FBWA`.

So press the `A` button.

The mode should go to:

```text
QHOVER
```

to change.

In this situation ArduPilot will do the stability control of the VTOL and you will only give the pilot commands.

---

### Step 4 – Zero Throttle (Throttle Zeroing)

Before `ARM`, the Throttle value should be close to zero.

To reduce it you can hold down the `LT` button.

In this case, the LT display goes up from zero, but this means that the “throttle reduction request” is enabled.

When LT is released, the LT display returns to zero, but the command Throttle value remains at its new value.

You can also lower the Throttle by pressing `LB` several times.

In the GUI you should value:

```text
Throttle 0 / 1000
```

Or close to zero.

---

### Stage 5 – Arming the Bird (Arming)

After ensuring Throttle is zero and selecting `QHOVER`, hold the `START` button for about 1.5 seconds.

The controller sends the `ARM` command to the ArduPilot.

If all pre-arm checks are correct, the GUI status should be:

```text
Arm: false
```

To:

```text
Arm: true
```

to change.

If ArduPilot does not allow ARM, you should not cross it with force-arm; first fix the cause of pre-arm failure.

---

### Step 6 – Start the motor spin-up

To increase Throttle, press `RT` slowly.

The more RT is compressed, the greater the Throttle rate of increase.

When RT is released, the RT display returns to zero, but the Throttle value remains at the current value.

RT is therefore not like the accelerator when the Throttle itself returns to zero; it acts like the command “increase the Throttle”.

For a more accurate boost you can use `RB` instead of RT.

Each time RB pressure adds a small step to Throttle.

---

### Stage 7 – Vertical Takeoff

In `QHOVER` mode, press RT slowly to increase Throttle.

When the thrust exceeds the weight of the bird, Phoenix must be separated vertically from the ground.

For the first test, only get up to about 1 to 2 meters.

Hold the Left Stick in the center and the Right Stick in the center.

The goal of the first experiment is just this:

```text
The Earth
↓
Vertical takeoff
↓
Hover Short
↓
Landing
```

---

### Stage 8 - Hold (Hover)

Once you reach the right height, drop the RT.

Throttle value remains at the current value.

In `QHOVER`, ArduPilot tries to control height and you direct direction and attitude.

To move forward slowly, move the Left Stick slightly forward.

To move slowly back, move the left stick back a bit.

To move left, turn left stick slightly to left.

To move to the right, turn the left stick slightly to the right.

To rotate around the vertical axis, move the Right Stick to the left or right.

Stick moves in the first test should be small, not full reflection.

---

### Stage 9 - Vertical Climb

To go up, press RT slightly.

As the Throttle value increases, the climb command becomes greater.

Once you reach the desired height, let go of RT.

For the first transition, it is best to have a minimum safe height, such as 30 to 50 meters.

---

### Step 10 - Preparation of Transition (Transition Preparation)

Before converting from VTOL to forward flight, first make sure the bird:

```text
It is stable
```

And:

```text
It has enough height
```

And:

```text
Yaw and Roll It is not severe
```

Then get ready to change mode.

---

### Step 11 – Turn to Forward Transition

Press the `B` button to transition.

Turn this mode button to:

```text
FBWA
```

It changes.

ArduPilot must handle the transition from vertical tailsitter mode to fixed-wing mode.

At this stage, you should not directly control the left or right engine yourself.

Control continues to be done via Roll/Pitch/Yaw/Throttle, and the built-in ArduPilot mixer gives the necessary commands to the two motors and two elevon.

---

### Stage 12 – Forward Flight

In `FBWA`, Left Stick continues to be used for Roll and Pitch.

Turn left stick slightly to the right.

Turn left stick slightly to the left.

To change pitch, move the left stick forward or backward.

To change speed or thrust, use RT and LT.

For your Phoenix model, the usual cruise speed is roughly in the range of 12 to 13 meters per second.

In `FBWA`, stick changes are best to be gentle and avoid sudden full-stick actions.

---

### Step 13 – Throttle Adjustment

To increase Throttle, press RT.

To reduce Throttle, press LT.

To increase a small step, press RB.

To reduce a small step, press LB.

So you have two types of Throttle Control:

```text
RT / LT
```

For the constant change,

And:

```text
RB / LB
```

For stepwise and accurate change.

---

### Step 14 – Guide to the destination (Manual Navigation)

To manually guide to the destination, look at the MAVPoxy map as a position reference.

Roll, correct the heading.

With pitch, control the vertical path.

With Throttle, adjust the energy and speed of flight.

In this case, the destination will not be followed automatically because you are piloting manually.

If you use `AUTO` or waypoint mission, the control will no longer be completely manual.

---

### Step 15 – Preparing to Return to VTOL (VTOL Re-entry Preparation)

Near the destination first reduce speed and extreme maneuvers.

Then press the `A` button.

The mode is back again to:

```text
QHOVER
```

It will come back.

ArduPilot should do the reverse transition:

```text
Forward Flight
↓
Transition
↓
Vertical Hover
```

---

### Stage 16 – Stabilization in the Final Hover

After transitioning to `QHOVER`, first let the bird stabilize for a few seconds.

Keep the Left Stick close to the center.

Keep the Right Stick close to the center as well.

If the heading needs to be corrected, move the Right Stick slightly left or right.

---

### Step 17 – Start Vertical Descent

To lower the height, press LT slowly.

As a result, the amount of Throttle gradually decreases.

After reaching the appropriate descent rate, drop the LT.

For initial landings, a low drop rate, such as around 0.5 to 1 meters per second, is more suitable.

Near the ground should be done a much gentler Throttle reduction.

---

### Step 18 - Touchdown

Keep Pitch/Roll/Yaw near neutral as you approach the ground.

Reduce the Throttle until the bird is on the ground.

After contact with the ground, set the Throttle value to zero with LT or LB.

In the GUI control that the command value is approximately:

```text
Throttle 0 / 1000
```

It will be.

---

### Step 19 – Disarming

After the bird is on the ground and Throttle is zeroed, hold the `BACK` button for about 1.5 seconds.

The controller sends the `DISARM` command.

The GUI status should go to:

```text
Arm: false
```

to change.

Do not use `BACK` for DISARM in flight.

---

### Step 20 - End of Session (Shutdown)

After `DISARM` you can stop the Environment Adapter.

Then close the GUI F310.

At the end stop ArduPilot/JSBSim with `Ctrl+C`.

The proper order of the shutdown is:

```text
First of all DISARM
and then F310 Controller
and then Environment Adapter
At the end of ArduPilot/JSBSim
```

---

## Definition of terms

*ARM* (ArduPilot) allows for activation of propulsion outputs, and flying engines can receive a thrust command.

DISARM means that the propulsion outputs are disabled by ArduPilot, and the bird should not produce an operational thrust.

QHOVER is a stabilized VTOL mode that controls the ArduPilot attitude and uses hover logic to hold or change height.

QSTABILIZE* means a stabilized manual VTOL mode that stabilizes the ArduPilot Roll and Pitch, but height control is not as automatic as QHOVER.

QLOITER** means the VTOL position holding position which, in addition to attitude and height, maintains horizontal position using position estimation.

FBWA means Fixed-Wing Stabilized mode, which the pilot commands Roll and Pitch, and which ArduPilot converts to controlled aircraft attitude.

The word "Roll" means that the bird rotates on a longitudinal axis from the nose to the back, causing the bird to tilt to the left or right.

The word "pitch" means that the bird rotates about the transverse axis and changes the direction of the nose up or down.

The word "Yaw" means that the bird rotates on a vertical axis and changes the heading to the left or right.

*Throttle* means the power level command or thrust requested from the propulsion system.

The term "hover" means a state of almost constant flight in space, with a low transmission speed, and the propulsion force mainly compensates for the bird's weight.

*Transition* means a controlled change between the tailsitter vertical flight mode and the fixed-wing forward flight mode or vice versa.

VTOL means the ability to take off and land vertically without the need for a horizontal runway.

Tailsitter means a VTOL that is almost vertical when hovering, and transitions the entire bird to a nearly horizontal position for forward flight.

*Pre-arm Check* means the ArduPilot set of safety checks before ARM permissions, such as sensor health, estimator, and configuration.

*MAVLink* means the communication protocol used between the GUI controller, ArduPilot, GCS and other system components.

*MANUAL_CONTROL* means a standard MAVLink message that transmits normalized commands for Pitch, Roll, Throttle, and Yaw from the controller to the Arduino Pilot.

Left Stick is the left analog ministick of the F310 used in Phoenix's current mapping for Roll and Pitch.

The word **Right Stick** means the right analog ministick of the F310 whose horizontal axis is used in the current mapping for Yaw.

**RT** means the F310 analog and spring-loaded Right Trigger, which is used in the current controller to continuously increase Throttle.

The word **LT** means the F310 analog and spring-loaded Left Trigger, used in the current controller for continuous Throttle reduction.

*RB* means the F310 Digital Right Bumper, which is used for stepwise and accurate Throttle enhancement.

The term **LB** means the F310 Digital Left Bumper, used to reduce the stepwise and accurate Throttle.

*D-Pad* means the Gamepad digital quad-directional key that appears in the current version of the GUI but is not directly assigned to flight control by default.

Touchdown means the moment of the bird's final contact with the ground at the end of the landing.

The term "failsafe" means the predetermined behavior of ArduPilot in the event of a loss of control, communication, or abnormal situation.
