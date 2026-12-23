# When the comma loses power with cruise on

Assessment of 2026-12-23, for opendbc `subaru-preglobal-low-set-speed` at `e7328f59`. 2019 Outback 2.5i only.

**Nothing here is solved yet.** Option 3 was driven on 2026-12-23. After an unplug EyeSight still switches cruise on by itself, but with the second version it only goes to 20, or openpilot's set speed if that is higher. With the third version, a test with the seat belt, cruise stayed off after four of four unplugs. The fourth, with a door, also makes EyeSight ask to cancel, but EyeSight may have held back a collision warning because of it. So both are taken out again. Until this is solved, brake straight away if the comma goes dark. **Never test it by unplugging the comma while driving.**

## The problem

openpilot controls the speed by replacing EyeSight's gas and brake messages. EyeSight doesn't know that. It keeps its own set speed, sees the car drive slower than it wants, and keeps asking for more gas. When the comma loses power, the harness relay closes, and EyeSight's request goes straight to the car.

The fix has to leave cruise off, or at least not speed the car up, and keep EyeSight's emergency braking working.

## Two deliberate tests

On 2026-12-23, on version 2.1, the driver unplugged the comma twice while driving with cruise on, to see what happens. Each log stops there, and the next one starts 20 to 25 s later, after a boot. So EyeSight taking over is a tested result, not a theory.

| Log that stops | Speed | openpilot's set speed | EyeSight's set speed | openpilot's gas | EyeSight's gas request |
| --- | --- | --- | --- | --- | --- |
| `0000005a--04cf01ed57` | 12 mph | 15 | **30** | 1899 | **5319** |
| `0000005b--b6b70f31f2` | 22 mph | 25 | 25 | 2168 | 3156 |

- Reported from the first one: the car started accelerating toward 30. The seconds after the loss are in no log.
- There was no warning in the logs: supply voltage was normal (13.4 to 13.7 V) up to the last reading.
- No unplanned loss with cruise on is in the 6.6 hours of logged driving.
- EyeSight had no fault in the next log, and cruise was off by then.
- An earlier log, `0000000b--1da5c56ab3`, also stops while driving, with cruise off. EyeSight had a fault in the log after it. Why that one stopped is not noted.

## How big it is

112 minutes with openpilot controlling the speed and no foot on the gas. Neutral is 1818. 3000 to 3500 was enough for strong acceleration.

| openpilot's set speed | Time with EyeSight's set speed 5+ mph above the car's speed and a request over 3500 |
| --- | --- |
| Below 20 | 74% of 7 minutes |
| 20 or more | 46% of 106 minutes |

The highest request was 9307, at set speeds of 45 to 55. So this comes with openpilot longitudinal (PR 2), not only with set speeds below 20.

## Two ways the comma can stop

| | openpilot crashes, the panda stays on | The whole comma loses power, or its cable comes loose |
| --- | --- | --- |
| Relay | Stays open for up to 5 s, until the panda misses openpilot's heartbeat. Then it closes | Closes at once. The relay is driven through the same cable |
| Can the comma still act? | Yes, the panda can | **No.** Only what EyeSight was told before, or separate hardware, can help |
| EyeSight's gas and brake in the meantime | Blocked for up to 5 s. What the car does then is unknown | Reach the car at once |

## Options

| # | Option | Crash | Power loss | Main cost or risk |
| --- | --- | --- | --- | --- |
| 1 | Secure the cable, and warn after it happens | Fewer | Fewer | Doesn't change what the car does |
| 2 | Keep EyeSight at 20 while openpilot is below 20 | Partly | Partly | RES below 20 goes to 25. Nothing changes above 20 |
| 3 | **Tell EyeSight that cruise is off** | Likely | Likely, to be tested | Could make EyeSight fault, which turns off emergency braking |
| 4 | The panda cancels cruise when openpilot stops | Yes | No | Change to panda firmware |
| 5 | **Small always-on board in the harness that cancels cruise** | Yes | Yes | Hardware to design, build and fit |
| 6 | Harness relay that reconnects EyeSight a few seconds late | Maybe | Maybe | Hardware. No emergency braking in between. Unknown whether cruise turns off |
| 7 | Turn EyeSight off | Likely | Unknown | No emergency braking for the whole drive |
| 8 | Backup battery for the comma | No | Rarely | Doesn't help if the cable comes loose |

### 1. Secure the cable, and warn after it happens

Fix the cable in place, so that it can't come out by accident. After a boot, openpilot could see that the last log stopped with cruise on, show a warning, and keep openpilot longitudinal off until the driver confirms. Cheap, and worth doing whatever else is chosen.

