#!/usr/bin/env bash
# Sync, then have Kodi reload the skin through our helper's service, which runs
# the script entry's actions sent with JSONRPC.NotifyAll (JSON-RPC can't call
# the ReloadSkin builtin directly, and Addons.ExecuteAddon now reaches the
# helper's plugin entry instead of its script).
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
# ReloadSkin during the Dim screensaver clears Kodi's screensaver flag but
# leaves the dim layer drawn, and input can no longer lift it (only a restart
# does). Wake it first: an Input action is swallowed as the wake-up.
active="$(rpc XBMC.GetInfoBooleans '{"booleans":["System.ScreenSaverActive"]}' \
  | jq -r '."System.ScreenSaverActive"')"
if [[ "$active" == true ]]; then
  rpc Input.ExecuteAction '{"action":"noop"}' >/dev/null
  echo "woke the screensaver"
fi
rpc JSONRPC.NotifyAll '{"sender":"script.next.helper","message":"run","data":["reload"]}' >/dev/null
echo "reloaded"
