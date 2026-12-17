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

For each route it writes `summary.md`, `timeseries.csv`, `can_census.csv` and `es_events.csv`:

- **summary.md**: fingerprint and firmware, which EyeSight messages appear on each bus, checksum
  validity, signal ranges, bits that change but are not in the DBC, and a first look at how
  `ES_Distance.Cruise_Throttle` and `ES_Brake.Brake_Pressure` relate to measured acceleration.
- **es_events.csv**: moments worth a look. `es_brake_no_cruise` (EyeSight braking with cruise off)
  and `undocumented_bits` are the leads for finding the pre-collision braking marker; `bookmark`
  rows are where you pressed the bookmark button.

## What helps most

- Normal drives on stock cruise in a mix of conditions: highway following, coast-downs, hills,
  stop-and-go.
- Bookmark any forward collision warning or pre-collision braking right away. Do not stage one
  on public roads.

Plan and goals: see [ROADMAP.md](ROADMAP.md).
