# Shared by the dev scripts: Kodi's profile folder and a JSON-RPC client.

repo="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
addons=(skin.next script.next.helper)

find_kodi_home() {
  if [[ -z "${KODI_HOME:-}" ]]; then
    local d
    for d in /mnt/c/Users/*/AppData/Local/Packages/XBMCFoundation.Kodi_*/LocalCache/Roaming/Kodi; do
      [[ -d "$d/addons" ]] && KODI_HOME="$d" && break
    done
  fi
  : "${KODI_HOME:?set KODI_HOME to the Kodi profile folder}"
  [[ -d "$KODI_HOME/addons" ]] || { echo "no addons folder under $KODI_HOME" >&2; exit 1; }
}

load_env() {
  local env="$repo/tools/dev/.env"
  [[ -f "$env" ]] || { echo "missing $env (copy .env.example)" >&2; exit 1; }
  # Values already in the environment win, so KODI_PORT=8081 reaches Kodi 21.
  local -A pre=(); local v
  for v in KODI_USER KODI_PASS KODI_PORT KODI_HOST; do [[ -v $v ]] && pre[$v]=${!v}; done
  set -a; source "$env"; set +a
  for v in "${!pre[@]}"; do printf -v "$v" %s "${pre[$v]}"; done
  : "${KODI_PASS:?KODI_PASS is empty in $env}"
  KODI_USER="${KODI_USER:-kodi}"
  KODI_PORT="${KODI_PORT:-8080}"
  # Under WSL's NAT networking, Windows is the default gateway.
  [[ -n "${KODI_HOST:-}" ]] || KODI_HOST="$(ip route show default | awk '{print $3; exit}')"
}

# rpc METHOD [PARAMS_JSON]: prints the result, or the error and fails.
rpc() {
  local body reply
  body="$(jq -nc --arg m "$1" --argjson p "${2:-{\}}" '{jsonrpc:"2.0",id:1,method:$m,params:$p}')"
  # Credentials go through a config file descriptor, not argv.
  if ! reply="$(curl -sS --fail-with-body --max-time 5 \
      -K <(printf 'user = "%s:%s"\n' "$KODI_USER" "$KODI_PASS") \
      -H 'Content-Type: application/json' -d "$body" \
      "http://$KODI_HOST:$KODI_PORT/jsonrpc")"; then
    echo "$1: request to $KODI_HOST:$KODI_PORT failed${reply:+: ${reply:0:200}}" >&2
    return 1
  fi
  if jq -e 'has("result")' <<<"$reply" >/dev/null 2>&1; then
    jq -c .result <<<"$reply"
  else
    echo "$1: $(jq -c '.error // .' <<<"$reply" 2>/dev/null || echo "${reply:0:200}")" >&2
    return 1
  fi
}

# The NAS MariaDB, for clone-db.sh. Credentials reach the client through a
# defaults file descriptor, not argv.
load_db_env() {
  local env="$repo/tools/dev/.env"
  [[ -f "$env" ]] || { echo "missing $env (copy .env.example)" >&2; exit 1; }
  set -a; source "$env"; set +a
  : "${KODI_DB_HOST:?KODI_DB_HOST is empty in $env}"
  : "${KODI_DB_USER:?KODI_DB_USER is empty in $env}"
  : "${KODI_DB_PASS:?KODI_DB_PASS is empty in $env}"
  KODI_DB_PORT="${KODI_DB_PORT:-3306}"
}

db_cnf() {
  local pass="${KODI_DB_PASS//\\/\\\\}"
  pass="${pass//\"/\\\"}"
  printf '[client]\nuser=%s\npassword="%s"\nhost=%s\nport=%s\n' \
    "$KODI_DB_USER" "$pass" "$KODI_DB_HOST" "$KODI_DB_PORT"
}
# --defaults-file, not -extra-file: no other option file may redirect us.
sql()  { mariadb      --defaults-file=<(db_cnf) --connect-timeout=10 "$@"; }
dump() { mariadb-dump --defaults-file=<(db_cnf) "$@"; }
