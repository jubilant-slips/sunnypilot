# For mpurnell1/opendbc `subaru-preglobal-long`: read the follow-distance setting on pre-global

Status: sent as https://github.com/mpurnell1/opendbc/pull/2 (2026-12-17).

## Finding

The pre-global camera reports the wheel rocker's follow-distance setting in
`ES_DashStatus.Cruise_Distance` (bits 21-23). The field is already in the `subaru_outback_2015` and
`subaru_outback_2019` DBCs, at the same position the global camera uses.

On a 2019 Outback 2.5 (route `00000007--e9b4de6c02`, 2026-12-17, stock sunnypilot, cruise main on and
not set), the field read 0 until cruise main came on. It then read 2 at 9.91 s, and stepped once per
press as the rocker was pushed: 3, 4, 3, 2, 1, 2, 3, 4, 3, 2, 1 (18.66-24.66 s). That is four levels,
1-4, with 0 while main is off, the same as global. No other bit near the presses stepped with it.

The `subaru_forester_2017` DBC has no such signal, so the 2017-18 Forester stays at 0 until someone
logs one.

## Change

`opendbc/car/subaru/carstate.py` at `b1b28911`, around line 183:

```python
    # The camera keeps the wheel rocker's follow-distance setting, 1 to 4, 0 with cruise main off. Pre-global
    # Outbacks and Legacys carry it in the same ES_DashStatus field; the 2017 Forester's DBC has none.
    has_distance = self.CP.carFingerprint != CAR.SUBARU_FORESTER_PREGLOBAL
    ret_sp.distanceBars = int(cp_cam.vl["ES_DashStatus"]["Cruise_Distance"]) if has_distance else 0
```

This replaces the `0 if self.CP.flags & SubaruFlags.PREGLOBAL else ...` line and its "pre-global
ES_DashStatus has no Cruise_Distance" comment. The pre-global path already parses ES_DashStatus from the
camera bus (`Cruise_On`, `Cruise_Set_Speed`), so the parser needs no change.

## Test

In `opendbc/car/subaru/tests/test_subaru.py`: for a `SUBARU_OUTBACK_PREGLOBAL_2018` CarState, ES_DashStatus
frames with `Cruise_Distance` 1-4 give `distanceBars` 1-4; for `SUBARU_FORESTER_PREGLOBAL` it stays 0.
