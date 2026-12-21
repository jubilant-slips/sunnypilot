# Test plan: 2019 Outback 2.5i, first drives on the pull request branch

Build: this sunnypilot branch, opendbc `subaru-outback-2018-long` at `bd9af96b`.
Agree on this plan before installing. Any change to opendbc after a drive means repeating steps 2 to 5.

**Never stage a collision warning or AEB event on a public road.** Real ones can be replayed from logs.

What differs from the last build driven (Matt's branch plus the 2.5i tune):

- The throttle no longer opens until openpilot's brake is fully off. Pull-aways may feel slightly later.
- Steering limits are sunnypilot's normal ones (max torque 2047, not 2243), so sharp curves may feel weaker.
- The wheel's follow-distance buttons don't change openpilot's setting.
- The option to disable stock AEB is gone. EyeSight's AEB is always allowed through.

Stop and go back to the previous build if: EyeSight shows a fault, the car surges, braking is clearly late or weak, or cruise main turns itself off.

| Step | Where | What to do | Pass |
| --- | --- | --- | --- |
| 1. Parked | Driveway | Turn on alpha longitudinal, restart, idle 5 minutes in park | No EyeSight fault, no openpilot fault |
| 2. Not engaged | Quiet road, 10 min | Drive normally with cruise off | No fault. Camera and car `ES_Brake` agree when AEB is active (it should not be) |
| 3. Low speed | Empty lot | Stop, hold 5 s, 30 s and 60 s, then pull away. Five times each | No cruise drop or fault. Brake is 0 before the throttle goes above 1818 |
| 4. Maneuvers | Empty flat road | Longitudinal maneuver mode, cruise set to 35 mph or more. openpilot does **not** brake for obstacles in this mode | All maneuvers finish; acceleration stays between -3.5 and +2.0 m/s² |
| 5. Normal driving | Familiar roads, 30 min or more | Traffic, below 20 mph behind a lead, stops, hills, highway | No fault, no unexplained cancel |

Press the bookmark button for anything odd. Upload **all logs** for every route.

## Check after each drive

- `ES_Distance.Cruise_Fault` from the camera, and `CruiseControl.Cruise_On` dropping without a button press.
- Every time cruise drops: what the camera's `ES_Distance.Signal2` was doing for the 2 seconds before it. openpilot hides one of its bits, which is only known to mean "too slow for ACC". It may have other causes, such as poor visibility.
- Messages refused by the panda (`safetyTxBlocked`) outside of AEB.