### 2. Keep EyeSight at 20 while openpilot is below 20

Built and tested in opendbc `56da8031`, reverted in `8a585a4b`, never driven. EyeSight would speed up to 20 at most, not 30. Its request still reached 6630 at a set speed of 20.

It was reverted because RES would go from 5 straight to 25: EyeSight gets the wheel buttons first, so RES can't be hidden from it. With option 3 it can, see there. Since version 2.3, SET with the gas pressed can raise the speed and stay below 20, so it is more usable now.

### 3. Tell EyeSight that cruise is off

Change `Cruise_Activated` in the copy of `CruiseControl` (0x144) that EyeSight gets, while the car's own cruise stays on. openpilot already sends EyeSight changed copies of other messages. The best option in software only.

For it:

- EyeSight's own cruise state follows this message in about 40 ms.
- With cruise off for over a second and no foot on the gas, its request never went above neutral (66,258 readings).
- All 206 times cruise turned on, there was a button press just before. So EyeSight may not switch itself on when it sees the car's real message again.
- If it does, it starts from neutral: in 29 switch-ons at 8+ mph below its set speed, the request stayed below 3850 for the first 2 s, though it reached 5764 within 5 s. That gives the driver about 2 s that they don't have now.
- With cruise off, 8 of 12 collision warnings led to EyeSight braking. So emergency braking works in that state.

**Built.** opendbc `c80f4be6`, with a toggle that is off by default: "Keep EyeSight Cruise Off (Experimental)".

- EyeSight gets every `CruiseControl` message with only `Cruise_Activated` (bit 49) cleared, and the parity bit (bit 8) corrected. All 1.53 million logged messages follow that parity.
- The set speed comes from the car (`Saved_Speed` in 0x360), because EyeSight has none with cruise off. The car counts the presses itself: while openpilot showed another number on the dash, it stayed on EyeSight's 99.4% of the time.
- The dash gets the real cruise state from openpilot. It won't show EyeSight's lead car.
- EyeSight's cancel request is always masked. With cruise off it often sets it, which could end cruise just as it starts.
- EyeSight braking is always treated as a collision event, because it does no cruise braking in that state.
- The panda only accepts a copy of one of the car's last five messages with that bit cleared.
- With the toggle off, everything sent is the same as before in 14 public log segments. With it on, all 41,992 copies match the car's messages apart from those two bits.

**Driven on 2026-12-23** (sunnypilot `f93e97e2`, logs `00000069` to `0000006c`): 3.9 miles, 8 minutes with cruise on.

- **The unplug: failed.** At 13 mph, openpilot was set to 15. EyeSight and the car were at 30, because RES had been pressed twice from their minimum of 20. The driver reports that cruise came on at 30. So EyeSight switches itself on when it sees the car's real message, without a button press. The next log starts 27 s later, with cruise off at 14.8 mph. How hard the car accelerated is not logged.
- No EyeSight fault, before or after the unplug.
- SET and RES worked from 5 to 45. Two stops with cruise on held for 3 and 28 s, and the car pulled away by itself.
- **Emergency braking works.** Three collision warnings at 1 to 7 mph toward a garage, two of them with braking, up to 1376 and 1717. All of EyeSight's braking reached the car. The first warning came with cruise on. The driver also braked, which turned cruise off before EyeSight's own braking started.
- **Its gas request did not stay at 1818.** It follows the car's real throttle instead of its own set speed (correlation 0.84 and 0.07). While the car was 8+ mph below its set speed, 95% of its requests were below 3250, about the same as openpilot's. It was never more than 1010 above openpilot's. Without this option that was over 3400 in the first unplug. So there is no jump at the moment of the loss, only what EyeSight does after it switches on.
- **EyeSight's set speed follows the car's**, about 0.3 s later. Normally EyeSight's changes first.

**Second version: the car's set speed stays with openpilot's.** opendbc `41350241`, same toggle. The car gets the button presses from openpilot's copy of ES_Distance. While openpilot's set speed is below 20, openpilot doesn't pass RES on, so the car stays at 20, and EyeSight with it. From 20 up all three are the same.

- SET is still passed on. The car stays at 20 then: 71 of 82 logged taps, and in the others it went up, as it does when SET takes the current speed.
- Holding RES from below 20 stops at 20. Press it again to go on.
- After a loss, EyeSight then aims for openpilot's own set speed, or 20 if openpilot's was lower. That limits the problem, it doesn't fix it: cruise still comes on by itself.

