"""
Tests for the ES_Brake pass-through audit in decode_route.py, on synthetic rlogs.

  python -m pytest tools/subaru_preglobal/test_decode_route.py
"""
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import decode_route as dr
from openpilot.cereal import log

DT = 0.05  # ES_Brake runs at 20 Hz


def es_brake(pressure=0, warning=False, counter=0):
  raw = pressure & 0xFFFF
  if warning:
    raw |= (1 << 16) | (1 << 27)
  raw |= (counter & 7) << 48
  dat = bytearray(raw.to_bytes(8, "little"))
  dat[7] = (sum(dat) - dat[7]) % 256
  return bytes(dat)


def write_rlog(path: Path, frames, bookmarks=()):
  """frames: (t, [(src, addr, dat), ...]) -> one can event per time step, after a carParams event."""
  path.parent.mkdir(parents=True, exist_ok=True)
  cp = log.Event.new_message(logMonoTime=1)
  cp.init("carParams").carFingerprint = "SUBARU_OUTBACK_PREGLOBAL_2018"
  out = [cp.to_bytes()]
  for t in bookmarks:
    bm = log.Event.new_message(logMonoTime=int(1e9 * t) + 3)
    bm.init("userBookmark")
    out.append(bm.to_bytes())
  for t, cans in frames:
    evt = log.Event.new_message(logMonoTime=int(1e9 * t) + 2)
    lst = evt.init("can", len(cans))
    for i, (src, addr, dat) in enumerate(cans):
      lst[i].src, lst[i].address, lst[i].dat = src, addr, dat
    out.append(evt.to_bytes())
  path.write_bytes(b"".join(out))


def run(tmp_path, frames, bookmarks=()):
  rlog = tmp_path / "logs" / "00000001--abcdef1234--0" / "rlog"
  write_rlog(rlog, frames, bookmarks)
  sys.argv = ["decode_route.py", str(tmp_path / "logs"), "-o", str(tmp_path / "out")]
  dr.main()
  out = tmp_path / "out" / "00000001--abcdef1234"
  with open(out / "passthrough.csv") as f:
    return list(csv.DictReader(f)), (out / "summary.md").read_text()


def drive(cam, car, n=200):
  """cam(i) and car(i) give frame i's camera and car-side ES_Brake (car None = not sent)."""
  frames = []
  for i in range(n):
    cans = [(dr.CAM_BUS, 0x160, cam(i))]
    if car(i) is not None:
      cans.append((dr.MAIN_TX_SRC, 0x160, car(i)))
    frames.append((i * DT, cans))
  return frames


def event(i):
  return 60 <= i < 80  # one second of EyeSight braking with the warning bits set


def cam_aeb(i):
  """The camera brakes at 400 with the warning bits set during the event."""
  return es_brake(400 if event(i) else 0, event(i), i)


def test_stock_forwarding_is_identical(tmp_path):
  episodes, summary = run(tmp_path, drive(cam_aeb, cam_aeb))
  assert episodes == []
  assert "byte-identical: 200 (100.00%)" in summary
  assert "differ between the camera's frame and the car's" in summary
  assert summary.split("and the car's")[1].split("##")[0].strip().endswith("None.")


def test_forwarded_echo_listed_before_its_source_in_one_batch(tmp_path):
  # Real logs (route 00000007--e9b4de6c02): each can event lists the src 128 echo first, then the camera frame.
  frames = [(i * DT, [(dr.MAIN_TX_SRC, 0x160, cam_aeb(i)), (dr.CAM_BUS, 0x160, cam_aeb(i))]) for i in range(200)]
  episodes, summary = run(tmp_path, frames)
  assert episodes == []
  assert "byte-identical: 200 (100.00%)" in summary


def test_forwarded_echo_logged_after_the_next_camera_frame(tmp_path):
  # Real logs: the panda's echo of forwarded frame i lands after the camera's frame i + 1.
  frames = []
  for i in range(200):
    cans = [(dr.CAM_BUS, 0x160, cam_aeb(i))]
    if i:
      cans.append((dr.MAIN_TX_SRC, 0x160, cam_aeb(i - 1)))
    frames.append((i * DT, cans))
  episodes, summary = run(tmp_path, frames)
  assert episodes == []
  assert "byte-identical: 199 (100.00%)" in summary


def test_long_build_that_drops_camera_braking(tmp_path):
  def car(i):
    return es_brake(0, False, i)  # openpilot's frame, built from the camera's SET_1 and COUNTER only
  episodes, summary = run(tmp_path, drive(cam_aeb, car))
  kinds = {e["kind"]: e for e in episodes}
  assert set(kinds) == {"brake_withheld", "warning_bits_dropped"}
  assert kinds["brake_withheld"]["max_camera_pressure"] == "400"
  assert kinds["brake_withheld"]["max_car_pressure"] == "0"
  assert float(kinds["brake_withheld"]["duration_s"]) == 1.0
  assert "1 stretches of 0.1 s or more" in summary
  # the warning bits show up as dropped, labelled as missing from the DBC
  assert "| ES_Brake | 16 | not in DBC | 20 | 0 | 200 |" in summary
  assert "| ES_Brake | 27 | not in DBC | 20 | 0 | 200 |" in summary


