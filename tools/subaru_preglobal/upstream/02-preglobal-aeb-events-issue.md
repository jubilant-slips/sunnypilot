# Draft issue: four stock pre-collision braking events on a 2019 Outback 2.5

Status: **posted 2026-12-18 as https://github.com/mpurnell1/subaru-long/issues/1** (without the `drive` label,
which only the form or the owner can set). Route IDs go to mpurnell1 by DM. Originally drafted For https://github.com/mpurnell1/subaru-long/issues, the only one of
mpurnell1's repos that takes issues. Blank issues are off there, so this uses their "Drive" form (label
`drive`): Car, Route, What happened. The body below is how the form lays out a submitted issue.

Before posting: both drives are uploaded in full to comma connect (2026-12-18). The owner sends the two route IDs
to mpurnell1 by DM, so the issue says "sent by DM" and the dongle ID stays out of it.

---

**Title:** 2019 Outback 2.5 (pre-global), stock: four EyeSight pre-collision braking events and their ES_Brake signature

**Body:**

### Car

2019 Outback 2.5i (pre-global, `SUBARU_OUTBACK_PREGLOBAL_2018`), stock sunnypilot, alpha longitudinal off

### Route

Sent by DM: two drives, all segments uploaded with full logs and video. `0000000d--6a413aa5ef` (events at 1067.6,
1160.5 and 1199.8 s, in segments 17, 19 and 20) and `0000000f--63aa174dde` (event at 56.2 s, segment 0).

### What happened

EyeSight braked on its own four times on Dec 18, with cruise off, at 15-38 mph. Each time a real car ahead was
slowing, and EyeSight acted before I did: these are true activations, not false alarms. I bookmarked three of the
four.
These look like the first logged pre-global pre-collision stops: comma's four public pre-global CI routes have
one first stage at pressure 20 and nothing more. Times below are seconds from the start of each drive.

| Drive | t (s) | Start speed | Peak `Brake_Pressure` | Peak decel | End | Driver brake |
| --- | --- | --- | --- | --- | --- | --- |
| `0000000d` | 1067.6 | 16 mph | 1,007 | 5.9 m/s² | Full stop | From +1.1 s, after EyeSight began braking |
| `0000000d` | 1160.5 | 38 mph | 1,111 | 6.6 m/s² | 9 mph | Pressed, then released at 1162.9 while EyeSight held 1,106 and the car kept slowing at 6.4 m/s² |
| `0000000d` | 1199.8 | 17 mph | 187 | 4.0 m/s² | Driver stopped it | Pressed before the braking stage, so probably brake assist |
| `0000000f` | 56.2 | 15 mph | 450 | 4.8 m/s² | Full stop | From +0.3 s, after EyeSight began braking |

"Driver brake" is `Brake_Pedal` (0xD1 byte 2). It does not read EyeSight's pressure: on the 38 mph event it
fell to 0 while EyeSight held 1,106.

**ES_Brake (0x160) stages, the same on all four:**

1. Pre-charge: pressure 5, 10, 15, 20 at 50 ms steps, with bit 22 (`Cruise_Brake_Active`) and bit 23. It lasts
   0.15-0.95 s.
2. Warning: bits 16 and 27, usually one frame after the pre-charge starts. Once they came 0.9 s later, after the
   whole pre-charge.
3. Braking: bit 19 comes on and bit 22 goes off. Pressure ramps at 600-1,200 counts/s.
4. Top stage, 38 mph event only: a step to 1,021-1,111 with bits 18 and 25 (not set at 1,001-1,007 on the 16 mph
   stop).
5. Brake lamps: bit 20, through the braking.

Bit 23 is set through the whole event, cruise off or not, so on pre-global it is not "cruise activated".

**Bit 19 marks pre-collision braking on its own.** On ten stock drives, ordinary cruise braking (5,158 frames,
pressure up to 620) used only bits 22 and 23, plus 20 for the lamps. Bit 19 appeared only in these four events,
and bits 16/27 only with warnings.

Also during the events:
- Brake_Type (0xD3) bit 20 follows bits 16/27 within 50 ms. Bit 42 is on during the pre-charge.
- ES_Status bit 8 is on throughout.
- ES_LDW bit 51 comes with the warning, or with the pre-charge when the warning came late.
- `carState.stockFcw` and `stockAeb` stayed False, since pre-global carstate never sets them.

**On `subaru-long` / `subaru-long-aeb` at opendbc `8851b7ef`, with the toggle on, I think all four are lost:**
- `create_preglobal_es_brake` keeps only `SET_1` and `COUNTER` from the camera, so bits 16, 18, 19, 25 and 27
  are 0 and the camera's pressure never goes out.
- The stock-AEB latch in `carcontroller.py` and the panda's forwarding are skipped on pre-global.
- `subaru_pg_long_limits` caps an ES_Brake openpilot sends at 600, below the 1,111 EyeSight used.

**A pre-global trigger these logs would support**, shaped like the global latch (forward the camera's
ES_Brake, ES_Distance and ES_Status while it lasts):
- Open on bit 19, or bit 16/27, in the camera's ES_Brake.
- Optionally also open on bit 22 with pressure while the car's cruise is off, to catch the pre-charge. It led the
  warning by 0.9 s once. Under openpilot longitudinal the camera's own cruise state may make this test
  unreliable, but bits 19, 16 and 27 do not depend on it.
- Close as the global latch does: none set, and the camera asks for no more than openpilot.

The four events could drive a replay test. I can share the raw frames for each, or the routes.

The decoder and a frame-by-frame timeline script are on
[jubilant-slips/sunnypilot `claude/funny-shannon-k90v7a`](https://github.com/jubilant-slips/sunnypilot/tree/claude/funny-shannon-k90v7a/tools/subaru_preglobal),
in `tools/subaru_preglobal/` (`decode_route.py`, `es_brake_timeline.py`). The full write-up is
`findings/aeb-events-2026-12-18.md`.

---
_Generated by [Claude Code](https://claude.ai/code)_
