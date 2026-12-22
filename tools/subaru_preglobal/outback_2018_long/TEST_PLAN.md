# Test plan: 2019 Outback 2.5i, first drives on the pull request branch

Build: this sunnypilot branch, opendbc `subaru-outback-2018-long`. First drives: `cae7a7d8`. Next: `ac5b47a8`, with the plan at the end.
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

Agreed 2026-12-21. Build: opendbc `ac5b47a8`.

Two things changed: less throttle below 5.5 m/s (12 mph), and a lower throttle limit. Braking, AEB pass-through and the messages to the camera are the same, so the steering-only drive isn't repeated.

In simulation on a flat road, asking for 1.0 m/s² now peaks at 1.2 instead of 1.5, and asking for 1.5 peaks at 1.6 instead of 2.0. On today's drive, which wasn't used for the fit, the simulator read 0.04 to 0.4 too low at the peak, so the car may still be stronger than that.

| Step | What to do | Pass |
| --- | --- | --- |
| 1. Parked, 5 min | Alpha longitudinal on | No fault |
| 2. Usual loop with speed control, 20 min | At least 5 natural stops and pull-aways without touching the gas, one uphill if there is one. Press cancel once while moving. Some highway | No fault. Every pull-away peaks under 2.0 m/s² |
| 3. Maneuver report, another day | See the plan at the end | See the plan at the end |

Watch for pull-aways that are too slow, above all uphill: on a 15% hill the simulation gets only about 0.3 m/s², down from 0.7. Use the gas whenever traffic needs it. The stop conditions at the top still apply.

### Results, 2026-12-21: `0000002f--fc19b0f459`

sunnypilot `34a93ed4`, opendbc `ac5b47a8`. 15.7 min moving, all with openpilot controlling speed, up to 48 mph.

- No EyeSight, cruise, steering or panda fault, and no AEB or warning.
- Throttle and brake were never on together. Outside startup and shutdown, safety refused messages four times, one frame each, as the driver pressed the gas.
- Four stops held by openpilot for 18 to 43 s, and one for 4 s. Cruise only dropped when the driver braked.
- Acceleration requests were followed within 0.18 to 0.28 m/s² RMS above 10 mph.

**Pull-aways: better.** Strongest acceleration over any half second, from wheel speed:

| Build | Drive | Requested up to | Reached |
| --- | --- | --- | --- |
| `cae7a7d8` | `0000002b` | 1.8, 1.1, 0.6 | 2.08, 1.92, 1.36 |
| `ac5b47a8` | `0000002f` | 1.6, 2.0, 2.0 | 1.76, 1.80, 1.79 |

`carState.aEgo` peaked at 1.82, 1.86 and 2.19 m/s². The 2.19 is over the limit as this plan is written. It lasted under 0.2 s as the wheels started to turn, while the comma's accelerometer read about 1.5, so it comes from how speed is filtered at a standstill.

**Not covered:** the cancel button, highway speed, and five pull-aways on openpilot. There were three, because the driver pressed the gas in the other two. Parked time before the drive was about 3 minutes, not 5.

**Steering, bookmark at 562 s.** From 12 to 3 mph the wheel swung left and right about every 2 s, up to 35° and then 86°, with the torque request going from full left to full right. This is not from these changes: they don't touch steering, and the same swings show in the logs of every earlier build, including sunnypilot staging with stock cruise. The likely cause is the steering controller's high gain at low speed combined with the 0.8 s the torque takes to ramp to full. It belongs in a separate change.

## Maneuver report, highway and cancel button

**Proposed 2026-12-22.** Driven the same evening, before the plan was formally agreed; results below. Build: the one on the car, opendbc `ac5b47a8`. Nothing to install. It replaces step 5 above. About 45 minutes, plus getting there.

This is openpilot's own test, `openpilot/tools/longitudinal_maneuvers`. It commands seven maneuvers, three runs each, and makes the report comma asks for with longitudinal changes.

