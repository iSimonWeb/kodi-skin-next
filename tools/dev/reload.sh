#!/usr/bin/env bash
# Sync, then have Kodi reload the skin through our helper's script entry
# (JSON-RPC can't call the ReloadSkin builtin directly).
set -euo pipefail
dev="$(dirname "$0")"
source "$dev/lib.sh"
load_env

"$dev/sync.sh" "$@"

enabled="$(rpc Addons.GetAddonDetails '{"addonid":"script.next.helper","properties":["enabled"]}' \
  | jq -r .addon.enabled)"
if [[ "$enabled" != true ]]; then
  rpc Addons.SetAddonEnabled '{"addonid":"script.next.helper","enabled":true}' >/dev/null
  echo "enabled script.next.helper"
fi
rpc Addons.ExecuteAddon '{"addonid":"script.next.helper","params":["reload"]}' >/dev/null
echo "reloaded"
