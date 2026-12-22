# Draft: Subaru: openpilot longitudinal for the 2019 Outback 2.5i

Base: `sunnypilot/opendbc` master. Branch: `subaru-preglobal-long-control` (one commit, `55704980`, on top of PR 1's). Until PR 1 merges, GitHub shows its commit here too. Add the dongle ID and routes at the end once they're public.

---

Builds on #623, the safety model; only the last commit is new here.

The first pre-global car with alpha longitudinal: the 2019 Outback 2.5i, keeping EyeSight's AEB. The platform is named `SUBARU_OUTBACK_PREGLOBAL_2018` because opendbc groups 2018 and 2019 together, but only the engine firmware of the car it was tested on gets it. Other 2018-19 firmware, the 3.6R and every other car are unchanged.

- **Tune:** the throttle that holds speed, the throttle gain and the engine braking were measured on a 2019 Outback 2.5i. The throttle below 3 m/s was fit to 22 pull-aways from 12 drives of the same car. The CVT RPM, and the throttle step from 3 m/s up, are from a 2021 Forester.
- **Brake:** only covers what the closed throttle doesn't. The throttle never opens while the brake is on.
- **Stock AEB:** openpilot closes the throttle and the camera brakes.
- **Camera:** gets the responses it expects, so it doesn't fault.
- **Low-speed cancel:** below about 15 mph the camera cancels its own ACC when it has no lead, with a bit in `ES_Distance` (`Signal2`). openpilot slows for stops and curves without one, so while it's engaged that bit isn't passed on. The brake pedal and cancel button still reach the car directly. What else sets the bit isn't known.
- **Other pre-global cars and engines:** add an entry to `LONG_TUNE` with their own data. A car can have one for each engine. The tests check every entry, including that it stays under 2 m/s² at the safety limit.

**Replay.** 48 recordings of the 2019 Outback (324 minutes, 177 with openpilot longitudinal on) were run through this controller and safety code, using the logged messages and openpilot's logged acceleration requests. Throttle and brake were never on together. Outside of AEB and the relay switching off at the end of a drive, safety refused messages three times, one frame each, as the driver pressed the gas. This doesn't show how the car responds to this controller.

**On the road.** 17 minutes of openpilot controlling speed, up to 48 mph, without a fault. It held four stops for 18 to 43 s. In three pull-aways it asked for up to 1.6, 2.0 and 2.0 m/s², and the car's strongest half second was 1.76, 1.80 and 1.79 m/s². `aEgo` read 2.19 for under 0.2 s as the wheels started to turn in the last one, while the comma's accelerometer read about 1.5. Above 10 mph the car followed requests within 0.18 to 0.28 m/s² RMS.

**Not covered.** Highway speed, and the cancel button. A longitudinal maneuver report is still to come.

**Open.** On an earlier build, cruise main turned off once after a standstill hold, and the car faulted when the gas was pressed. The cause isn't known. It didn't happen in 24 stops with openpilot engaged on six later drives.

Based on @mpurnell1's work, who wrote the original controller and figured out how to keep the camera from faulting, building on @nathanakalish's longitudinal work for global Subarus.

Assisted-by: Claude

Validation
* Dongle ID: to be added
* Route: to be added, before this is ready for review

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Gze5DPivKStK4NYrMxXCsW
