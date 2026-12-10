#!/usr/bin/env bash
# One-command Kodi visual checks: k.sh help lists them.
# K_DELAY is the settle time between steps; K_GRAB swaps the screen grabber,
# so the sheet can be tried offline with a stub.
set -euo pipefail
dev="$(dirname "$0")"
source "$dev/lib.sh"

DELAY=${K_DELAY:-0.4}
SHOT_WIDTH=1280
SHEET_WIDTH=640
SHEET_COLS=3
grab=${K_GRAB:-$dev/grab.sh}

usage() {
  cat <<'USAGE'
usage: k.sh CMD ...
  rpc METHOD [PARAMS]    JSON-RPC call, prints the result
  lbl LABEL...           info labels, one label=value per line
  bool COND...           info booleans, same output
  nav STEP...            send input, then print window= and control=
      up down left right select back home info menu contextmenu
      N          repeat the previous step N times in all (right 3)
      wait SECS  pause
      act:NAME   Input.ExecuteAction     open:WINDOW  GUI.ActivateWindow
      text:STR   Input.SendText
      key:NAME   a keyboard key through Kodi's keymaps (Input.ButtonEvent),
                 as a real key press: key:c opens our context menu
      Step syntax is checked before anything is sent; action and window
      names are not. In a sheet, steps split on spaces.
  shot [OUT] [WIDTH]     grab the screen (default .scratch/shots/<time>.jpg)
  sheet OUT STATE...     contact sheet; STATE is "caption: nav steps", each
                         run after the previous (e.g. "home:" "menu: down 2")
  reload [--full]        sync and reload the skin
  mode light|dark|auto   switch the mode, then print Skin.HasSetting(Next.Light)
USAGE
}

ready=
kodi() { [[ -n $ready ]] || { load_env; ready=1; }; }

# plan holds "METHOD<TAB>PARAMS" lines, or "wait<TAB>SECS".
plan=()
parse_steps() {
  plan=()
  local prev= s name
  while (($#)); do
    s=$1; shift
    if [[ $s =~ ^[0-9]+$ ]]; then
      [[ -n $prev ]] || { echo "k.sh: '$s' has no previous step to repeat" >&2; return 1; }
      ((10#$s > 0)) || { echo "k.sh: repeat count must be at least 1" >&2; return 1; }
      local i
      for ((i = 1; i < 10#$s; i++)); do plan+=("$prev"); done
      continue
    fi
    case $s in
      up|down|left|right|select|back|home|info)
        name=${s^}; prev="Input.$name"$'\t{}' ;;
      contextmenu) prev="Input.ContextMenu"$'\t{}' ;;
      menu) prev="Input.ExecuteAction"$'\t{"action":"menu"}' ;;  # no Input.Menu method
      wait)
        [[ ${1:-} =~ ^[0-9]+(\.[0-9]+)?$ ]] || { echo "k.sh: wait needs seconds" >&2; return 1; }
        prev="wait"$'\t'$1; shift ;;
      act:?*) prev="Input.ExecuteAction"$'\t'"$(jq -nc --arg a "${s#act:}" '{action:$a}')" ;;
      open:?*) prev="GUI.ActivateWindow"$'\t'"$(jq -nc --arg w "${s#open:}" '{window:$w}')" ;;
      text:*) prev="Input.SendText"$'\t'"$(jq -nc --arg t "${s#text:}" '{text:$t,done:false}')" ;;
      key:?*) prev="Input.ButtonEvent"$'\t'"$(jq -nc --arg b "${s#key:}" '{button:$b,keymap:"KB"}')" ;;
      *) echo "k.sh: unknown step '$s'" >&2; return 1 ;;
    esac
    plan+=("$prev")
  done
}

run_plan() {
  local line
  for line in "${plan[@]}"; do
    if [[ ${line%%$'\t'*} == wait ]]; then
      sleep "${line#*$'\t'}"
    else
      kodi; rpc "${line%%$'\t'*}" "${line#*$'\t'}" >/dev/null
      sleep "$DELAY"
    fi
  done
}

state_line() {
  kodi
  rpc XBMC.GetInfoLabels '{"labels":["System.CurrentWindow","System.CurrentControl"]}' \
    | jq -r '"window=\(.["System.CurrentWindow"]) control=\(.["System.CurrentControl"])"'
}

info() { # info METHOD KEY NAME...
  local method=$1 key=$2; shift 2
  kodi
  rpc "$method" "$(jq -nc --arg k "$key" '$ARGS.positional | {($k): .}' --args "$@")" \
    | jq -r 'to_entries[] | "\(.key)=\(.value)"'
}

cmd=${1:-help}
[[ $# -eq 0 ]] || shift
case $cmd in
  help|-h|--help) usage ;;
  rpc)
    [[ $# -ge 1 ]] || { usage >&2; exit 2; }
    kodi; rpc "$@" ;;
  lbl)  [[ $# -ge 1 ]] || { usage >&2; exit 2; }; info XBMC.GetInfoLabels labels "$@" ;;
  bool) [[ $# -ge 1 ]] || { usage >&2; exit 2; }; info XBMC.GetInfoBooleans booleans "$@" ;;
  nav)
    parse_steps "$@"; run_plan; state_line ;;
  shot)
    out=${1:-}
    [[ -n $out ]] || out="$repo/.scratch/shots/$(date +%Y%m%d-%H%M%S).jpg"
    mkdir -p "$(dirname "$out")"
    "$grab" "$out" "${2:-$SHOT_WIDTH}" >/dev/null
    echo "$out" ;;
  sheet)
    [[ $# -ge 2 ]] || { usage >&2; exit 2; }
    out=$1; shift
    # Validate every state before touching Kodi.
    for st in "$@"; do
      [[ $st == *:* ]] || { echo "k.sh: state '$st' needs 'caption: steps'" >&2; exit 1; }
      read -ra words <<<"${st#*:}"
      parse_steps "${words[@]}"
    done
    tmp=$(mktemp -d)
    trap 'rm -rf "$tmp"' EXIT
    tiles=(); n=0
    for st in "$@"; do
      read -ra words <<<"${st#*:}"
      parse_steps "${words[@]}"; run_plan
      sleep "$DELAY"
      shot=$(printf '%s/%02d.png' "$tmp" "$n"); n=$((n + 1))
      "$grab" "$shot" "$SHEET_WIDTH" >/dev/null
      cap=${st%%:*}
      tiles+=(-label "${cap//%/%%}" "$shot")   # montage reads % as an escape
    done
    mkdir -p "$(dirname "$out")"
    montage -background '#111' -fill white -pointsize 20 \
      "${tiles[@]}" -tile "${SHEET_COLS}x" -geometry '+8+8' "$out"
    echo "$out" ;;
  reload) exec "$dev/reload.sh" "$@" ;;
  mode)
    # Through the helper's service, as reload: Addons.ExecuteAddon no longer
    # reaches its script entry.
    [[ ${1:-} =~ ^(light|dark|auto)$ ]] || { echo "k.sh: mode needs light, dark or auto" >&2; exit 2; }
    kodi
    rpc JSONRPC.NotifyAll "$(jq -nc --arg m "$1" '{sender:"script.next.helper",message:"run",data:["mode",$m]}')" >/dev/null
    sleep 2   # on auto the service sets Next.Light by the time of day, maybe later
    info XBMC.GetInfoLabels labels 'Skin.String(Next.Mode)'
    info XBMC.GetInfoBooleans booleans 'Skin.HasSetting(Next.Light)' ;;
  *) echo "k.sh: unknown command '$cmd'" >&2; usage >&2; exit 2 ;;
esac
