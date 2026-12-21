# Test plan: 2019 Outback 2.5i, first drives on the pull request branch

Build: this sunnypilot branch, opendbc `subaru-outback-2018-long`. First drives: `cae7a7d8`. Next: `ac5b47a8`, not installed until the plan at the end is agreed.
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
| 1. Parked | Outside | Idle 5 minutes in park, alpha longitudinal on | No EyeSight or openpilot fault |
| 2. Steering only | Usual loop, 20 min | Alpha longitudinal on, cruise not set | No fault |
| 3. Pedals | Quiet road, a few minutes | Set cruise. Brake moving and stopped, press and release the gas, press cancel | Brake and cancel disengage. Gas hands back smoothly |
| 4. Speed control | Same loop, 20 min | Traffic, stops, holds, pull-aways, highway | No fault, no unexplained cancel, acceleration between -3.5 and +2.0 m/s² |
| 5. Maneuvers, another day | Empty, flat, straight road of a mile or more | Longitudinal maneuver mode, cruise set to 40 mph. openpilot does **not** brake for obstacles in this mode | All maneuvers finish; acceleration stays between -3.5 and +2.0 m/s² |

Press the bookmark button for anything odd. Upload **all logs** for every route.

## Check after each drive

- `ES_Distance.Cruise_Fault` from the camera, and `CruiseControl.Cruise_On` dropping without a button press.
- Every time cruise drops: what the camera's `ES_Distance.Signal2` was doing for the 2 seconds before it. openpilot hides one of its bits, which is only known to mean "too slow for ACC". It may have other causes, such as poor visibility.
- Messages refused by the panda (`safetyTxBlocked`) outside of AEB.

## Results, 2026-12-21

Both drives on sunnypilot `a6dcb8ca`, opendbc `cae7a7d8`.

| | `0000002a--437786e9e5` | `0000002b--756be5253b` |
| --- | --- | --- |
| Moving | 11 min, steering only | 12 min, openpilot controlling speed for 11, up to 45 mph |
| EyeSight, cruise or steering faults | None | None |
| Throttle and brake on together | Not engaged | 0 of 13,535 commands |
| Refused outside AEB, startup and shutdown | None | Two, one frame each, as the driver pressed the gas |
| AEB, both on a car ahead | t=485.9 s, cruise off, 15 mph. Braking stage, peak 237. The driver also braked | t=62.4 s, openpilot braking, 10 mph. Warning only, peak 575. The camera took over after one frame, from 164 to 343 |

In the second event openpilot was braking at 2 m/s² for the car ahead. The driver pressed the gas for 0.6 s, which overrides it, and released it before the warning.

Cruise dropped three times without a brake reading in `carState`. `Brake_Type.Brake_Light` rose 30 ms before each one, so the driver had touched the pedal. The camera's `Signal2` changed after cruise dropped, or in the same batch of messages, so it wasn't the cause.

Above 10 mph the car followed the requested acceleration within 0.15 to 0.19 m/s² RMS.

**Fails step 4: pull-aways are too strong below 5 mph.**

| t | Requested | Peak | Pitch |
| --- | --- | --- | --- |
| 102.1 s | 1.8 | 2.15 | 0.3° |
| 137.5 s | 1.1 | 2.0 | 2° |
| 146.9 s | 0.7 | 1.8 | 1.3° |

The throttle was inside the safety limit each time, so the limit at low speed doesn't keep this car under 2 m/s² either.

Not covered yet: highway speed with openpilot controlling speed, the cancel button, a hold of 60 s, the maneuver report, and AEB's full braking stage starting while engaged.

## Next drive, with softer pull-aways

**Proposed, not agreed yet.** Build: opendbc `ac5b47a8`.

Two things changed: less throttle below 5.5 m/s (12 mph), and a lower throttle limit. Braking, AEB pass-through and the messages to the camera are the same, so the steering-only drive isn't repeated.

In simulation on a flat road, asking for 1.0 m/s² now peaks at 1.2 instead of 1.5, and asking for 1.5 peaks at 1.6 instead of 2.0. On today's drive, which wasn't used for the fit, the simulator read 0.04 to 0.4 too low at the peak, so the car may still be stronger than that.

| Step | What to do | Pass |
| --- | --- | --- |
| 1. Parked, 5 min | Alpha longitudinal on | No fault |
| 2. Usual loop with speed control, 20 min | At least 5 natural stops and pull-aways without touching the gas, one uphill if there is one. Press cancel once while moving. Some highway | No fault. Every pull-away peaks under 2.0 m/s² |
| 3. Maneuver report, another day | Step 5 above | As above |

Watch for pull-aways that are too slow, above all uphill: on a 15% hill the simulation gets only about 0.3 m/s², down from 0.7. Use the gas whenever traffic needs it. The stop conditions at the top still apply.
