# Public pre-global Subaru logs: EyeSight safety events (2026-12-17)

Read-only scan of every public pre-global Subaru log reachable from this environment: comma's four CI test routes
(116 segments, 113.7 min). Decoded with `decode_route.py` plus a scratch script for per-segment stats and bit context.
All four are openpilot dashcam drives from mid-2020 (stock EyeSight longitudinal; `openpilotLongitudinalControl` False).

## Lead findings

1. **One EyeSight braking event with cruise off: 2015-17 Outback, route `5ab784f361e19b78/2020-06-08--16-30-41`,
   t = 369.70 s (segment 6, about 9.7 s in), 7.84 m/s (17.5 mph).** No pedal pressed, a lead closing (ES_Distance
   `Close_Distance` 5.0 -> 1.37). EyeSight ramped `Brake_Pressure` 5 -> 10 -> 15 -> 20 over 150 ms and held 20 for
   3.30 s, together with an FCW (ES_Brake bits 16/27 for 1.75 s). This is the first logged pre-global EyeSight brake
   request without cruise. It looks like a first stage, not a full stop: measured deceleration peaked at only
   -0.34 m/s² (from +0.07), the driver pressed the gas 0.90 s after the warning, and EyeSight kept requesting 20 for
   another 2.35 s while the car accelerated at +2.5 m/s². openpilot's `stockFcw`/`stockAeb` stayed False throughout.
2. **The same frame-level FCW signature as the 2019 Outback, on the 2015-17 Outback**: bits 16 and 27 rose and fell
   in the same frame; ES_LDW bit 51 rose 50 ms earlier; Brake_Type bit 20 rose 20 ms after (369.77) and fell 30 ms
   after (371.53). Unlike the three FCWs on the owner's car, this one came with brake pressure, at a higher speed.
3. **Extra markers that accompany the no-cruise brake request** (all are in the DBC, but under misleading names):
   ES_Brake bit 22 `Cruise_Brake_Active` (rose first, with pressure 5) and bit 23 `Cruise_Activated` (rose with
   bits 16/27, although cruise was off); ES_Status bit 8 `Brake`; Brake_Type bit 42 `Brake_Cruise_On` (car side);
   ES_LDW bit 49 alongside bit 51. All of these stay up while pressure is non-zero, then clear within 50 ms of it.
   A longitudinal build that rebuilds ES_Status from four fields and zeroes ES_Brake bits 16/22/23/27 would drop
   every one of them.
4. **Pass-through audit: 136,365 ES_Brake frames on all four routes, 100.00% byte-identical**, as expected for stock.
5. **Cruise_Distance (ES_DashStatus 0x166 bits 21-23) is 1-4 with cruise main on, on the Legacy and both Outbacks.**
   With main off it reads 0 on the 2018-19 Outback and Legacy, but **4 on the 2015-17 Outback** (startup only, see
   below). The Forester has no 0x166; its dash message is 0x163 with a different layout and no distance field found.
6. **The Hugging Face dataset could not be scanned.** File downloads redirect to **`us.aws.cdn.hf.co`**, which this
   environment's network policy refuses (proxy 403, `connect_rejected`). The repo's own LFS batch API returns the
   same host. `huggingface.co` itself works: `database.json` lists 108 `SUBARU_OUTBACK_PREGLOBAL_2018` and
   50 `SUBARU_OUTBACK_PREGLOBAL` segments, and no Forester or Legacy pre-global ones. Allowing that one host would
   let the next run cover them.

## The cruise-off brake event, frame by frame

Times are seconds from the route's first log event (the decoder's time base). Speed and acceleration are from carState.
Raw ES_Brake bytes: pressure starts at `050040000020056a` (369.70), FCW frame `0a00c108002006f9` (369.75), held
`1400c108002000fd` (pressure 20 + bits 16/22/23/27), after the FCW `1400c000002001f5` (371.50),
last non-zero `1400c000002006fa` (372.95), then `00008000002007a7` (373.00, only bit 23) and idle `0000000000200020` (373.05).

