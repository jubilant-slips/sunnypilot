# First drives on mpurnell1's `subaru-long-aeb` (2026-12-18, evening)

2019 Outback 2.5, sunnypilot `subaru-long-aeb` `2bea3222` (opendbc `subaru-long` `649215de`). Seven routes,
`00000014` to `0000001a`, 19:28 to 19:48, about 13 min. Alpha longitudinal was off on the first two and on from
`00000016`. Route IDs go to mpurnell1 by DM. The scripts used (`overview.py`, `changes.py`, `stops.py`,
`checks.py`) are in `/tmp/sp_decode` on the owner's Mac.

## What the owner noticed, and what the logs say

### 1. EyeSight faults after stopping at a light and pulling away (two drives)

Both standstill launches under openpilot longitudinal ended the same way. There were no successful ones.

| Route | Stop | Last thing openpilot did | Car's cruise off (main and set) | EyeSight fault |
| --- | --- | --- | --- | --- |
| `00000016` | Stopped at 92.2 s, openpilot holding the brake at about 300 | 96.3-97.3 s: released its brake to 0, `Cruise_Brake_Active` and `ES_Status.Brake` off, throttle 2384-2618 | 97.35 s, still stopped, 0.09 s after `Brake_Cruise_On` cleared | 97.87 s: `Cruise_Fault`, `Not_Ready_Startup` 3 |
| `00000018` | Engaged at a standstill at 60.5 s, held about 29 s | 89.36-89.61 s: gas tap to the camera. The camera dropped its 506 hold at 89.67 s, openpilot's brake was 0 from 89.50 s, throttle about 2300 | 90.67 s, at 2.0 m/s, 1.3 s after moving off | 91.22 s: `Cruise_Fault`, `Not_Ready_Startup` 3 |

- Neither the driver's brake nor the gas was pressed when cruise dropped.
- The car's ECM drops cruise first: `CruiseControl.Cruise_Activated` and `Cruise_On` both clear. EyeSight's
  fault follows 0.5 s later.
- Between the drop and the fault, openpilot presses `Cruise_Button` 1 (main) every 100 ms in its ES_Distance, to
  turn main back on. That button spam may be what EyeSight faults on.
- In `00000016` the camera had released its own hold at 91.87 s, before the stop, and was asking for throttle
  3,000-3,100 while openpilot held the car.
- `carState.accFaulted` never went true on these routes, although `ES_Distance.Cruise_Fault` did.

### 2. Higher RPM sitting in park on the first drive

Route `00000014` (19:28, alpha longitudinal off) idled at 1,709 RPM in park, then settled to 820 by 35 s. The
4:58 pm drive, warm, idled at 800-890 from the start. With longitudinal off openpilot sends no throttle,
ES_Status or Throttle copy, so this is the engine's normal cold-start fast idle, not the branch.

### 3. Stop signs: slowed but rolled through, or stopped partway into the road

Experimental mode (`longitudinalPlanSource` e2e) on route `00000019`. Two causes:

- **The plan never commits to a stop.** `shouldStop` stayed 0 throughout, and the plan's end speed stayed 6-10 m/s
  as the car approached. At 166 s the car was at 1.6 m/s while the plan still ended at 5.8 m/s. The driver braked
  each time.
- **The brakes deliver less than requested.** For example:
  - 59.5 s: requested -1.14 m/s², got -0.64.
  - 62.0 s: requested -2.50, got -2.03.
  - 164-165.5 s, below 3 m/s: requested -0.7 to -1.3, got -0.2 to -0.6.
  
  So the car stops later than planned, worst at a crawl. This is what rattail98's stock-cruise drives are for.

## EyeSight pre-collision braking

No pre-collision bits (16, 19, 27) in any of the 15,146 camera ES_Brake frames on these routes, so EyeSight never
started an event. The three bookmarks are the park idle (`00000014` 13.8 s) and the two faults (`00000016` 101.2 s,
`00000018` 99.3 s).

## For mpurnell1 / rattail98

1. Standstill launch under longitudinal: 2 of 2 ended in the ECM dropping cruise, then an EyeSight fault. One came
   from openpilot's own hold and one from the camera's hold after the gas tap. Timelines above.
2. The main-button re-press after a cruise drop may be what turns the drop into an EyeSight fault.
3. The brakes deliver 60-80% of the requested deceleration, less at a crawl.
4. Stock EyeSight cruise drives for tuning are still to come.

Posted to mpurnell1 on 2026-12-19 (no route IDs): https://github.com/mpurnell1/subaru-long/issues/1#issuecomment-7859826692
Full logs to upload and share by DM: `00000016` segments 0-1, `00000018` segments 0-2, `00000019` segments 0-4 (`00000017` optional).
