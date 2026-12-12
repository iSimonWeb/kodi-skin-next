#!/usr/bin/env bash
# Home's bar and the rail for the default order: the repo tracks
# skin.next/xml/Includes_NextBar.xml as bar.py renders it, and the helper
# rewrites the installed copy for a saved order. With no argument, fail when
# the tracked file has drifted from bar.py; --write renders it again.
set -euo pipefail
repo="$(cd "$(dirname "$0")/../.." && pwd)"
lib="$repo/script.next.helper/resources/lib"
out="$repo/skin.next/xml/Includes_NextBar.xml"
case "${1:-}" in
  "") python3 -I "$lib/bar.py" --check "$out" ;;
  --write) python3 -I "$lib/bar.py" --write "$out" ;;
  *) echo "usage: gen-bar.sh [--write]" >&2; exit 2 ;;
esac