**openpilot doesn't look at the road for speed in this mode.** It won't brake for cars, people, curves or stop signs, and the set speed doesn't limit it. EyeSight's AEB still works, but don't count on it. The driver's brake is what stops the car.

### Where and when

- An empty, straight, flat road or a large empty lot, with no cars or people. The car stops in the lane and brakes hard, so not a road where anyone could come up behind.
- One clear mile does it in one go. With less, use at least a third of a mile and turn around between maneuvers.
- Dry, daylight, no ice. Nothing loose in the car.

### Steps

1. **Turn it on.** Parked with the car off: Settings > Developer > Longitudinal Maneuver Mode. Start the car. The screen must say "Longitudinal Maneuver Mode".
2. **Start.** Check the road ahead and behind. Drive at 25 to 30 mph and press SET. Hands on the wheel, foot over the brake.
3. **Let it run**, about 5 minutes. Before each run it holds a steady speed for 3 seconds, or stands still.

| Maneuver, 3 runs each | What it feels like | Top speed |
| --- | --- | --- |
| Come to a stop | Gentle stop from 11 mph | 11 mph once set up |
| Start from a stop | Firm pull-away for 6 s | About 20 mph |
| Creep | Speeds up and slows down 3 times | About 7 mph |
| Brake 1 m/s² from 20 mph | Gentle braking | 20 mph |
| **Brake 3.5 m/s² from 20 mph** | **Hard braking, close to a stop** | 20 mph |
| Gas 1 m/s² from 20 mph | Gentle acceleration | About 26 mph |
| **Gas 2 m/s² from 20 mph** | **Strong acceleration for 3 s** | About 32 mph |

4. **To pause**, press cancel while the screen says "Setting up", turn around, get back to 25 mph and press SET. Braking or cancelling during a run spoils that run, and the test moves on. That's fine: two good runs of each are enough. After a spoiled run, wait 20 seconds before pressing SET again. The run keeps counting down while openpilot is off, and pressing SET early would pick it up in the middle.
5. **Finish.** At "Maneuvers Finished" the car keeps rolling at its speed and won't slow down. Press cancel, which also covers the cancel button check, then brake and park.
6. **Turn the car off** and wait until the comma shows its home screen. This is what ends the mode. Check in Settings that it is off.
7. **Drive home normally**, with 10 minutes of highway on openpilot longitudinal if there is one on the way.
8. **Upload all logs** for both routes.

### Stop the test if

Brake, park and turn the car off if EyeSight or openpilot shows a fault, the car surges, braking is late or weak, cruise main turns itself off, or anyone appears on the road.

The wheel may swing from side to side below about 12 mph, as at the bookmark on `0000002f`. Hold it straight. If it's more than you can easily hold, stop.

### Pass

- At least two valid runs of every maneuver.
- The strongest half second, from wheel speed, stays between -3.5 and +2.0 m/s². The steps above used the peak of `aEgo`, which reads too high for a moment as the wheels start to turn. This is worked out from the logs, as for `0000002f`.
- No fault. Throttle and brake are never on together, and nothing is refused by the panda except as the driver takes over.
- Cancel drops cruise straight away.
- Highway: no fault, no unexplained cancel.

A result outside the limits goes in the pull request too, with the fix.

### Results, 2026-12-21 evening: `00000035--aeace1d462`

sunnypilot `34a93ed4`, opendbc `ac5b47a8`. All seven maneuvers finished. 20 of 21 runs are valid; cancel was pressed during the second creep run. The numbers are in [PR_2_control.md](PR_2_control.md).

| Pass condition | Result |
| --- | --- |
| Two valid runs of each | Yes |
| Strongest half second between -3.5 and +2.0 m/s² | **No, slightly over both.** +2.18 on a 2.5° downhill (1.75 without the slope), up to 2.10 as the wheels start to turn, and -3.65 in one of three hard brakes (-3.48 over a full second) |
| No fault, throttle and brake never together | Yes, 0 of 10,667 commands |
| Nothing refused except as the driver takes over | Yes |
| Cancel drops cruise straight away | Yes: `00000036--4085df7df2`, 18 mph, within 0.1 s |
| Highway | **Not driven.** Top speed was 32 mph |

