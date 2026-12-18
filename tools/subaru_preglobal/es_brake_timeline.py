#!/usr/bin/env python3
"""Frame-by-frame timeline of EyeSight braking events on a pre-global Subaru route.

For every bookmark and every EyeSight brake request made with cruise off, prints one line per
change: speed, acceleration, the driver's brake pedal (Brake_Pedal 0xD1 byte 2 and Brake_Type
bit 46), the brake lights, ES_Brake pressure, every other ES_Brake bit that is set (counter and
checksum left out), and the ES_Brake pressure the car side received (src 128).

Read-only. Usage, from a sunnypilot checkout with opendbc_repo on PYTHONPATH:
  python tools/subaru_preglobal/es_brake_timeline.py <logs dir> <route> [--before S] [--after S]
"""
import argparse
import os
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import decode_route as dr

COUNTER_CSUM = 0xFFFF | (0x7 << 48) | (0xFF << 56)


def main():
  ap = argparse.ArgumentParser()
  ap.add_argument("logs")
  ap.add_argument("route")
  ap.add_argument("--before", type=float, default=3.0)
  ap.add_argument("--after", type=float, default=4.0)
  args = ap.parse_args()

  segs = sorted(Path(args.logs).glob(args.route + "--*"), key=lambda p: int(p.name.rsplit("--", 1)[1]))
  files = [f for s in segs for f in s.glob("rlog*")]

  t0 = None
  bookmarks, starts, rows = [], [], []
  cs = {}
  pedal = pedal_on = light = car_bp = prev_bp = 0
  for f in files:
    for evt in dr.read_events(f):
      if t0 is None:
        t0 = evt.logMonoTime
      t = (evt.logMonoTime - t0) * 1e-9
      w = evt.which()
      if w in ("userBookmark", "bookmarkButton"):
        if not bookmarks or t - bookmarks[-1] > 2:
          bookmarks.append(t)
      elif w == "carState":
        c = evt.carState
        cs = {"v": c.vEgo, "a": c.aEgo, "acc": c.cruiseState.enabled}
      elif w == "can":
        for m in sorted(evt.can, key=lambda m: m.src >= 128):
          raw = int.from_bytes(bytes(m.dat), "little")
          if m.src == 0 and m.address == 0xD1:
            pedal = raw >> 16 & 0xFF
          elif m.src == 0 and m.address == 0xD3:
            pedal_on, light = raw >> 46 & 1, raw >> 21 & 1
          elif m.src == 128 and m.address == 0x160:
            car_bp = raw & 0xFFFF
            if rows and rows[-1][0] == t:  # echo of the frame just logged: same batch, same time
              rows[-1] = rows[-1][:-1] + (car_bp,)
          elif m.src == 2 and m.address == 0x160:
            bp = raw & 0xFFFF
            if bp and not prev_bp and not cs.get("acc"):
              starts.append(t)
            prev_bp = bp
            bits = [i for i in range(64) if (raw & ~COUNTER_CSUM) >> i & 1]
            rows.append((t, cs.get("v", 0.0), cs.get("a", 0.0), pedal, pedal_on, light, bp, bits, car_bp))

  print(f"route {args.route}: {len(segs)} segments")
  print("bookmarks (s):", " ".join(f"{b:.1f}" for b in bookmarks) or "none")
  print("EyeSight brake requests with cruise off (s):", " ".join(f"{b:.1f}" for b in starts) or "none")

  windows = []
  for m in sorted(bookmarks + starts):
    if windows and m - args.before <= windows[-1][1]:
      windows[-1][1] = max(windows[-1][1], m + args.after)
    else:
      windows.append([m - args.before, m + args.after])

  for lo, hi in windows:
    print(f"\n===== {lo:.1f} to {hi:.1f} s")
    print("       t  v m/s  a m/s2 | pedal on light | ES_Brake bp  bits                    | car got")
    last = None
    for t, v, a, ped, on, li, bp, bits, cbp in rows:
      if not lo <= t <= hi:
        continue
      key = (ped, on, li, bp, tuple(bits))
      if key != last:
        print(f"{t:8.2f} {v:5.2f} {a:6.2f}  |  {ped:3d}   {on}   {li}   | {bp:4d}  {str(bits):24s} | {cbp:4d}")
        last = key


if __name__ == "__main__":
  main()
