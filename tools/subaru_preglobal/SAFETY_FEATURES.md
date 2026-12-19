# Safety features on the 2019 Outback, and how we check each one survives

The question for any longitudinal build is not "does it drive well" but "does every safety feature the
car had on stock still work, and if not, do we know exactly which and when". This file lists every
feature, what we know about how it shows on CAN, what a longitudinal build touches, and the evidence
we need before calling it kept.

Reference build: mpurnell1's `subaru-preglobal-long` (opendbc `b1b28911`, 2026-12-17). With the
alpha longitudinal toggle on, it replaces on the car side ES_Brake (0x160), ES_Distance (0x161),
ES_Status (0x162) and ES_LKAS (0x164). On the camera side it replaces Brake_Type (0xD3) and Throttle
(0x140). ES_DashStatus (0x166) and ES_LDW (0x167) still pass through unchanged. It replaces these
whenever the toggle is on, engaged or not: in the driveway, in reverse, with cruise off.

## Features

| Feature | Made by | How it reaches the car | Seen in our logs? | Under the reference build |
| --- | --- | --- | --- | --- |
| Pre-collision braking (AEB) | EyeSight camera | ES_Brake, staged: pre-charge (pressure 5-20, bit 22), warning (bits 16/27), braking (bit 19, pressure up to 1,111; bits 18/25 at the top on one event). Bit 19 never appears in ACC braking. Details: `findings/aeb-events-2026-12-18.md` | Yes: 4 events on 2026-12-18 (15-38 mph, up to 0.67 g, two full stops) | **Lost** on their branch: openpilot's pre-global ES_Brake carries only its own pressure, the stock-AEB latch and the panda's forwarding run on global cars only, and the panda caps openpilot's ES_Brake at 600 (opendbc `subaru-long` `8851b7ef`). **Fix written, offline only:** jubilant-slips/opendbc `preglobal-stock-aeb` (`06df7108`) forwards the camera's frames for the event; the replay test passes on all four events. Not driven yet |
| Forward collision warning (FCW) | EyeSight camera | ES_Brake bits 16 and 27 (not in the DBC), ES_LDW bit 51. The brake module answers with Brake_Type bit 20 within 20 ms | Yes: 3 events, route 00000005--58eec1d3e3 | **Partly lost.** The ES_LDW path passes through, so the chime probably still sounds (unconfirmed). Bits 16 and 27 are zeroed, so whatever the brake module does with them (likely brake pre-fill) stops |
| Pre-collision throttle management | EyeSight camera | Unknown. Possibly an ES_Distance or ES_Status bit | No | **Unknown.** ES_Status is rebuilt from four fields; every other bit is zeroed |
| Adaptive cruise | EyeSight camera | ES_Distance throttle, ES_Status RPM, ES_Brake pressure | Yes | Replaced by openpilot, by design |
| Follow-distance setting | Wheel rocker, kept by the camera | `ES_DashStatus.Cruise_Distance` (bits 21-23): 1-4, 0 with cruise main off, as on global | Yes, route 00000007--e9b4de6c02 | Reads 0 on pre-global, so openpilot's personality cannot follow the wheel button. One-line fix: `upstream/01-preglobal-distance-bars.md` |
| Lead vehicle start alert | EyeSight camera | Probably ES_DashStatus | No | Probably kept (pass-through), unconfirmed |
| Lane departure and sway warning | EyeSight camera | ES_LDW | Yes | Kept (pass-through). sunnypilot steers, so lane keep assist itself is already replaced |
| Reverse Automatic Braking (RAB), if fitted | Rear sonar, brakes through the brake module | Car bus. Not identified yet | No | Not touched directly. But the Brake_Type and Throttle copies run in reverse too, and an EyeSight fault in reverse has already happened once on this build (opendbc `85cf8209`). Whether RAB still works after an EyeSight fault is unknown |
| Rear cross-traffic alert, blind spot | Rear radar | Car bus | Not identified yet | Not touched |

## How we build confidence, in order

1. **Know each feature's stock signature.** Before judging a build, capture each feature firing on
   stock sunnypilot (toggle off) and decode it. Done: FCW (3 events), the distance setting, and
   pre-collision braking (4 natural events on 2026-12-18). RAB and throttle management are not.
2. **Check the checker.** Run `decode_route.py` on stock drives. The pass-through audit must report
   100% byte-identical ES_Brake, and no bit differences apart from sunnypilot's own `Cruise_Button`. If
   it does not, the tool is wrong, not the car. Done 2026-12-17: 25,408 frames on three stock drives, all
   identical.
3. **Audit every build drive.** On a longitudinal build, the audit lists each stretch where the car got
   less brake than EyeSight asked for, and every bit EyeSight set that the car never saw. Each line
   must be explained: either openpilot owns that field by design, or it is a safety output being dropped.
4. **Replay before driving.** Feed recorded stock event frames (FCW, and the four AEB events) through
   the build's message builders offline, and assert the safety bits come out intact. That is a unit test
   in opendbc, with no car involved. Done for the four AEB events on 2026-12-19 (`preglobal-stock-aeb`):
   the panda safety replay passes. FCW-only events are not covered yet.
5. **Controlled tests last.** Only in a closed lot, at walking speed, with a soft target. Stock first,
   then the build with the toggle on and openpilot disengaged, then engaged.

## Data to collect next (all passive, stock sunnypilot, toggle off)

- **Follow distance:** done 2026-12-17 (see above).
- **Following at each setting:** a few minutes of steady highway following at each distance level. This
  gives EyeSight's gap and closing behavior per setting, to compare with openpilot's personalities.
  The actuator tune (throttle and brake to acceleration) does not depend on the setting, so all stock
  driving counts toward that.
- **RAB, if the car has it:** in an empty lot, reverse slowly toward a large cardboard box and let the
  car brake. Bookmark it. This gives RAB's CAN signature, so we can show it still fires with the toggle on.
- **Any natural FCW or braking event:** bookmark it as before, and note what was ahead (a real hazard or
  a false alarm). Never stage one on a public road. Four braking events are now logged, so the closed-lot
  test is needed only to verify a build, not to learn the signature.
