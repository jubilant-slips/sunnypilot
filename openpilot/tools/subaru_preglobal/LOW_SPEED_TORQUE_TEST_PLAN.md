# Test plan: more steering torque at low speed

Status: agreed on 2026-12-27, not driven yet. Any change to the limit or the stop conditions needs a new sign-off.
Car: 2019 Outback, `SUBARU_OUTBACK_PREGLOBAL_2018`. Branch: `subaru-low-speed-torque`, built on `subaru-preglobal-test` `b79a5c180f`.

## Question

Does openpilot turn tighter at low speed with this limit, without a steering fault and without wobbling?

## What changes on the car

- Always: the steering unit's second fault bit is a steering fault. sunnypilot disengages and shows "LKAS Fault: Restart the Car".
- With "More Steering Torque at Low Speed" off: nothing else. It is off by default.
- With it on, the most torque openpilot may use depends on speed. The safety code enforces the same limit:

| Speed | Limit | Today |
| --- | --- | --- |
| up to 15 mph | 2350 | 2047 |
| 20 mph | 2242 | 2047 |
| 25 mph | 2134 | 2047 |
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
- No faults in 28 runs at up to 2350 at 15 and 20 mph, or in the runs at up to 2450 at 10 mph.
- **The steering faulted once, at 10 mph, as the command passed about 2500.** It ignored openpilot until a restart, and EyeSight faulted
  0.9 s later. The car's own power steering kept working.
- openpilot was at the limit for 0.6% of about 9 hours of normal driving, mostly below 13 mph.

## What isn't known

- How much the car gains at 10 mph. The holds there ended before the wheel had settled.
- What 2350 does below 9 mph, where the tires resist most.
- Whether the fault can come at a lower torque after minutes of use, when hot or cold, or on a rough road.
- Whether the wheel wobbles on a normal road, since openpilot reacts up to 15% harder.

## Part 1: repeat 10 mph in the closed lot

On `subaru-torque-sweep`, with its own plan and "Torque Sweep: 10 mph Only": 16 runs at 2047, 2243 and 2350, holding for 3 s.
**Go on only if** there was no fault, and 2350 cornered at least 5% harder than 2047 on average.

## Part 2: first use, same lot

1. Write down the current branch and commit. Install this branch and let it build at home.
2. Drive there with the setting **off**. Steering should feel as usual.
3. Car off, turn the setting on, start the car.
4. At 10, 15 and 20 mph, let openpilot steer and push against it, twice in each direction. It has to give way as easily as before.
5. Creep at 3 to 8 mph for a few minutes with openpilot steering.

## Part 3: normal drives

- Hands on the wheel in every turn. If it faults halfway through a turn, openpilot stops steering at once.
- Dry, daylight, quiet roads you know. Choose a loop with several tight turns at 8 to 25 mph.
- Drive the loop twice with the setting off and twice with it on. Then use it for at least 3 hours in all.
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

- Driver: 2026-12-27
- Claude: 2026-12-27
