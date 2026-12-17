#!/usr/bin/env python3
"""
Passive decoder for pre-global Subaru (2015-2019 Outback/Legacy, 2017-18 Forester) drive logs.

Reads rlog files that a comma device recorded while running sunnypilot or openpilot and writes,
per route:
  summary.md            fingerprint, firmware, CAN census, EyeSight message checks, findings
  timeseries.csv        20 Hz: speed, accel, pedals, cruise state, EyeSight longitudinal fields
  can_census.csv        every (bus, address) seen, its rate, and its DBC name if any
  es_events.csv         moments worth a human look: possible AEB/FCW, undocumented bit flips, bookmarks
  passthrough.csv       every stretch where the car's ES_Brake carried less than the camera's (see below)
  bookmark_bits.csv     bits on any message that change near a bookmark and stay quiet otherwise (button finder)

Pass-through audit: the camera's ES_Brake (bus 2) is what EyeSight asks for; the ES_Brake logged as src 128 is
what went out on the car side, whether the panda forwarded the camera's frame (stock) or openpilot sent its own
(openpilot longitudinal). On a stock drive the two should always match, which checks the audit itself. On a
longitudinal build, any stretch where the car got less brake, or lost the warning bits, is EyeSight's safety
output not reaching the car.

It never sends anything to the car. It only reads files.

Usage:
  python tools/subaru_preglobal/decode_route.py <logs dir or rlog files...> [-o OUT_DIR]

<logs dir> can be the folder the pull script fills (one sub-folder per segment, like
"00000042--0a1b2c3d4e--3"), a single segment folder, or rlog files directly.
"""
import argparse
import bz2
import csv
import math
import re
import sys
from collections import Counter, defaultdict, deque
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
for p in (REPO, REPO / "opendbc_repo"):
  if str(p) not in sys.path:
    sys.path.insert(0, str(p))

try:
  import zstandard as zstd
  from openpilot.cereal import log as capnp_log
  from opendbc.can.dbc import DBC
except ImportError as e:
  sys.exit(f"Import failed ({e}).\nRun from a sunnypilot checkout with submodules " +
           "(git submodule update --init opendbc_repo) and install: pip install pycapnp zstandard numpy")

# EyeSight (camera) messages on the pre-global platform. Bus 2 = camera side of the harness (stock values),
# bus 0 = car side (what the car actually receives; openpilot replaces 0x161 and 0x164 there).
ES_MSGS = {
  0x160: ("ES_Brake", 7),
  0x161: ("ES_Distance", 7),
  0x162: ("ES_Status", 4),
  0x164: ("ES_LKAS", 7),
  0x166: ("ES_DashStatus", None),
  0x167: ("ES_LDW", None),
}
CAM_BUS, MAIN_BUS = 2, 0
# Frames transmitted on bus 0 (forwarded from the camera, or sent by openpilot) are logged with src 128.
MAIN_TX_SRC = 128
# ES_Brake bits set by EyeSight during forward-collision warnings (route 00000005--58eec1d3e3). Not in the DBC.
ES_BRAKE_WARNING_BITS = (16, 27)
# The camera frames openpilot longitudinal replaces on the car side. Every bit is compared, not just the ones
# openpilot means to change, so a safety bit no one has decoded yet still shows up if it is dropped.
REPLACED_ES = (0x160, 0x161, 0x162)
# (start bit, size) of each one's 3-bit COUNTER. A car-side frame is paired with the camera frame carrying the same
# counter: the panda's echo of a forwarded frame is often logged after the camera's next frame has arrived, and
# openpilot's own frames copy the counter of the camera frame they were built from.
ES_COUNTER = {0x160: (48, 3), 0x161: (44, 3), 0x162: (48, 3)}
# Button finder: bits that change within this many seconds of a bookmark, and seldom elsewhere, are listed.
BOOKMARK_WINDOW_S = 60.0
# A button or a setting changes on a tiny share of its message's frames (a press is a few frames out of thousands).
# Bits changing on more than this share of their message's frames near a bookmark are counters or live values.
BUTTON_MAX_CHANGE_SHARE = 0.02
# A bit that changes more often than this over the drive is a counter, checksum or live value, not a button.
BIT_TIMES_CAP = 2000
# A camera frame older than this is not compared: the camera side stopped logging or the relay was open.
PASSTHROUGH_MAX_AGE = 0.15
# One ES_Brake cycle at 20 Hz is 50 ms. A design that copies the camera's latest frame can trail it by one
# cycle at the start of an event, so shorter stretches are counted apart from real suppression.
PASSTHROUGH_LAG_S = 0.1
# Bits found on route 00000005--58eec1d3e3 (2019 Outback, 2026-12-16). Each rise and fall becomes an event.
WATCHED_BITS = {
  (CAM_BUS, 0x160, 16): "es_warning_b16",    # ES_Brake: set during 3 forward-collision warnings, no brake pressure
  (CAM_BUS, 0x160, 27): "es_warning_b27",    # ES_Brake: set together with bit 16
  (CAM_BUS, 0x167, 51): "ldw_b51",           # ES_LDW "Left_Depart_Front" in the DBC; rose ~0.4 s before bits 16/27
  (MAIN_BUS, 0xD3, 20): "brake_type_b20",    # Brake_Type (car side): rose within 20 ms of bits 16/27, before the driver braked
  (CAM_BUS, 0x161, 22): "es_standstill",     # ES_Distance.Standstill: EyeSight hold, ~1 s after stopping
  (CAM_BUS, 0x161, 41): "es_standstill_2",   # ES_Distance.Standstill_2: hold with steady Brake_Pressure (~292)
}
# Undocumented bits that change constantly and are not events. ES_DashStatus bit 35 sits next to
# COUNTER (37|3) and steps with it; it is probably part of a wider counter.
NOISY_BITS = {0x166: {35}}
PREGLOBAL_DBCS = {
  "SUBARU_OUTBACK_PREGLOBAL_2018": "subaru_outback_2019_generated",
  "SUBARU_OUTBACK_PREGLOBAL": "subaru_outback_2015_generated",
  "SUBARU_LEGACY_PREGLOBAL": "subaru_outback_2015_generated",
  "SUBARU_FORESTER_PREGLOBAL": "subaru_forester_2017_generated",
}
# Logs from before the 2024 platform rename carry the old fingerprint names: those in opendbc car/fingerprints.py
# MIGRATION, plus the 2020 names it does not list (seen in comma's CI routes for these cars).
LEGACY_FINGERPRINTS = {
  "SUBARU OUTBACK 2018 - 2019": "SUBARU_OUTBACK_PREGLOBAL_2018",
  "SUBARU OUTBACK 2015 - 2017": "SUBARU_OUTBACK_PREGLOBAL",
  "SUBARU OUTBACK 2015 - 2018": "SUBARU_OUTBACK_PREGLOBAL",
  "SUBARU LEGACY 2015 - 2018": "SUBARU_LEGACY_PREGLOBAL",
  "SUBARU FORESTER 2017 - 2018": "SUBARU_FORESTER_PREGLOBAL",
  "SUBARU FORESTER 2017": "SUBARU_FORESTER_PREGLOBAL",
}
# Global-platform constant, for comparison only: BRAKE_MAX 600 ~ -3.5 m/s^2 (opendbc subaru/values.py)
GLOBAL_BRAKE_SLOPE = -3.5 / 600
SEG_RE = re.compile(r"^(?P<route>.+)--(?P<seg>\d+)$")


