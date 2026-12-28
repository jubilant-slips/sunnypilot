# Test plan: more steering torque at low speed

Status: second version, agreed on 2026-12-27. Parts 1 and 2 are driven, parts 3 and 4 are not. Any change to the limit or the stop
conditions needs a new sign-off.

Changed in the second version: 2350 is held up to 20 mph instead of 15, part 3 is a second lot session for what part 2 missed, and the
decision to go on rests on the gain over all three speeds instead of 10 mph alone.
Car: 2019 Outback, `SUBARU_OUTBACK_PREGLOBAL_2018`. Branch: `subaru-low-speed-torque`, built on `subaru-preglobal-test` `b79a5c180f`.

## Question

Does openpilot turn tighter at low speed with this limit, without a steering fault and without wobbling?

## What changes on the car

- Always: the steering unit's second fault bit is a steering fault. sunnypilot disengages and shows "LKAS Fault: Restart the Car".
- With "More Steering Torque at Low Speed" off: nothing else. It is off by default.
- With it on, the most torque openpilot may use depends on speed. The safety code enforces the same limit:

| Speed | Limit | Today |
| --- | --- | --- |
| up to 20 mph | 2350 | 2047 |
| 25 mph | 2185 | 2047 |
| 29 mph and up | 2047 | 2047 |

- Below 29 mph, everything openpilot asks for grows with the limit, not only the most it can ask for. That is how Rivian's limit works too.
- How fast torque may rise and fall, and how the driver overrides it, stay as they are.

## What is known (2026-12-27, one car, one lot)

| Torque | Cornering at 15 mph | Cornering at 20 mph |
| --- | --- | --- |
| 2047 | 1.45 m/s^2 | 1.62 m/s^2 |
| 2243 | 1.64 | 1.98 |
| 2350 | 1.72 | 2.13 |

- 2047 gives about 1.9 to 2.0 m/s^2 between 23 and 40 mph on normal drives.
- Those runs weren't all at the same speed. With speed fitted, going from 2047 to 2350 gave 16% more cornering over 10, 15 and 20 mph
  (likely range 11 to 22%). Hardest cornering at 2350: 2.3 m/s^2.
- No faults in 28 runs at up to 2350 at 15 and 20 mph, or in the runs at up to 2450 at 10 mph.
- With the first version of this limit, about 4.5 minutes of lot driving: no faults, about 20 s of it above 2047.
- **The steering faulted once, at 10 mph, as the command passed about 2500.** It ignored openpilot until a restart, and EyeSight faulted
  0.9 s later. The car's own power steering kept working.
- openpilot was at the limit for 0.6% of about 9 hours of normal driving, mostly below 13 mph.

## What isn't known

- How much the car gains at 10 mph. Depending on how speed is corrected for, 1 to 17%.
- What more than 2047 does between 20 and 29 mph. No run has tested it.
- Whether the extra torque caused the wobble seen at 5 mph: the wheel swung 10 to 20 degrees about every 1.7 s, going nearly straight.
  Older drives at 2047 do it too, but less.
- Whether the fault can come at a lower torque after minutes of use, when hot or cold, or on a rough road.
- Whether the wheel wobbles on a normal road, since openpilot reacts up to 15% harder.

## Part 1: repeat 10 mph in the closed lot (done)

On `subaru-torque-sweep`, with its own plan and "Torque Sweep: 10 mph Only": 16 runs at 2047, 2243 and 2350, holding for 3 s.
The first version asked for no fault and at least 5% harder cornering at 2350.

**Result:** all 16 runs finished without a fault. The gain at 10 mph alone was too unclear to call, so the 5% was not shown there. Both of us
agreed to go on because the gain over all three speeds is 16%, from more runs.

## Part 2: first use, same lot (done)

1. Write down the current branch and commit. Install this branch and let it build at home.
2. Drive there with the setting **off**. Steering should feel as usual.
3. Car off, turn the setting on, start the car.
4. At 10, 15 and 20 mph, let openpilot steer and push against it, twice in each direction. It has to give way as easily as before.
5. Creep at 3 to 8 mph for a few minutes with openpilot steering.

**Result:** no faults. openpilot gave up half its torque within 0.34 s in all nine clear pushes. Only one push was in a left turn and none
was at 20 mph.

## Part 3: what part 2 missed, same lot

1. Write down the current branch and commit. Install the new version at home and let it build.
2. Drive there with the setting **off**. Steering should feel as usual.
3. Setting off: creep nearly straight at 5 mph with openpilot steering for at least a minute, hands resting lightly or just off the wheel.
4. Car off, turn the setting on, start the car. Creep the same way, in the same place, for at least a minute.
5. While openpilot steers left at 10 and 15 mph, push right against it, twice at each speed.
6. At 20 mph, push against it twice in each direction. Hold each push for about a second.
7. Car off, turn the setting off, and drive home. The logs are checked before part 4.

**Go on only if** there was no fault, openpilot gave way within 1 s every time, and the wheel doesn't wobble more with the setting on.

## Part 4: normal drives

- Hands on the wheel in every turn. If it faults halfway through a turn, openpilot stops steering at once.
- Dry, daylight, quiet roads you know. Choose a loop with several tight turns at 8 to 25 mph.
- Drive the loop twice with the setting off and twice with it on. Then use it until it has been on for at least 3 hours.
- Don't provoke anything: no harder turns or higher speeds than you would drive anyway.

## Stop, and turn the setting off, if

- there is any steering, EyeSight or sunnypilot fault. Steer yourself, stop somewhere safe, and restart the car. **Don't turn it back on**
- the wheel wobbles, hunts or jerks
- openpilot is harder to override than before
- it cuts a corner or runs wide in a way it didn't before
- the steering feels different afterwards, or there is a new noise or smell
- anything feels wrong. No reason needed

## Afterwards, from the logs

| Measure | Needed to keep it |
| --- | --- |
| Steering or EyeSight faults | none |
| Turning at least 15% less than wanted, at the limit, below 29 mph | less than with it off, on the same loop |
| Cornering while openpilot steers | under 3.0 m/s^2 |
| Override | openpilot gives up half its torque within 1 s of the push |
| Wobble | no more back-and-forth torque than with it off, on the same loop |

## Sign-off

- Driver: 2026-12-27 (first version), 2026-12-27 (second version)
- Claude: 2026-12-27 (first version), 2026-12-27 (second version)
