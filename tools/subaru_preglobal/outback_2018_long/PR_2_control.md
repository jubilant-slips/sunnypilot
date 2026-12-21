# Draft: Subaru: openpilot longitudinal for the 2018-19 Outback 2.5i

Base: `sunnypilot/opendbc` master, after PR 1. Branch: `subaru-outback-2018-long`. Do not open until the routes below are filled in.

---

Alpha longitudinal for the 2018-19 Outback with the 2.5i engine, keeping EyeSight's AEB. No other car or engine gets it, including the 3.6R.

- **Tune:** the throttle that holds speed, the throttle gain and the engine braking were measured on a 2019 Outback 2.5i. The CVT RPM and launch step are from a 2021 Forester.
- **Brake:** only covers what the closed throttle doesn't. The throttle never opens while the brake is on.
- **Stock AEB:** openpilot closes the throttle and the camera brakes.
- **Camera:** gets the responses it expects, so it doesn't fault.
- **Other cars:** add an entry to `LONG_TUNE` with their own data. The tests check every entry, including that it stays under 2 m/s² at the safety limit.

Based on @mpurnell1's work, who wrote the original controller and figured out how to keep the camera from faulting.

Assisted-by: Claude

**Replay.** 40 recorded drives of the 2019 Outback (270 minutes, 16 with openpilot longitudinal on) were run through this controller and safety code, using the logged messages and openpilot's logged acceleration requests. Throttle and brake were never on together. Outside of AEB and the relay switching off at the end of a drive, safety refused messages twice, one frame each, as the driver pressed the gas. This doesn't show how the car responds to this controller.

Validation
* Dongle ID: dbf116cc11bc013d
* Stock cruise: `00000010--f42715f6be`
* Normal driving: **needs a drive on this exact code**
* Stops and pull-aways: **needs a drive on this exact code**
* Maneuver report: **missing**