def read_events(path: Path):
  data = path.read_bytes()
  if path.suffix == ".zst" or data[:4] == b"\x28\xb5\x2f\xfd":
    with zstd.ZstdDecompressor().stream_reader(data) as r:
      data = r.read()
  elif path.suffix == ".bz2" or data[:3] == b"BZh":
    data = bz2.decompress(data)
  try:
    yield from capnp_log.Event.read_multiple_bytes(data)
  except Exception as e:  # truncated segment (device lost power mid-write) still yields what it could
    print(f"  warning: {path} ended early: {e}", file=sys.stderr)


def find_routes(inputs: list[str]) -> dict[str, list[Path]]:
  """Group rlog files by route, ordered by segment number."""
  files: list[Path] = []
  for i in map(Path, inputs):
    if i.is_file():
      files.append(i)
    elif i.is_dir():
      files += [p for p in i.rglob("*") if p.is_file() and p.name.startswith("rlog")]
  routes: dict[str, list[tuple[int, Path]]] = defaultdict(list)
  for f in files:
    m = SEG_RE.match(f.parent.name)
    route, seg = (m["route"], int(m["seg"])) if m else (f.parent.name or f.stem, 0)
    routes[route].append((seg, f))
  return {r: [f for _, f in sorted(v)] for r, v in sorted(routes.items())}


def decode_sig(sig, dat: bytes) -> float:
  raw = sig.get_raw_value(dat)
  if sig.is_signed and raw & (1 << (sig.size - 1)):
    raw -= 1 << sig.size
  return raw * sig.factor + sig.offset


def sig_bits(sig) -> set[int]:
  """Bit positions (byte*8 + bit-in-byte) a DBC signal covers."""
  bits, i, remaining = set(), sig.msb // 8, sig.size
  while remaining > 0 and 0 <= i < 64:
    lsb = sig.lsb if sig.lsb // 8 == i else i * 8
    msb = sig.msb if sig.msb // 8 == i else (i + 1) * 8 - 1
    bits |= set(range(lsb, msb + 1))
    remaining -= msb - lsb + 1
    i = i - 1 if sig.is_little_endian else i + 1
  return bits


