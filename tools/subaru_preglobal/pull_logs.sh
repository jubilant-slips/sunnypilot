#!/usr/bin/env bash
# Copy finished drive logs from a comma device to this computer over SSH.
#
# Read-only on the device: it lists and reads files, never deletes or changes anything there.
# Segments still being recorded (they hold a *.lock file) are skipped and picked up next run.
# Safe to run repeatedly or on a timer: already-copied segments are skipped, and if the
# device is not reachable the script exits quietly with status 0.
#
# Settings come from environment variables or from ~/.config/subaru-preglobal-logs.conf:
#   COMMA_HOST   device IP address on your Wi-Fi (required), e.g. 192.168.1.42
#   COMMA_USER   SSH user (default: comma)
#   SSH_KEY      private key that matches a public key on your GitHub account (default: ssh's own choice)
#   DEST         where logs go (default: ~/openpilot-logs)
#   WITH_VIDEO   1 to also copy qcamera.ts, the small low-res road video (default: 0)
#
# Usage: tools/subaru_preglobal/pull_logs.sh [--dry-run]
set -euo pipefail

CONF="${SUBARU_LOGS_CONF:-$HOME/.config/subaru-preglobal-logs.conf}"
# shellcheck disable=SC1090
[[ -f "$CONF" ]] && source "$CONF"

COMMA_HOST="${COMMA_HOST:?Set COMMA_HOST (device IP) in $CONF or the environment}"
COMMA_USER="${COMMA_USER:-comma}"
DEST="${DEST:-$HOME/openpilot-logs}"
WITH_VIDEO="${WITH_VIDEO:-0}"
DRY_RUN=0
[[ "${1:-}" == "--dry-run" ]] && DRY_RUN=1

SSH_OPTS=(-o ConnectTimeout=5 -o BatchMode=yes -o ServerAliveInterval=10 -o StrictHostKeyChecking=accept-new)
[[ -n "${SSH_KEY:-}" ]] && SSH_OPTS+=(-i "$SSH_KEY")
SSH=(ssh "${SSH_OPTS[@]}" "$COMMA_USER@$COMMA_HOST")

log() { printf '%s %s\n' "$(date '+%F %T')" "$*"; }

if ! "${SSH[@]}" true 2>/dev/null; then
  log "device $COMMA_HOST not reachable; nothing to do"
  exit 0
fi

WANT="rlog.zst rlog.bz2 rlog"
[[ "$WITH_VIDEO" == "1" ]] && WANT="$WANT qcamera.ts"

# On the device: for each finished segment, print "<root> <segment> <file> <size>" for the files we want.
# /data/media/0/realdata is the default log folder on both openpilot and sunnypilot (staging included);
# /mnt/external_realdata is sunnypilot's optional external-storage folder.
LISTING=$("${SSH[@]}" "WANT='$WANT' sh -s" <<'REMOTE'
for root in /data/media/0/realdata /mnt/external_realdata; do
  [ -d "$root" ] || continue
  for seg in "$root"/*/; do
    seg=${seg%/}
    [ -d "$seg" ] || continue
    ls "$seg"/*.lock >/dev/null 2>&1 && continue
    for f in $WANT; do
      [ -f "$seg/$f" ] && echo "$root $(basename "$seg") $f $(wc -c < "$seg/$f" | tr -d ' ')"
    done
  done
done
REMOTE
)

mkdir -p "$DEST"
copied=0
skipped=0
while read -r root seg file size; do
  [[ -z "${root:-}" ]] && continue
  local_file="$DEST/$seg/$file"
  if [[ -f "$local_file" ]] && [[ "$(wc -c < "$local_file" | tr -d ' ')" == "$size" ]]; then
    skipped=$((skipped + 1))
    continue
  fi
  if [[ "$DRY_RUN" == "1" ]]; then
    log "would copy $seg/$file ($size bytes)"
    continue
  fi
  mkdir -p "$DEST/$seg"
  tmp="$local_file.part"
  # -n: keep ssh from reading stdin, which is the listing this loop reads from
  if ssh -n "${SSH_OPTS[@]}" "$COMMA_USER@$COMMA_HOST" "cat '$root/$seg/$file'" > "$tmp" && [[ "$(wc -c < "$tmp" | tr -d ' ')" == "$size" ]]; then
    mv "$tmp" "$local_file"
    copied=$((copied + 1))
    log "copied $seg/$file ($size bytes)"
  else
    rm -f "$tmp"
    log "failed $seg/$file; will retry next run"
  fi
done <<< "$LISTING"

log "done: $copied copied, $skipped already here, logs in $DEST"
