# Set speeds below 20 mph, 2019 Outback 2.5i

Sunnypilot `claude/busy-allen-wxjsdp` (versions 1 to 2.4: `claude/elegant-hamilton-nuubed`), opendbc `subaru-preglobal-low-set-speed`: PR 2 (sunnypilot/opendbc#624), the torque tune from sunnypilot/opendbc#625, and this feature.

| Version | opendbc | State |
| --- | --- | --- |
| 1 | `4e24ec18` | Driven 2026-12-22. RES jumps from 15 to 25. **Don't use its low speeds in traffic** |
| 2 | `70218837` | Driven 2026-12-22, drives 2 and 3. Every step is right, but the set speed can jump for 0.16 s when cruise is turned on with SET |
| 2.1 | `cfd87616` | Driven 2026-12-23, drive 4. Version 2 with that jump fixed. Passed, but swings between 4 and 7 mph at a set speed of 5 |
| 2.2 | `66cc5ebb` | Driven 2026-12-23, drives 5 and 6. Version 2.1 with a steadier 5 mph. Passed, but not yet at a steady 5 mph uphill |
| 2.3 | `b0e0c317` | Driven 2026-12-23, drive 7. Version 2.2, and SET takes the current speed with the gas pressed. Passed, but not just after releasing the gas |
| 2.4 | `e7328f59` | Driven 2026-12-23, drive 8. Passed. Version 2.3, and SET also takes the current speed up to 1 s after releasing the gas. Set speeds below 20 only for cars set to mph |
| 3 | `b2ff3955` | **Not driven yet.** On sunnypilot `claude/busy-allen-wxjsdp`. Set speeds below 20 have their own setting, which needs "Keep EyeSight Cruise Off". With both on, the same messages as the last build driven (`e236748f`) in replayed drives |

## Drive plan for version 3

One build with the code of all the pull requests: 623, 624, 625, and [#2](https://github.com/jubilant-slips/opendbc/pull/2) and [#1](https://github.com/jubilant-slips/opendbc/pull/1) in the opendbc fork. Three drives, so that each has its own route. The settings are under Vehicle and can only be changed with the car off:

- **Cruise off:** "Keep EyeSight Cruise Off"
- **Low speeds:** "Set Speeds Below 20 mph"

**Before driving:** let it finish building, check that alpha longitudinal is on, and that the comma's cable is firmly seated.

| Drive | Cruise off | Low speeds | What to do | Pass |
| --- | --- | --- | --- | --- |
| A, for 623 to 625 | Off | Off | About 20 minutes on usual roads, set speed 25 or more, with stops and pull-aways as they come. Tap SET down as far as it goes. Turn cruise off once with the CRUISE button | **Stops at 20.** No fault, dash and comma show the same speed |
| B, for #2 | On | Off | The same | **Stops at 20.** No fault, cruise never turns itself off, dash and comma show the same speed |
| C, for #1 | On | On | On an empty, straight road, foot over the brake: from 30 tap SET down to 5 and RES back to 30. Hold 10 for a minute and 5 for a minute | Every tap is 5, steady speed |

**Stop if** there is any fault or new warning light, the dash and the comma disagree, the car surges or brakes when it shouldn't, or cruise turns itself off.

**If the comma goes dark, brake straight away.** Don't unplug it while driving, and don't drive at a target to get a collision warning. No set speeds below 20 in traffic.

Upload all logs, and note the route of each drive for the pull requests. Going back: sunnypilot `claude/wizardly-fermat-0p9d4d`.

## Drive 1: `00000053--88629a7a78`, version 1

- No EyeSight, cruise or steering fault.
- With the set speed at 15 or lower, cruise stayed on for up to 82 seconds with no car ahead.
- With nothing to slow for, it held 14.5 to 15.3 mph for 18 seconds at 15.
- It slowed to 5 to 7 mph several times at a set speed of 13 or 15. That was openpilot's driving model, which is always active, not the set speed.
- **Failed step 3:** RES at 5, 10 and 15 went to 25, though the button was hidden in `CruiseControl`.
- At 79.5 s one tap of SET went from 25 to 15.
- Not covered: a steady 10 or 5 mph.

**Why:** the wheel buttons go to EyeSight first. In all 627 logged presses of SET and RES, its `ES_Distance.Cruise_Button` came about 50 ms before `CruiseControl`. RES can't be hidden from it.

## Drives 2 and 3: `00000054--47982f64d0` and `00000055--43417bdc38`, version 2

- No EyeSight, cruise or steering fault. All 12 times cruise turned off, the driver was braking.
- Every tap and hold gave the right step, up and down.
- **The dash shows openpilot's set speed**, down to 5 (seen by the driver).
- With nothing to slow for, it held 20.0 to 20.1 mph at 20, and 14.5 to 15.5 at 15.
- At a set speed of 12 it slowed to 6.6 mph with no car detected ahead. That was the driving model, not the set speed.
- **Bug, fixed in 2.1:** turning cruise on with SET at 22 mph, the set speed went from 20 to 35 for 0.16 s and then to 22. openpilot went back to EyeSight's set speed before EyeSight had updated it. It also happened once in drive 2 (30, 35, 22).
- Not covered: a steady 10 or 5 mph. At those set speeds the car was still slowing down most of the time (15 s at 10, 21 s at 5).

Replayed over all 502 logged segments, version 2 would have jumped 19 times and 2.1 never does. Nothing else differs. 2.1 shows the current speed until EyeSight updates, which can be a few mph off for a moment.

## Drive 4: `00000059--c536620e25`, version 2.1

- No EyeSight, cruise or steering fault.
- The CRUISE button at a set speed of 15 turned cruise off in 0.07 s, and RES went back to 15. The brake turned it off every time.
- Turning cruise on with SET went straight from 25 to 20 while EyeSight's own set speed was 40. No jump.
- At 10 it mostly held 9.3 to 10.7 mph, for 2 minutes in total.
- **At 5 it swung between 3.6 and 6.6 mph**, 4.9 on average, for 62 s.

**Why it swung:** below 3 m/s (6.7 mph) the throttle was held back after any deceleration until openpilot asked for more than 0.35 m/s² (`DECEL_REQ_OFF`). Holding 5 mph takes smaller requests, so the car slowed to 4 mph, and then the throttle jumped by about 800. All four jumps came at that limit.

**Fixed in 2.2:** the throttle is only held back below 2 m/s (4.5 mph), one line in `longitudinal.py`. The output differs only between about 2 and 7 mph and for requests from -0.1 to +0.3 m/s². In a simple simulation the swing goes from 3.6 to 5.8 mph at worst, to 4.7 to 5.2. This is the controller from PR 624, changed only here.

## Drives 5 and 6: `0000005f--e7572aad47` and `00000060--dc8399c374`, version 2.2

- No EyeSight, cruise or steering fault. The dash and openpilot always showed the same set speed.

| Set speed | Version 2.1, drive 4 | Version 2.2, drive 5 |
| --- | --- | --- |
| 5 | 3.6 to 6.6 mph, throttle jumps | 4.5 to 5.7 mph for 69 s, no throttle jumps |
| 7 | Not tested | 6.3 to 7.4 mph for 28 s, no throttle jumps |
| 10 to 5 and back, three times | Not tested | Every step right |

- The two holds at 5 were on different slopes: about 1.5 degrees up in drive 4, about 1 degree down in drive 5. The old rule would still have held the throttle back for 77 of the 84 s at that set speed in drive 5.
- **Not covered:** a steady 5 mph uphill. Both holds were shorter than planned (2 minutes at 5, 1 minute at 7).
- Drive 6 was normal traffic at set speeds of 20 to 45. openpilot made four full stops by itself, braking at 1.3 to 1.6 m/s² at most, against 1.2 to 1.5 in six stops with older versions. Behind a car it stopped with 3.4 to 4.0 m on the radar.
- Three pull-aways peaked at 1.9 to 2.1 m/s², against 1.7 to 2.1 before.
- Once, the car ahead crept and slowed again: the car started, braked below 1 mph, and then went. 2.2 changes nothing at that speed.

## Drive 7: `00000063--a1e3abb07b`, version 2.3

About 10 minutes, for the test plan of version 2.3. No EyeSight or steering fault. All 16 times cruise turned off, the driver was braking.

| Step | Result |
| --- | --- |
| SET with gas, from 20 | 3 of 3 went to 30 or 31, never below 20 first |
| SET with gas, below 20 | 3 of 3 went from 10 to 16 or 17 |
| SET with gas, EyeSight's set speed higher | 15 to 21, 15 to 22, then 22 to 35 |
| SET without gas, then RES | 5 mph steps |
| Holding SET with gas | EyeSight counts down 1 mph at a time in 3 of 3, like openpilot |
| 5 mph uphill | 4.5 to 5.3 mph for 19 s and 5.0 to 5.5 for 13 s, 3 to 4 degrees up, no throttle jumps |

- **Failed, fixed in 2.4:** a tap of SET 0.28 and 0.18 s after releasing the gas. EyeSight took the current speed (31 and 30), openpilot went from 20 to 15.
- Not covered: 5 minutes parked, normal driving, the CRUISE button, km/h. The holds at 5 were shorter than the planned minute.

**Why it failed:** EyeSight treats the gas as still pressed for about a second. In all 38 logged taps of SET while driving faster than its set speed, it took the current speed up to 0.93 s after the release, and stepped down from 1.29 s. 2.4 uses 1 s.

Replayed over all 548 logged segments, 2.4 differs from 2.3 in 8 places. All 8 start with a tap of SET within a second of releasing the gas.

## Drive 8: `00000067--6549d0f662`, version 2.4

About 17 minutes, for the test plan of version 2.4. No EyeSight or steering fault. All 7 times cruise turned off, the driver was braking.

| Step | Result |
| --- | --- |
| Parked | No fault in 3 minutes, not the planned 5. Cruise main off and on twice |
| SET just after the gas, from 20 or 21 | 3 of 3 went to 30 or 31, never lower first |
| SET just after the gas, from 10 or 11 | 3 of 3 went to 16, 17 or 18. SET over 3 s after the gas stepped down |
| Normal driving | About 11 minutes at set speeds of 25 or more. Three full stops, braking at 1.1 to 1.5 m/s² at most, 3.9 m behind the car in the one with a car ahead. Pull-aways peaked at 1.9 to 2.0 m/s² |

- The taps of SET came 0 to 0.6 s after the gas.
- openpilot braked at up to about 2.3 m/s² from 30 to 6 mph just before the driver turned right. That was the driving model, not the set speed.
- In the next drive, `00000068--3dad31f3f7`, EyeSight gave a collision warning at about 5 mph with cruise off, and the driver braked. The panda refused openpilot's messages for those 3.4 s and passed on all of EyeSight's, as intended.
- Not covered: the CRUISE button to turn cruise off (passed in drive 4), km/h.

## Version 2

| Set speed | SET | RES |
| --- | --- | --- |
| Turning cruise on | The current speed, 5 at the lowest | The last set speed |
| On | Tap: next multiple of 5 down, to 5. With the gas pressed or released less than 1 s ago, and faster than the set speed: the current speed. Hold: 1 mph at a time | Tap: next multiple of 5 up. Hold: 1 mph at a time |

- The steps are the same all the way up and down: 35, 30, 25, 20, 15, 10, 5 and back.
- The set speed is EyeSight's until it goes below 20. From then on openpilot counts the presses itself, until cruise is turned on with SET at 20 or faster, SET takes a current speed above EyeSight's set speed, or cruise main is switched off.
- Only for cars set to mph. In km/h the set speed is always EyeSight's, because its minimum there has not been measured.
- EyeSight counts RES too, so its own set speed ends up higher, by up to 15 mph. openpilot sends the dash EyeSight's status message (`ES_DashStatus`, 0x166) with openpilot's set speed in it.
- Safety blocks that message unless it is one of EyeSight's last two with only the set speed changed.

**If openpilot crashes or the comma loses power while cruise is on, EyeSight may take over and accelerate hard.** Brake straight away, which turns cruise off. See [If the comma dies](#if-the-comma-dies).

Replayed through version 2, every logged tap gives the right step, and all 86 times cruise was turned on with SET below 20, it takes the current speed.

### Not known until it's driven

- Whether anything else in the car uses it.

## If the comma dies

All options and a recommendation: [POWER_LOSS.md](POWER_LOSS.md).

Checked in 492 logged segments on 2026-12-23. What the car really does has not been recorded. **Don't test it by unplugging the comma while driving.**

- EyeSight sees the car stay below its own set speed and keeps asking for more gas. In drive 1, with EyeSight at 20 and openpilot at 15 or lower, its `Cruise_Throttle` reached 6233 at about 11 mph. openpilot's own limit there is about 2960. openpilot replaces that command only while it runs.
- The highest in all logged drives with openpilot longitudinal: 6630 with EyeSight at 20, 7373 below 15 mph, and **9307 at set speeds of 45 to 55**. `Cruise_Throttle` has 13 bits, so above 8191 it starts again from 0 and the next bits go from 1 to 2. Readings of that signal alone miss this.
- This isn't new in version 2. It can happen in any build with openpilot longitudinal when openpilot goes slower than EyeSight wants. The highest requests come at normal set speeds. Low set speeds make it last longer.
- openpilot can't lower EyeSight's set speed. No message on any of the three buses has the buttons before EyeSight reports them, so they are probably wired to it.

### Considered: telling EyeSight that cruise is off

Not built. It would change `Cruise_Activated` in the `CruiseControl` (0x144) copy sent to EyeSight.

For it:

- EyeSight's own cruise state follows 0x144 about 40 ms later.
- With cruise off and no foot on the gas, its `Cruise_Throttle` never went above 2220 (74,780 frames, without openpilot driving).
- With cruise off, 8 of 12 collision warnings led to braking, up to a pressure of 1402.

Against it:

- When the comma dies, EyeSight sees the car's real message again, with cruise on, and could switch itself back on. Every logged switch-on had a button press, so this is unknown.
- The car doesn't drop cruise when `ES_Status.Cruise_Activated` goes to 0: it stayed on in 183 of 187 times openpilot sent that for over 0.3 s, for up to 25 s.
- It does drop cruise on EyeSight's cancel request (`ES_Distance.Signal2`, bit value 2). With cruise off, that was set only 52% of the time while coasting at 3 to 20 mph.
- Other messages would still say cruise is on, which might fault EyeSight. A fault turns off its emergency braking until the car is restarted.
- It's unknown what RES does to its set speed in that state, or how to switch it back on above 20 without a button press.

The cancel request was set 100% of the time with the driver braking while moving. Faking the brake pedal to get it is ruled out: it would give the emergency braking false information.

## Test plan for version 2.4

**Passed in drive 8**, with a shorter parked step and less normal driving than planned. **Don't test the comma losing power.** It is the only open problem of this feature in mph.

| Step | What to do | Pass |
| --- | --- | --- |
| 1. Parked | Idle 5 minutes in park, alpha longitudinal on. Turn cruise main on and off | No fault, the dash looks normal |
| 2. SET just after the gas, from 20 | Set speed 20. Gas to about 30, release the gas, tap SET right away. Three times | About 30, never below 20 first |
| 3. SET just after the gas, below 20 | Set speed 10. Gas to about 15, release the gas, tap SET right away. Three times | About 15. A few seconds later, SET goes down to the next multiple of 5 |
| 4. Normal driving | 20 minutes on usual roads, set speed 25 or more, with stops and pull-aways behind other cars as they come. Turn cruise off once with the CRUISE button | As before, no fault, dash and comma always agree |

**Stop if** there is any fault or new warning light, the dash goes blank or flickers, the dash and the comma disagree, the car surges or brakes when it shouldn't, or cruise turns itself off.

Upload all logs for every route. Going back to version 2.3: sunnypilot commit `1aaf5255`, on the same branch.

## Test plan for version 2

Steps 1 to 5 of version 2 passed with 2.1, except for how steady 5 mph is. The steps for 2.2 passed in drives 5 and 6, with shorter holds.

### Version 2.2

Foot over the brake, on an empty road.

| Step | What to do | Pass |
| --- | --- | --- |
| 1 | Hold 5 mph for 2 minutes | Close to 5, without the slow swing |
| 2 | Hold RES from 5, let go at 7, and hold that for a minute | Steady |
| 3 | Set speed from 10 to 5 and back, three times | Smooth, no surge |
| 4 | Stop behind a car, only if it happens in normal driving | Stops and pulls away as before |

**Stop if** the car surges, creeps toward a car ahead, or is slower to stop.

### Version 2

Hands on the wheel and foot over the brake throughout. Steps 3 to 5 need an empty, flat, straight road or a large empty lot, in daylight, with nobody behind or ahead.

| Step | What to do | Pass |
| --- | --- | --- |
| 1. Parked | Idle 5 minutes in park, alpha longitudinal on. Turn cruise main on and off | No fault. The dash looks normal |
| 2. Normal speeds | 10 minutes, usual roads, cruise at 25 mph or more. Tap and hold SET and RES, cancel, brake, resume | Dash and comma always show the same speed. No fault |
| 3. Down and up | From 30, tap SET down to 10, then RES back up to 30. Then hold SET from 23 to 17, and RES back | Every tap is 5, every step of a hold is 1. **Dash and comma agree**, also below 20 |
| 4. Turning it on | Press SET at about 15 mph. Brake, then RES | 15 both times |
| 5. Holding | 10 mph for 2 minutes, then 5 mph for a minute | Cruise stays on. Slows down only for a reason |

**Don't use set speeds below 20 in traffic, even after all five pass**, until [the comma dying](#if-the-comma-dies) is solved. Use them only on an empty road with a foot over the brake. Before driving, check that the comma's cable is firmly seated. Upload all logs.

**If the comma goes dark or restarts, brake straight away**, at any speed.

**Stop if** there is any fault or a new warning light, the dash goes blank or flickers, the dash and the comma disagree, the car surges or brakes when it shouldn't, cruise turns itself off, or the wheel swings.

Going back: sunnypilot `claude/amazing-goldberg-cwsnur` (`bf02bea4`).
