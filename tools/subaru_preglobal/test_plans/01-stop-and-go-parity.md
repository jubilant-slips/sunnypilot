# Test plan 01: stop-and-go parity fix

Status: draft, not yet agreed. Nothing in step 3 runs until Joe and Claude both sign off below.
Roadmap stage: 2 (Decode), first upstream candidate. Car: Joe's 2019 Outback, pre-global.

## Scope

- The fix is opendbc commit `f2d002b5`, on branch `subaru-preglobal-parity`.
- It changes one thing: the parity bit (the top bit of the last byte) in the Throttle (0x140) and
  Brake_Pedal (0xD1) frames that stop-and-go already sends to the camera. It is set so each frame has
  odd parity, like the car's own frames.
- No new message IDs, no new send timing, no change to steering, ES_Distance, ES_Brake or any
  car-bus (bus 0) message.
- Only applies with sunnypilot's Subaru stop-and-go option turned on.

## 1. Baseline on the current build (no changes)

- Write down the current branch and commit from Settings → Software. That is the rollback target.
- Drive 3 or more commutes that include stop-and-go traffic, with stop-and-go on and cruise engaged
  behind a lead car. Aim for 10 or more stops in all.
- After each stop where the car should resume, note it.
- Bookmark on the device right away if it does not resume, or if anything odd happens.
- Pull the logs as usual.

## 2. Build the patched branch

Claude does this; no car involvement.

- Base it on the exact branch and commit noted in step 1, not on master, so that only the fix differs.
- Add the opendbc fix.
- Push it to Joe's fork as `subaru-preglobal-parity-test`. Claude confirms the diff and the unit tests
  before handing it over.

## 3. Install and drive (only after sign-off)

- Install: Settings → Software, or the installer URL for the fork branch. Claude gives the exact steps
  at the time.
- First drive: stop-and-go on, in light traffic you know well. Then the same commute pattern as the
  baseline, until at least 10 stops.
- Roll back by reinstalling the branch and commit from step 1. The same way works over SSH if the
  screen is unusable.

## What we log and compare

| Measure | Baseline | Patched | Expected |
| --- | --- | --- | --- |
| Odd parity of sent Throttle and Brake_Pedal frames | about 39% (Throttle) | | 100% |
| Resume attempts, and successes within 3 s | | | no worse than baseline |
| EyeSight faults, warnings, cruise drop-outs | | | none new |
| sunnypilot disengagements, CAN or relay errors | | | none new |
| Frames blocked by safety (src 192+) | | | no increase |

## Stop conditions

Revert to the step 1 build immediately, and send nothing further, if any of these happens:

- Any new EyeSight fault, warning light or "EyeSight off" message.
- Cruise engages, resumes, accelerates or cancels when it should not.
- Any sunnypilot CAN error, relay malfunction or controls-mismatch alert.
- Anything that feels wrong to the driver. No reason needed.

## Success criteria

- 100% odd parity on every sent frame.
- Resume success no worse than baseline.
- Zero new faults or alerts across at least 10 stops.

If all three hold, the fix goes to sunnypilot as a PR with the before and after numbers. If resume
gets better, that is a bonus finding for the PR, not a requirement.

## Sign-off

- Joe: ____ (date)
- Claude: ____ (date)
