# Draft: Subaru pre-global: longitudinal safety with stock AEB pass-through

Base: `sunnypilot/opendbc` master. Branch: `subaru-preglobal-long-safety` (one commit, `56a9f036`). Open as [sunnypilot/opendbc#623](https://github.com/sunnypilot/opendbc/pull/623). This is the current description, to paste over the one there once the routes are public.

---

The foundation for openpilot longitudinal on pre-global Subarus: the safety model, for debug builds only. Nothing sets the longitudinal flag yet, so no car changes behavior. The controller follows in a second PR, for the 2019 Outback 2.5i only, the car this was tested on. Other pre-global cars can be added one at a time with their own data. Global Subarus use other messages and safety code and are not part of this.

**Limits.** The gas limit depends on speed, as asked for in commaai/opendbc#3689. On the Outback 2.5i's measured tables it allows at most about 1.9 m/s² on a flat road. Below 3 m/s those come from 22 pull-aways, which differ by about 0.2 m/s²: at the limit, the car's strongest half second has been up to 2.1 m/s², as the wheels start to turn. Brake is limited to 600, RPM to 3600.

**Stock AEB.** The camera's messages are blocked while openpilot controls speed. When the camera starts AEB and asks for at least as much brake as openpilot, its messages go through and openpilot's are blocked, until the event is over. openpilot can't set the AEB bits itself, and a brake message that safety refuses can't hold off AEB.

**Copies to the camera.** The camera faults if the car doesn't respond to its commands, so openpilot sends it copies of `Brake_Type` and `Throttle`. Safety checks that they carry the driver's real pedals. The one exception is a small gas tap below 2 m/s that releases the camera's standstill hold.

**Tests.** Six real AEB events, all on a car ahead, and 388 distinct ACC braking frames from a 2019 Outback are replayed. In every event the car gets the camera's full braking stage, and ACC braking with cruise engaged never triggers it. If cruise turns off while the camera is braking for its own ACC, the rest of that braking (up to 1 s in the logs) is passed through, as it is on the stock car. 100% line and branch coverage, no surviving mutants in this file, MISRA clean.

**On the road.** Four AEB events with openpilot longitudinal on, all on a car ahead. Two were on this pass-through code:

- openpilot engaged and braking at 2 to 3 m/s², 10 mph. The camera's warning started with 287 of brake against openpilot's 164. From one frame later the car got the camera's brake, up to 575. The driver had pressed the gas for 0.6 s just before, which overrides openpilot, and then braked, which disengaged it. The camera never reached its braking stage.
- openpilot not engaged, 15 mph to a stop. The camera's braking stage, up to 237, reached the car. The driver also braked.

Two were on an earlier build with the same logic:

- openpilot not engaged, 20 mph to a near stop. Every camera frame from the second on reached the car, up to pressure 1402. Peak deceleration 7.4 m/s².
- openpilot engaged and braking at 5 mph. The camera's frames reached the car from one frame (50 ms) after its warning. The driver braked at about the same time, before the camera's braking stage.

The panda forwards a message before safety looks at it, so the hand-over always takes one frame.

**Not covered.** The camera's braking stage has not yet started on the road with openpilot still engaged; that case is tested by replay only. A forward collision warning without braking isn't passed to the car, openpilot shows its own alert.

Based on @mpurnell1's `subaru-long` branch, who found the messages and wrote the original safety code, building on @nathanakalish's longitudinal work for global Subarus.

Assisted-by: Claude

Validation
* Dongle ID: dbf116cc11bc013d
* Route, AEB while openpilot is braking: 0000002b--756be5253b
* Route, AEB with openpilot not engaged: 0000002a--437786e9e5
* Route, this exact safety code: 0000003b--3a16934a7b

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Gze5DPivKStK4NYrMxXCsW
