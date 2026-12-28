#!/usr/bin/env python3
"""Summarizes a torque sweep: python report.py <rlog or folder of segments>..."""
import argparse
import csv
import re
import sys
from collections import defaultdict
from dataclasses import asdict, dataclass
from pathlib import Path

import numpy as np

from openpilot.tools.torque_sweep.sweep import End, LEVELS, MIN_RACK_SHARE, OVERRIDE_RELEASE, PRESSED_TIME, RAMP_RATE, SPEEDS, STEER_MAX

GRAVITY = 9.81
WINDOW = 0.75  # s, the end of the hold, once the car has settled
TITLE = re.compile(r'(LEFT|RIGHT) (\d+) at (\d+) mph')


@dataclass
class Run:
  speed: int  # mph
  side: str
  level: int
  override: bool
  end: str
  sent: float  # torque units, highest that reached the car
  rack: float  # torque units, median over the window
  rack_fade: float  # %, how much the rack's output fell over the hold
  lat_accel: float  # m/s^2, median over the window, from the yaw rate and with the road's roll taken out
  lat_accel_max: float  # m/s^2
  jerk_max: float  # m/s^3 over 0.5 s
  angle_max: float  # deg
  driver_torque: float  # highest
  release_time: float  # s from the driver's push until openpilot gave up half its torque, inf if it didn't, nan without a push


def smooth_diff(t, x, dt=0.5):
  if len(t) < 2 or t[-1] - t[0] < dt:
    return np.zeros(1)
  start = t[t <= t[-1] - dt]
  return (np.interp(start + dt, t, x) - np.interp(start, t, x)) / dt


def push_start(t, pushing):
  """When the driver first pushed for PRESSED_TIME without a break. The sensor also jumps for a frame or two on its own"""
  start = None
  for now, push in zip(t, pushing, strict=True):
    if not push:
      start = None
      continue
    start = now if start is None else start
    if now - start >= PRESSED_TIME:
      return start
  return None


def analyze(title: str, end: str, d: dict[str, np.ndarray]) -> Run:
  match = TITLE.search(title)
  assert match is not None
  side, level, speed = match[1], int(match[2]), int(match[3])
  sign = 1 if side == 'LEFT' else -1
  t = d['t']
  sent, rack = d['sent'] * sign, np.abs(d['rack'])
  # curvature and yaw rate are positive to the right
  lat = -sign * (d['yaw_rate'] * d['v'] - d['roll'] * GRAVITY)
  window = t > t[-1] - WINDOW
  hold = t > level / RAMP_RATE
  first = hold & (t < level / RAMP_RATE + 0.4)

  if not d['override'][0] and np.median(rack[window]) < MIN_RACK_SHARE * level:
    end = str(End.NO_RESPONSE)  # older sweeps didn't notice

  release = float('nan')
  start = push_start(t, hold & (d['driver'] * sign < -75))
  if d['override'][0] and start is not None:
    low = np.flatnonzero((t >= start) & (sent < OVERRIDE_RELEASE * level))
    release = t[low[0]] - start if len(low) else float('inf')

  return Run(
    speed=speed, side=side, level=level, override=bool(d['override'][0]), end=end,
    sent=float(sent.max()),
    rack=float(np.median(rack[window])),
    rack_fade=float(100 * (1 - np.median(rack[window]) / np.median(rack[first]))) if first.any() else float('nan'),
    lat_accel=float(np.median(lat[window])),
    lat_accel_max=float(lat.max()),
    jerk_max=float(smooth_diff(t, lat).max()),
    angle_max=float(np.abs(d['angle']).max()),
    driver_torque=float(np.abs(d['driver']).max()),
    release_time=float(release),
  )


def read_runs(msgs) -> list[Run]:
  """Each run is from the first active alert to the message that follows it"""
  runs: list[Run] = []
  rows: list[tuple] = []
  title, override, active = '', False, False
  sent = rack = driver = angle = v = 0.
  for msg in msgs:
    which = msg.which()
    if which == 'carOutput':
      sent = msg.carOutput.actuatorsOutput.torqueOutputCan
    elif which == 'carState':
      cs = msg.carState
      rack, driver, angle, v = cs.steeringTorqueEps, cs.steeringTorque, cs.steeringAngleDeg, cs.vEgo
    elif which == 'carControl' and active:
      cc = msg.carControl
      if len(cc.angularVelocity) == 3 and len(cc.orientationNED) == 3:
        rows.append((msg.logMonoTime * 1e-9, sent, rack, driver, angle, v, cc.angularVelocity[2], cc.orientationNED[0], override))
    elif which == 'alertDebug':
      text1, text2 = msg.alertDebug.alertText1, msg.alertDebug.alertText2
      if text1.startswith('Active') and TITLE.search(text2):
        if not active:
          rows = []
        active, title, override = True, text2, 'PUSH' in text1 or 'yourself' in text1
      elif active:
        active = False
        if len(rows) > 10:
          data = np.array(rows, dtype=float)
          names = ('t', 'sent', 'rack', 'driver', 'angle', 'v', 'yaw_rate', 'roll', 'override')
          d = {name: data[:, i] for i, name in enumerate(names)}
          d['t'] = d['t'] - d['t'][0]
          runs.append(analyze(title, text1.removeprefix('Ended: ').removeprefix('Sweep stopped: '), d))
  return runs