**Driven on 2026-12-23** (sunnypilot `b8fac752`, logs `0000006d` to `00000072`), under 3 minutes with cruise on. The driver unplugged the comma while driving, with cruise on:

| Log that stops | Speed | openpilot | Car | EyeSight | Reported by the driver |
| --- | --- | --- | --- | --- | --- |
| `0000006f--ef55953450` | 9 mph | 15 | 20 | 20 | Cruise came on at 20, not much acceleration |
| `00000070--cf88d2bca1` | 23 mph | 30 | 30 | 30 | A cable pull too, what the car did wasn't described |
| `00000071--52d9d2f7fe` | 7 mph | 7 | 20 | 20 | Went up to 20, slowly |

- What the car did after each loss is only known from the driver. The logs start again after the reboot, with cruise off.
- The three set speeds were right in all 2204 settled readings, 390 of them with openpilot below 20.
- 14 RES presses were held back. The car stayed at 20 each time, and EyeSight had no fault in any of the logs.
- Holding RES went up by 1 mph at a time and stopped at 20.
- Found: SET taps within a second of the gas can go 14, 10, 14, 10, 5, because the second tap takes the current speed. That rule is the same without this option.

Still open: longer drives, and a collision warning where cruise stays on until EyeSight brakes.

**Third version, a test: let EyeSight cancel cruise itself.** opendbc `814b7f86`, with its own toggle. Replaced by the fourth version. From all logs up to then:

- EyeSight has a cancel request in ES_Distance (0x161 bit 18). openpilot masks it. After a loss it would reach the car directly.
- One message with it was enough: cruise ended within 30 ms in all 32 cases where one was sent to the car.
- EyeSight asks to cancel all the time while the brake is pressed at 5+ mph, while the gear is P, R or N, during its startup and after a fault. With cruise told off and the car driving normally it doesn't, so this didn't help in the unplugs.
- It doesn't stop at once: in 585 brake releases it went on for at least 69 ms. It sends one message every 50 ms, so at least one should reach the car after a loss.
- So if EyeSight had a reason to ask for a cancel all the time while openpilot drives, cruise should end right after a loss.

The candidate is the driver's seat belt (0x282 bit 40, every 100 ms), in EyeSight's copy only. Faking the brake or the gear is ruled out, emergency braking most likely depends on them. The main switch doesn't work: EyeSight stops asking when it's ready, also with the switch off.

- The belt works by itself: in 9 drives the driver buckled up while driving at 5 to 20 mph without the brake, after EyeSight's startup. EyeSight asked for a cancel until then, and stopped with one of its next messages, 20 to 61 ms later.
- Only while cruise is on, EyeSight's copy says unbuckled. The rest of the car gets the real belt.
- The panda only accepts a copy of one of the car's last two messages, with the belt unchanged or unbuckled, never buckled when it isn't.
- **It won't work every time.** EyeSight reacts to the belt within 10 to 20 ms. With the logged message timing, in 10 to 18% of losses it would see the real belt before it sends its next message. Then it is as without this: up to openpilot's set speed or 20.
- A door that seems open could close that gap, because that message (0x374) only comes every 1.2 s. See the fourth version.
- Emergency braking: Subaru's EyeSight manuals that fit the 2015, 2018 and 2019 Legacy/Outback (MSA5M1518D, 1814A, 1914A; they don't name the model) list the driver's belt as a reason for cruise control and lane keeping to cancel. They don't list it for Pre-Collision Braking, which doesn't operate at 1 mph or less, at 100 mph or more, or while Vehicle Dynamics Control is active. An open door does matter there: it releases the brake after an emergency stop. This is from the manual, not measured.
- While EyeSight has a collision event, its own messages go to the car, with the cancel request. So cruise should turn off then. Not seen yet.

Replayed over 14 public log segments: every copy matches the car's message apart from the belt, the panda refuses none except where the old code is refused too, and with the toggle off everything is the same as before.

**Driven on 2026-12-23** (sunnypilot `5075656b`, logs `00000074` to `0000007a`): 2.7 miles, 5.8 minutes with cruise on. The driver unplugged the comma four times while driving with cruise on, and reports that cruise did not come on after any of them.

| Log that stops | Speed | openpilot | Car and EyeSight | EyeSight's last message |
| --- | --- | --- | --- | --- |
| `00000074--c2fedcc2df` | 9 mph | 9 | 20 | Asks to cancel |
| `00000075--3f4488141c` | 12 mph | 10 | 20 | Asks to cancel |
| `00000077--036ac04a13` | 35 mph | 35 | 35 | Asks to cancel |
| `00000078--6bc3a25f3e` | 14 mph | 15 | 20 | Asks to cancel |

