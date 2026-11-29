#!/usr/bin/env bash
# Follow kodi.log, showing errors, warnings and skin loading. -a shows every line.
set -euo pipefail
source "$(dirname "$0")/lib.sh"
find_kodi_home

pattern=' (error|warning|fatal) |[Ss]kin|script\.next\.helper'
[[ "${1:-}" == "-a" ]] && pattern='.'
# inotify never fires on the drvfs mount, so poll.
tail ---disable-inotify -s 0.5 -n 0 -F "$KODI_HOME/kodi.log" | grep --line-buffered -E "$pattern"