def torque_for(runs: list[Run], speed: int, target: float) -> float | None:
  """Torque that corners at target m/s^2, from a line through every finished hold at this speed. None if out of range"""
  holds = [r for r in runs if r.speed == speed and not r.override and r.end == 'Complete']
  if len({r.level for r in holds}) < 3:
    return None
  slope, offset = np.polyfit([r.level for r in holds], [r.lat_accel for r in holds], 1)
  if slope <= 0:
    return None
  return float((target - offset) / slope)


def print_report(runs: list[Run], target: float) -> None:
  print(f'{len(runs)} runs\n')
  print('| mph | torque | rack L / R | rack fade | cornering L / R (m/s^2) | max jerk (m/s^3) | max angle |')
  print('|---|---|---|---|---|---|---|')
  by_step = defaultdict(list)
  for r in runs:
    if not r.override and r.end == 'Complete':
      by_step[r.speed, r.level].append(r)
  for (speed, level), rs in sorted(by_step.items()):
    def sides(name, fmt, rs=rs):
      return ' / '.join(format(np.mean(x), fmt) if (x := [getattr(r, name) for r in rs if r.side == s]) else '-' for s in ('LEFT', 'RIGHT'))
    print(f"| {speed} | {level} | {sides('rack', '.0f')} | {max(r.rack_fade for r in rs):.0f}% | {sides('lat_accel', '.2f')} " +
          f"| {max(r.jerk_max for r in rs):.1f} | {max(r.angle_max for r in rs):.0f} |")

  print(f'\nTorque that corners at {target} m/s^2:')
  for speed in sorted({*SPEEDS, *(r.speed for r in runs)}):
    torque = torque_for(runs, speed, target)
    note = '' if torque is None or torque <= max(LEVELS) else '  (more than the sweep tried, so only a guess)'
    print(f"  {speed} mph: {'not enough finished runs' if torque is None else f'{torque:.0f}  ({torque / STEER_MAX:.2f}x today)' + note}")

  print('\nDriver override:')
  for r in runs:
    if r.override:
      release = f', openpilot gave up half its torque in {r.release_time:.2f} s' if np.isfinite(r.release_time) else ', openpilot did NOT give way'
      print(f'  {r.side} {r.level}: {r.end}, highest driver torque {r.driver_torque:.0f}{'' if np.isnan(r.release_time) else release}')

  print('\nOther runs that did not finish:')
  for r in runs:
    if r.end != 'Complete' and not r.override:
      print(f'  {r.speed} mph {r.side} {r.level}: {r.end}, highest cornering {r.lat_accel_max:.2f} m/s^2')


def main():
  from openpilot.tools.lib.logreader import LogReader

  parser = argparse.ArgumentParser(description=__doc__)
  parser.add_argument('paths', nargs='+', type=Path)
  parser.add_argument('--target', type=float, default=2.0, help='cornering to find the torque for, in m/s^2')
  parser.add_argument('--csv', type=Path, help='also save every run here')
  args = parser.parse_args()

  # segments sort by their number, not as text
  logs = [log for path in args.paths for log in (path.glob('**/rlog*') if path.is_dir() else [path])]
  logs.sort(key=lambda p: [int(x) if x.isdigit() else x for x in re.split(r'(\d+)', str(p))])
  runs = read_runs(msg for log in logs for msg in LogReader(str(log)))
  if not runs:
    sys.exit('No torque sweep in these logs')

  print_report(runs, args.target)
  if args.csv:
    with open(args.csv, 'w') as f:
      writer = csv.DictWriter(f, fieldnames=list(asdict(runs[0])))
      writer.writeheader()
      writer.writerows(asdict(r) for r in runs)


if __name__ == '__main__':
  main()
