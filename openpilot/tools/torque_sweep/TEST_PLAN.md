# Test plan: steering torque sweep

Status: agreed on 2026-12-27, not run yet. Any change to the limits, steps or stop conditions needs a new sign-off.
Car: 2019 Outback, `SUBARU_OUTBACK_PREGLOBAL_2018`. Branch: `subaru-torque-sweep`, built on `subaru-preglobal-test` `b79a5c180f`.

## Question

How much torque does it take to corner equally hard at 10, 15 and 20 mph, and does the steering rack deliver it?
Today's limit is 2047 at every speed. The highest this car has run is 2243.

## What changes on the car

- With the toggle off, nothing: the torque limit stays 2047 at every speed.
- With "Steering Torque Sweep" on, for one drive:
  - The limit is 2800 up to 10 m/s (22 mph), falling to 2047 at 13 m/s (29 mph). The safety code enforces the same limit.
  - sunnypilot asks for no steering torque except during a run. **You steer the rest of the time, also with sunnypilot engaged.**
- How fast torque may rise and fall, and how the driver overrides it, stay as they are.
- The toggle turns itself off when the car is turned off.

## The steps

48 runs, lowest torque first, left and right at each level:

| Speed | Torque levels |
| --- | --- |
| 10 mph | 2047, 2243, 2350, 2450, 2550, 2650, 2800 |
| 15 mph | the same |
| 20 mph | the same |

At 10 mph, the first run at 2047, 2450 and 2800 in each direction is an **override check**: the screen tells you to turn the
wheel the other way. Nothing is measured at a level until you have shown you can push through it.

A run lasts about 3.5 s: torque builds for about 1 s, holds for 1.5 s, then drops. Allow 20 to 30 minutes in all.

## It ends a run by itself when

- you hold the wheel firmly, brake, or steering turns off. It tries again, up to 3 times
- the speed is off by more than 1.5 m/s (3.4 mph). It tries again, up to 3 times
- cornering passes 2.8 m/s^2 (sunnypilot's own limit is 3.0)
- the wheel passes 360 degrees

It doesn't go to a higher level when a level didn't finish, passed a limit, or gave no extra torque at the rack.
A steering fault ends the whole sweep.

## Where

- Private or closed, empty, and with permission. Never a public road.
- Dry, flat, and at least 100 x 60 m clear, with no poles, curbs, islands or people. A run needs up to 46 m ahead and
  10 m to the side, and you need room to stop and turn round.
- If a run didn't end, the car would drive a circle up to about 70 m across at 20 mph.

## Before

1. Write down the current branch and commit from Settings > Software. That is the way back.
2. Install the branch. Drive normally with the toggle **off** first and check that steering feels unchanged.
3. Park in the lot. Turn the car off, wait for the settings to unlock, and turn on
   Settings > Vehicle > Steering Torque Sweep. Start the car.
4. "Set Speeds Below 20 mph" has to be on, or cruise can't hold 10 and 15 mph.
5. Check that the screen shows "Lateral Maneuver Mode". If it doesn't, stop: the toggle didn't take.

## Each run

1. Turn on steering and set cruise to the speed shown. Keep a foot over the brake: with a set speed below 20 mph, the car
   speeds up to 20 if the comma loses power.
2. Read which way the next run turns, and point the car so that side is clear.
3. Straighten up and loosen your grip, with your hands still around the wheel. It counts down from 2.
4. The wheel turns by itself. Keep your thumbs out of the spokes.
5. When the text changes, take the wheel and drive round for the next one.

To skip or pause, keep a firm hold of the wheel. To stop, brake, then turn the car off.

## Stop the test if

- any steering, EyeSight or sunnypilot fault appears
- the wheel shakes, or torque comes when no run is active
- an override check takes more effort than you are comfortable with
- the steering feels weaker or different afterwards, or there is a new noise or smell
- anything feels wrong. No reason needed

## Afterwards

`python openpilot/tools/torque_sweep/report.py <folder with the pulled segments>` prints rack output, cornering, jerk and wheel
angle for each level, the torque that gives 2.0 m/s^2 at each speed, and how fast each override check let go.

| Measure | Needed to use a level in normal driving |
| --- | --- |
| Rack output | rises with the command, and fades less than 5% during the hold |
| Cornering | under 3.0 m/s^2 in every run, both directions |
| Override | openpilot lets go within 1 s of the push, both directions |
| Faults | none |

This sweep doesn't show how the steering behaves on a normal drive at higher torque, for example whether the wheel oscillates.
That is a separate change and a separate test.

## Sign-off

- Driver: 2026-12-27
- Claude: 2026-12-27
