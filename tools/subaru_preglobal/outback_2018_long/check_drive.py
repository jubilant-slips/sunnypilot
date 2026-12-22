#!/usr/bin/env python3
"""
Checks drives of a pre-global Subaru for EyeSight faults, and for collision warnings the car stopped acknowledging.

While EyeSight warns (ES_Brake bits 16 and 27), the car sets Brake_Type bit 20. On stock it stays set for the whole
warning. EyeSight faulted about 0.5 s after it cleared early, so any early gap is a failure, with or without a fault.

Usage, from a sunnypilot checkout: python check_drive.py <logs dir> [--from 0000004a]
<logs dir> holds one folder per segment, like "00000042--0a1b2c3d4e--3", each with an rlog. It only reads files.
"""
import argparse
import bz2
import multiprocessing
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path[:0] = [str(Path.cwd()), str(Path.cwd() / "opendbc_repo")]

import zstandard as zstd

from openpilot.cereal import log as capnp_log

CAR, CAMERA, FORWARDED = 0, 2, 128  # bus numbers in the log. Camera messages safety lets through are on FORWARDED
ES_BRAKE, BRAKE_TYPE = 0x160, 0xD3
WARNING_BITS = 1 << 16 | 1 << 27
MAX_FIRST_ACK = 0.15  # s, up to 0.07 in the logs so far
MAX_GAP = 0.03        # s, more than one Brake_Type message
SEGMENT = re.compile(r"^(?P<route>[0-9a-f]{8}--[0-9a-f]+)--(?P<seg>\d+)$")


def read(path: Path):
  data = path.read_bytes()
  if data[:4] == b"\x28\xb5\x2f\xfd":
    with zstd.ZstdDecompressor().stream_reader(data) as r:
      data = r.read()
  elif data[:3] == b"BZh":
    data = bz2.decompress(data)
  try:
    yield from capnp_log.Event.read_multiple_bytes(data)
  except Exception as e:  # cut short when the device lost power
    if "prematurely" not in str(e):
      raise


class Warning_:
  def __init__(self, t, v):
    self.start, self.v = t, v
    self.first_ack = None
    self.gap_start = None
    self.gaps = []
    self.end = self.peak = 0
    self.openpilot_braking = self.fault = self.cut_off = False

  def ack(self, t, on):
    if on and self.first_ack is None:
      self.first_ack = t - self.start
    elif on and self.gap_start is not None:
      self.gaps.append(t - self.gap_start)
      self.gap_start = None
    elif not on and self.first_ack is not None and self.gap_start is None:
      self.gap_start = t

  def finish(self, t, fault):
    if self.gap_start is not None:
      self.gaps.append(t - self.gap_start)
    self.end, self.fault = t, fault

  @property
  def ok(self):
    acked = self.first_ack is not None and self.first_ack <= MAX_FIRST_ACK
    return acked and not self.fault and max(self.gaps, default=0) <= MAX_GAP


def check(args):
  route, paths = args
  long = long_active = False
  fault = None
  commit = ""
  t0 = t_state = None
  moving = engaged = v = 0.
  openpilot_brake = 0
  warning, warnings, faults = None, [], []
  for path in paths:
    for e in read(path):
      which, t = e.which(), e.logMonoTime * 1e-9
      t0 = t if t0 is None else t0
      if which == "initData":
        commit = e.initData.gitCommit[:8]
      elif which == "carParams":
        long = e.carParams.openpilotLongitudinalControl
      elif which == "carControl":
        long_active = e.carControl.longActive
      elif which == "carState":
        v = e.carState.vEgo
        if t_state is not None and t - t_state < 0.1 and v > 0.3:
          moving += t - t_state
          engaged += (t - t_state) if long and long_active else 0.
        t_state = t
      elif which == "sendcan":
        for c in e.sendcan:
          if c.address == ES_BRAKE and c.src == CAR:
            openpilot_brake = int.from_bytes(bytes(c.dat)[:2], "little")
      elif which == "can":
        for c in e.can:
          if c.address == BRAKE_TYPE and c.src == CAR and warning is not None:
            warning.ack(t, bool(bytes(c.dat)[2] >> 4 & 1))
          elif c.address == ES_BRAKE and c.src == CAMERA:
            dat = int.from_bytes(bytes(c.dat), "little")
            warns, new_fault = bool(dat & WARNING_BITS), bool(dat >> 21 & 1)
            if new_fault and not fault:
              faults.append((t - t0, v, fault is None))
            if warns and warning is None:
              warning = Warning_(t, v)
            elif not warns and warning is not None:
              warning.finish(t, new_fault and not fault)
              warnings.append(warning)
              warning = None
            if warning is not None:
              warning.peak = max(warning.peak, dat & 0xFFFF)
              warning.openpilot_braking |= openpilot_brake > (dat & 0xFFFF)
            fault = new_fault
  if warning is not None:
    warning.finish(t, False)
    warning.cut_off = True
    warnings.append(warning)

  lines = []
  for w in warnings:
    first = "never" if w.first_ack is None else f"{w.first_ack:.2f} s"
    notes = [n for n, on in (("FAULT", w.fault), ("openpilot braking harder", w.openpilot_braking), ("log ends during it", w.cut_off)) if on]
    lines.append(f"  {'ok  ' if w.ok else 'FAIL'} warning at {w.start - t0:.1f} s, {w.v * 2.237:.0f} mph, {w.end - w.start:.2f} s long, peak brake {w.peak}: "
                 + f"acknowledged after {first}, longest gap {max(w.gaps, default=0):.2f} s" + (f" ({', '.join(notes)})" if notes else ""))
  for ft, fv, at_start in faults:
    lines.append("  FAIL EyeSight was already faulted when the log starts" if at_start else f"  FAIL EyeSight fault at {ft:.1f} s, {fv * 2.237:.0f} mph")
  return route, commit, long, moving, engaged, len(warnings), sum(not w.ok for w in warnings), len(faults), lines


def main():
  ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
  ap.add_argument("logs", type=Path)
  ap.add_argument("--from", dest="first", default="", help="skip routes before this one, like 0000004a")
  args = ap.parse_args()

  routes = defaultdict(list)
  for d in args.logs.iterdir():
    m = SEGMENT.match(d.name)
    rlog = next((f for f in (d / "rlog.zst", d / "rlog.bz2", d / "rlog") if f.is_file()), None)
    if m and rlog and m["route"] >= args.first:
      routes[m["route"]].append((int(m["seg"]), rlog))
  if not routes:
    sys.exit("No logs found")

  totals = defaultdict(lambda: [0.] * 6)
  with multiprocessing.get_context("fork").Pool() as pool:
    jobs = [(r, [p for _, p in sorted(s)]) for r, s in sorted(routes.items())]
    for route, commit, long, *stats, lines in pool.imap(check, jobs, chunksize=1):
      total = totals[(long, commit)]
      totals[(long, commit)] = [a + b for a, b in zip(total, [*stats, 1], strict=True)]
      if lines:
        print(f"{route}, build {commit}, long {'on' if long else 'off'}")
        print("\n".join(lines))

  print("\nlong | build    | routes | moving h | engaged h | warnings | failed | faults")
  for (long, commit), (moving, engaged, n, failed, faults, count) in sorted(totals.items()):
    print(f"{'on ' if long else 'off'}  | {commit:8} | {count:6.0f} | {moving / 3600:8.2f} | {engaged / 3600:9.2f} | {n:8.0f} | {failed:6.0f} | {faults:6.0f}")


if __name__ == "__main__":
  main()