- While EyeSight was told that cruise is off and the belt unbuckled, it asked to cancel in 6851 of 6852 messages. It started within about 50 ms. The request never got to the car while openpilot was running.
- No EyeSight fault, and no belt message to the dash.
- Every time cruise turned off, there is a reason: the driver's brake, openpilot's cancel because cruise was turned on while it was starting, or the driver's real belt. Once the brake only shows 0.24 s later, as in drives without this option.
- Each time cruise came on while openpilot was starting, SET had just been pressed.
- Four out of four fits the estimate of 82 to 90%, but doesn't show that it always works.
- Collision warnings at 1 to 4 mph in `0000007a`: warnings and a light pre-charge (20), no braking stage. Cruise was off, so EyeSight saw the real belt. They say nothing about braking with the belt told unbuckled.

**Fourth version, a test: a door instead of the seat belt.** opendbc `2c930fb9`, with its own toggle. Taken out again after the drive below. The seat belt code is still in `814b7f86`.

The car sends the seat belt 10 times a second, but the doors (0x374) only every 1.2 s (never longer in 13,225 gaps), and right away when something in it changes. So EyeSight keeps asking to cancel for longer after a loss. Estimated from the logged message timing, if EyeSight reacts within 10 to 30 ms and one message is enough, as with the seat belt:

| EyeSight is told | No cancel request gets out |
| --- | --- |
| Belt unbuckled | 4 to 18% |
| Door open | 0.3 to 1.3% |
| Both | 0.1 to 0.5% |

- While cruise is on, EyeSight's copy says that one door is open (bit 24, the one that is open most often in the logs). The rest of the car gets the real doors.
- openpilot sends an extra copy right away when that changes, as the car does itself.
- **Collision safeguard.** An open door releases the brakes after an emergency stop. EyeSight gets the real doors as soon as it has a collision event, or openpilot has a collision warning or brakes harder than 2 m/s², and for 3 s after. The panda refuses an opened door during EyeSight's event. It doesn't help if a door keeps EyeSight from noticing the danger at all.
- The panda never accepts a closed door when the car's is open.
- Unknown: whether EyeSight asks to cancel with a door open while driving. Subaru's manual says so, but in the logs doors were only open in P, where it always asks.
- Other signals from the manual's list: X-MODE could be a backup, but its message isn't known yet. The parking brake comes with the red brake warning light, for which Subaru says to turn emergency braking off. Gear and paddles are sent 100 times a second. Vehicle Dynamics Control or a stopped or faulty EyeSight turn emergency braking off.

Replayed over 14 public log segments: all 755 copies are right, the panda refuses none except in the two segments where it refuses everything with the old code too, and with the toggle off everything is the same as before.

**Driven on 2026-12-23** (sunnypilot `5c7d3228`, logs `0000007b` to `0000007d`), 5.2 minutes with cruise on, up to 35 mph:

- **It works as a cancel request.** While told that a door is open, EyeSight asked to cancel in 6058 of 6061 messages, starting 10 to 60 ms after it was told. The request never got to the car while cruise was on.
- `0000007b--7e84b04f36` stops at 14 mph with cruise on, and EyeSight's last message asks to cancel. Whether that was an unplug and what the car did isn't noted.
- **It may hold back collision warnings.** The driver drove toward a garage door twice, and braked both times:

| | Cruise off, real doors | Cruise on, told that a door is open |
| --- | --- | --- |
| Speed | 8 mph | 7.5 mph |
| EyeSight sees the object | Yes | Yes, for about 0.4 s |
| Warning | 0.1 to 0.15 s later | **None** |
| Braking by EyeSight | Light pre-charge only, the driver braked first | None before the driver braked |
| After the driver braked | Normal | Asks for full braking 20 ms after getting the real doors back, then **faults** 0.55 s later |

- This is one case. EyeSight also skips or delays warnings with the real doors: 44 of 64 similar approaches had none. But the safeguard can't help here: neither EyeSight nor openpilot saw a risk, so the door stayed open. The seat belt has the same open question.
- It can't be shown to be safe without many real near-collisions, so it isn't a solution to propose.

**The fault was a bug in openpilot longitudinal, not the door.** When the driver brakes before EyeSight's warning, EyeSight only sets `PCB_Full` and `PCB_Full_2` (0x160 bits 18 and 25), with no warning and no pressure. openpilot didn't count that as a collision event and kept it from the car, 11 of 11 messages. In the only other two events with these bits, they came with the warning, reached the car, and there was no fault. After a fault, emergency braking is off until the next start. It happens with every toggle off too. Fixed in opendbc `42a88c02`: they now reach the car. See the next drive.