- **Start from stop:** the car moves about 1.5 s after the request. The brake takes 1 s to release, then the engine needs 0.5 s. openpilot's request grows from 1.5 to 2.0 m/s² while it waits, so the car then pulls away at about 2.0.
- **Camera braking after cruise turns off:** the driver braked at 31 mph while the camera was braking for its own ACC. Its braking ramped down from 421 over 0.85 s and was passed to the car, and openpilot's messages were refused meanwhile. The same ramp follows cruise turning off in 7 other places in the logs, including the stock drive `00000010`. It isn't AEB, and the stock car gets it too.
- **Cruise dropping in `00000037--0eb5a1e4d8` at 32.4 s:** the brake light switch came on 30 ms before, so it was a light brake tap. Cruise main turning off in `00000033` and `00000035` was the button.
- `00000033--10cceffe62` was a first try at the maneuvers. The driver took over during the set-up each time, so no run started. It also had a `controlsMismatch` for 1 s while parked, just after start-up. The same happened at start-up in 2 of the other 55 drives logged, `0000000f` and `00000016`, so it isn't from maneuver mode.

## Next drive, with quicker pull-aways

**Agreed 2026-12-22**, driven the same evening; results below. Build: opendbc `f508cdaa`, one commit on top of the last build.

### What changed

Only how the car leaves a standstill. The safety code is the same.

- **The brake releases in 0.15 to 0.2 s instead of 1 s.** Stock EyeSight does it in 0.15 s in 3 of the 4 stock pull-aways logged on this car. The fourth, downhill, took 0.9 s.
- **openpilot's request no longer grows while the car waits.** The correction that builds up over time is off at a standstill and fully back at 4.5 mph.

A simulation fit to 36 logged pull-aways gives, on a flat road:

| Asked for | Old: moves after, strongest half second | New |
| --- | --- | --- |
| 1.0 m/s² | 1.5 s, 1.59 | 0.7 to 1.0 s, 1.25 |
| 1.5 m/s² | 1.5 s, 1.93 | 0.7 to 1.0 s, 1.70 |
| 2.0 m/s² | 1.5 s, 1.93 | 0.7 to 1.0 s, 1.93 |

The car did 1.5 s and 1.96 to 2.10 at 1.5 m/s², so the old column is close. How long the brakes take to let go after a quick release isn't known, which is why the new time is a range. In the 32 times openpilot asked to go from a stop, it never changed its mind, so a quicker release shouldn't cause false starts.

### Steps

1. **First stop.** Somewhere quiet and flat, engage openpilot longitudinal, let it stop and pull away once. Foot over the brake: the car will move off sooner than you're used to.
2. **Uphill.** If there's a gentle hill on the way, let it do one normal stop and pull-away there. Brake if it rolls back.
3. **Maneuver mode**, as in the section above, all seven. The other maneuvers haven't changed, but one full report on the final code is what the pull request needs.
4. **Highway**, 10 minutes on openpilot longitudinal, with maneuver mode off.
5. **Upload all logs.**

### Stop the test if

The car rolls back more than a few inches, moves off when it shouldn't, jerks as it leaves, or any of the reasons in the section above.

### Pass

- Start from stop: moving within 1.1 s, and the strongest half second under 2.0 m/s².
- No rollback, no false start, no fault, and cruise main stays on.
- Throttle and brake never on together, nothing refused except as the driver takes over.
- Highway: no fault, no unexplained cancel.

Going back: sunnypilot `34a93ed4` with opendbc `ac5b47a8`.

### Results, 2026-12-21 evening: `0000003a--e6d43fe20c`, `0000003b--3a16934a7b` and `0000003c--7c32aa73f3`

