# 2018-19 Outback 2.5i longitudinal: pull request package

This branch is the test build for the pull requests. It is sunnypilot master with opendbc pointed at the branch below. Nothing has been opened yet.

| Order | opendbc branch | What it is | Draft |
| --- | --- | --- | --- |
| 1 | `subaru-outback-2018-long-safety` | Safety code and tests. No car changes behavior | [PR_1_safety.md](PR_1_safety.md) |
| 2 | `subaru-outback-2018-long` | Controller and tune for the Outback 2.5i | [PR_2_control.md](PR_2_control.md) |
| 3 | `subaru-long-adding-a-car` | Guide for other owners: what to record and prove | `docs/SUBARU_LONG.md` in that branch |

Each branch is one commit on top of the one before, starting from the opendbc version sunnypilot uses now (`bce48b33`).

## Still needed

- [ ] Matt Purnell agrees with the plan and how they are credited
- [ ] The drives in [TEST_PLAN.md](TEST_PLAN.md), on this exact build
- [ ] A longitudinal maneuver report
- [x] A real AEB event with longitudinal on: route `00000028`, 2026-12-21, on an earlier build with the same pass-through logic
- [ ] An explanation for the route 18 fault, or enough clean pull-aways to show it is gone. The last four drives on the earlier build (routes 25 to 28) had 16 stops with openpilot engaged and no cruise drop or fault
- [ ] What else sets the camera's `Signal2` cancel bit
- [ ] A second 2018-19 Outback 2.5i, if one can be found
