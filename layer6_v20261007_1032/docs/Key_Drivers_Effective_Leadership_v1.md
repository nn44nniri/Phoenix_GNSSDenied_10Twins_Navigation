Based on the `GUIDE_USING_v1.md` and its matching with the actual mapping of the `phoenix_f310_controller_v6.tar.gz` package, the keys and axes affecting the ArduPilot guidance are as follows. The guide also explicitly introduces Roll/Pitch/Yaw, two Triggers, two Bumper, four modes, and ARM/DISARM as the main controls. GUIDE_USING_v1

| Key / Control F310 | Application |
|---|---|
| **A / Button 0** | Selects **QHOVER** mode for flight and VTOL vertical hover. |
| **B / Button 1** | Selects **FBWA** mode for transition and fixed-wing forward flight. |
| **X / Button 2** | Selects **QSTABILIZE** mode to stabilize attitude in VTOL mode. |
| **Y / Button 3** | Selects **QLOITER** mode to maintain position and height with valid position estimate. |
| **START / Button 7** | Holding about 1.5 second sends command **ARM** to ArduPilot. |
| **BACK / Button 6** | Holding about 1.5 second sends the command **DISARM**. |
| **RT / Axis 5** | Increases the persistent command Throttle value steadily. |
| **LT / Axis 2** | Reduces persistent command Throttle value steadily. |
| **RB / Button 5** | Increases Throttle one small step at a time. |
| **LB / Button 4** | Reduces Throttle one small step at a time. |
| **Left Analog Stick – Horizontal** | Apply the command **Roll** to bank and move/round left and right. |
| **Left Analog Stick – Vertical** | Apply the command **Pitch** to move forward/rear in the VTOL and change attitude in the forward flight. |
| **Right Analog Stick – Horizontal** | Apply the command **Yaw** to rotate the heading left or right. |
| **Right Analog Stick – Vertical** | In v6 it reads as `right_y_aux`, but in the current mapping **does not give any command to ArduPilot**. |
| **D-Pad ↑ ↓ ← →** | It reads in v6 and displays in GUI, but in current mapping **not connected to any navigation or flight command of ArduPilot**. |
| **MODE / Button 8** | On current settings it is `null` and **has no flying function**. |
| **Left Stick Press / Button 9** | In the current settings is `null` and **does not send any commands**. |
| **Right Stick Press / Button 10** | In the current settings is `null` and **does not send any commands**. |

In the GUI, there are two other important controls: **THROTTLE ZERO** reduces persistent throttle to zero immediately, and **NEUTRAL ATTITUDE** returns the Roll/Pitch/Yaw commands to neutral. GUIDE_USING_v1

So in terms of **A, B, X, Y, START, BACK, RT, LT, RB, LB, Left Stick X/Y and Right Stick X**. Vertical axis Right Stick, D-Pad, MODE and pressing two mini-sticks in the current version do not have active navigation input.