sunnypilot `7f34e485`, opendbc `f508cdaa`. The separate flat stop was dropped, because maneuver mode does it on an empty road. The numbers are in [PR_2_control.md](PR_2_control.md).

| Pass condition | Result |
| --- | --- |
| Start from stop: moving within 1.1 s, strongest half second under 2.0 m/s² | Yes: 0.81 to 0.85 s, 1.77 to 1.84 m/s² |
| No rollback, false start or fault, cruise main stays on | Yes, on the pull-aways openpilot did |
| Throttle and brake never on together | Yes, 0 of 23,575 commands |
| Nothing refused except as the driver takes over | Yes |
| Two valid runs of each maneuver | Yes, all 21 valid |
| Highway | **Partly.** 2 minutes above 45 mph, top speed 51 mph. No fault |
| Uphill stop and pull-away | **Half.** openpilot stopped behind a car on a 5.7° hill and held. The driver pressed the gas before openpilot pulled away. On up to 2° it pulled away by itself |

- **Hard braking** was -3.61 to -3.67 m/s² over the strongest half second in all three runs, slightly over -3.5, on a slight uphill. openpilot asked for exactly -3.5.
- **Highest acceleration:** 2.05 m/s² over half a second at 344 s, pulling away with 2.0 requested.
- **Cruise drops without a button:** all came with a light brake tap, seen as the brake light switch or, at 47 mph, a brief pedal reading.

## Next drive, with lower limits

**Proposed 2026-12-22, not agreed yet.** Build: opendbc `subaru-outback-2018-long`, one commit on top of `f508cdaa`. About 25 minutes, plus getting there.

### What changed

The two maximums, in the safety code and the controller. How much gas or brake each request gets below them is the same.

| Maximum | Was | Now | Expected at the maximum, strongest half second |
| --- | --- | --- | --- |
| Brake | 600 | 540 | About -2.9 to -3.5 m/s², was -3.25 to -3.84 |
| Gas at 2 m/s and below, rising to the old limit at 5 m/s | 2550 | 2500 | About 1.9 to 2.0 m/s², was up to 2.05 |

comma wants acceleration between -3.5 and +2.0 m/s² at all times. The -3.84 was one stop from 41 mph on `00000026`, an earlier build with the same brake maximum. The six from 20 mph in maneuver mode gave -3.25 to -3.67. The expected numbers scale those by the change, so they are estimates.

In 150,252 logged commands with openpilot in control, 316 were above the new brake maximum: 283 in maneuver mode and 33 in the stop from 41 mph.

**The hardest stop openpilot can ask for is up to about 10% weaker.** Brake as you normally would if it isn't slowing enough. EyeSight's AEB doesn't use these limits.

### Steps

1. **Maneuver mode**, all seven, on the same empty road and by the same rules as in "Maneuver report, highway and cancel button". Turn the car off afterwards and check the mode is off.
2. **Normal drive**, 10 minutes with openpilot longitudinal, including a few stops.
3. **Optional, only if they're on the way:** 10 minutes above 55 mph, and one stop on a steeper hill where openpilot pulls away by itself. Brake if it rolls back.
4. **Upload all logs.**

### Stop the test if

Any of the reasons in the sections above.

### Pass

- At least two valid runs of every maneuver.
- The strongest half second stays between -3.5 and +2.0 m/s². If a run is over, the slope is worked out before deciding.
- The hard brake still reaches at least -2.9 m/s².
- No fault. Throttle and brake never on together, nothing refused except as the driver takes over.

Going back: sunnypilot `7f34e485` with opendbc `f508cdaa`.

## Next drive: collision warnings stay on the car

**Proposed 2026-12-22, not agreed yet.** Do this one before "Next drive, with lower limits", which isn't in this build. Build: sunnypilot `claude/amazing-goldberg-cwsnur`, opendbc `subaru-outback-2018-long-aeb-warning-ack` (`fe697807`), one commit on top of the `f508cdaa` that is on the car now.

