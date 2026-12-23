# Set speeds below 20 mph, 2019 Outback 2.5i

Sunnypilot `claude/elegant-hamilton-nuubed`, opendbc `subaru-preglobal-low-set-speed`: PR 2 (sunnypilot/opendbc#624), the torque tune from sunnypilot/opendbc#625, and this feature.

| Version | opendbc | State |
| --- | --- | --- |
| 1 | `4e24ec18` | Driven 2026-12-22. RES jumps from 15 to 25. **Don't use its low speeds in traffic** |
| 2 | `70218837` | **Proposed 2026-12-23, test plan not agreed yet, not driven.** This branch still points at version 1 |

## Drive 1: `00000053--88629a7a78`, version 1

- No EyeSight, cruise or steering fault.
- With the set speed at 15 or lower, cruise stayed on for up to 82 seconds with no car ahead.
- With nothing to slow for, it held 14.5 to 15.3 mph for 18 seconds at 15.
- It slowed to 5 to 7 mph several times at a set speed of 13 or 15. That was openpilot's vision (experimental mode), not the set speed.
- **Failed step 3:** RES at 5, 10 and 15 went to 25, though the button was hidden in `CruiseControl`.
- At 79.5 s one tap of SET went from 25 to 15.
- Not covered: a steady 10 or 5 mph.

**Why:** the wheel buttons go to EyeSight first. In all 627 logged presses of SET and RES, its `ES_Distance.Cruise_Button` came about 50 ms before `CruiseControl`. RES can't be hidden from it.

## Version 2

| Set speed | SET | RES |
| --- | --- | --- |
| Turning cruise on | The current speed, 5 at the lowest | The last set speed |
| On | Tap: next multiple of 5 down, to 5. Hold: 1 mph at a time | Tap: next multiple of 5 up. Hold: 1 mph at a time |

- The steps are the same all the way up and down: 35, 30, 25, 20, 15, 10, 5 and back.
- The set speed is EyeSight's until it goes below 20. From then on openpilot counts the presses itself, until cruise is turned on with SET at 20 or faster, or cruise main is switched off.
- EyeSight counts RES too, so its own set speed ends up higher, by up to 15 mph. openpilot sends the dash EyeSight's status message (`ES_DashStatus`, 0x166) with openpilot's set speed in it.
- Safety blocks that message unless it is one of EyeSight's last two with only the set speed changed.

**If openpilot crashes or the comma loses power while cruise is on, EyeSight may carry on with its own, higher set speed.** Brake if that happens.

Replayed through version 2, every logged tap gives the right step, and all 86 times cruise was turned on with SET below 20, it takes the current speed.

### Not known until it's driven

- Whether the dash takes its set speed from this message, and shows numbers below 20.
- Whether anything else in the car uses it.

## Test plan for version 2

Hands on the wheel and foot over the brake throughout. Steps 3 to 5 need an empty, flat, straight road or a large empty lot, in daylight, with nobody behind or ahead.

| Step | What to do | Pass |
| --- | --- | --- |
| 1. Parked | Idle 5 minutes in park, alpha longitudinal on. Turn cruise main on and off | No fault. The dash looks normal |
| 2. Normal speeds | 10 minutes, usual roads, cruise at 25 mph or more. Tap and hold SET and RES, cancel, brake, resume | Dash and comma always show the same speed. No fault |
| 3. Down and up | From 30, tap SET down to 10, then RES back up to 30. Then hold SET from 23 to 17, and RES back | Every tap is 5, every step of a hold is 1. **Dash and comma agree**, also below 20 |
| 4. Turning it on | Press SET at about 15 mph. Brake, then RES | 15 both times |
| 5. Holding | 10 mph for 2 minutes, then 5 mph for a minute | Cruise stays on. Slows down only for a reason |

Use the low speeds in traffic only after all five pass. Upload all logs.

**Stop if** there is any fault or a new warning light, the dash goes blank or flickers, the dash and the comma disagree, the car surges or brakes when it shouldn't, cruise turns itself off, or the wheel swings.

Going back: sunnypilot `claude/amazing-goldberg-cwsnur` (`bf02bea4`).