**Second version again, with the braking fix, driven on 2026-12-23** (sunnypilot `751724cd`, logs `0000007f` to `00000081`): 1.5 miles, 4.9 minutes with cruise on, up to 30 mph.

- No EyeSight fault. Its cancel request never got to the car while cruise was on.
- `0000007f--4f3d190d5b` stops at 15 mph with cruise on, openpilot at 15, the car and EyeSight at 20. The gas requests were almost the same (2072 and 2123). What the car did isn't noted. Cruise was off in the next log.
- Three more approaches to the garage door, all with the real door and belt signals. EyeSight warned every time, also with cruise on:

| | 1 | 2 | 3 |
| --- | --- | --- | --- |
| Cruise | Off | Off | On |
| Speed when the warning came | 6.5 mph | 6.4 mph | 5.7 mph |
| Gas pedal released, after the warning | 0.3 s | 0.8 s | Just before it |
| Driver braked, after the warning | 0.6 s | 1.1 s | 0.1 s |
| Light pre-charge | Yes | Yes | Yes |
| EyeSight's own braking stage | No | No | No |
| Full braking request while the driver braked | **Yes, 12 of 12 messages reached the car** | No | No |

- In 1 the car answered the full braking request (0x0D3 bit 43), as in the two earlier events without a fault. In the event with the fault it never got the request and never answered. So the request getting through works. But this time the warning was there too, so the code before the fix would have passed it on as well. The request without a warning hasn't come up again.
- That EyeSight didn't brake by itself is normal here: the driver braked first. In the 10 logged events with a braking stage that started with a warning, it came 0.1 to 1.1 s after the warning. Subaru's manual (MSA5M1914A, pages 22 and 23) says that it brakes just before a collision that can't be avoided, that it may leave the braking to a driver who brakes, and that walls and doors are not likely to be detected.

X-MODE is also found, on and off three times in `0000007c`: 0x282 bit 43 and 0x144 bit 59, among others. Not tried, it has the same open question about warnings.

Still open: longer drives, and other cars.

### 4. The panda cancels cruise when openpilot stops

When the heartbeat stops with openpilot in control, keep EyeSight blocked and send the message that openpilot already uses to cancel cruise. Only close the relay when cruise is off. It covers crashes, not an unplugged cable. Panda firmware today never sends messages by itself, so this may be hard to get accepted.

### 5. Small always-on board in the harness

A microcontroller powered from the car, on the car side of the harness box. If openpilot's messages stop while it was in control, it sends the cancel message to the car for about a second. It works for every cause except its own failure.

Open: EyeSight sends the same message ID at the same time, so the cancel has to win. It must never send anything else, and it is one more part that can fail. Every user would need one.

### 6. Relay that reconnects late

If the car turns cruise off when EyeSight goes silent, a delay of a few seconds would be enough. Whether it does is unknown. 0.2 s without two of the three messages didn't do it. It can be tested with openpilot running, by holding back the three messages for longer and longer at low speed. The same test shows whether crashes are already harmless.

### 7. Turn EyeSight off

What opendbc does on global Subarus of the second generation (`DISABLE_EYESIGHT`). It loses emergency braking on every drive to cover a rare failure. Not known to work on this EyeSight, nor what it does when the comma stops keeping it off.

### 8. Backup battery

The comma's power, its CAN connection and the relay all run through one cable. A battery only helps if the power fails and the cable stays in.

### Ruled out

- **Faking wheel speed, gas or brake to EyeSight**, to keep its request low. Its emergency braking uses the same signals.
- **Lowering EyeSight's set speed with button messages.** The buttons are on none of the three buses before EyeSight reports them.
- **Turning cruise off just before the loss.** There was no voltage drop to react to.
- **Leaving it to the driver.** Fine for one careful driver, not for other people.

## Recommendation

1. Propose the second version of option 3. It doesn't turn cruise off after a loss, but limits it to openpilot's set speed or 20, and takes nothing away from EyeSight's collision warnings as far as the logs show.
2. In any case: option 1, and no set speeds below 20 in traffic until it is solved.
3. For a full solution: option 5. No false seat belt, door or X-MODE signal to EyeSight, unless Subaru's documentation or many logs show that its collision warnings don't depend on it.
4. Option 4 is a useful addition for crashes in any case.

**Solved means:** after the comma stops, for any reason, cruise is off or the car doesn't speed up, EyeSight has no fault, and its emergency braking works.
