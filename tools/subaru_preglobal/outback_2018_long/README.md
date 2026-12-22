# Pre-global Subaru longitudinal, starting with the 2019 Outback 2.5i: pull request package

This branch is the test build for the pull requests. It is sunnypilot master with opendbc pointed at the branch below. PR 1 is open as a draft: [sunnypilot/opendbc#623](https://github.com/sunnypilot/opendbc/pull/623). PR 2 is open too: [sunnypilot/opendbc#624](https://github.com/sunnypilot/opendbc/pull/624). The guide isn't ready yet.

| Order | opendbc branch | What it is | Draft |
| --- | --- | --- | --- |
| 1 | `subaru-preglobal-long-safety` | Safety code and tests. No car changes behavior | [PR_1_safety.md](PR_1_safety.md) |
| 2 | `subaru-preglobal-long-control` | Controller and tune for the 2019 Outback 2.5i | [PR_2_control.md](PR_2_control.md) |
| 3 | `subaru-long-adding-a-car` | Guide for other pre-global owners: what to record and prove | `docs/SUBARU_LONG.md` in that branch |

PR 1 is one commit on current sunnypilot/opendbc master (`4cae2ae0`) and PR 2 is on top of it, with a commit from Matt Purnell that renames the controller so global cars can share it. Together they do the same as `subaru-outback-2018-long` at `ac5b47a8`. The car's build uses the next commit on that branch, `f508cdaa`, which adds the pull-away fix. It has been driven and is now in PR 2 too. The guide still needs the same clean-up.

## Scope

- **Here:** the foundation for pre-global Subarus, turned on only for the engine firmware of the 2019 Outback 2.5i it was tested on.
- **Next, one small PR each:** other pre-global cars and engines, with their owners' data. The 3.6R needs its own throttle limit in safety.
- **Separate:** global Subarus. They share the control approach, but not the messages, AEB detection or safety code. Matt Purnell leads those.

The branch and folder names say 2018 because of the platform's name, `SUBARU_OUTBACK_PREGLOBAL_2018`.

## Still needed

- [x] Credit: Matt Purnell is fine with it and asked to credit nathanakalish too, who laid the groundwork
- [ ] Matt Purnell agrees to one shared safety PR, based on this version instead of `pr-sp-preglobal-safety`
- [ ] The drives in [TEST_PLAN.md](TEST_PLAN.md), on this exact build. Done 2026-12-21, except above 51 mph
- [x] A longitudinal maneuver report on the final code: `0000003a--e6d43fe20c`, 2026-12-21
- [ ] The three routes for each PR made public, then both descriptions pasted in
- [ ] Worth having: 10 minutes above 55 mph, and openpilot pulling away on a steeper hill
- [x] A real AEB event with longitudinal on: route `00000028`, 2026-12-21, on an earlier build with the same pass-through logic. Then `0000002a` and `0000002b`
- [ ] An explanation for the route 18 fault, or enough clean pull-aways to show it is gone. The last four drives on the earlier build (routes 25 to 28) had 16 stops with openpilot engaged and no cruise drop or fault, and the drives on this branch (`0000002b`, `0000002f`) had 8 more
- [ ] The fix for the EyeSight fault after a collision warning (`00000049`, 2026-12-22) driven and added to both PRs. It is on opendbc `subaru-preglobal-aeb-warning-ack`, on top of PR 2. See the end of [TEST_PLAN.md](TEST_PLAN.md)
- [ ] What else sets the camera's `Signal2` cancel bit
- [ ] A second Outback 2.5i, if one can be found. A 2018 would show whether the two years can share a tune
