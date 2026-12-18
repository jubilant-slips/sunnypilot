# Pre-collision braking on the 2019 Outback 2.5, stock: four logged events (2026-12-18)

Stock sunnypilot (alpha longitudinal off), fingerprint `SUBARU_OUTBACK_PREGLOBAL_2018`. Seven routes were pulled
over Remote Control on 2026-12-18 (`0000000a` to `00000010`, 58 segments, about 54 min). The owner bookmarked
the automatic braking. Decoded with `decode_route.py` (`92fed87`) and the new `es_brake_timeline.py`.

These are the first pre-global EyeSight pre-collision braking events logged with full braking, on any car we know
of. The public scan (`public-routes-2026-12-17.md`) found one first stage only (pressure 20, on a 2015-17 Outback).

## Lead findings

1. **Four EyeSight braking events with cruise off, three of them bookmarked, all true activations.** Each time a
   real car ahead was slowing, and EyeSight acted before the driver (owner's account). Speeds were 15 to 38 mph. Peak
   deceleration was 4.0 to 6.6 m/s² (0.4 to 0.67 g). Two ended in a full stop, and one took 38 mph down to 9 mph.
2. **The braking is staged, and each stage has its own ES_Brake bits.**
   - Pre-charge: pressure 5, 10, 15, 20 at 50 ms steps, with bit 22 (+ bit 23). Held 0.15 to 0.95 s.
   - Warning: bits 16 and 27, as in the FCWs logged before. Usually one frame after the pre-charge starts, but once
     0.9 s later.
   - Braking: bit 19 comes on and bit 22 goes off. Pressure ramps at 600-1,200 counts/s to 187-578.
   - Full braking: a step to 1,000-1,111. Twice; bits 18 and 25 only on the 38 mph event.
   - Brake lights: bit 20, from early in the braking stage until the car stops or the driver's brake takes over.
3. **Bit 19 never appears in ordinary cruise braking.** Across ten stock routes, ACC braking (cruise engaged, 5,158
   frames, pressure up to 620) used bits 22 and 23, plus 20 for the lights. Bit 19 appeared only in these events, and
   bits 16/27 only with warnings. So bit 19, or bits 16/27, mark pre-collision braking without needing the cruise
   state.
4. **EyeSight's pressure reaches 1,111, well above the ACC range.** Stock ACC peaked at 620 on these routes.
   mpurnell1's pre-global safety caps openpilot's own ES_Brake at 600 (`max_brake`, gen1's). A pass-through has to
   forward the camera's frame, as the global latch does, rather than send it as openpilot's.
5. **The driver joined in on every event, but EyeSight braked first in three of them, and alone at the end of one.**
   Brake_Pedal (0xD1 byte 2) does not read EyeSight's pressure. On the 38 mph event it fell to 0 while EyeSight held
   1,106 and the car kept slowing at 6.4 m/s². So it is the driver's foot.
6. **openpilot saw nothing.** `carState.stockFcw` and `stockAeb` stayed False on every event, because pre-global
   carstate never sets them.
7. **Stock pass-through is clean.** 63,584 ES_Brake frames on the seven routes, all byte-identical car side and
   camera side.

## Under the current longitudinal build, every one of these is lost

mpurnell1's opendbc `subaru-long` (`8851b7ef`, 2026-12-18) now holds the pre-global code. With the toggle on:

- `create_preglobal_es_brake` builds ES_Brake from openpilot's pressure, `SET_1` and `COUNTER` only.
  Bits 16, 18, 19, 25 and 27 are always 0, and the camera's pressure never reaches the car.
- The stock-AEB latch in `carcontroller.py` and the panda's `subaru_stock_aeb` forwarding run on global cars only
  (`not (self.CP.flags & SubaruFlags.PREGLOBAL)`).
- The pre-global panda safety caps an ES_Brake openpilot sends at 600.

So all four events would have reached the brake module as pressure 0, or as openpilot's own request.

## A pre-global trigger, from these logs

Modelled on the global latch: forward the camera's ES_Brake (and ES_Distance and ES_Status, which the camera writes
on the same counter) for as long as the event lasts. Open the latch when the camera frame has any of:

- bit 19 (pre-collision braking stage),
- bit 16 or 27 (warning),
- bit 22 with pressure, while the car's own cruise is not engaged (the pre-charge, which once led the warning by
  0.9 s).

Close it when none are set and the camera asks for no more pressure than openpilot. Bit 23 cannot be used: EyeSight
sets it for ACC and for pre-collision braking alike. Under openpilot longitudinal the "cruise not engaged" test needs
care, because the camera's own cruise state may be engaged then. Bits 19, 16 and 27 do not depend on it.

A replay test can use these four events directly. The raw frames are in the owner's rlogs, and the timelines are
reproducible with `es_brake_timeline.py`.

## The events

Times are seconds from the route's first log event.