class RouteDecoder:
  def __init__(self, route: str):
    self.route = route
    self.dbc = None
    self.cp = None
    self.cp_sp = None
    self.t0 = None
    self.cs = {}  # latest carState fields
    self.census = defaultdict(int)  # (bus, addr) -> count
    self.t_first = defaultdict(lambda: math.inf)
    self.t_last = defaultdict(lambda: -math.inf)
    self.last_dat = {}  # (bus, addr) -> bytes
    self.bit_toggles = defaultdict(lambda: [0] * 64)  # (bus, addr) -> toggles per bit
    self.chk = defaultdict(lambda: [0, 0])  # (bus, addr) -> [ok, total]
    self.sig_stats = defaultdict(lambda: [math.inf, -math.inf, set()])  # (bus, msg, sig) -> min, max, values
    self.rows = []
    self.events = []
    self.latest_es = {}  # sig name -> value from camera bus
    self.prev_flags = {}
    self.watch_state = {}
    self.watch_since = {}
    self.last_resume_sent = -math.inf
    self.segments = 0
    self.bookmarks = []
    self.prev_any = {}  # (bus, addr) -> bytes, every message on buses 0-2
    self.bit_times = defaultdict(list)  # (bus, addr, bit) -> change times, until BIT_TIMES_CAP
    self.bit_noisy = set()
    self.bit_last_value = {}  # (bus, addr, bit) -> value after its last change
    self.msg_secs = defaultdict(Counter)  # (bus, addr) -> frames per whole second of the drive
    self.cam_recent = defaultdict(lambda: deque(maxlen=4))  # addr -> recent (t, dat), camera bus, for REPLACED_ES
    self.bit_diffs = defaultdict(lambda: [[0] * 64, [0] * 64, 0])  # addr -> [camera 1 car 0], [camera 0 car 1], frames
    self.pt_counts = defaultdict(int)
    self.pt_open = {}  # kind -> episode dict while it lasts
    self.pt_episodes = []

  def t(self, mono: int) -> float:
    if self.t0 is None:
      self.t0 = mono
    return (mono - self.t0) * 1e-9

  def event(self, t, kind, detail):
    self.events.append({"t_s": round(t, 2), "kind": kind, "detail": detail, **self.cs_snapshot()})

  def cs_snapshot(self):
    return {k: self.cs.get(k, "") for k in ("vEgo", "aEgo", "cruise_enabled", "brakePressed", "gasPressed")}

  def set_dbc(self, fingerprint: str):
    name = PREGLOBAL_DBCS.get(LEGACY_FINGERPRINTS.get(fingerprint, fingerprint))
    if name and self.dbc is None:
      self.dbc = DBC(name)
      self.uncovered = {}
      for addr in ES_MSGS:
        msg = self.dbc.addr_to_msg.get(addr)
        covered = set().union(*(sig_bits(s) for s in msg.sigs.values())) if msg else set()
        self.uncovered[addr] = set(range(64)) - covered

  def handle(self, evt):
    which = evt.which()
    t = self.t(evt.logMonoTime)
    if which == "carParams":
      self.cp = evt.carParams
      self.set_dbc(self.cp.carFingerprint)
    elif which == "carParamsSP":
      self.cp_sp = evt.carParamsSP
    elif which == "carState":
      cs = evt.carState
      self.cs.update(vEgo=round(cs.vEgo, 3), aEgo=round(cs.aEgo, 3), cruise_enabled=int(cs.cruiseState.enabled),
                     brakePressed=int(cs.brakePressed), gasPressed=int(cs.gasPressed),
                     setSpeed=round(cs.cruiseState.speed, 2))
      for flag in ("stockFcw", "stockAeb"):
        v = bool(getattr(cs, flag))
        if v and not self.prev_flags.get(flag):
          self.event(t, flag, "carState flag rose")
        self.prev_flags[flag] = v
    elif which in ("userBookmark", "bookmarkButton"):
      # a press is logged both as userBookmark and as bookmarkButton
      if not self.bookmarks or t - self.bookmarks[-1] > 2.0:
        self.bookmarks.append(t)
      self.event(t, "bookmark", "user bookmark pressed")
    elif which == "can":
      # Within one batch the panda lists its echo of a forwarded frame (src 128+) ahead of the received frame it
      # came from, both with the same time. Received frames go first so the audit can pair each echo with its source.
      for c in sorted(evt.can, key=lambda c: c.src >= 128):
        self.handle_can(t, c.src, c.address, bytes(c.dat))
    elif which == "sendcan":
      for c in evt.sendcan:
        self.handle_sendcan(t, c.src, c.address, bytes(c.dat))

  def watch(self, t, bus, addr, dat):
    for (wbus, waddr, bit), kind in WATCHED_BITS.items():
      if (wbus, waddr) != (bus, addr) or len(dat) * 8 <= bit:
        continue
      v = int.from_bytes(dat, "little") >> bit & 1
      prev = self.watch_state.get(kind)
      if prev is not None and v != prev:
        if v:
          self.watch_since[kind] = t
          self.event(t, kind + "_on", f"raw {dat.hex()}")
        else:
          self.event(t, kind + "_off", f"after {t - self.watch_since.get(kind, t):.2f} s")
      self.watch_state[kind] = v

  def handle_sendcan(self, t, bus, addr, dat):
    # sunnypilot stop-and-go resume: Throttle_Pedal != 0 in the Throttle copy sent to the camera while stopped
    # (Throttle_Pedal is also nonzero when it just passes the driver's own gas press through: skip those)
    if addr == 0x140 and bus == CAM_BUS and dat and dat[0] and abs(float(self.cs.get("vEgo") or 0)) < 0.1 \
       and not self.cs.get("gasPressed"):
      if t - self.last_resume_sent > 1.0:
        hold = self.watch_state.get("es_standstill"), self.watch_state.get("es_standstill_2")
        self.event(t, "sng_resume_sent", f"Throttle_Pedal raw {dat[0]}, EyeSight Standstill/Standstill_2 = {hold}")
      self.last_resume_sent = t

  def handle_can(self, t, bus, addr, dat):
    key = (bus, addr)
    self.census[key] += 1
    self.t_first[key] = min(self.t_first[key], t)
    self.t_last[key] = max(self.t_last[key], t)
    self.watch(t, bus, addr, dat)
    if bus < 3:
      self.track_bits(t, bus, addr, dat)
    if addr in REPLACED_ES and bus == CAM_BUS:
      self.cam_recent[addr].append((t, dat))
    elif addr in REPLACED_ES and bus == MAIN_TX_SRC:
      cam_dat = self.camera_pair(t, addr, dat)
      if cam_dat is not None:
        self.compare_bits(addr, cam_dat, dat)
      if addr == 0x160:
        self.audit_es_brake(t, cam_dat, dat)
    if addr not in ES_MSGS or bus not in (CAM_BUS, MAIN_BUS):
      return
    name, chk_byte = ES_MSGS[addr]

    prev = self.last_dat.get(key)
    if prev is not None and len(prev) == len(dat):
      diff = int.from_bytes(prev, "little") ^ int.from_bytes(dat, "little")
      if diff:
        tog = self.bit_toggles[key]
        for b in range(len(dat) * 8):
          if diff >> b & 1:
            tog[b] += 1
        # Undocumented bits changing on the camera's own ES messages: the main lead for the AEB marker
        if bus == CAM_BUS and self.dbc is not None:
          new_bits = [b for b in self.uncovered.get(addr, ()) if diff >> b & 1 and b not in NOISY_BITS.get(addr, ())]
          if new_bits:
            self.event(t, "undocumented_bits", f"{name} bits {new_bits} {prev.hex()} -> {dat.hex()}")
    self.last_dat[key] = dat

    if chk_byte is not None and len(dat) > chk_byte:
      ok = (sum(dat) - dat[chk_byte]) % 256 == dat[chk_byte]
      self.chk[key][0] += ok
      self.chk[key][1] += 1

    if self.dbc is None or addr not in self.dbc.addr_to_msg:
      return
    msg = self.dbc.addr_to_msg[addr]
    vals = {s: decode_sig(sig, dat) for s, sig in msg.sigs.items()}
    for s, v in vals.items():
      st = self.sig_stats[(bus, name, s)]
      st[0], st[1] = min(st[0], v), max(st[1], v)
      if len(st[2]) <= 64:
        st[2].add(v)

    if bus != CAM_BUS:
      return
    if name == "ES_Brake":
      prev_bp = self.latest_es.get("Brake_Pressure", 0)
      bp = vals["Brake_Pressure"]
      if bp > 0 and prev_bp == 0:
        kind = "es_brake_no_cruise" if not self.cs.get("cruise_enabled") else "es_brake_start"
        self.event(t, kind, f"Brake_Pressure {bp:.0f} raw {dat.hex()}")
      self.latest_es["Brake_Pressure"] = bp
      self.latest_es["ES_Brake_raw"] = dat.hex()
    elif name == "ES_Status":
      self.latest_es["Cruise_RPM"] = vals["Cruise_RPM"]
    elif name == "ES_Distance":
      self.latest_es.update(Cruise_Throttle=vals["Cruise_Throttle"], Close_Distance=round(vals["Close_Distance"], 2),
                            Car_Follow=vals["Car_Follow"], Cruise_Button=vals["Cruise_Button"])
      # ES_Distance arrives at ~20 Hz: use it as the sample clock
      self.rows.append({"t_s": round(t, 3), **self.cs, **{k: self.latest_es.get(k, "") for k in (
        "Cruise_Throttle", "Cruise_RPM", "Brake_Pressure", "Close_Distance", "Car_Follow", "Cruise_Button", "ES_Brake_raw")}})

  # ---------- button finder ----------

  def track_bits(self, t, bus, addr, dat):
    key = (bus, addr)
    self.msg_secs[key][int(t)] += 1
    prev = self.prev_any.get(key)
    self.prev_any[key] = dat
    if prev is None or len(prev) != len(dat):
      return
    cur = int.from_bytes(dat, "little")
    diff = int.from_bytes(prev, "little") ^ cur
    while diff:
      low = diff & -diff
      bit = low.bit_length() - 1
      diff ^= low
      k = (bus, addr, bit)
      if k in self.bit_noisy:
        continue
      times = self.bit_times[k]
      times.append(t)
      self.bit_last_value[k] = cur >> bit & 1
      if len(times) > BIT_TIMES_CAP:
        self.bit_noisy.add(k)
        del self.bit_times[k]

  def bookmark_candidates(self):
    """Bits that change near a bookmark and rarely anywhere else, most specific first."""
    if not self.bookmarks:
      return []
    def near(x):
      return any(abs(x - b) <= BOOKMARK_WINDOW_S for b in self.bookmarks)

    window_secs = {sec for b in self.bookmarks
                   for sec in range(int(b - BOOKMARK_WINDOW_S), int(b + BOOKMARK_WINDOW_S) + 1)}
    rows = []
    for (bus, addr, bit), times in self.bit_times.items():
      inside = [x for x in times if near(x)]
      outside = len(times) - len(inside)
      if len(inside) < 2 or outside > len(inside):
        continue
      frames_near = sum(n for sec, n in self.msg_secs[(bus, addr)].items() if sec in window_secs)
      if not frames_near or len(inside) / frames_near > BUTTON_MAX_CHANGE_SHARE:
        continue
      msg = self.dbc.addr_to_msg.get(addr) if self.dbc else None
      rows.append({"bus": bus, "address_hex": hex(addr), "message": msg.name if msg else "", "bit": bit,
                   "dbc_signal": self.sig_at(addr, bit) if msg else "not in DBC",
                   "changes_near_bookmark": len(inside), "changes_elsewhere": outside, "frames_near_bookmark": frames_near,
                   "change_times_s": " ".join(f"{x:.2f}" for x in inside[:40])})
    rows.sort(key=lambda r: (r["changes_elsewhere"] / r["changes_near_bookmark"], -r["changes_near_bookmark"]))
    return rows

  def bookmark_summary(self, rows) -> list[str]:
    L = ["## Bits that change near bookmarks (button finder)", ""]
    if not self.bookmarks:
      return L + ["No bookmarks in this route.", ""]
    L += [f"Bookmarks at {', '.join(f'{b:.1f}' for b in self.bookmarks)} s. Bits that changed at least twice within " +
          f"{BOOKMARK_WINDOW_S:.0f} s of one, no more often elsewhere in the drive, and on at most " +
          f"{BUTTON_MAX_CHANGE_SHARE:.0%} of their message's frames there (so counters and live values drop out). A button " +
          "shows as a bit pulsing once per press; a setting it changes shows as bits stepping on the same presses. " +
          "Full list in bookmark_bits.csv.", ""]
    if not rows:
      return L + ["None found.", ""]
    L += ["| Bus | Message | Bit | DBC signal | Changes near | Elsewhere | First change times (s) |",
          "| --- | --- | --- | --- | --- | --- | --- |"]
    for r in rows[:30]:
      name = r["message"] or r["address_hex"]
      L.append(f"| {r['bus']} | {name} | {r['bit']} | {r['dbc_signal']} | {r['changes_near_bookmark']} | " +
               f"{r['changes_elsewhere']} | {' '.join(r['change_times_s'].split()[:8])} |")
    return L + [""]

  # ---------- pass-through audit ----------

  @staticmethod
  def es_brake_fields(dat: bytes):
    raw = int.from_bytes(dat[:8].ljust(8, b"\0"), "little")
    return raw & 0xFFFF, {b: raw >> b & 1 for b in ES_BRAKE_WARNING_BITS}

  def camera_pair(self, t, addr, car_dat):
    """The camera frame a car-side frame came from: the same bytes, else the same counter, else the latest."""
    recent = [dat for ts, dat in self.cam_recent[addr] if t - ts <= PASSTHROUGH_MAX_AGE]
    if not recent:
      return None
    if car_dat in recent:
      return car_dat
    start, size = ES_COUNTER[addr]
    mask = (1 << size) - 1

    def counter(dat):
      return int.from_bytes(dat, "little") >> start & mask

    same = [dat for dat in recent if len(dat) == len(car_dat) and counter(dat) == counter(car_dat)]
    return same[-1] if same else recent[-1]

  def audit_es_brake(self, t, cam_dat, car_dat):
    """Compare the ES_Brake the car received with the camera frame it came from."""
    if cam_dat is None:
      self.pt_counts["no_camera_frame"] += 1
      return
    self.pt_counts["compared"] += 1
    if car_dat == cam_dat:
      self.pt_counts["identical"] += 1
    cam_bp, cam_bits = self.es_brake_fields(cam_dat)
    car_bp, car_bits = self.es_brake_fields(car_dat)
    found = {
      "brake_withheld": cam_bp > car_bp,
      "warning_bits_dropped": any(cam_bits[b] and not car_bits[b] for b in ES_BRAKE_WARNING_BITS),
    }
    for kind, now in found.items():
      ep = self.pt_open.get(kind)
      if now:
        self.pt_counts[kind] += 1
        if ep is None:
          ep = self.pt_open[kind] = {"kind": kind, "t_start": t, "t_end": t, "max_camera_pressure": cam_bp,
                                     "max_car_pressure": car_bp, "max_shortfall": cam_bp - car_bp,
                                     "cruise_enabled": self.cs.get("cruise_enabled", ""), "vEgo": self.cs.get("vEgo", ""),
                                     "camera_raw": cam_dat.hex(), "car_raw": car_dat.hex()}
          self.event(t, kind, f"camera {cam_dat.hex()} car {car_dat.hex()}")
        ep["t_end"] = t
        ep["max_camera_pressure"] = max(ep["max_camera_pressure"], cam_bp)
        ep["max_car_pressure"] = max(ep["max_car_pressure"], car_bp)
        ep["max_shortfall"] = max(ep["max_shortfall"], cam_bp - car_bp)
      elif ep is not None:
        self.close_episode(kind)

  def compare_bits(self, addr, cam_dat, car_dat):
    if len(cam_dat) != len(car_dat):
      return
    a, b = int.from_bytes(cam_dat, "little"), int.from_bytes(car_dat, "little")
    d = self.bit_diffs[addr]
    d[2] += 1
    for bit in range(len(car_dat) * 8):
      ca, cb = a >> bit & 1, b >> bit & 1
      if ca and not cb:
        d[0][bit] += 1
      elif cb and not ca:
        d[1][bit] += 1

  def sig_at(self, addr, bit):
    msg = self.dbc.addr_to_msg.get(addr) if self.dbc else None
    for name, sig in (msg.sigs.items() if msg else ()):
      if bit in sig_bits(sig):
        return name
    return "not in DBC"

  def bit_diff_summary(self) -> list[str]:
    L = ["### Bits that differ between the camera's frame and the car's", "",
         "Every bit of ES_Brake, ES_Distance and ES_Status, frame by frame. On a stock drive this table is empty. On a",
         "longitudinal build, the fields openpilot commands are expected here; any other bit the camera set and the car",
         "never saw is EyeSight output being dropped, and needs an explanation. Stock sunnypilot already sends its own",
         "ES_Distance on pre-global (cruise buttons), copied from a camera frame, so small ES_Distance differences are expected.", ""]
    rows = []
    for addr, (lost, added, n) in sorted(self.bit_diffs.items()):
      chk = ES_MSGS[addr][1]
      for bit in range(64):
        if (lost[bit] or added[bit]) and not (chk is not None and bit // 8 == chk):
          rows.append(f"| {ES_MSGS[addr][0]} | {bit} | {self.sig_at(addr, bit)} | {lost[bit]} | {added[bit]} | {n} |")
    if not rows:
      return L + ["None.", ""]
    return L + ["| Message | Bit | DBC signal | Camera 1, car 0 (frames) | Camera 0, car 1 (frames) | Frames compared |",
                "| --- | --- | --- | --- | --- | --- |"] + rows + [""]

  def close_episode(self, kind):
    ep = self.pt_open.pop(kind)
    ep["duration_s"] = round(ep["t_end"] - ep["t_start"] + 0.05, 2)  # + one 20 Hz frame
    ep["t_start"], ep["t_end"] = round(ep["t_start"], 2), round(ep["t_end"], 2)
    self.pt_episodes.append(ep)

  def passthrough_summary(self) -> list[str]:
    c = self.pt_counts
    L = ["## Did the car get what EyeSight asked for?", "",
         "Each ES_Brake that went out on the car side (src 128) against the camera's latest frame (bus 2).", ""]
    if not c["compared"]:
      return L + ["No car-side ES_Brake frames to compare (no src 128 frames, or no camera frames near them).", ""]
    def long_eps(kind):
      return [e for e in self.pt_episodes if e["kind"] == kind and e["duration_s"] >= PASSTHROUGH_LAG_S]

    L += [f"- Frames compared: {c['compared']}; byte-identical: {c['identical']} ({100 * c['identical'] / c['compared']:.2f}%)",
          f"- Car got less brake pressure than the camera asked for: {c['brake_withheld']} frames, " +
          f"{len(long_eps('brake_withheld'))} stretches of {PASSTHROUGH_LAG_S} s or more",
          f"- Camera's warning bits {list(ES_BRAKE_WARNING_BITS)} missing on the car side: {c['warning_bits_dropped']} frames, " +
          f"{len(long_eps('warning_bits_dropped'))} stretches of {PASSTHROUGH_LAG_S} s or more"]
    if c["no_camera_frame"]:
      L.append(f"- Not compared, no recent camera frame: {c['no_camera_frame']}")
    L += ["", "On a stock drive every frame should be identical. Stretches are listed in passthrough.csv.", ""]
    worst = sorted(long_eps("brake_withheld"), key=lambda e: -e["max_shortfall"])[:10]
    if worst:
      L += ["| Start (s) | Length (s) | Camera asked (max) | Car got (max) | Cruise engaged | Speed (m/s) |",
            "| --- | --- | --- | --- | --- | --- |"]
      L += [f"| {e['t_start']} | {e['duration_s']} | {e['max_camera_pressure']} | {e['max_car_pressure']} | " +
            f"{e['cruise_enabled']} | {e['vEgo']} |" for e in worst]
      L.append("")
    return L + self.bit_diff_summary()

  # ---------- outputs ----------

  def write(self, out: Path):
    out.mkdir(parents=True, exist_ok=True)
    cols = ["t_s", "vEgo", "aEgo", "cruise_enabled", "setSpeed", "brakePressed", "gasPressed", "Cruise_Throttle",
            "Cruise_RPM", "Brake_Pressure", "Close_Distance", "Car_Follow", "Cruise_Button", "ES_Brake_raw"]
    with open(out / "timeseries.csv", "w", newline="") as f:
      w = csv.DictWriter(f, cols, extrasaction="ignore")
      w.writeheader()
      w.writerows(self.rows)

    with open(out / "can_census.csv", "w", newline="") as f:
      w = csv.writer(f)
      w.writerow(["bus", "address_hex", "dbc_name", "count", "rate_hz"])
      for (bus, addr), n in sorted(self.census.items()):
        w.writerow([bus, hex(addr), self.msg_name(addr), n, self.rate(bus, addr)])

    with open(out / "es_events.csv", "w", newline="") as f:
      w = csv.DictWriter(f, ["t_s", "kind", "detail", "vEgo", "aEgo", "cruise_enabled", "brakePressed", "gasPressed"])
      w.writeheader()
      w.writerows(self.events)

    for kind in list(self.pt_open):
      self.close_episode(kind)
    with open(out / "passthrough.csv", "w", newline="") as f:
      w = csv.DictWriter(f, ["kind", "t_start", "t_end", "duration_s", "max_camera_pressure", "max_car_pressure",
                             "max_shortfall", "cruise_enabled", "vEgo", "camera_raw", "car_raw"])
      w.writeheader()
      w.writerows(sorted(self.pt_episodes, key=lambda e: e["t_start"]))

    self.bm_rows = self.bookmark_candidates()
    with open(out / "bookmark_bits.csv", "w", newline="") as f:
      w = csv.DictWriter(f, ["bus", "address_hex", "message", "bit", "dbc_signal", "changes_near_bookmark",
                             "changes_elsewhere", "frames_near_bookmark", "change_times_s"])
      w.writeheader()
      w.writerows(self.bm_rows)

    (out / "summary.md").write_text(self.summary())

  def msg_name(self, addr):
    if self.dbc and addr in self.dbc.addr_to_msg:
      return self.dbc.addr_to_msg[addr].name
    return ""

  def rate(self, bus, addr):
    dt = self.t_last[(bus, addr)] - self.t_first[(bus, addr)]
    return round((self.census[(bus, addr)] - 1) / dt, 1) if dt > 0 else ""

  def summary(self) -> str:
    duration = f"Duration: {self.rows[-1]['t_s'] / 60:.1f} min of EyeSight samples." if self.rows else "No ES_Distance frames found."
    L = [f"# Route {self.route}", "", f"Segments decoded: {self.segments}. {duration}", ""]
    if self.cp is not None:
      L += ["## Car", "", f"- Fingerprint: `{self.cp.carFingerprint}`", f"- Brand: {self.cp.brand}",
            f"- openpilot longitudinal: {self.cp.openpilotLongitudinalControl}",
            f"- Safety configs: {[(str(s.safetyModel), s.safetyParam) for s in self.cp.safetyConfigs]}"]
      if self.cp_sp is not None:
        L.append(f"- sunnypilot flags: {self.cp_sp.flags} (safetyParam {self.cp_sp.safetyParam})")
      L += ["", "| ECU | Address | Bus | Firmware |", "| --- | --- | --- | --- |"]
      for fw in self.cp.carFw:
        L.append(f"| {fw.ecu} | {hex(fw.address)} | {fw.bus} | `{bytes(fw.fwVersion)!r}` |")
      L.append("")
    if self.dbc is None:
      L += ["**No pre-global DBC matched this fingerprint, so signals were not decoded.**", ""]

    L += ["## EyeSight messages", "", "Bus 2 is the camera's own output. Bus 0 counts only frames received there; frames the panda forwards from the " +
          "camera are logged as src 128 and are not counted here, so bus 0 counts are low once forwarding starts.", "",
          "| Message | Bus | Frames | Rate (Hz) | Checksum valid | Bits that ever change | Changing bits not in the DBC |",
          "| --- | --- | --- | --- | --- | --- | --- |"]
    for addr, (name, _) in ES_MSGS.items():
      for bus in (CAM_BUS, MAIN_BUS):
        n = self.census.get((bus, addr), 0)
        if not n:
          continue
        ok, tot = self.chk.get((bus, addr), [0, 0])
        tog = self.bit_toggles.get((bus, addr), [0] * 64)
        active = [b for b in range(64) if tog[b]]
        undoc = [b for b in active if self.dbc is not None and b in self.uncovered.get(addr, ())]
        chk = f"{100 * ok / tot:.1f}%" if tot else "n/a"
        L.append(f"| {name} (0x{addr:x}) | {bus} | {n} | {self.rate(bus, addr)} | {chk} | {len(active)} | {undoc or 'none'} |")
    L.append("")

    L += ["## Signal ranges on the camera bus", "", "| Message.Signal | Min | Max | Distinct values |", "| --- | --- | --- | --- |"]
    for (bus, name, s), (lo, hi, vals) in sorted(self.sig_stats.items()):
      if bus == CAM_BUS and s not in ("Checksum", "COUNTER"):
        nv = f"{len(vals)}" if len(vals) <= 64 else ">64"
        L.append(f"| {name}.{s} | {lo:g} | {hi:g} | {nv} |")
    L.append("")

    L += self.passthrough_summary()
    L += self.bookmark_summary(getattr(self, "bm_rows", []))
    L += self.fits()

    kinds = defaultdict(int)
    for e in self.events:
      kinds[e["kind"]] += 1
    L += ["## Events for review (es_events.csv)", ""]
    L += [f"- {k}: {n}" for k, n in sorted(kinds.items())] or ["- none"]
    L += ["", "How to read these:", "",
          "- `es_warning_b16_on`/`es_warning_b27_on`: EyeSight collision-warning candidate (ES_Brake bits 16 and 27).",
          "- `es_brake_no_cruise`: EyeSight asked for brake pressure with cruise off. This would be pre-collision braking.",
          "- `es_standstill_on`/`es_standstill_2_on`: EyeSight is holding the car at a stop.",
          "- `sng_resume_sent`: sunnypilot sent a resume throttle while stopped; the detail shows whether EyeSight was holding.",
          "- `undocumented_bits`: other bits outside the DBC changed on the camera bus.",
          "- `brake_withheld`/`warning_bits_dropped`: the car-side ES_Brake carried less than the camera's (pass-through audit).", ""]

    unknown = sorted({a for (b, a) in self.census if self.dbc is not None and a not in self.dbc.addr_to_msg})
    L += ["## CAN IDs not in the DBC", "", ", ".join(hex(a) for a in unknown) or "none", ""]
    return "\n".join(L)

  def fits(self) -> list[str]:
    """Rough steady-state relationships. Ignores actuator lag; good enough to compare with other cars."""
    L = ["## Longitudinal command vs measured acceleration", "",
         "Samples with cruise engaged and no pedal input. aEgo is not lag-compensated.", ""]
    clean = [r for r in self.rows if r.get("cruise_enabled") == 1 and not r.get("gasPressed") and not r.get("brakePressed")
             and r.get("Cruise_Throttle") != "" and r.get("aEgo", "") != ""]
    bins = defaultdict(list)
    for r in clean:
      if not r.get("Brake_Pressure"):
        bins[int(r["Cruise_Throttle"] // 200) * 200].append(r["aEgo"])
    if bins:
      L += ["| Cruise_Throttle bin | Samples | Mean aEgo (m/s^2) |", "| --- | --- | --- |"]
      for b in sorted(bins):
        if len(bins[b]) >= 20:
          L.append(f"| {b}-{b + 199} | {len(bins[b])} | {sum(bins[b]) / len(bins[b]):+.2f} |")
      L.append("")
    br = [(r["Brake_Pressure"], r["aEgo"]) for r in clean if r.get("Brake_Pressure")]
    if len(br) >= 20:
      mx = sum(x for x, _ in br) / len(br)
      my = sum(y for _, y in br) / len(br)
      sxx = sum((x - mx) ** 2 for x, _ in br)
      slope = sum((x - mx) * (y - my) for x, y in br) / sxx if sxx else float("nan")
      L += [f"Brake_Pressure > 0: {len(br)} samples, fitted slope {slope:.5f} m/s^2 per unit " +
            f"(global-platform constant {GLOBAL_BRAKE_SLOPE:.5f}).", ""]
    else:
      L += [f"Brake_Pressure > 0 with cruise engaged: {len(br)} samples, too few to fit.", ""]
    return L


def main():
  ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
  ap.add_argument("inputs", nargs="+")
  ap.add_argument("-o", "--out", default="decoded", help="output folder (default: ./decoded)")
  args = ap.parse_args()

  routes = find_routes(args.inputs)
  if not routes:
    sys.exit("No rlog files found.")
  for route, files in routes.items():
    print(f"{route}: {len(files)} segment(s)")
    dec = RouteDecoder(route)
    # carParams is published a few seconds after startup; find the fingerprint first so early frames decode too
    for f in files:
      fp = next((e.carParams.carFingerprint for e in read_events(f) if e.which() == "carParams"), None)
      if fp:
        dec.set_dbc(fp)
        break
    for f in files:
      dec.segments += 1
      for evt in read_events(f):
        dec.handle(evt)
    out = Path(args.out) / route
    dec.write(out)
    print(f"  -> {out}/summary.md")


if __name__ == "__main__":
  main()
