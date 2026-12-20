#!/usr/bin/env python3
"""
Fit the pre-global Subaru longitudinal tune (opendbc/car/subaru/values.py LONG_TUNE tables) from drive logs.

Reads rlogs only. For every segment it extracts a 20 Hz table (cached as .npz under the output folder, so later runs
only process new segments), then fits from three kinds of driving:

  stock     alpha long OFF, EyeSight cruise engaged, no pedals: what the camera commands and what the car does.
            -> THROTTLE_HOLD / RPM_HOLD, THROTTLE_GAIN / THROTTLE_STEP, brake counts per m/s^2
  coast     cruise off, both pedals up, throttle pedal 0: what the closed throttle does on its own.
            -> THR_DECEL (engine braking per speed)
  op        alpha long ON and longActive, no pedals: what openpilot asked for against what it got.
            -> how far the tune under test is off, and a second brake-map estimate from openpilot's own brake counts

Acceleration is grade-corrected with the calibrated pitch the controller itself uses (carControl.orientationNED[1]),
with the same sign as subaru/carcontroller.py: a_flat = aEgo + g*sin(pitch).

Usage:
  python tools/subaru_preglobal/long_fit.py ~/openpilot-logs                      # everything pulled so far
  python tools/subaru_preglobal/long_fit.py ~/openpilot-logs --route 0000001f     # one drive, e.g. on a new tune

Writes report.md and proposal.json to <logs>/long_fit (or -o). Needs pycapnp, zstandard and numpy, as decode_route.py.
"""
import argparse
import bz2
import itertools
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

REPO = Path(os.environ.get("SP_REPO", Path(__file__).resolve().parents[2]))
for _p in (REPO, REPO / "opendbc_repo"):
  if str(_p) not in sys.path:
    sys.path.insert(0, str(_p))
import zstandard as zstd
from openpilot.cereal import log as capnp_log

G = 9.81
HZ = 20
CACHE_VERSION = 2
FIELDS = ["t", "v", "a", "gas", "brake", "cruise", "standstill", "pitch", "long_active", "req",
          "cam_thr", "cam_rpm", "cam_brk", "op_thr", "op_rpm", "op_brk", "pedal", "op_long"]

# The tune being checked: _OUTBACK_25_LONG (jubilant-slips/opendbc claude/loving-turing-2pe4xt, b8d831d), which is
# the 2021 Forester's tables with its own THR_DECEL_V, THROTTLE_GAIN_V and THROTTLE_HOLD_V. Keep in step with values.py.
CURRENT = {
  "THROTTLE_HOLD_BP": [0.0, 8.0, 10.0, 12.0, 14.0, 16.0, 18.0, 20.0, 22.0, 24.0, 26.0, 28.0, 30.0, 32.0, 34.0, 36.0, 38.0],
  "THROTTLE_HOLD_V": [1818, 1876, 1958, 1980, 2030, 2030, 2110, 2180, 2245, 2245, 2310, 2374, 2492, 2608, 2751, 2812, 2825],
  "RPM_HOLD_BP": [0.0, 8.0, 10.0, 12.0, 14.0, 16.0, 18.0, 20.0, 22.0, 24.0, 26.0, 28.0, 30.0, 32.0, 34.0, 36.0, 38.0],
  "RPM_HOLD_V": [600, 1066, 1095, 1116, 1152, 1169, 1193, 1264, 1334, 1456, 1611, 1677, 1788, 1982, 2156, 2326, 2452],
  "THROTTLE_GAIN_BP": [3.0, 5.5, 8.0, 11.0, 15.5, 21.5],
  "THROTTLE_GAIN_V": [480, 615, 600, 895, 1250, 1550],
  "THR_DECEL_BP": [0.0, 1.0, 3.0, 5.0, 7.0, 9.0, 12.0, 16.0, 20.0, 24.0, 28.0],
  "THR_DECEL_V": [0.22, 0.15, -0.17, -0.21, -0.31, -0.33, -0.34, -0.35, -0.33, -0.37, -0.39],
  "BRAKE_LOOKUP_BP": [-3.5, 0.0],
  "BRAKE_LOOKUP_V": [600, 0],
}


def events(data):
  it = iter(capnp_log.Event.read_multiple_bytes(data))
  while True:
    try:
      yield next(it)
    except StopIteration:
      return
    except Exception:
      return  # truncated tail (power cut): keep what was read


def le(dat, start, n):
  return int.from_bytes(dat[start:start + n], "little")


