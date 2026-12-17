# Proposal 01: resume from EyeSight's hold, not from a timer

Status: proposal only. No code has been written and nothing changes on the car. It needs more logged
holds and its own test plan (or an update to test plan 01) before any build.

## What happens today

`opendbc/sunnypilot/car/subaru/stop_and_go.py`, default (electric parking brake) mode:

- sunnypilot sends 15 frames of Throttle_Pedal = 5 in its Throttle copy to the camera.
- It does this when all of these hold:
  - sunnypilot is engaged and sees a lead.
  - The car reports standstill.
  - ES_Distance `Close_Distance` is between 3 and 4.5 m and increasing.
- It never looks at whether EyeSight is actually holding the car.

## What the logs show

Route 00000005--58eec1d3e3 (2019 Outback, 2026-12-16) had two stops with cruise engaged.

| Stop | Length | EyeSight hold? | What happened |
| --- | --- | --- | --- |
| 190.0-192.0 s | 2 s | No: `Standstill` stayed 0 | EyeSight was already releasing its brake (pressure 187 -> 103) when sunnypilot's resume burst started at 191.46 s. EyeSight pulled away by itself; the injection was not needed. |
| 446.5-463.7 s | 17 s | Yes | Hold sequence below. One injection at 462.40 s released it within 0.1 s. |

The hold sequence on the 17 s stop, all on the camera bus:

1. 447.61 s: ES_Distance `Standstill` (bit 22) 0 -> 1, about 1.1 s after the car stopped.
   ES_DashStatus `Driver_Input` also goes to 1.
2. 449.35 s: ES_Distance `Standstill_2` (bit 41) 0 -> 1, and ES_Brake `Brake_Pressure` steps to a
   steady 292.
3. 462.40 s: sunnypilot injection starts.
4. 462.50 s: `Standstill_2` clears and brake pressure releases.
5. 462.65 s: `Standstill` clears.
6. 464.0 s: the car moves.

## Proposed change

Send the resume throttle only while EyeSight is holding:

- Require ES_Distance `Standstill` == 1 (and probably `Standstill_2` == 1) in addition to today's lead
  and distance conditions.
- Stop sending as soon as `Standstill_2` clears, instead of always sending 15 frames.
- Leave the manual-parking-brake mode alone until it has its own data.

Expected benefits:

- No throttle injection while EyeSight is still in its automatic pull-away window after a short stop.
- Fewer frames on the bus overall.
- A resume trigger tied to EyeSight's real state rather than a distance guess.

## Open questions before building

- Only one hold has been logged. We need 10 or more holds in different traffic to confirm that
  `Standstill` and `Standstill_2` always appear, and in that order.
- Does EyeSight ever leave hold on its own (`Standstill_2` clearing without an injection)? If so, the
  injection must not fight it.
- What happens if the hold lasts long enough for EyeSight to give up (EPB applies, cruise cancels)?
  We need a logged example of this.
- Do 2015-17 Outbacks and Foresters set the same bits? Check public routes or other owners' logs.

## How we would check it

- The decoder now logs `es_standstill_on/off`, `es_standstill_2_on/off` and `sng_resume_sent`, with
  EyeSight's hold state shown for each resume. A few weeks of normal commuting will answer the first
  two open questions without any change to the car.
- When those answers are in, write the change in `stop_and_go.py` with unit tests. Then add it to test
  plan 01, or write test plan 02, before driving it.
