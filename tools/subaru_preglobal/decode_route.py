#!/usr/bin/env python3
"""
Passive decoder for pre-global Subaru (2015-2019 Outback/Legacy, 2017-18 Forester) drive logs.

Reads rlog files that a comma device recorded while running sunnypilot or openpilot and writes,
per route:
  summary.md            fingerprint, firmware, CAN census, EyeSight message checks, findings
  timeseries.csv        20 Hz: speed, accel, pedals, cruise state, EyeSight longitudinal fields
  can_census.csv        every (bus, address) seen, its rate, and its DBC name if any
  es_events.csv         moments worth a human look: possible AEB/FCW, undocumented bit flips, bookmarks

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
from collections import defaultdict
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
PREGLOBAL_DBCS = {
  "SUBARU_OUTBACK_PREGLOBAL_2018": "subaru_outback_2019_generated",
  "SUBARU_OUTBACK_PREGLOBAL": "subaru_outback_2015_generated",
  "SUBARU_LEGACY_PREGLOBAL": "subaru_outback_2015_generated",
  "SUBARU_FORESTER_PREGLOBAL": "subaru_forester_2017_generated",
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
    self.segments = 0

  def t(self, mono: int) -> float:
    if self.t0 is None:
      self.t0 = mono
    return (mono - self.t0) * 1e-9

  def event(self, t, kind, detail):
    self.events.append({"t_s": round(t, 2), "kind": kind, "detail": detail, **self.cs_snapshot()})

  def cs_snapshot(self):
    return {k: self.cs.get(k, "") for k in ("vEgo", "aEgo", "cruise_enabled", "brakePressed", "gasPressed")}

  def set_dbc(self, fingerprint: str):
    name = PREGLOBAL_DBCS.get(fingerprint)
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
      self.event(t, "bookmark", "user bookmark pressed")
    elif which == "can":
      for c in evt.can:
        self.handle_can(t, c.src, c.address, bytes(c.dat))

  def handle_can(self, t, bus, addr, dat):
    key = (bus, addr)
    self.census[key] += 1
    self.t_first[key] = min(self.t_first[key], t)
    self.t_last[key] = max(self.t_last[key], t)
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
          new_bits = [b for b in self.uncovered.get(addr, ()) if diff >> b & 1]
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

    L += ["## EyeSight messages", "", "Bus 2 is the camera's own output; bus 0 is what the car receives.", "",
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

    L += self.fits()

    kinds = defaultdict(int)
    for e in self.events:
      kinds[e["kind"]] += 1
    L += ["## Events for review (es_events.csv)", ""]
    L += [f"- {k}: {n}" for k, n in sorted(kinds.items())] or ["- none"]
    L += ["", "`es_brake_no_cruise` (EyeSight braking with cruise off) and `undocumented_bits` are the leads for " +
          "finding the pre-collision braking marker.", ""]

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
