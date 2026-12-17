# Pre-global Subaru longitudinal with EyeSight kept on: roadmap

The findings doc "Subaru longitudinal and EyeSight AEB in sunnypilot"
(https://claude.ai/artifact/WG4msdhqTJr4KngiHenUF5) is the source of truth for the plan and its
status. This file mirrors its stages and gates next to the tools, and keeps the working findings.

Car: 2019 Subaru Outback, pre-global, fingerprint `SUBARU_OUTBACK_PREGLOBAL_2018`
(opendbc DBC `opendbc/dbc/generator/subaru/subaru_outback_2019.dbc`, which already covers 2018-19).
Runs sunnypilot staging.

## Goal

openpilot speed control on the 2019 Outback, with EyeSight's pre-collision braking always able to
reach the brakes.

## Ground rules

- Stages 1-4 send nothing to the car.
- No stage starts until the one before it meets its gate.
- Nothing is sent onto the CAN bus without a written test plan that both of us have agreed to.
- Never stage a warning or pre-collision event on public roads.

## Stages

| Stage | Goal | Done when | Status |
| --- | --- | --- | --- |
| 1. Data | About 10+ hours of stock-cruise driving: highway, hills, following, stop and go. Bookmark any FCW, lane departure or pre-collision braking as it happens | Enough samples to fit throttle and brake maps, plus at least a few warning events | In progress |
| 2. Decode | Find the AEB marker in `ES_Brake` (0x160). Decode the warnings (FCW, lead departed, `ES_LDW`). Name the unknown ES fields and the ~28 unmapped IDs seen while driving. Add checksum and counter signals for the 5 car messages the pre-global safety code reads | Every changing ES bit is explained and holds across a week of drives; DBC changes are in a PR | In progress |
| 3. Model and shadow mode | Fit acceleration against `Cruise_Throttle` and `Brake_Pressure` across speed and grade, with delay. Run openpilot's planner and an AEB detector offline and on the device, logging only | The model predicts drives it was not fit on; the AEB detector matches every bookmarked event with no false positives over weeks | Not started |
| 4. Safety code first | Turn on checksum and counter checks in `subaru_preglobal.h`. Add pre-global longitudinal limits and a rule that EyeSight's own braking always gets through. Unit tests plus replays of logged drives | Tests pass, and every logged EyeSight braking moment replays to the car unchanged | Not started |
| 5. Throttle veto | openpilot may only ask for less throttle than EyeSight; `ES_Brake` is never written. Empty lot first, then roads | Written test plan followed; logs reviewed after every step | Not started |
| 6. Braking | Merge openpilot's brake request with EyeSight's; EyeSight's AEB always wins | AEB verified in a closed lot with a soft target, with openpilot engaged and disengaged | Not started |
| 7. Upstream | PR to sunnypilot | A few other pre-global owners have tested it | Not started |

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