def extract(path: Path) -> dict:
  data = path.read_bytes()
  if data[:4] == b"\x28\xb5\x2f\xfd":
    with zstd.ZstdDecompressor().stream_reader(data) as r:
      data = r.read()
  elif data[:3] == b"BZh":
    data = bz2.decompress(data)
  st = {"op_long": 0.0, "pitch": 0.0, "long_active": 0.0, "req": 0.0, "cam_thr": np.nan, "cam_rpm": np.nan,
        "cam_brk": np.nan, "op_thr": np.nan, "op_rpm": np.nan, "op_brk": np.nan, "pedal": np.nan}
  rows, n_cs, t0 = [], 0, None
  for e in events(data):
    w = e.which()
    if w == "carParams":
      st["op_long"] = float(e.carParams.openpilotLongitudinalControl)
    elif w == "carControl":
      cc = e.carControl
      if len(cc.orientationNED) == 3:
        st["pitch"] = cc.orientationNED[1]
      st["long_active"] = float(cc.longActive)
      st["req"] = cc.actuators.accel
    elif w in ("can", "sendcan"):
      for m in getattr(e, w):
        a, b, d = m.address, m.src, m.dat
        if w == "can" and b == 2:  # camera side: stock EyeSight's own commands
          if a == 0x160:
            st["cam_brk"] = le(d, 0, 2)
          elif a == 0x161:
            st["cam_thr"] = le(d, 0, 2) & 0x1FFF
          elif a == 0x162:
            st["cam_rpm"] = le(d, 2, 2)
        elif w == "can" and b == 0 and a == 0x140:
          st["pedal"] = d[0]
        elif w == "sendcan" and b == 0:  # what openpilot sent the car in the camera's place
          if a == 0x160:
            st["op_brk"] = le(d, 0, 2)
          elif a == 0x161:
            st["op_thr"] = le(d, 0, 2) & 0x1FFF
          elif a == 0x162:
            st["op_rpm"] = le(d, 2, 2)
    elif w == "carState":
      n_cs += 1
      if n_cs % (100 // HZ):
        continue
      cs = e.carState
      t0 = e.logMonoTime if t0 is None else t0
      rows.append([(e.logMonoTime - t0) * 1e-9, cs.vEgo, cs.aEgo, cs.gasPressed, cs.brakePressed, cs.cruiseState.enabled,
                   cs.standstill, st["pitch"], st["long_active"], st["req"], st["cam_thr"], st["cam_rpm"], st["cam_brk"],
                   st["op_thr"], st["op_rpm"], st["op_brk"], st["pedal"], st["op_long"]])
  arr = np.array(rows, dtype=np.float64).reshape(-1, len(FIELDS))
  return {k: arr[:, i] for i, k in enumerate(FIELDS)}


def load_segment(args):
  path, cache_dir = args
  seg = path.parent.name
  cache = cache_dir / f"{seg}.npz"
  stamp = np.array([path.stat().st_size, CACHE_VERSION])
  if cache.exists():
    z = np.load(cache)
    if "stamp" in z and np.array_equal(z["stamp"], stamp):
      return seg, {k: z[k] for k in FIELDS}
  d = extract(path)
  np.savez_compressed(cache, stamp=stamp, **d)
  return seg, d


def shift(x, n):
  """x[t + n] aligned to t (NaN past the end)."""
  out = np.full_like(x, np.nan)
  if n < len(x):
    out[:len(x) - n] = x[n:]
  return out


def held(mask, n):
  """True where mask has been true for at least the last n samples."""
  run = np.zeros(len(mask), dtype=int)
  c = 0
  for i, m in enumerate(mask):
    c = c + 1 if m else 0
    run[i] = c
  return run >= n


def build(segs: dict) -> dict:
  """Concatenate segments with derived columns. Shifts are done per segment so nothing crosses a boundary."""
  cols = {}
  for seg, d in sorted(segs.items()):
    if len(d["t"]) < HZ * 3:
      continue
    d = dict(d)
    d["a_flat"] = d["a"] + G * np.sin(d["pitch"])
    for lag in (0.3, 0.6):
      d[f"af{lag}"] = shift(d["a_flat"], int(round(lag * HZ)))
      d[f"a{lag}"] = shift(d["a"], int(round(lag * HZ)))
    for lag_ms in range(0, 1050, 100):
      d[f"lag{lag_ms}"] = shift(d["a_flat"], int(round(lag_ms / 1000 * HZ)))
    no_pedal = (d["gas"] == 0) & (d["brake"] == 0)
    d["stock"] = (d["op_long"] == 0) & (d["cruise"] == 1) & no_pedal & (d["v"] > 0.5) & ~np.isnan(d["cam_thr"])
    coast = (d["cruise"] == 0) & (d["long_active"] == 0) & no_pedal & (d["pedal"] == 0) & (d["v"] > 0.3) & \
            ~(d["cam_brk"] > 0)
    d["coast"] = held(coast, int(1.5 * HZ))  # let the throttle close and the CVT settle first
    d["op"] = (d["op_long"] == 1) & (d["long_active"] == 1) & no_pedal
    d["route"] = np.array([seg.rsplit("--", 1)[0]] * len(d["t"]))
    for k, v in d.items():
      cols.setdefault(k, []).append(v)
  return {k: np.concatenate(v) for k, v in cols.items()}


def binned(x, y, edges, min_n, stat=np.median):
  out = []
  for lo, hi in itertools.pairwise(edges):
    m = (x >= lo) & (x < hi) & ~np.isnan(y)
    n = int(m.sum())
    out.append((lo, hi, n, float(stat(y[m])) if n >= min_n else None))
  return out


def mids(bp):
  bp = list(bp)
  return [-1e9] + [(a + b) / 2 for a, b in itertools.pairwise(bp)] + [1e9]


def fmt(x, nd=2):
  return "-" if x is None else f"{x:.{nd}f}"


def analyse(D: dict, min_n: int) -> tuple[str, dict]:
  L, P = [], {}

  def mins(m):
    return m.sum() / HZ / 60

  L += ["# Pre-global Outback longitudinal fit", ""]
  L += [f"Samples: {len(D['t']) / HZ / 60:.1f} min total. Stock cruise, no pedals: {mins(D['stock']):.1f} min. " +
        f"Coasting (cruise off, pedals up): {mins(D['coast']):.1f} min. openpilot in control, no pedals: {mins(D['op']):.1f} min.", ""]
  L += ["| route | min | stock cruise | coast | openpilot long |", "|---|---|---|---|---|"]
  for r in sorted(set(D["route"])):
    m = D["route"] == r
    L.append(f"| {r} | {mins(m):.1f} | {mins(m & D['stock']):.1f} | {mins(m & D['coast']):.1f} | {mins(m & D['op']):.1f} |")
  L.append("")

  # ---- coastdown: THR_DECEL ----
  bp = CURRENT["THR_DECEL_BP"]
  m = D["coast"]
  rows = binned(D["v"][m], D["a_flat"][m], mids(bp), min_n)
  m2 = D["stock"] & (D["cam_thr"] <= 810) & (D["cam_brk"] == 0)
  rows2 = binned(D["v"][m2], D["af0.3"][m2], mids(bp), min_n)
  L += ["## Engine braking (THR_DECEL)", "",
        "Grade-corrected deceleration with the throttle closed and no brake, per speed bin. " +
        "`coast` is your own driving with both feet off; `stock closed` is EyeSight cruise with its throttle at 808 and no brake.", "",
        "| m/s | current | coast n | coast | stock closed n | stock closed |", "|---|---|---|---|---|---|"]
  fit = []
  for b, cur, (_, _, n, med), (_, _, n2, med2) in zip(bp, CURRENT["THR_DECEL_V"], rows, rows2, strict=True):
    L.append(f"| {b:g} | {cur:.2f} | {n} | {fmt(med)} | {n2} | {fmt(med2)} |")
    fit.append(round(med, 2) if med is not None else cur)
  P["THR_DECEL_BP"], P["THR_DECEL_V"] = bp, fit
  L.append("")

  def coast_v(v):  # engine braking as measured here
    return np.interp(v, P["THR_DECEL_BP"], P["THR_DECEL_V"])

  def coast_cur(v):  # engine braking the tune under test credits
    return np.interp(v, CURRENT["THR_DECEL_BP"], CURRENT["THR_DECEL_V"])

  # ---- hold pair ----
  edges = np.arange(0.0, 41.0, 2.0)
  grade = G * np.sin(D["pitch"])
  m = D["stock"] & (D["cam_brk"] == 0) & (np.abs(D["a"]) < 0.1) & (np.abs(D["a0.3"]) < 0.1)
  L += ["## Hold (THROTTLE_HOLD, RPM_HOLD)", "",
        "EyeSight's throttle and RPM while the car holds speed (|aEgo| < 0.1 now and 0.3 s later), fitted against " +
        "g*sin(pitch) per 2 m/s bin: the intercept is the hold on the flat, the slope what a grade costs.", "",
        "| m/s | n | throttle | current | counts per m/s^2 of grade | RPM | current |", "|---|---|---|---|---|---|---|"]
  hbp, hthr, hrpm = [], [], []
  for lo, hi in itertools.pairwise(edges):
    s_ = m & (D["v"] >= lo) & (D["v"] < hi)
    c = (lo + hi) / 2
    ct = np.interp(c, CURRENT["THROTTLE_HOLD_BP"], CURRENT["THROTTLE_HOLD_V"])
    cr = np.interp(c, CURRENT["RPM_HOLD_BP"], CURRENT["RPM_HOLD_V"])
    n = int(s_.sum())
    if n < min_n or np.ptp(grade[s_]) < 0.2:
      L.append(f"| {lo:g}-{hi:g} | {n} | - | {ct:.0f} | - | - | {cr:.0f} |")
      continue
    A = np.c_[np.ones(n), grade[s_]]
    (t0, tk), *_ = np.linalg.lstsq(A, D["cam_thr"][s_], rcond=None)
    (r0, _), *_ = np.linalg.lstsq(A, D["cam_rpm"][s_], rcond=None)
    L.append(f"| {lo:g}-{hi:g} | {n} | {t0:.0f} | {ct:.0f} | {tk:.0f} | {r0:.0f} | {cr:.0f} |")
    hbp.append(c)
    hthr.append(round(t0))
    hrpm.append(round(r0))
  P["hold_measured"] = {"BP": hbp, "THROTTLE": hthr, "RPM": hrpm}
  L.append("")

  def hold_thr(v):
    if len(hbp) > 1:
      return np.interp(v, hbp, hthr)
    return np.interp(v, CURRENT["THROTTLE_HOLD_BP"], CURRENT["THROTTLE_HOLD_V"])

  # ---- throttle gain ----
  gbp = CURRENT["THROTTLE_GAIN_BP"]
  m = D["stock"] & (D["cam_brk"] == 0) & (D["cam_thr"] > 810) & (D["af0.3"] > 0.05) & ~np.isnan(D["af0.3"])
  L += ["## Throttle gain (THROTTLE_GAIN, THROTTLE_STEP)", "",
        "While EyeSight accelerates: its throttle above hold fitted as step + gain * (grade-corrected accel 0.3 s later), " +
        "per speed band, once against this car's measured hold and once against the tune's.", "",
        "| m/s | n | gain (own hold) | step | gain (tune hold) | step | current gain |", "|---|---|---|---|---|---|---|"]
  edges_g = mids(gbp)
  P["gain_measured"] = {}
  for b_, cur, lo, hi in zip(gbp, CURRENT["THROTTLE_GAIN_V"], edges_g[:-1], edges_g[1:], strict=True):
    s_ = m & (D["v"] >= max(lo, 1.0)) & (D["v"] < min(hi, 40.0))
    n = int(s_.sum())
    if n < min_n * 2:
      L.append(f"| {b_:g} | {n} | - | - | - | - | {cur} |")
      continue
    A = np.c_[np.ones(n), D["af0.3"][s_]]
    fits = []
    for hold in (hold_thr(D["v"][s_]), np.interp(D["v"][s_], CURRENT["THROTTLE_HOLD_BP"], CURRENT["THROTTLE_HOLD_V"])):
      (st, g), *_ = np.linalg.lstsq(A, D["cam_thr"][s_] - hold, rcond=None)
      fits += [g, st]
    P["gain_measured"][b_] = round(fits[0])
    L.append(f"| {b_:g} | {n} | {fits[0]:.0f} | {fits[1]:.0f} | {fits[2]:.0f} | {fits[3]:.0f} | {cur} |")
  L.append("")

  # ---- brake map ----
  L += ["## Brake (BRAKE_LOOKUP)", "",
        "Brake counts against the deceleration the brake itself made: grade-corrected accel after the lag, minus the " +
        "engine braking measured above. The current map is 600 counts at -3.5 m/s^2, 171 counts per m/s^2.", ""]
  for name, sel, cnt, lag in (("stock EyeSight", D["stock"] & (D["cam_thr"] <= 810), D["cam_brk"], "af0.3"),
                              ("openpilot", D["op"], D["op_brk"], "af0.6")):
    m = sel & (cnt > 30) & (D["v"] > 1.5)
    a_brk = D[lag] - coast_v(D["v"])
    ok = m & (a_brk < -0.2) & ~np.isnan(a_brk)
    L.append(f"**{name}** ({int(ok.sum())} samples, {lag[2:]} s lag)")
    L.append("")
    if ok.sum() >= min_n:
      k = float(np.median(cnt[ok] / -a_brk[ok]))
      ls = float(np.sum(cnt[ok] * -a_brk[ok]) / np.sum(a_brk[ok] ** 2))
      P[f"brake_counts_per_mps2_{name.split()[0]}"] = round(k)
      L.append(f"Counts per m/s^2: median ratio {k:.0f}, least squares {ls:.0f}.")
      L.append("")
      L += ["| counts | n | brake decel | counts/(m/s^2) |", "|---|---|---|---|"]
      for lo, hi, n, med in binned(cnt[ok], a_brk[ok], [30, 100, 200, 300, 450, 700], max(5, min_n // 4)):
        L.append(f"| {lo}-{hi} | {n} | {fmt(med)} | {fmt(None if med is None else (lo + hi) / 2 / -med, 0)} |")
    L.append("")
  L += ["Lag scan (stock brake): correlation of counts with grade-corrected decel at each lag.", ""]
  m = D["stock"] & (D["cam_thr"] <= 810) & (D["cam_brk"] > 30)
  scan = []
  for lag_ms in range(0, 1050, 100):
    y = D[f"lag{lag_ms}"]
    ok = m & ~np.isnan(y)
    if ok.sum() > 20:
      scan.append((lag_ms, float(np.corrcoef(D["cam_brk"][ok], -y[ok])[0, 1])))
  L.append(", ".join(f"{a} ms r={r:.2f}" for a, r in scan))
  L.append("")

  # ---- openpilot tracking ----
  L += ["## openpilot in control: requested vs delivered", "",
        "Requested accel (carControl.actuators.accel) against aEgo 0.6 s later, both without grade correction, as the " +
        "planner sees it. `credited` is the engine braking the tune under test assumes at that speed; `measured` is " +
        "the engine braking fitted above. Drives made on an older tune credited that tune's numbers, not these.", ""]
  m = D["op"] & (D["v"] > 0.3)
  L += ["| requested | speed | n | delivered | shortfall | credited | measured |", "|---|---|---|---|---|---|---|"]
  for rlo, rhi in ((-3.5, -2.0), (-2.0, -1.0), (-1.0, -0.5), (-0.5, -0.15), (-0.15, 0.15), (0.15, 0.6), (0.6, 2.0)):
    for vlo, vhi in ((0.3, 3.0), (3.0, 10.0), (10.0, 40.0)):
      s = m & (D["req"] >= rlo) & (D["req"] < rhi) & (D["v"] >= vlo) & (D["v"] < vhi) & ~np.isnan(D["a0.6"])
      n = int(s.sum())
      if n < max(10, min_n // 4):
        continue
      req, got = float(np.mean(D["req"][s])), float(np.mean(D["a0.6"][s]))
      L.append(f"| {rlo:g} to {rhi:g} | {vlo:g}-{vhi:g} | {n} | {got:.2f} (asked {req:.2f}) | {got - req:+.2f} | " +
               f"{float(np.mean(coast_cur(D['v'][s]))):.2f} | {float(np.mean(coast_v(D['v'][s]))):.2f} |")
  L.append("")
  return "\n".join(L), P


def main():
  ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
  ap.add_argument("logs", type=Path, help="folder the pull script fills, one sub-folder per segment")
  ap.add_argument("-o", "--out", type=Path, default=None)
  ap.add_argument("--route", action="append", default=[], help="only routes starting with this (repeatable)")
  ap.add_argument("-j", type=int, default=os.cpu_count())
  ap.add_argument("--min-n", type=int, default=40, help="samples needed before a bin is reported (20 Hz)")
  args = ap.parse_args()
  out = args.out or args.logs / "long_fit"
  cache = out / "cache"
  cache.mkdir(parents=True, exist_ok=True)
  files = []
  for seg in sorted(p for p in args.logs.iterdir() if p.is_dir() and "--" in p.name):
    if args.route and not any(seg.name.startswith(r) for r in args.route):
      continue
    rl = next((seg / f for f in ("rlog.zst", "rlog.bz2", "rlog") if (seg / f).exists()), None)
    if rl:
      files.append((rl, cache))
  with ProcessPoolExecutor(args.j) as ex:
    segs = dict(ex.map(load_segment, files))
  report, proposal = analyse(build(segs), args.min_n)
  (out / "report.md").write_text(report)
  (out / "proposal.json").write_text(json.dumps(proposal, indent=1))
  print(report)


if __name__ == "__main__":
  main()
