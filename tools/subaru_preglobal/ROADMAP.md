# Pre-global Subaru longitudinal with EyeSight kept on: roadmap

The findings doc "Subaru longitudinal and EyeSight AEB in sunnypilot"
(https://claude.ai/artifact/WG4msdhqTJr4KngiHenUF5) is the source of truth for the plan and its
status. This file mirrors its stages and gates next to the tools, and keeps the working findings.

Car: 2019 Subaru Outback 2.5, pre-global, fingerprint `SUBARU_OUTBACK_PREGLOBAL_2018`
(opendbc DBC `opendbc/dbc/generator/subaru/subaru_outback_2019.dbc`, which already covers 2018-19).
Runs sunnypilot staging.

## Goal

openpilot speed control on the 2019 Outback, with EyeSight's pre-collision braking always able to
reach the brakes. We get there by contributing to mpurnell1's pre-global branch
(`mpurnell1/subaru-preglobal-long`, opendbc branch `subaru-preglobal-long` on `mpurnell1/opendbc`),
not by building a separate port. That branch already drives a 2018-19 Outback, with AEB off.

## Ground rules

- Installing any longitudinal branch counts as sending to the car. It needs a written test plan that
  both of us have agreed to first, the same as any other CAN change.
- Stock data and decoding come before changes; every change comes with a replay or unit test.
- Every drive on a longitudinal build goes through the pass-through audit, and every difference it
  reports is explained before the next drive.
- Never stage a warning or pre-collision event on public roads.

## Stages

| Stage | Goal | Done when | Status |
| --- | --- | --- | --- |
| 1. Stock signatures | Capture and decode each safety feature on stock, toggle off: FCW, the follow-distance setting, pre-collision throttle management, RAB if fitted, and AEB. See SAFETY_FEATURES.md | Every feature has a logged CAN signature, or is marked not fitted | In progress (FCW, follow distance and pre-collision braking done; RAB and throttle management left) |
| 2. Align with mpurnell1 | Send the FCW-bit finding and the audit tool. Agree how to contribute: PRs against `mpurnell1/opendbc` `subaru-preglobal-long`, and access to the other 2019 owner's build routes | They have replied and we agree on the route for changes | In progress: they took the follow-distance fix into `subaru-long` themselves (`894dbe09`), closing PR #2 unmerged. AEB findings posted as mpurnell1/subaru-long#1 (2026-12-18); route IDs by DM |
| 3. Follow distance | Decode the pre-global follow-distance setting and send a PR, so `distanceBars` stops reading 0 | PR merged on their branch | Done: in `subaru-long` as their `894dbe09` (2026-12-18). Our PR mpurnell1/opendbc#2 was closed unmerged, without comment, after the branch moved |
| 4. Audit their build offline | Run the pass-through audit on shared build routes. Write down which differences are by design | Every reported difference is explained | Not started |
| 5. FCW bits through | openpilot's ES_Brake copies ES_Brake bits 16 and 27 from the camera's frame, with a unit test that replays the three recorded FCW events | Test passes on recorded frames, PR merged; the audit on a build drive shows no FCW bits dropped | Not started |
| 6. Drive their build on the 2.5 | After a written test plan: toggle on but disengaged first (audit only), then engaged. Fit a 2.5 tune from stock cruise data, as they did for the 3.6R (34 min stock, 12 of them cruise) | Audit clean apart from known items; 2.5 tune PR merged | Not started |
| 7. Pre-global AEB pass-through | Decode the AEB marker. Give their stock-AEB latch a pre-global trigger and a matching safety rule | AEB verified in a closed lot with a soft target, toggle on, both engaged and disengaged | In progress: mpurnell1 shipped the pass-through in `subaru-long` `eacb9f8c` (sunnypilot `subaru-long-aeb`). Ours (`preglobal-stock-aeb`, `06df7108`) differs only in handing the brake back on the camera's first empty frame. Next: drive `subaru-long-aeb`, then the lot test |

Separate from these stages: the parity fix for stock sunnypilot stop-and-go (`test_plans/01`) still
applies to sunnypilot without longitudinal. mpurnell1's branch fixes parity in its own relay.

## Findings so far

Tools: `pull_logs.sh` copies finished segments over SSH. `decode_route.py` writes a per-route
`summary.md`, `timeseries.csv`, `can_census.csv` and `es_events.csv`.

First pull, 2026-12-16: 5 routes, 9 segments. Two were real drives of about 2.6 minutes each.

- Checksums on every ES_ message were 100% valid.
- One stock-ACC braking event: `Brake_Pressure` reached 78. It maps to about -0.0046 m/s^2 per unit,
  against the global-platform constant of -0.00583.
- No EyeSight braking with cruise off has been seen yet.
- ES_DashStatus bit 35 steps with the adjacent `COUNTER` (37|3) and is probably part of a wider counter.
  It is not an event flag, and the decoder no longer reports it.
- Unknown CAN IDs seen while driving: 0x110-0x112, 0x121, 0x13c, 0x156, 0x188, 0x22a, 0x280, 0x284,
  0x325, 0x361, 0x368, 0x372, 0x375, 0x376, 0x64e, 0x660, 0x679, 0x67a, 0x688, 0x6ba, 0x6c8, 0x6cf,
  0x6f9-0x6fc.
- Integrity fields in the 5 car messages the pre-global safety mode reads (bus 0, all 5 routes):
  - None of them has a checksum byte. Sum and XOR rules, with and without the address, matched none.
  - Throttle (0x140) has a 4-bit counter at bits 8-11 that counts 0-15. It is already `COUNTER` in the
    DBC, and it steps +1 on 99.97% of frames.
  - Throttle (0x140), Brake_Pedal (0xD1) and CruiseControl (0x144) each have odd bit parity over all
    their bits on 100% of frames. The likely parity bits are bit 63 in Throttle (inside `Signal4`),
    bit 31 in Brake_Pedal (inside `Signal1`) and bit 8 in CruiseControl (not in the DBC).
  - Wheel_Speeds (0xD4) and Steering_Torque (0x371) have no counter, checksum or parity.
- sunnypilot's stop-and-go spoof of Throttle (0x140, sent to the camera) has even parity on about 61%
  of frames (route 00000002: 9,230 of 15,103), while stock frames are always odd. It copies `Signal4`
  and changes `COUNTER` without fixing the parity bit. Its Brake_Pedal spoof keeps correct parity.
  It is unknown whether EyeSight drops bad-parity frames; if it does, stop-and-go resume may be unreliable.
  Resuming with the manual parking brake changes Brake_Pedal `Speed` and breaks its parity too.
  - Fix: opendbc commit `f2d002b5`, on branch `subaru-preglobal-parity`. Not pushed.
    Plan: `test_plans/01-stop-and-go-parity.md`.
- Public comma CI routes (Forester 2017, Outback 2015-17, another Outback 2018-19): odd parity on all
  three messages on 100% of frames, the Throttle counter steps +1, and ES_Brake checksums are valid.
  No Legacy route was available.

Second drive, 2026-12-16 (route 00000005--58eec1d3e3, 14.5 min), with stop-and-go on:

- EyeSight hold at a stop is visible on the camera bus.
  - ES_Distance `Standstill` (bit 22) goes 1 about 1.1 s after stopping.
  - `Standstill_2` (bit 41) goes 1 about 1.7 s later, with a steady `Brake_Pressure` of about 292.
  - One sunnypilot resume injection cleared both within 0.1 s, and the car moved 1.5 s later.
  - On a 2 s stop, EyeSight never entered hold and pulled away by itself. sunnypilot's injection there
    was unneeded. See `proposals/01-hold-gated-resume.md`.
- Forward-collision warnings: three, triggered at 3-5 mph with cruise off. Each one showed the same
  sequence:
  - ES_LDW bit 51 (DBC `Left_Depart_Front`, probably misnamed) rises about 0.3-0.75 s before the rest.
  - ES_Brake bits 16 and 27 (not in the DBC) are set for 0.6-0.9 s. These are the warning-marker candidates.
  - Car-side Brake_Type (0xD3) bit 20 rises within 20 ms of bits 16/27 and falls with them. In the
    first episode it rose before the driver braked.
  - These four bits never take those values anywhere else in the drive.
- No pre-collision braking was seen. `Brake_Pressure` stayed 0 in all three warnings, and EyeSight
  never requested pressure with cruise off. The deceleration (up to -3.4 m/s^2) came with the driver
  braking. Whether EyeSight cut the throttle (pre-collision throttle management) cannot be seen,
  because the driver had already lifted.
- Design consequence: EyeSight sends its warning inside ES_Brake even with cruise off. Any design that
  writes ES_Brake must pass bits 16 and 27 through.
- The decoder now reports all of these as events: `es_warning_b16/b27`, `ldw_b51`, `brake_type_b20`,
  `es_standstill(_2)` and `sng_resume_sent`.

## Pre-global AEB pass-through, written 2026-12-19

Branch `preglobal-stock-aeb` on jubilant-slips/opendbc, one commit (`06df7108`) on mpurnell1's `subaru-long`
(`8851b7ef`). Not offered to mpurnell1 yet.

**mpurnell1 shipped their own the same day:** opendbc `subaru-long` `eacb9f8c`, pinned by sunnypilot
`subaru-long-aeb` `2bea3222` (opendbc `649215de`). Same trigger, same forwarding, same DBC bits (named `PCB_*`), and it
also refuses bits 18 and 25 from openpilot. Replaying our fixture through it (2026-12-19):
- Cruise off (openpilot disengaged): every frame of all four events reaches the car whole, peaks included.
- ACC braking: none of the 388 distinct frames is forwarded.
- Engaged and braking 100: it keeps the global hold rule, so after EyeSight lets go the lingering warning bits hold
  the car at 0 for 50 ms, 50 ms, 600 ms and 800 ms on the four events. Ours hands the brake back on the first empty
  frame. That is the one behavioral difference, and the change worth offering them, with the replay fixture.
- Posted to mpurnell1 on 2026-12-19: https://github.com/mpurnell1/subaru-long/issues/1#issuecomment-7858885645
  (the hold gap, the one-line fix, the replay test, and an offer of a PR).

- Panda (`subaru_preglobal.h`): the global stock-AEB latch, with a pre-global trigger. The camera's ES_Brake bit 19,
  bit 16 or 27, or bit 22 with the car's cruise off, with pressure at least openpilot's, forwards the camera's
  ES_Distance, ES_Brake and ES_Status and refuses openpilot's. openpilot may not set bits 16, 19 or 27.
- One difference from global: once the camera asks for no pressure the brake goes back to openpilot, warning bits or
  not. The replay showed why: bits 16/27 stay on up to 0.8 s after EyeSight lets go, at a crawl behind the stopped
  car, and the global rule would hold openpilot's brake at 0 for that long.
- Car: `stockFcw`/`stockAeb` are now set on pre-global, and carcontroller cuts the drive while the latch is open.
- DBC: bits 16, 19 and 27 named `Pre_Collision_Warning`, `Pre_Collision_Brake`, `Pre_Collision_Warning_2`.
- Replay test (`opendbc/safety/tests/subaru_preglobal_aeb_events.json`): every camera frame of the four events, and
  all 388 distinct ACC braking frames (5,204 in all, cruise engaged, up to 620). Disengaged, every frame of every
  event reaches the brake whole. Engaged and braking 100, the braking stage always gets the camera's pressure and
  the peak gets through. ACC braking is never forwarded. Raw ES_Brake bytes only: no route IDs, GPS or video.
- Checks: Subaru safety and car tests 1,485 passed. Ruff is clean. MISRA shows only the four rule 10.8 hits already
  in `8851b7ef`. The tests fail if the latch is removed (16 failures) or given the global hold rule (10).
- Not covered: with openpilot engaged, the pre-charge alone (pressure 5-20, no warning) is not forwarded. On event 3
  that was 0.9 s of 5-20 counts before the warning. Pre-global FCW-only warnings with no pressure still lose bits
  16/27 (stage 5).

## Fourth pull, 2026-12-18: pre-collision braking

Seven stock routes (`0000000a` to `00000010`, about 54 min), with the automatic braking bookmarked. Full write-up:
[findings/aeb-events-2026-12-18.md](findings/aeb-events-2026-12-18.md).

- Four EyeSight braking events with cruise off: 15-38 mph, peak 4.0-6.6 m/s², two full stops, 38 to 9 mph once.
- Staged: pre-charge (pressure 5-20, bit 22), warning (bits 16/27), braking (bit 19, pressure to 1,111). Bit 19
  never appears in ACC braking on ten stock routes, so it marks pre-collision braking by itself.
- The driver joined in every time, but EyeSight braked first in three, and alone at the end of the 38 mph one.
- openpilot's `stockFcw`/`stockAeb` stayed False: pre-global carstate does not set them.
- mpurnell1 moved the pre-global code into opendbc `subaru-long` (now `8851b7ef`) and deleted
  `subaru-preglobal-long`. The follow-distance fix is in, as their own commit `894dbe09`. Pre-global AEB is still
  dropped with the toggle on.
- New tool: `es_brake_timeline.py`, a frame-by-frame view of every bookmark and cruise-off brake request.

## Third pull, 2026-12-17

Routes 00000006--f422d04dc3 (3.3 min) and 00000007--e9b4de6c02 (3.7 min), stock sunnypilot, pulled
over Remote Control from the Mac.

- **Follow distance is decoded.** `ES_DashStatus.Cruise_Distance` (bits 21-23, already in the DBC) reads
  0 with cruise main off, and 2 when main came on. It then stepped once per press of the wheel rocker,
  with main on and not set: 3, 4, 3, 2, 1, 2, 3, 4, 3, 2, 1. Four levels, 1-4, as on global.
  mpurnell1's build sets `distanceBars` to 0 on pre-global; the fix is in `upstream/01-preglobal-distance-bars.md`.
- **The pass-through audit is validated on stock.** After two fixes found on these drives, every
  car-side ES_Brake matched the camera's byte for byte: 17,272 frames on 00000005 (with its three FCWs),
  3,837 on 00000006 and 4,299 on 00000007. The only other difference is `ES_Distance.Cruise_Button`,
  which stock sunnypilot sets itself.
  - Fix 1: in each CAN batch the panda lists its echo (src 128) ahead of the received frame, at the
    same time. Received frames are now handled first.
  - Fix 2: the button finder caught relay start-up traffic, because the bookmark was 26 s after boot.
    It now drops bits that change on more than 2% of their message's frames.
- The automatic pull (launchd, every 10 minutes) was installed on the Mac the same day. Its first run
  logged the device as unreachable, which may just mean the device had shut down. If `pull.log` still
  says "not reachable" while the device is on, allow Local Network access for background jobs in macOS
  (System Settings, Privacy & Security, Local Network).

## mpurnell1's pre-global build (checked 2026-12-17)

mpurnell1 ([status repo](https://github.com/mpurnell1/subaru-long)) runs openpilot longitudinal for
global gen1 Subarus. Since 2026-12-16 they also have a 2018-19 Outback build in test,
`mpurnell1/subaru-preglobal-long` (sunnypilot) and `-op` (stock openpilot), driven by another
2019 Outback owner (akelu). Read at opendbc `b1b28911` on `mpurnell1/opendbc`:

- It uses the intercept design the findings doc proposed for pre-global: the panda blocks the camera's
  ES_Brake, ES_Distance and ES_Status and openpilot sends its own, checked against longitudinal limits.
- The 3.6R has its own tune, fitted from 34 minutes of stock EyeSight. Other 2018-19 Outbacks, keyed
  on engine firmware, run the 2019-21 Forester tune.
- It found two of our findings on its own:
  - The pre-global car frames carry odd parity, and the camera faults on bad parity.
  - The camera faults when Brake_Type's cruise-brake bit does not match what it asked for.
- It also widens `ES_Distance.Cruise_Throttle` to 13 bits (stock reaches 4708).
- **AEB is off** while the toggle is on, whether or not openpilot is engaged:
  - `create_preglobal_es_brake` builds ES_Brake from `SET_1` and `COUNTER` only, so ES_Brake bits 16 and
    27 (our FCW markers) are always zero on the car side.
  - The gen1 stock-AEB latch is skipped on pre-global, so EyeSight's own brake pressure never reaches the car.
  - The pre-global safety mode caps any ES_Brake at the longitudinal brake limit, so a pass-through
    would also need a safety change, as gen1's has.
- `distanceBars` is fixed at 0 on pre-global, because the follow-distance setting is not decoded there.
- Its AEB pass-through for gen1 (`subaru-long-aeb`) triggers on `AEB_Status`, `stockFcw` and two LKAS
  alerts. Pre-global has no decoded equivalent. Our ES_Brake bits 16 and 27 are the first candidate.

What this changes for us:

- Stages 3-6 here would rebuild what that branch already has. Our unique inputs are:
  - the decoded FCW markers;
  - the pass-through audit (`decode_route.py`);
  - a second 2019 Outback's data, including the engine variant;
  - the parts not yet decoded: AEB, follow distance, RAB.
- Safety feature by feature: [SAFETY_FEATURES.md](SAFETY_FEATURES.md).

## Open questions

- Resolved: bus 0 shows few ES_ frames because the frames the panda forwards are logged as src 128. For
  example, ES_Brake had 161 received plus 2,934 forwarded, against 3,094 on bus 2.
- What is Brake_Type (0xD3) bit 20: brake pre-fill or brake assist arming, or something else? Needs a
  warning with the driver off the brake. Only in a closed lot with a soft target.
- Does EyeSight ever leave hold by itself, and what happens on a very long hold?
- safetyParam was 1 on routes 2-4 (0 before). This probably means sunnypilot's Subaru stop-and-go
  toggle is on, which lets openpilot send Throttle (0x140) and Brake_Pedal (0xD1) to the camera bus.
  Not yet confirmed in code.
- With openpilot spoofing EyeSight's cruise state, does EyeSight still run pre-collision braking
  normally, or does it fault? Only logs from the car can answer this.
