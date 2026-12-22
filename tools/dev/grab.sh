#!/usr/bin/env bash
# Capture what the Windows screen shows: grab.sh OUT [WIDTH]
# Kodi's own screenshots can't be trusted here: Kodi 22's come out dim, and
# Kodi 21's kept showing Home after a custom window opened. This grabs the
# display Kodi is on from Windows instead, so Kodi must be fullscreen on it.
# OUT's extension picks the format (.png, .jpg); WIDTH scales it down.
set -euo pipefail
[[ $# -ge 1 ]] || { echo "usage: $0 OUT [WIDTH]" >&2; exit 2; }
out=$1 width=${2:-}

tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
# powershell.exe reads both paths through the \\wsl.localhost share.
timeout 30 powershell.exe -NoProfile -ExecutionPolicy Bypass \
  -File "$(wslpath -w "$(dirname "$0")/grab.ps1")" -out "$(wslpath -w "$tmp")\\screen.png" >/dev/null || true
[[ -s "$tmp/screen.png" ]] || { echo "grab failed: is Kodi running?" >&2; exit 1; }

if [[ -n "$width" ]]; then
  convert "$tmp/screen.png" -resize "${width}x" -quality 85 "$out"
elif [[ "$out" == *.png ]]; then
  cp "$tmp/screen.png" "$out"
else
  convert "$tmp/screen.png" -quality 85 "$out"
fi
echo "$out"