| # | Route | t | Start speed | Pre-charge | Warning | Braking stage | Peak pressure | Peak decel | End | Driver brake | Bookmark |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 0000000d--6a413aa5ef | 1067.60 | 7.2 m/s (16 mph) | 5-20, 0.95 s | +0.05 s | +0.95 s, 59-389, then 1,001 at +1.50 s | 1,007 | -5.9 m/s² | Stopped at 1070.10, released 0.1 s later | From +1.10 s (0.15 s into braking) | 1073.1 |
| 2 | 0000000d--6a413aa5ef | 1160.55 | 17.2 m/s (38 mph) | 5-15, then dropped when the driver tapped the brake; again 5-20 from 1161.20, 0.45 s | +0.05 s | 1161.65, 57-578, then 1,021-1,111 from 1162.15 (bits 18, 25) | 1,111 | -6.6 m/s² | Released at 1163.85, at 4.2 m/s (9 mph) | Tap 1160.70-1161.05; pressed 1161.60, released 1162.90 while EyeSight held 1,106 | 1165.4 |
| 3 | 0000000d--6a413aa5ef | 1199.85 | 7.4 m/s (17 mph) | 5-20, 0.9 s, **no warning yet** | +0.90 s | 1201.05, 68-187 | 187 | -4.0 m/s² | Released at 1201.55; the driver slowed to 3 m/s | From 1201.00, before the braking stage. Probably brake assist | none |
| 4 | 0000000f--63aa174dde | 56.16 | 6.8 m/s (15 mph) | 5-15, 0.15 s | +0.05 s | +0.15 s, 122-450, held 383 | 450 | -4.8 m/s² | Released at 58.21 at 1 m/s; stopped at 59.0 | From +0.30 s (0.15 s into braking, at pressure 306) | 59.9 |

Every event had main cruise on and cruise not engaged. Event 3 was not bookmarked.

### Event 4, frame by frame (route 0000000f, the shortest drive)

```
       t  v m/s  a m/s2 | pedal on light | ES_Brake bp  bits                    | car got
   56.16  6.83   0.27  |    0   0   0   |    5  [22]                     |    5
   56.21  6.84   0.13  |    0   0   0   |   10  [16, 22, 23, 27]         |   10
   56.26  6.85   0.24  |    0   0   0   |   15  [16, 22, 23, 27]         |   15
   56.32  6.83  -0.02  |    0   0   0   |  122  [16, 19, 23, 27]         |  122
   56.41  6.81  -0.14  |    0   0   0   |  244  [16, 19, 23, 27]         |  244
   56.46  6.80  -0.16  |   12   1   1   |  306  [16, 19, 23, 27]         |  306
   56.51  6.72  -0.83  |   17   1   1   |  369  [16, 19, 20, 23, 27]     |  369
   56.62  6.34  -2.80  |   30   1   1   |  450  [16, 19, 20, 23, 27]     |  450
   57.46  2.79  -4.78  |   38   1   1   |  383  [16, 19, 20, 23, 27]     |  383
   58.21  0.98  -1.42  |   12   1   1   |    0  [16, 20, 23, 27]         |    0
   59.01 -0.03  -1.75  |    6   1   1   |    0  [20]                     |    0
   59.31  0.00   0.13  |    0   0   1   |    0  []                       |    0
```

`pedal` is Brake_Pedal (0xD1) byte 2, which is what openpilot's `brakePressed` reads on pre-global. `on` is
Brake_Type bit 46 (`Brake_Pedal_On`), and `light` is Brake_Type bit 21. Bits are ES_Brake bits other than pressure,
counter and checksum.

### Other signals during the events

- **Brake_Type (0xD3, car side):** bit 20 follows the warning bits, as on the FCWs (+20 ms). Bit 42
  (`Brake_Cruise_On`) is on during the pre-charge and clears when the braking stage starts.
- **ES_Status bit 8** (`Brake`) is on for the whole event, as in the public 2015-17 Outback event.
- **ES_LDW bit 51** comes on with the warning on events 1, 2 and 4, for about 1 s, and sometimes again later. On
  event 3 it came on with the pre-charge, 0.85 s before the late warning. Brake_Type bit 42 did the same.
- **ES_Distance:** `Cruise_Throttle` drops to 808 (`THROTTLE_ENGINE_BRAKE` in opendbc) on the 38 mph event,
  from 1818.

## ES_Brake bits on pre-global: what the logs now say

| Bit | DBC name | Seen with | Reading |
| --- | --- | --- | --- |
| 0-15 | Brake_Pressure | ACC up to 620; pre-collision braking up to 1,111 | |
| 16, 27 | (none) | Warnings only, with or without braking | Collision warning |
| 18, 25 | (none) | Only at 1,021-1,111 on the 38 mph event; not at 1,001-1,007 on event 1 | Unknown: a highest stage, or speed-dependent |
| 19 | (none) | Only pre-collision braking stages, never ACC | Pre-collision braking active |
| 20 | Cruise_Brake_Lights | ACC and pre-collision braking, and after the stop until release | Brake lamp request |
| 21 | Cruise_Fault | Cruise off, pressure 0 (2,649 frames) | Not looked at yet |
| 22 | Cruise_Brake_Active | ACC braking; pre-collision pre-charge (pressure 5-20) | A gentle brake request |
| 23 | Cruise_Activated | Always with cruise engaged; also through pre-collision events with cruise off | EyeSight brake control active, not "cruise on" |

## Open questions

1. Answered by the owner: each time a real car ahead was slowing, and EyeSight acted before the driver did. All
   four are true activations, so a replay test should assert the camera's braking reaches the car in full.
2. Bits 18 and 25: why on the 38 mph event at 1,021-1,111 and not on event 1 at 1,001-1,007?
3. Event 3 started its braking stage only after the driver pressed (pressure 0 for one frame, then 68): is that
   Subaru's Pre-Collision Brake Assist rather than autonomous braking?
4. On the slow FCWs, ES_LDW bit 51 led the warning by 0.3-0.75 s. Here it came with the warning, or with the
   pre-charge. Is bit 51 the "obstacle ahead" flag, with bits 16/27 following?
