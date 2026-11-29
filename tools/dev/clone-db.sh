#!/usr/bin/env bash
# Copy the live Kodi 21 databases on the NAS into Kodi21Test* copies for the
# portable Kodi 21 test install. The live databases are only read: one
# --single-transaction snapshot each, which is consistent because every table
# is InnoDB (checked first). Run it while the other devices are idle, since the
# snapshot holds metadata locks. --replace rebuilds existing copies.
set -euo pipefail
source "$(dirname "$0")/lib.sh"
load_db_env

pairs=("KodiVideos131 Kodi21TestVideos131" "KodiMusic83 Kodi21TestMusic83")
copy_prefix=Kodi21Test
replace=false
case "${1:-}" in
  "") ;;
  --replace) replace=true ;;
  *) echo "usage: $0 [--replace]" >&2; exit 2 ;;
esac

die() { echo "$*" >&2; exit 1; }
count() { sql -N -e "$1"; }

# Only ever drop or create a copy, never anything else this user can reach.
drop_copy() {
  [[ "$1" == "$copy_prefix"* ]] || die "refusing to drop $1"
  sql -e "DROP DATABASE IF EXISTS \`$1\`"
}

building=""
trap '[[ -n "$building" ]] && { echo "dropping incomplete $building" >&2; drop_copy "$building"; }' EXIT

for pair in "${pairs[@]}"; do
  read -r src dst <<<"$pair"
  [[ "$dst" == "$copy_prefix"* && "$src" != "$copy_prefix"* && "$src" != "$dst" ]] \
    || die "bad pair: $src -> $dst"

  # Check the source before touching anything.
  read -r charset collation < <(sql -N -e "SELECT default_character_set_name, default_collation_name FROM information_schema.schemata WHERE schema_name='$src'") \
    || die "$src not found"
  [[ "$(count "SELECT COUNT(*) FROM information_schema.tables WHERE table_schema='$src' AND table_type='BASE TABLE' AND engine<>'InnoDB'")" == 0 ]] \
    || die "$src has non-InnoDB tables, so a snapshot would not be consistent"

  if [[ "$(count "SELECT COUNT(*) FROM information_schema.schemata WHERE schema_name='$dst'")" != 0 ]]; then
    $replace || die "$dst already exists (use --replace)"
    drop_copy "$dst"
  fi

  building="$dst"
  sql -e "CREATE DATABASE \`$dst\` CHARACTER SET $charset COLLATE $collation"
  # View, trigger and routine bodies can name their schema; point them at the copy.
  dump --single-transaction --skip-lock-tables --triggers --routines "$src" \
    | sed "s/\`$src\`\./\`$dst\`./g" \
    | sql "$dst"

  # Anything in the copy that still names the source could read or write the
  # live database, so it must not survive.
  leaks="$(count "SELECT
    (SELECT COUNT(*) FROM information_schema.views    WHERE table_schema='$dst'   AND view_definition    LIKE '%$src%')
  + (SELECT COUNT(*) FROM information_schema.triggers WHERE trigger_schema='$dst' AND action_statement   LIKE '%$src%')
  + (SELECT COUNT(*) FROM information_schema.routines WHERE routine_schema='$dst' AND routine_definition LIKE '%$src%')")"
  [[ "$leaks" == 0 ]] || die "$dst: $leaks views, triggers or routines still reference $src"

  building=""
  echo "$src -> $dst: $(count "SELECT COUNT(*) FROM information_schema.tables WHERE table_schema='$dst'") tables and views"
done
