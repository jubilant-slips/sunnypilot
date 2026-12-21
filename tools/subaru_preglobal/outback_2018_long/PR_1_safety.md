# Draft: Subaru pre-global: longitudinal safety with stock AEB pass-through

Base: `sunnypilot/opendbc` master. Branch: `subaru-outback-2018-long-safety`. Do not open until the routes below are filled in.

---

Safety model for openpilot longitudinal on pre-global Subaru, for debug builds only. Nothing sets the longitudinal flag yet, so no car changes behavior. The controller for the 2018-19 Outback 2.5i follows in a second PR.

**Limits.** The gas limit depends on speed, as asked for in commaai/opendbc#3689. On the Outback 2.5i's measured tables it allows at most about 1.8 m/s² on a flat road. Brake is limited to 600, RPM to 3600.

**Stock AEB.** The camera's messages are blocked while openpilot controls speed. When the camera starts AEB and asks for at least as much brake as openpilot, its messages go through and openpilot's are blocked, until the event is over. openpilot can't set the AEB bits itself, and a brake message that safety refuses can't hold off AEB.

**Copies to the camera.** The camera faults if the car doesn't respond to its commands, so openpilot sends it copies of `Brake_Type` and `Throttle`. Safety checks that they carry the driver's real pedals. The one exception is a small gas tap below 2 m/s that releases the camera's standstill hold.

**Tests.** Four real AEB events and 388 distinct ACC braking frames from a 2019 Outback are replayed. In every event the car gets the camera's full braking stage, and ACC braking never triggers it. 100% line and branch coverage, no surviving mutants in this file, MISRA clean.

**Not covered.** No AEB event has happened on the road while openpilot was engaged; that case is tested by replay only. A forward collision warning without braking isn't passed to the car, openpilot shows its own alert.

Based on @mpurnell1's work, who found the messages and wrote the original safety code.

Assisted-by: Claude

Validation
* Dongle ID: dbf116cc11bc013d
* Route: **needs a drive on this exact code**
