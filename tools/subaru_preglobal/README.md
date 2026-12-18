# Pre-global Subaru research tools

Passive tools for studying how EyeSight controls speed on pre-global Subarus (2015-19 Outback and
Legacy, 2017-18 Forester). Nothing here sends anything to the car: the pull script only reads files
from the comma device, and the decoder only reads log files.

These work with sunnypilot staging as-is. Staging writes logs to the same place as openpilot
(`/data/media/0/realdata` on the device) and uses the same SSH setup, so there is nothing to switch.

## 1. One-time setup

On the comma device:

1. Settings → Developer → turn on **Enable SSH**.
2. Settings → Developer → **SSH Keys** → add your GitHub username. The device installs the public
   keys from your GitHub account, so the matching private key on your computer can log in.
3. Note the device's IP address on your home Wi-Fi (Settings → Network → Advanced, or your router's
   client list). A DHCP reservation in the router keeps it from changing.

On your computer, check you can log in:

```sh
ssh comma@<device-ip>
```

Then create `~/.config/subaru-preglobal-logs.conf`:

```sh
COMMA_HOST=192.168.1.42          # your device's IP
DEST="$HOME/openpilot-logs"      # where drives are copied
# SSH_KEY="$HOME/.ssh/id_ed25519"  # only if ssh does not pick the right key by itself
# WITH_VIDEO=1                     # also copy the small low-res road video
```

## 2. Pull logs after a drive

```sh
tools/subaru_preglobal/pull_logs.sh            # copy new finished segments
tools/subaru_preglobal/pull_logs.sh --dry-run  # list what would be copied
```

The device must be powered and on your Wi-Fi. Segments still being recorded are skipped and copied
on the next run. A segment is one minute of driving; one rlog is roughly 15-40 MB.

### Run it automatically (macOS)

Save this as `~/Library/LaunchAgents/com.subaru-preglobal.pull-logs.plist`, with your own paths,
then run `launchctl load ~/Library/LaunchAgents/com.subaru-preglobal.pull-logs.plist`. It tries
every 10 minutes and does nothing when the device is off or away.

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key><string>com.subaru-preglobal.pull-logs</string>
  <key>ProgramArguments</key>
  <array>
    <string>/bin/bash</string>
    <string>/Users/YOU/code/sunnypilot/tools/subaru_preglobal/pull_logs.sh</string>
  </array>
  <key>StartInterval</key><integer>600</integer>
  <key>StandardOutPath</key><string>/Users/YOU/openpilot-logs/pull.log</string>
  <key>StandardErrorPath</key><string>/Users/YOU/openpilot-logs/pull.log</string>
</dict>
</plist>
```

## 3. Decode

Needs a checkout of this repo with the opendbc submodule, and three Python packages:

```sh
git submodule update --init opendbc_repo
python3 -m venv ~/.venvs/sp-logs && source ~/.venvs/sp-logs/bin/activate
pip install pycapnp zstandard numpy
python tools/subaru_preglobal/decode_route.py ~/openpilot-logs -o ~/openpilot-logs/decoded
```

For each route it writes `summary.md`, `timeseries.csv`, `can_census.csv`, `es_events.csv` and
`passthrough.csv`:

- **summary.md**: fingerprint and firmware, which EyeSight messages appear on each bus, checksum
  validity, signal ranges, bits that change but are not in the DBC, and a first look at how
  `ES_Distance.Cruise_Throttle` and `ES_Brake.Brake_Pressure` relate to measured acceleration.
- **es_events.csv**: moments worth a look. `es_brake_no_cruise` (EyeSight braking with cruise off)
  and `undocumented_bits` are the leads for finding the pre-collision braking marker; `bookmark`
  rows are where you pressed the bookmark button.
- **passthrough.csv** and the summary's "Did the car get what EyeSight asked for?" section: every
  ES_Brake that went out on the car side, compared with the camera's own. It lists each stretch where the
  car got less brake pressure than EyeSight asked for, or lost EyeSight's warning bits, and every bit of
  ES_Brake, ES_Distance and ES_Status that differs. On a stock drive it must report no differences; on a
  longitudinal build it shows exactly what EyeSight output was dropped.

- **bookmark_bits.csv** and the summary's "button finder" section: every bit, on any message and bus, that
  changed at least twice within 60 s of a bookmark and no more often in the rest of the drive. Bookmark,
  then press a button a few times: the button shows as a bit pulsing per press, and the setting it changes
  as bits stepping on the same presses.

- **es_brake_timeline.py**: `python tools/subaru_preglobal/es_brake_timeline.py <logs dir> <route>` prints a
  frame-by-frame view around every bookmark and every EyeSight brake request with cruise off: speed,
  acceleration, the driver's brake pedal and lights, ES_Brake pressure and bits, and what the car side got.

Tests: `python -m pytest tools/subaru_preglobal/test_decode_route.py` (synthetic logs, no car data needed).

## What helps most

- Normal drives on stock cruise in a mix of conditions: highway following, coast-downs, hills,
  stop-and-go.
- Bookmark any forward collision warning or pre-collision braking right away, and note what was ahead.
  Do not stage one on public roads.

Plan and goals: see [ROADMAP.md](ROADMAP.md). Which safety features a longitudinal build keeps, and how
each is checked: [SAFETY_FEATURES.md](SAFETY_FEATURES.md).
