# Set speeds below 20 mph, 2019 Outback 2.5i

**Proposed 2026-12-23, not agreed yet, not driven yet.** Agree on the test plan below before installing.

Build: sunnypilot `claude/elegant-hamilton-nuubed`, opendbc `subaru-preglobal-low-set-speed` (`4e24ec18`). That is PR 2 (sunnypilot/opendbc#624) with one commit on top, plus the torque tune from sunnypilot/opendbc#625.

## What it does

| Set speed | Who keeps it | SET | RES |
| --- | --- | --- | --- |
| Above 20 mph | EyeSight, as before | EyeSight | EyeSight |
| 20 | EyeSight, as before | Tap: 15. Hold: 19, 18, ... | EyeSight: 25 |
| Below 20 | openpilot | Tap: 10, 5. Hold: 1 mph at a time | Tap: 10, 15, 20. Hold: 1 mph at a time, stops at 20 |

- The comma shows the real set speed. **The dash keeps showing 20.**
- A press that brings the speed down to 20 stops there. Going lower takes a new press.
- After braking or cancel, RES goes back to the last low speed. SET starts at 20.
- SET with the gas pressed doesn't lower it.
- Only with openpilot longitudinal. If EyeSight's own set speed leaves 20, EyeSight's applies.

## How

EyeSight's set speed stays at 20 and ignores SET there, but RES would raise it to 25. So below 20 openpilot hides RES from it. The car's `CruiseControl` message (0x144) now goes to the camera through openpilot, like `Throttle` and `Brake_Type` already do. Safety blocks a copy unless it is one of the car's last ten messages, with nothing changed except that RES may be missing.

## Known from the logs

484 log segments, up to a minute each.

- EyeSight's set speed never went below 20 with cruise on, and SET at 20 left it at 20.
- With openpilot longitudinal, cruise stayed on below 20 mph with no car ahead. The longest stretch was 23 seconds.
- Replayed through the new code, the set speed is EyeSight's everywhere except after 8 presses of SET at 20. Engaging with SET gave 20 all 96 times EyeSight was at 20.
- RES to go back to a low speed is only covered by unit tests: no log has RES engaging with EyeSight at 20.

## Not known until it's driven

- Whether EyeSight reads the buttons from this message. If not, RES below 20 raises the set speed to 25.
- Whether EyeSight accepts the copies. It does for the two other messages.
- Whether cruise stays on for minutes at 5 to 15 mph with no car ahead. openpilot hides EyeSight's "too slow" cancel, which may have other causes.
- How steady the speed is. From 5 to 20 mph, requests under 0.4 m/s² were followed within about 0.12 to 0.24 m/s². Below 5 mph the car pulls harder than asked.
- Steering. From 12 to 3 mph, earlier drives had the wheel swinging left and right.

## Test plan

Hands on the wheel and foot over the brake throughout. Steps 3 to 5 need an empty, flat, straight road or a large empty lot, in daylight, with nobody behind or ahead. If EyeSight's own cruise light goes out or the car speeds up, brake.

| Step | What to do | Pass |
| --- | --- | --- |
| 1. Parked | Idle 5 minutes in park, alpha longitudinal on. Turn cruise main on and off | No EyeSight or openpilot fault |
| 2. Normal speeds | 10 minutes, usual roads, cruise at 25 mph or more. Tap and hold SET and RES, cancel, brake, resume | Dash and comma always show the same speed. No fault |
| 3. 15 mph | At 20, tap SET. Hold 15 for a minute. Tap RES once, then once more | Comma 15, 20, 25. **The dash stays at 20 after the first RES** |
| 4. 10 mph | Tap SET down to 10. Hold for 2 minutes. Brake, then press RES | Speed stays within 2 mph, cruise stays on. RES goes back to 10 |
| 5. 5 mph | Only if step 4 passed. Hold for a minute | The same |

Use the low speeds in traffic only after all five pass. Upload all logs.

**Stop if** EyeSight shows a fault, the car surges or brakes when it shouldn't, cruise turns itself off, the wheel swings, or the first RES at 15 shows 25 on the dash. For the last one, tap SET to get back to 20 and don't use the low speeds.

Going back: sunnypilot `claude/amazing-goldberg-cwsnur` (`bf02bea4`).