| t (s) | vEgo (m/s) | aEgo | Gas | Brake_Pressure | ES_Brake b16 b22 b23 b27 | ES_Status b8 | ES_LDW b49 b51 | Dash b20 Driver_Input | Brake_Type b20 b42 | Close_Distance |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 369.65 | 7.84 | +0.08 | 0 | 0 | 0 0 0 0 | 0 | 0 0 | 1 | 0 0 | 1.41 |
| 369.70 | 7.84 | +0.07 | 0 | 5 | 0 1 0 0 | 0 | 0 0 (both rise at 369.70, just after this frame) | 1 | 0 0 | 1.41 |
| 369.75 | 7.82 | +0.03 | 0 | 10 | 1 1 1 1 | 1 | 1 1 | 0 | 0 1 | 1.39 |
| 369.80 | 7.81 | -0.01 | 0 | 15 | 1 1 1 1 | 1 | 1 1 | 0 | 1 1 | 1.37 |
| 369.85 | 7.80 | -0.02 | 0 | 20 | 1 1 1 1 | 1 | 1 1 | 0 | 1 1 | 1.35 |
| 370.30 | 7.60 | -0.34 | 0 | 20 | 1 1 1 1 | 1 | 1 1 | 0 | 1 1 | 1.35 |
| 370.65 | 7.52 | -0.30 | 1 | 20 | 1 1 1 1 | 1 | 1 1 | 0 | 1 1 | 1.49 |
| 371.50 | 7.65 | +0.33 | 1 | 20 | 0 1 1 0 | 1 | 1 1 → 0 0 | 0 | 1 1 | 3.47 |
| 371.55 | 7.71 | +0.45 | 1 | 20 | 0 1 1 0 | 1 | 0 0 | 1 | 0 1 | 3.71 |
| 372.95 | 11.18 | +2.34 | 1 | 20 | 0 1 1 0 | 1 | 0 0 | 1 | 0 1 | 5.00 |
| 373.00 | 11.27 | +2.27 | 1 | 0 | 0 0 1 0 | 1 | 0 0 | 1 | 0 1 | 5.00 |
| 373.05 | 11.33 | +2.15 | 1 | 0 | 0 0 0 0 | 0 | 0 0 | 1 | 0 0 | 5.00 |

Everything else that changed within 2 s before and after 369.70 (counters and checksums left out):

- **ES_Brake**: only bits 0-4 (Brake_Pressure) and 16, 22, 23, 27. Nothing else in 2 s before.
- **ES_Distance**: only live fields: Cruise_Throttle (bits 0-11, from +1.3 s as the driver accelerated),
  Close_Distance (24-31, falling throughout), and Distance_Swap (bit 21) rising at -1.86 s. No undocumented bit.
- **ES_Status**: Cruise_RPM (16-31) throughout, and bit 8 (`Brake`) rising at 369.75.
- **ES_DashStatus**: bit 20 `Driver_Input` 1 → 0 at 369.75, back at 371.55 (it tracks the FCW, not the pedals);
  bit 44 `Steep_Hill_Disengage` 1 → 0 at -0.90 s; Far_Distance (48-50) at +1.7 to +2.0 s.
- **ES_LDW**: bits 49 (`Sig1Right_Depart_Front`) and 51 (`Left_Depart_Front`) on 369.70 → 371.50 (1.80 s). Bit 51
  led bits 16/27 by 50 ms here, against 0.3-0.75 s on the 2019 Outback.
- **Brake_Type (0xD3, bus 0)**: bit 42 `Brake_Cruise_On` 369.75 → 373.05, i.e. while EyeSight requested pressure;
  bit 20 369.77 → 371.53 (follows bits 16/27). Bit 21 `Brake_Light` and bit 46 `Brake_Pedal_On` stayed 0: the
  driver never braked and the brake lights did not come on from this request.

The decoder also lists an `es_brake_no_cruise` at 309.95 s on the same route. That one is a false positive: ES_Brake
already had `Cruise_Activated` set and carState's `cruiseState.enabled` turned True one sample later (cruise engaging
in a slow-down, pressure reaching 313).

## FCW events

Only one in 113.7 min of public driving: the event above.

| Route | t (s) | Speed | Bits 16/27 | ES_LDW b51 | Brake_Type b20 | Brake_Pressure |
| --- | --- | --- | --- | --- | --- | --- |
| 5ab784f3 (2015-17 Outback) | 369.75 | 7.83 m/s (17.5 mph) | together, 1.75 s | -0.05 s, 1.80 s long | +0.02 s, off +0.03 s after | 20 (from -0.05 s to +3.25 s) |

Bits 16 and 27 rose and fell together in this event, as in all three on the owner's car (4 of 4 so far).

## Cruise_Distance (ES_DashStatus 0x166, bits 21-23)

| Car | Values with main on (frames) | Main off |
| --- | --- | --- |
| 2018-19 Outback (e19eb5d5) | 3 (14,764) | 0 (169, startup) |
| Legacy 2015-18 (df5ca766) | 3 (27,394); 1, 2, 4 while the driver stepped 4-3-2-1-2-3-4-3-2-3-2-1-2-3-4-3 at a stop, t = 961-969 s | 0 (6, main switched off at 974.28 s) |
| 2015-17 Outback (5ab784f3) | 4 (13,918), 2 (45,923); 3 for 0.25 s while stepping 4 → 2 at 704.4 s | **4** (171, 0-8.5 s, startup with `Not_Ready_Startup` 3) |
| Forester 2017-18 (95441c38) | no 0x166 on either bus | n/a |

