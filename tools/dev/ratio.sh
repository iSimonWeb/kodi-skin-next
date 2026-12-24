#!/usr/bin/env bash
# Show the skin at one of the screen shapes addon.xml declares:
#   ratio.sh 4:3|3:2|16:10|16:9|17:9|18:9|19.5:9|21:9|full [LEFT TOP]
# Kodi goes windowed at that shape and reloads the skin, since a window only
# picks its canvas when it loads. "full" goes back to full screen. LEFT and TOP
# place the window (default: the second display). Kodi goes full screen on the
# display its window is on.
set -euo pipefail
dev="$(dirname "$0")"
source "$dev/lib.sh"

# The biggest of each shape that a 1920x1080 display shows between a title bar
# and the taskbar.
declare -A sizes=(
  [4:3]="1304 978" [3:2]="1467 978" [16:10]="1565 978" [16:9]="1739 978"
  [17:9]="1847 978" [18:9]="1880 940" [19.5:9]="1885 870" [21:9]="1890 797"
)
shape=${1:-} left=${2:-2566} top=${3:-0}
[[ $shape == full || -n "${sizes[$shape]:-}" ]] || {
  sed -n '2,8s/^# \{0,1\}//p' "$0" >&2; exit 2; }
load_env

fullscreen() {
  rpc XBMC.GetInfoBooleans '{"booleans":["System.IsFullscreen"]}' |
    jq -e '."System.IsFullscreen"' >/dev/null
}
toggle() { rpc Input.ExecuteAction '{"action":"togglefullscreen"}' >/dev/null; sleep 2; }

if [[ $shape == full ]]; then
  fullscreen || toggle
else
  ! fullscreen || toggle
  read -r width height <<<"${sizes[$shape]}"
  timeout 30 powershell.exe -NoProfile -ExecutionPolicy Bypass \
    -File "$(wslpath -w "$dev/window.ps1")" "$left" "$top" "$width" "$height" >/dev/null ||
    { echo "the window didn't take ${width}x$height" >&2; exit 1; }
fi
sleep 1
"$dev/reload.sh" >/dev/null
echo "$shape"