def test_one_frame_lag_is_not_counted_as_suppression(tmp_path):
  def car(i):
    return cam_aeb(max(i - 1, 0))  # a pass-through that trails the camera by one cycle
  episodes, summary = run(tmp_path, drive(cam_aeb, car))
  assert all(float(e["duration_s"]) < dr.PASSTHROUGH_LAG_S for e in episodes)
  assert "0 stretches of 0.1 s or more" in summary


def test_openpilot_braking_harder_is_fine(tmp_path):
  def cam(i):
    return es_brake(100 if event(i) else 0, False, i)

  def car(i):
    return es_brake(300 if event(i) else 0, False, i)
  episodes, _ = run(tmp_path, drive(cam, car))
  assert episodes == []


def test_stale_camera_frames_are_not_compared(tmp_path):
  # the camera side stops logging after half a second; the car side keeps going
  frames = [(i * DT, [(dr.MAIN_TX_SRC, 0x160, es_brake(0, False, i))] + ([(dr.CAM_BUS, 0x160, es_brake(400, True, i))] if i < 10 else []))
            for i in range(50)]
  _, summary = run(tmp_path, frames)
  assert "Not compared, no recent camera frame" in summary


def test_button_finder_picks_the_pressed_bit(tmp_path):
  # 10 minutes at 10 Hz on one camera message: bits 0-3 a rolling counter, bit 21 pulses for each of 6 presses
  # a few seconds after the bookmark at 300 s, bits 40-41 step a setting 1 -> 4 -> 1 on those presses, and
  # bit 50 flips a few times far from the bookmark.
  presses = [305, 310, 315, 320, 325, 330]
  levels = [2, 3, 4, 3, 2, 1]
  frames = []
  for i in range(6000):
    t = i * 0.1
    level = next((lv for p, lv in zip(reversed(presses), reversed(levels), strict=True) if t >= p), 1)
    pressed = any(p <= t < p + 0.3 for p in presses)
    far = 50 <= t < 60 or 500 <= t < 510 or 550 <= t < 560
    raw = (i % 16) | (pressed << 21) | (level - 1) << 40 | far << 50
    frames.append((t, [(dr.CAM_BUS, 0x166, raw.to_bytes(8, "little"))]))
  rlog = tmp_path / "logs" / "00000001--abcdef1234--0" / "rlog"
  write_rlog(rlog, frames, bookmarks=[300.0])
  sys.argv = ["decode_route.py", str(tmp_path / "logs"), "-o", str(tmp_path / "out")]
  dr.main()
  with open(tmp_path / "out" / "00000001--abcdef1234" / "bookmark_bits.csv") as f:
    rows = list(csv.DictReader(f))
  bits = {int(r["bit"]): r for r in rows}
  assert set(bits) == {21, 40, 41}
  assert bits[21]["changes_near_bookmark"] == "12" and bits[21]["changes_elsewhere"] == "0"
  assert bits[21]["message"] == "ES_DashStatus"


def test_button_finder_ignores_relay_startup_traffic(tmp_path):
  # A bookmark 26 s after start-up: for the first 40 s a car message also shows on the camera side (relay not yet
  # switched), its counter changing every frame, then it is gone. Only the button bit may be listed.
  frames = []
  for i in range(3000):
    t = i * 0.1
    cans = [(dr.CAM_BUS, 0x166, ((any(p <= t < p + 0.3 for p in (30, 35, 40))) << 21).to_bytes(8, "little"))]
    if t < 40:
      cans.append((dr.CAM_BUS, 0x2, (i % 16 << 24).to_bytes(8, "little")))
    frames.append((t, cans))
  rlog = tmp_path / "logs" / "00000001--abcdef1234--0" / "rlog"
  write_rlog(rlog, frames, bookmarks=[26.2, 26.21])
  sys.argv = ["decode_route.py", str(tmp_path / "logs"), "-o", str(tmp_path / "out")]
  dr.main()
  out = tmp_path / "out" / "00000001--abcdef1234"
  with open(out / "bookmark_bits.csv") as f:
    rows = list(csv.DictReader(f))
  assert [(r["address_hex"], r["bit"]) for r in rows] == [("0x166", "21")]
  assert "Bookmarks at 26.2 s." in (out / "summary.md").read_text()


def test_legacy_fingerprint_names_load_the_dbc():
  for old, new in dr.LEGACY_FINGERPRINTS.items():
    assert new in dr.PREGLOBAL_DBCS
    dec = dr.RouteDecoder("r")
    dec.set_dbc(old)
    assert dec.dbc is not None and 0x160 in dec.dbc.addr_to_msg, old
