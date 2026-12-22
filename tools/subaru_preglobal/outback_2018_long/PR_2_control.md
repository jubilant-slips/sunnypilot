# Draft: Subaru: openpilot longitudinal for the 2019 Outback 2.5i

Base: `sunnypilot/opendbc` master. Branch: `subaru-preglobal-long-control`. Open as [sunnypilot/opendbc#624](https://github.com/sunnypilot/opendbc/pull/624) at `30a5e3b2`: PR 1's commit, ours (`55704980`) and Matt Purnell's rename, which sends the same messages in 36,001 simulated steps. The pull-away fix goes on top once it's been driven. This is the current description, to paste over the one there. Add the dongle ID and routes at the end once they're public.

---

Builds on #623, the safety model; the first commit here is that one.

The first pre-global car with alpha longitudinal: the 2019 Outback 2.5i, keeping EyeSight's AEB. The platform is named `SUBARU_OUTBACK_PREGLOBAL_2018` because opendbc groups 2018 and 2019 together, but only the engine firmware of the car it was tested on gets it. Other 2018-19 firmware, the 3.6R and every other car are unchanged.

- **Tune:** the throttle that holds speed, the throttle gain and the engine braking were measured on a 2019 Outback 2.5i. The throttle below 3 m/s was fit to 22 pull-aways from 12 drives of the same car. The CVT RPM, and the throttle step from 3 m/s up, are from a 2021 Forester.
- **Brake:** only covers what the closed throttle doesn't. The throttle never opens while the brake is on.
- **Stock AEB:** openpilot closes the throttle and the camera brakes.
- **Camera:** gets the responses it expects, so it doesn't fault.
- **Low-speed cancel:** below about 15 mph the camera cancels its own ACC when it has no lead, with a bit in `ES_Distance` (`Signal2`). openpilot slows for stops and curves without one, so while it's engaged that bit isn't passed on. The brake pedal and cancel button still reach the car directly. What else sets the bit isn't known.
- **Other pre-global cars and engines:** add an entry to `LONG_TUNE` with their own data. A car can have one for each engine. The tests check every entry, including that it stays under 2 m/s² at the safety limit.

**Replay.** 48 recordings of the 2019 Outback (324 minutes, 177 with openpilot longitudinal on) were run through this controller and safety code, using the logged messages and openpilot's logged acceleration requests. Throttle and brake were never on together. Outside of AEB and the relay switching off at the end of a drive, safety refused messages three times, one frame each, as the driver pressed the gas. This doesn't show how the car responds to this controller.

**On the road.** 17 minutes of openpilot controlling speed, up to 48 mph, without a fault. It held four stops for 18 to 43 s. In three pull-aways it asked for up to 1.6, 2.0 and 2.0 m/s², and the car's strongest half second was 1.76, 1.80 and 1.79 m/s². `aEgo` read 2.19 for under 0.2 s as the wheels started to turn in the last one, while the comma's accelerometer read about 1.5. Above 10 mph the car followed requests within 0.18 to 0.28 m/s² RMS.

**Maneuver report.** All seven maneuvers, three runs each, 20 of 21 valid (cancel was pressed during one). No fault, no AEB, and throttle and brake never on together.

| Maneuver | Strongest half second, m/s² | Mean time to reach the request |
| --- | --- | --- |
| Start from stop, 1.5 | 1.96 to 2.10 | 1.78 s |
| Gas, 1.0 from 20 mph | 1.31 to 1.37 | 0.90 s |
| Gas, 2.0 from 20 mph | 1.69 to 1.95 | Not reached |
| Brake, 1.0 from 20 mph | -1.33 to -1.57 | 0.98 s |
| Brake, 3.5 from 20 mph | -3.23 to -3.65 | 1.15 s, one run of three |

The half seconds are from wheel speed, the times are the report's own, from the comma's motion sensors. The highest acceleration with openpilot in control was 2.18 m/s², getting up to speed on a 2.5° downhill, or 1.75 without the slope. The strongest braking was -3.65 over half a second and -3.48 over a full second. A pull-away starts about 1.5 s after the request: the brake takes 1 s to release and the engine another 0.5 s. openpilot's request grows from 1.5 to 2.0 in that time, so the car pulls away harder than first asked. A fix for both is ready and will be added here once it has been driven.

**Cancel button.** Pressed at 18 mph, cruise was off within 0.1 s.

**Not covered.** Highway speed.

**Open.** On an earlier build, cruise main turned off once after a standstill hold, and the car faulted when the gas was pressed. The cause isn't known. It didn't happen in 24 stops with openpilot engaged on six later drives.

Based on @mpurnell1's work, who wrote the original controller and figured out how to keep the camera from faulting, building on @nathanakalish's longitudinal work for global Subarus.

Assisted-by: Claude

Validation
* Dongle ID: to be added
* Route: to be added, before this is ready for review

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Gze5DPivKStK4NYrMxXCsW
