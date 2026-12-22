# Draft: Subaru: openpilot longitudinal for the 2019 Outback 2.5i

Base: `sunnypilot/opendbc` master. Branch: `subaru-preglobal-long-control`. Open as [sunnypilot/opendbc#624](https://github.com/sunnypilot/opendbc/pull/624) at `16346062`: PR 1's commit, ours (`55704980`), Matt Purnell's rename and the pull-away fix. It sends the same messages as the build that was driven (`f508cdaa`) in 36,001 simulated steps. This is the current description, to paste over the one there once the routes are public.

---

Builds on #623, the safety model; the first commit here is that one.

The first pre-global car with alpha longitudinal: the 2019 Outback 2.5i, keeping EyeSight's AEB. The platform is named `SUBARU_OUTBACK_PREGLOBAL_2018` because opendbc groups 2018 and 2019 together, but only the engine firmware of the car it was tested on gets it. Other 2018-19 firmware, the 3.6R and every other car are unchanged.

- **Tune:** the throttle that holds speed, the throttle gain and the engine braking were measured on a 2019 Outback 2.5i. The throttle below 3 m/s was fit to 22 pull-aways from 12 drives of the same car. The CVT RPM, and the throttle step from 3 m/s up, are from a 2021 Forester.
- **Brake:** only covers what the closed throttle doesn't. The throttle never opens while the brake is on.
- **Stock AEB:** openpilot closes the throttle and the camera brakes.
- **Camera:** gets the responses it expects, so it doesn't fault.
- **Low-speed cancel:** below about 15 mph the camera cancels its own ACC when it has no lead, with a bit in `ES_Distance` (`Signal2`). openpilot slows for stops and curves without one, so while it's engaged that bit isn't passed on. The brake pedal and cancel button still reach the car directly. What else sets the bit isn't known.
- **Other pre-global cars and engines:** add an entry to `LONG_TUNE` with their own data. A car can have one for each engine. The tests check every entry, including that it stays under 2 m/s² at the safety limit.

**Replay.** 60 recordings of the 2019 Outback (364 minutes, 216 with openpilot longitudinal on) were run through this controller and safety code, using the logged messages and openpilot's logged acceleration requests. Throttle and brake were never on together. Outside of AEB and the relay switching off at the end of a drive, safety refused messages five times, one frame each, as the driver took over. This doesn't show how the car responds to this controller.

**On the road.** 13 minutes of openpilot controlling speed with this controller, up to 51 mph, and 17 minutes before the last commit. No fault on either. From 10 to 51 mph the car's acceleration followed the request within 0.08 to 0.14 m/s² RMS. It stopped 20 times with openpilot engaged, once behind a car on a 5.7° hill, and pulled away by itself 17 times.

**Maneuver report.** All seven maneuvers, three runs each, all 21 valid. No fault, no AEB, and throttle and brake never on together.

| Maneuver | Strongest half second, m/s² | Mean time to reach the request |
| --- | --- | --- |
| Start from stop, 1.5 | 1.77 to 1.84 | 1.27 s |
| Gas, 1.0 from 20 mph | 1.34 to 1.64 | 0.90 s |
| Gas, 2.0 from 20 mph | 1.76 to 1.82 | Not reached |
| Brake, 1.0 from 20 mph | -1.21 to -1.45 | 1.12 s |
| Brake, 3.5 from 20 mph | -3.61 to -3.67 | 1.25 s |

The half seconds are from wheel speed, the times are the report's own, from the comma's motion sensors. The hard brakes were on a slight uphill, about 1°, which adds roughly 0.1 to 0.2 m/s². The highest acceleration on this controller was 2.05 m/s² over half a second, as the wheels started to turn with 2.0 requested.

**Pull-aways.** The last commit releases the brake in 0.15 to 0.2 s, as the stock camera does, and stops the request growing while the car waits. Before it, the same 1.5 m/s² request took about 1.5 s to move the car and gave 1.96 to 2.10 m/s². Now it takes 0.8 s and gives 1.77 to 1.84.

**Cancel button.** Pressed at 18 mph, cruise was off within 0.1 s.

**Not covered.** Speeds above 51 mph, and openpilot pulling away on anything steeper than about 2° with the last commit. On the 5.7° hill the driver pressed the gas first.

**Open.** On an earlier build, cruise main turned off once after a standstill hold, and the car faulted when the gas was pressed. The cause isn't known. It didn't happen in more than 40 stops with openpilot engaged since.

Based on @mpurnell1's work, who wrote the original controller and figured out how to keep the camera from faulting, building on @nathanakalish's longitudinal work for global Subarus.

Assisted-by: Claude

Validation
* Dongle ID: dbf116cc11bc013d
* Route, maneuver report: 0000003a--e6d43fe20c
* Route, hill stop and up to 51 mph: 0000003b--3a16934a7b
* Route, cancel button: 00000036--4085df7df2

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Gze5DPivKStK4NYrMxXCsW