The 1-4 range holds on all three cars with 0x166. "0 with main off" holds on the 2018-19 Outback and the Legacy; the
2015-17 Outback instead reports its stored setting during startup. No mid-drive main-off was logged on that car, so it
is unknown whether it reads 0 then. The Forester's 0x163 (`ES_DashStatus` in its DBC) has Cruise_On (bit 16, set in
99.5% of frames), Cruise_Activated_Dash (17), set speed (24-31), and an undocumented bit 20 that changes 8 times; no
3-bit field looks like a distance setting.

## Segments scanned

| Source | Route | Fingerprint (as logged → current) | Segments | Minutes | Cruise engaged | Never engaged in |
| --- | --- | --- | --- | --- | --- | --- |
| CI | `e19eb5d5353b1ac1/2020-08-09--14-37-56` | SUBARU OUTBACK 2018 - 2019 → SUBARU_OUTBACK_PREGLOBAL_2018 | 0-12 (13) | 12.5 | 9 segments | 0, 5, 11, 12 |
| CI | `5ab784f361e19b78/2020-06-08--16-30-41` | SUBARU OUTBACK 2015 - 2018 → SUBARU_OUTBACK_PREGLOBAL | 0-50 (51) | 50.0 | 44 segments | 0-4, 49, 50 |
| CI | `df5ca7660000fba8/2020-06-16--17-37-19` | SUBARU LEGACY 2015 - 2018 → SUBARU_LEGACY_PREGLOBAL | 2-24 (23; 0 and 1 not on the server) | 22.9 | 17 segments | 12, 15-19 |
| CI | `95441c38ae8c130e/2020-06-08--12-10-17` | SUBARU FORESTER 2017 → SUBARU_FORESTER_PREGLOBAL | 0-28 (29) | 28.3 | 28 segments | 28 |
| HF commaCarSegments | 108 × OUTBACK_PREGLOBAL_2018, 50 × OUTBACK_PREGLOBAL | | 0 | 0 | | blocked: `us.aws.cdn.hf.co` |

"Cruise engaged" is carState `cruiseState.enabled`; ES_Brake bit 23 agreed with it on every segment. Files are
`rlog.bz2` at `https://commadataci.blob.core.windows.net/openpilotci/<dongle>/<route>/<seg>/rlog.bz2`.

EyeSight brake requests with cruise engaged (`es_brake_start`): 11 on the 2018-19 Outback, 37 on the 2015-17 Outback,
14 on the Legacy, 4 on the Forester. Pressure 20 is a common plateau there too (14 of 66 requests peaked at exactly 20).

## Pass-through audit

| Route | ES_Brake frames compared | Byte-identical | Brake withheld | Warning bits dropped | Other bit differences |
| --- | --- | --- | --- | --- | --- |
| e19eb5d5 (2018-19 Outback) | 14,894 | 100.00% | 0 | 0 | ES_Distance bit 48 (`Cruise_Button`): car 1, camera 0 in 4 frames |
| 5ab784f3 (2015-17 Outback) | 60,017 | 100.00% | 0 | 0 | ES_Distance bit 48: 6 frames |
| df5ca766 (Legacy) | 27,498 | 100.00% | 0 | 0 | ES_Distance bit 48: 11 + 5 frames |
| 95441c38 (Forester) | 33,956 | 100.00% | 0 | 0 | ES_Distance bit 48: 1 frame |

The ES_Distance bit 48 differences are most likely 2020 openpilot sending its own cruise-button (cancel) frames,
which the summary's note expects; ES_Brake is what matters for the safety audit. ES_Status was identical everywhere.

## Decoder fixes in this commit

- 2020 logs carry the old fingerprint names, so the decoder loaded no DBC for any of these routes. Added a
  `LEGACY_FINGERPRINTS` map, including two 2020 names that opendbc's `MIGRATION` table does not list
  (`SUBARU OUTBACK 2015 - 2018`, `SUBARU FORESTER 2017`), with a test.

## Open questions

1. Is pressure 20 with bits 16/27 the first stage of pre-collision braking (a warning brake or brake pre-fill), with a
   full-pressure second stage that this driver pre-empted with the gas? The 3.3 s request continuing under +2.5 m/s²
   throttle suggests the brake module ignores it under a driver override, or that 20 is too small to matter.
   A real AEB stop is still unlogged on any pre-global car.
2. Brake_Type bit 42 follows EyeSight's pressure request on the car side, with cruise off. Is it the brake module
   acknowledging an EyeSight brake request in general? It would be the car-side check that the request arrived.
3. Does the 2018-19 Outback show the same ES_Brake bit 22/23, ES_Status bit 8 and Brake_Type bit 42 pattern on its
   FCWs? The owner's three FCWs had pressure 0, so those bits may not have been looked at; worth re-checking that route.
4. 2015-17 Outback Cruise_Distance with main switched off mid-drive: 0 or the stored setting?
5. The Forester's distance setting: not in 0x163 as far as these 28 min show; bit 20 of 0x163 is a candidate to check.
6. The 158 Hugging Face segments (both Outbacks) remain unscanned until `us.aws.cdn.hf.co` is allowed.
