#!/usr/bin/env bash
# Mouse input for Kodi without touching the real cursor: mouse.sh STEP...
#   move X Y | click X Y | rclick X Y | wheel N (positive is down) |
#   glide N (a trackpad's flick) | wait MS
# X and Y are on the skin's 1920-wide canvas. With - for the steps, it reads
# lines of them from stdin and answers each with ok, so a script pays for one
# PowerShell.
set -euo pipefail
[[ $# -ge 1 ]] || { sed -n '2,7s/^# //p' "$0" >&2; exit 2; }
[[ $1 != - ]] || shift
timeout 120 powershell.exe -NoProfile -ExecutionPolicy Bypass \
  -File "$(wslpath -w "$(dirname "$0")/mouse.ps1")" "$@"