### Why

On `00000049--90cedbf733`, build `4c6ccaeb`, EyeSight warned at 3 mph on the way up to the garage, with openpilot not engaged. It braked lightly for 0.4 s and kept warning. Safety handed the messages back to openpilot when the braking ended, so the car stopped seeing the warning and cleared its acknowledgement (`Brake_Type` bit 20). EyeSight faulted 0.52 s later. A fault turns off EyeSight, including AEB, until the car is restarted.

The acknowledgement ended early in all five warnings with openpilot longitudinal on, and in none of the seven stock ones. Only the longest gap faulted. That the gap causes the fault fits the logs but isn't proven.

### What changed

- While EyeSight warns and openpilot isn't braking, EyeSight's messages go to the car, with or without brake pressure.
- While openpilot brakes harder than EyeSight, it keeps the brake and passes the warning on. This has never come up in a log, so only the unit tests cover it.

### Before you start

- Until this build is on the car, keep alpha longitudinal off.
- After installing, let it finish building and check that alpha longitudinal is on.
- Only restart or unplug the comma while parked, see `0000000c` below.

### Steps

| Step | Where | What to do | Pass |
| --- | --- | --- | --- |
| 1. Parked | Outside | Idle 5 minutes in park | No EyeSight or openpilot fault |
| 2. Short drive | Local roads, 15 min | 5 minutes with cruise off, then openpilot controlling speed with a few stops | No fault. Brake and cancel disengage straight away |
| 3. Warnings, long on | Empty private lot, soft target | Cruise off. Drive at the target at 3 to 5 mph, foot over the brake, and stop before it. 5 or more warnings | Every warning acknowledged to its end, no fault |
| 4. Warnings, long off | Same target, same day | The same, 2 or 3 warnings | For comparison |
| 5. Normal driving | Usual roads, about 10 hours | openpilot controlling speed | No fault, every natural warning acknowledged to its end |

For steps 3 and 4:

- The target has to be soft and light, like a foam block or an empty cardboard box, with nothing behind it. Not a garage door, a wall, a car or a person. Nobody stands near it.
- **You stop the car, not EyeSight.** It may not see the target, and it may not brake.
- Don't engage openpilot. It may not see the target either.
- Turn the car off and on again after every two warnings, so an earlier fault can't hide a later result.
- If EyeSight doesn't warn after three tries, stop. Don't go faster or closer.

Don't stage a warning with openpilot engaged. If one happens on the road, bookmark it once it's safe.

### Stop the test if

EyeSight shows a fault, the car brakes or surges when it shouldn't, braking is late or weak, or cruise main turns itself off. Park, restart the car, turn alpha longitudinal off and upload the logs.

### Check the logs

From the sunnypilot checkout, with the environment for the decoder active:

```sh
python tools/subaru_preglobal/outback_2018_long/check_drive.py ~/openpilot-logs --from 0000004a
```

It lists every warning, how long the acknowledgement was missing, every fault, and the hours driven for each build.

### What the result means

- **Steps 3 and 4 pass:** the fix goes into the two pull requests.
- **A gap, but no fault:** the fix is incomplete. Stop and look at the log.
- **A fault without a gap:** the explanation above is wrong or not the only one.
- **With openpilot longitudinal off:** one fault, already there at the start of `0000000c`. The comma's log before it, `0000000b`, cuts off at 27 mph, and `0000000c` starts right after the comma booted. So EyeSight faulted around a comma reboot while driving. Neither log shows a warning.
- **Step 5:** four older faults (`00000016`, `00000018`, `00000020`, `00000021`, all on earlier builds) had no warning before them and are still unexplained. Ten hours without a fault would mean fewer than about one in 3 hours, at 95% confidence.

Going back: sunnypilot `claude/nice-tesla-trzb8r` at `4c6ccaeb`, with alpha longitudinal off. That build still has the fault.
