#!/usr/bin/env bash
# Mirror skin.next/ into Kodi's addons folder. KODI_HOME overrides the default,
# the Microsoft Store build's virtualised profile seen from WSL.
set -euo pipefail

repo="$(cd "$(dirname "$0")/../.." && pwd)"
if [[ -z "${KODI_HOME:-}" ]]; then
  for d in /mnt/c/Users/*/AppData/Local/Packages/XBMCFoundation.Kodi_*/LocalCache/Roaming/Kodi; do
    [[ -d "$d/addons" ]] && KODI_HOME="$d" && break
  done
fi
kodi_home="${KODI_HOME:?set KODI_HOME to the Kodi profile folder}"
target="$kodi_home/addons/skin.next"

[[ -d "$kodi_home/addons" ]] || { echo "no addons folder under $kodi_home" >&2; exit 1; }

# -rlt, not -a: drvfs mounts reject owner and permission changes.
# The braces keep rsync's exit status under pipefail; grep finding nothing is fine.
rsync -rlt --delete --itemize-changes "$repo/skin.next/" "$target/" | { grep -v '^\.' || true; }
echo "synced to $target"
