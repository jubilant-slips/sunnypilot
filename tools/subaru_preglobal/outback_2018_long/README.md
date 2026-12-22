# Pre-global Subaru longitudinal, starting with the 2019 Outback 2.5i: pull request package

This branch is the test build for the pull requests. It is sunnypilot master with opendbc pointed at the branch below. Nothing has been opened yet.

| Order | opendbc branch | What it is | Draft |
| --- | --- | --- | --- |
| 1 | `subaru-outback-2018-long-safety` | Safety code and tests. No car changes behavior | [PR_1_safety.md](PR_1_safety.md) |
| 2 | `subaru-outback-2018-long` | Controller and tune for the 2019 Outback 2.5i | [PR_2_control.md](PR_2_control.md) |
| 3 | `subaru-long-adding-a-car` | Guide for other pre-global owners: what to record and prove | `docs/SUBARU_LONG.md` in that branch |

Each branch builds on the one before, to be squashed when opened, starting from the opendbc version sunnypilot uses now (`bce48b33`).

## Scope

- **Here:** the foundation for pre-global Subarus, turned on only for the engine firmware of the 2019 Outback 2.5i it was tested on.
- **Next, one small PR each:** other pre-global cars and engines, with their owners' data. The 3.6R needs its own throttle limit in safety.
- **Separate:** global Subarus. They share the control approach, but not the messages, AEB detection or safety code. The proposal is that Matt Purnell leads those.

The branch and folder names say 2018 because of the platform's name, `SUBARU_OUTBACK_PREGLOBAL_2018`.

## Still needed

- [ ] Matt Purnell agrees with the plan and how they are credited
- [ ] The drives in [TEST_PLAN.md](TEST_PLAN.md), on this exact build. Done 2026-12-21, except highway speed and the cancel button
- [ ] A longitudinal maneuver report
- [x] A real AEB event with longitudinal on: route `00000028`, 2026-12-21, on an earlier build with the same pass-through logic. Then `0000002a` and `0000002b`
- [ ] An explanation for the route 18 fault, or enough clean pull-aways to show it is gone. The last four drives on the earlier build (routes 25 to 28) had 16 stops with openpilot engaged and no cruise drop or fault, and the drives on this branch (`0000002b`, `0000002f`) had 8 more
- [ ] What else sets the camera's `Signal2` cancel bit
- [ ] A second Outback 2.5i, if one can be found. A 2018 would show whether the two years can share a tune
