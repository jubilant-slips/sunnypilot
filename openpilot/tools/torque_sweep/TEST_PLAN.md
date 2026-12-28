# Test plan: steering torque sweep

Status: fourth version, for a 10 mph repeat, agreed on 2026-12-27 and not run yet. The third version was agreed and run on 2026-12-27.
Any change to the limits, steps or stop conditions needs a new sign-off.
Car: 2019 Outback, `SUBARU_OUTBACK_PREGLOBAL_2018`. Branch: `subaru-torque-sweep`, built on `subaru-preglobal-test` `b79a5c180f`.

## Question

Does more torque than 2047 make the car corner harder at 15 and 20 mph, and by how much?

## The 10 mph repeat (fourth version)

"Torque Sweep: 10 mph Only" replaces "20 mph Only". Turn it on together with Steering Torque Sweep. Everything else in this plan applies.

- 16 runs: 2047, 2243 and 2350, left and right, every hold twice, with an override check at 2047 and 2350 in each direction.
- Holds last 3 s instead of 2 s, because the wheel was still turning when the first sweep's 1.5 s holds ended. A run covers up to 30 m.
- The wheel turns further than at 15 and 20 mph. A run still ends at 360 degrees.
- **After any fault, go home.** "If it faults at 15 mph" is about the third version and doesn't apply.
- "Set Speeds Below 20 mph" has to be on.

## What the second sweep showed (2026-12-27, 15 and 20 mph)

All 28 runs finished without a fault. 2350 cornered about 19% harder than 2047 at 15 mph (7 to 33%), and about 31% at 20 mph (24 to 39%).

## What the first sweep showed (2026-12-27, 10 mph only)

- **The steering faulted as the command passed about 2500.** It set bit 28 of `Steering_Torque`, now `Steer_Error_2`, and its output
  faded to nothing over 1.5 s. EyeSight faulted 0.9 s after the bit. Both cleared when the car was restarted.
- Every run up to 2450 was free of faults.
- 2450 cornered about 8% harder than 2047, give or take 15%. These were single runs, and still rising when they ended.
- openpilot gave way in all four override checks, two each at 2047 and 2450.
- The sweep didn't notice the fault and went on to the next run. The plan had said it would stop.

## What changes on the car

- With the toggle on or off: `Steer_Error_2` is a steering fault. sunnypilot disengages and shows "LKAS Fault: Restart the Car".
- With the toggle off, nothing else: the torque limit stays 2047 at every speed.
- With "Steering Torque Sweep" on, for one drive:
  - The limit is 2350 up to 10 m/s (22 mph), falling to 2047 at 13 m/s (29 mph). The safety code enforces the same limit.
    That is 100 below the highest level that ran without a fault, and about 150 below where it faulted.
  - sunnypilot asks for no steering torque except during a run. **You steer the rest of the time, also with sunnypilot engaged.**
- How fast torque may rise and fall, and how the driver overrides it, stay as they are.
- The toggle turns itself off when the car is turned off.

The fault has only been seen once, at 10 mph. Nobody knows that it can't come at a lower torque at 15 or 20 mph.

## The steps

28 runs, lowest torque first, left and right, every hold twice:

| Speed | Torque levels |
| --- | --- |
| 15 mph | 2047, 2243, 2350 |
| 20 mph | the same |

At 15 mph, the first run at 2047 and 2350 in each direction is an **override check**: the screen tells you which way to push.
Push hard and keep pushing until the text changes. Nothing is measured at a level until openpilot has given way at it.

A hold lasts about 3.5 s: torque builds for about 1 s, holds for 2 s, then drops. An override check lasts up to 4.5 s.
Allow about 15 minutes in all.

## If it faults at 15 mph

One more go at 20 mph, on the same visit. The sweep remembers the highest torque sent in the run that ended in a fault, also after a
restart, and never goes that high again:

| It faulted at | Levels left at 20 mph |
| --- | --- |
| 2244 to 2350 | 2047, 2243 |
| 2048 to 2243 | 2047 |
| 2047 or less | none, the sweep won't start. Go home |

1. Stop, turn the car off and wait for the settings to unlock.
2. Start the car with the sweep **off**. Check that there is no warning on the dash or the screen, and that sunnypilot steers normally
   for a minute. If not, go home.
3. Turn the car off. Turn on both Steering Torque Sweep and Torque Sweep: 20 mph Only. Start the car.
4. The override checks come first again, now at 20 mph.

**After a second fault, or if openpilot didn't give way in an override check, go home.** The 20 mph setting also works without a fault,
for example if the 15 mph runs are done and you had to break off.

## It ends the whole sweep by itself when

- the car reports a steering, cruise or EyeSight fault
- the rack gives less than half of the torque for 0.3 s, whether or not the car reports a fault
- you pushed for 0.5 s in an override check and openpilot didn't give up half of its torque

## It ends a run by itself when

- you hold the wheel firmly for 0.1 s, brake, or steering turns off. It tries again, up to 3 times
- the speed is off by more than 1.5 m/s (3.4 mph). It tries again, up to 3 times
- it felt no push in an override check. It tries again until it does
- cornering passes 2.8 m/s^2 (sunnypilot's own limit is 3.0)
- the wheel passes 360 degrees

It doesn't go to a higher level when a level didn't finish, passed a limit, or gave no extra torque at the rack.

## Where

- Private or closed, empty, and with permission. Never a public road.
- Dry, flat, and at least 100 x 80 m clear, with no poles, curbs, islands or people. A run covers up to 40 m, or 50 m
  for an override check at 20 mph, turning to one side, and you need room to stop and turn round.
- If a run didn't end, the car would drive a circle about 80 m across at 20 mph, if it corners at 2.0 m/s^2.

## Before

1. Write down the current branch and commit from Settings > Software. That is the way back.
2. Install the branch. Drive normally with the toggle **off** first and check that steering feels unchanged.
3. Park in the lot. Turn the car off, wait for the settings to unlock, and turn on
   Settings > Vehicle > Steering Torque Sweep. Start the car.
4. "Set Speeds Below 20 mph" has to be on, or cruise can't hold 15 mph.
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

- any steering, EyeSight or sunnypilot fault appears. Steer yourself, stop, and see "If it faults at 15 mph"
- the wheel shakes, or torque comes when no run is active
- an override check takes more effort than you are comfortable with
- the steering feels weaker or different afterwards, or there is a new noise or smell
- anything feels wrong. No reason needed

## Afterwards

`python openpilot/tools/torque_sweep/report.py <folder with the pulled segments>` prints rack output, cornering, jerk and wheel
angle for each run, the torque that gives 2.0 m/s^2 at each speed, and how fast openpilot gave way in each override check.

| Measure | Needed to use a level in normal driving |
| --- | --- |
| Rack output | rises with the command, and fades less than 5% during the hold |
| Cornering | under 3.0 m/s^2 in every run, both directions |
| Override | openpilot gives up half its torque within 1 s of the push, both directions |
| Faults | none |

This sweep doesn't show how the steering behaves on a normal drive at higher torque, for example whether the wheel oscillates.
That is a separate change and a separate test.

## Sign-off

- First version: driver and Claude, 2026-12-27
- Second version, driver: 2026-12-27
- Second version, Claude: 2026-12-27
- Third version, driver: 2026-12-27
- Third version, Claude: 2026-12-27
- Fourth version, driver: 2026-12-27
- Fourth version, Claude: 2026-12-27
