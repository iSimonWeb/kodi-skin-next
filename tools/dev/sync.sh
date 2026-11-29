#!/usr/bin/env bash
# Copy our add-ons into Kodi's addons folder. After the first run only files
# changed since the last sync are copied, because every stat over the WSL mount
# is slow. Run --full after deleting or renaming files, after copying files
# that keep an old mtime, or when Kodi's addons folder was reset.
# KODI_HOME overrides the Microsoft Store build's profile folder.
set -euo pipefail
source "$(dirname "$0")/lib.sh"
find_kodi_home

stamp="$repo/tools/dev/.sync-stamp"
next="$(mktemp)"   # taken before copying, so edits made during a sync count next time
trap 'rm -f "$next"' EXIT

case "${1:-}" in
  ""|--full) ;;
  *) echo "usage: $0 [--full]" >&2; exit 2 ;;
esac

if [[ "${1:-}" == "--full" || ! -f "$stamp" ]]; then
  for a in "${addons[@]}"; do
    # -rlt, not -a: drvfs mounts reject owner and permission changes.
    # The braces keep rsync's exit status under pipefail.
    rsync -rlt --delete --itemize-changes "$repo/$a/" "$KODI_HOME/addons/$a/" \
      | { grep -v '^\.' || true; }
  done
else
  (cd "$repo" && find "${addons[@]}" -type f -newer "$stamp" -print) \
    | rsync -rlt --files-from=- --out-format='%n' "$repo/" "$KODI_HOME/addons/"
fi
mv "$next" "$stamp"
