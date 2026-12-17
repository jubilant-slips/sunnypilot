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
- The ES_DashStatus "bit 35" flips look like a slowly changing multi-bit field, not an event flag.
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

## Open questions

- In one drive, bus 0 logged far fewer ES_ frames than bus 2 (161 against about 3,100). Likely
  explanation: frames the panda forwards are logged with src 128+bus, not as received on bus 0
  (bus 2 shows the same pattern for Throttle). Confirm, then teach the decoder to count them.
- safetyParam was 1 on routes 2-4 (0 before). This probably means sunnypilot's Subaru stop-and-go
  toggle is on, which lets openpilot send Throttle (0x140) and Brake_Pedal (0xD1) to the camera bus.
  Not yet confirmed in code.
- With openpilot spoofing EyeSight's cruise state, does EyeSight still run pre-collision braking
  normally, or does it fault? Only logs from the car can answer this.
