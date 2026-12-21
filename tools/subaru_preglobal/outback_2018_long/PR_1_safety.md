# Draft: Subaru pre-global: longitudinal safety with stock AEB pass-through

Base: `sunnypilot/opendbc` master. Branch: `subaru-outback-2018-long-safety`. Do not open until the routes below are filled in.

---

The foundation for openpilot longitudinal on pre-global Subarus: the safety model, for debug builds only. Nothing sets the longitudinal flag yet, so no car changes behavior. The controller follows in a second PR, for the 2019 Outback 2.5i only. It was tested on that car; other pre-global cars can be added one at a time with their own data. Global Subarus use other messages and safety code, and are not part of this.

**Limits.** The gas limit depends on speed, as asked for in commaai/opendbc#3689. On the Outback 2.5i's measured tables it allows at most about 1.9 m/s² on a flat road. Below 3 m/s those come from 22 pull-aways, which differ by about 0.2 m/s². Brake is limited to 600, RPM to 3600.

**Stock AEB.** The camera's messages are blocked while openpilot controls speed. When the camera starts AEB and asks for at least as much brake as openpilot, its messages go through and openpilot's are blocked, until the event is over. openpilot can't set the AEB bits itself, and a brake message that safety refuses can't hold off AEB.

**Copies to the camera.** The camera faults if the car doesn't respond to its commands, so openpilot sends it copies of `Brake_Type` and `Throttle`. Safety checks that they carry the driver's real pedals. The one exception is a small gas tap below 2 m/s that releases the camera's standstill hold.

**Tests.** Six real AEB events, all on a car ahead, and 388 distinct ACC braking frames from a 2019 Outback are replayed. In every event the car gets the camera's full braking stage, and ACC braking never triggers it. 100% line and branch coverage, no surviving mutants in this file, MISRA clean.

**On the road.** Two of the six events happened on 2026-12-21 with openpilot longitudinal on, on an earlier build with the same pass-through logic (`6cc62396`):

- openpilot not engaged, 20 mph to a near stop: every camera frame from the second on reached the car, up to pressure 1402 (the first asked for 5). Peak deceleration 7.4 m/s².
- openpilot engaged and braking at 5 mph: the camera's frames reached the car from one frame (50 ms) after its warning. The driver braked and openpilot disengaged at about the same time, before the camera's braking stage.

The panda forwards a message before safety looks at it, so the hand-over always takes one frame.

**Not covered.** The camera's braking stage has not yet started on the road with openpilot still engaged; that case is tested by replay only. A forward collision warning without braking isn't passed to the car, openpilot shows its own alert.

Based on @mpurnell1's work, who found the messages and wrote the original safety code.

Assisted-by: Claude

Validation
* Dongle ID: dbf116cc11bc013d
* AEB with longitudinal on: `00000028--4dfd918d4c`, 145 s and 154 s (earlier build, see above)
* Route: **needs a drive on this exact code**
