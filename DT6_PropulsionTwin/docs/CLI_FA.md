# CLI Guide

`propulsion_twin run|report --case motor_bench|powertrain_replay` (two endpoints of the case name are also accepted).

| Option | Amount / Explanation |
|---|---|
| --help | Help, no amount |
| --case | motor_bench or powertrain_replay |
| --config | File path key=value; CLI precedes it |
| --input | CSV path; default data/CASE.csv |
| --out | The parent path output; reports |
| --from / --to | Limits include; number per unit of time selected |
| --time-unit | s, ms, min, h; default s |
| --step | Nonnegative number in s; zero without constant step control; does not resamplify |
| --save-every | Positive integer, store each N sample |
| --source | origin tag; default analytical_fixture_not_measurement |
| --template | HTML File Template in report; tools/report.html |
| --esc-map | CSV path, power_per_chain_W,efficiency |
| --prop-map | CSV, J,CT,CP |
| --chains | Number of identical chains, 1 to 10000 |
| --calibrated | 0/1, Announce Effective Calibration of Model |
| --escCal | 0/1, ESC Standalone Map Activation |
| --propCal | 0/1, Locust Independent Table Activation |
| --Rm | Positive resistance Ω |
| --Ke | Positive constant V·s/rad |
| --Kt | Positive constant N·m/A |
| --I0 | Unnecessary flow A |
| --floor | Non-negative W power floor |
| --Tmin / --Tmax | About K, Tmin<Tmax |
| --maxAccel | Absolute magnitude Maximum angular velocity variation of nonnegative rad/s2 |
| --maxDI | Maximum rate of change of flow nonnegative A/s |
| --maxGap | Valid Chat Time S Positive |
| --diameter | Diameter of m positive |
| --rpmMin / --rpmMax | Around rpm, 0≤min<max |
| --rhoMin / --rhoMax | Density kg/m3, 0<min<max |
| --maxOblique | Deg diagonal angle limit Non-negative, default 0 |
| --sTorque | Nonnegative N·m torque standard deviation |
| --sOmega | Standard deviation of angular velocity uneven rad/s |
| --cov | Covariance of torque and speed; invalid if absolute value is greater than the product of sigmas |
| --sModel | Uncertainty of Nonnegative N·m Torque Model |
| --sI / --sV | Standard deviation of current A and nonnegative voltage V |

code reason_bits: 1 data/health incomplete, 2 calibration, 4 temperature, 8 transient/gap, 16 power inconsistency, 32 first instance, 64 out of locust domain, 128 invalid covariance. regime: 0 unauthorized/unknown, 1 conditional pseudomana, 2 alignment inconsistency. efficiency_source: 0 undisclosed, 1 independent input torque, 2 estimated; in fixture all analytical and lacking physical observation.
