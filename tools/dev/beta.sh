#!/usr/bin/env bash
# A test build of one add-on as it stands in the tree, uncommitted changes
# included, for Kodi's "Install from zip file", and with --tv its installation
# on an Android TV paired with adb. Neither the tree, the index nor the
# version in addon.xml change.
#   beta.sh skin.next 0.91.10~beta1 [--tv]
# TV=host:port names the TV and FROM another folder to build from, as for a
# build with switches in it. Kodi must answer JSON-RPC from other programs.
# A ~betaN sorts below its release and above the version before, so the TV
# moves on by itself once the release is out.
set -euo pipefail

root=$(git -C "$(dirname "$0")" rev-parse --show-toplevel)
cd "$root"
addon=${1:-} version=${2:-} tv=${3:-}
[[ $addon == skin.next || $addon == script.next.helper ]] && [[ $version =~ ^[0-9.]+~beta[0-9]+$ ]] \
	&& [[ -z $tv || $tv == --tv ]] \
	|| { echo "usage: $0 skin.next|script.next.helper X.Y.Z~betaN [--tv]" >&2; exit 2; }
from=${FROM:-$root}

work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
export GIT_INDEX_FILE="$work/index"
git read-tree HEAD
git --work-tree="$from" add -- "$addon"
xml=$(git show ":$addon/addon.xml" \
	| sed "s/\(<addon id=\"$addon\" version=\"\)[^\"]*/\1$version/" | git hash-object -w --stdin)
git update-index --cacheinfo "100644,$xml,$addon/addon.xml"
tree=$(git write-tree)

mkdir -p dist
zip="$addon-${version//\~/-}.zip"
packed=()
if [[ $addon == skin.next ]]; then   # its media packed, as package.sh does
	git archive "$tree" skin.next/media | tar -x -C "$work"
	kodi-TexturePacker -dupecheck -input "$work/skin.next/media" -output "$work/Textures.xbt" >"$work/pack.log" \
		|| { cat "$work/pack.log" >&2; exit 1; }
	python3 -I tools/dev/check_xbt.py "$work/Textures.xbt" "$work/skin.next/media"
	packed=(--prefix=skin.next/media/ --add-file="$work/Textures.xbt" --prefix=)
fi
git archive --format=zip -o "dist/$zip" "${packed[@]}" "$tree" -- "$addon" \
	':(exclude,glob)skin.next/media/**/*.png' ':(exclude,glob)skin.next/media/**/*.jpg' \
	':(exclude,glob)skin.next/media/**/*.gif'
echo "dist/$zip"
[[ -n $tv ]] || exit 0

: "${TV:?set TV to the host:port that adb is paired with}"
RPC_PORT=19090   # here, forwarded to the TV's 9090
adb -s "$TV" forward "tcp:$RPC_PORT" tcp:9090 >/dev/null
r() { RPC_PORT=$RPC_PORT python3 -I tools/dev/tv_rpc.py "$@"; }
row() { # row LIST NAME: focus moves down LIST to the row that starts with NAME
	local label
	for _ in $(seq 40); do
		label=$(r lbl "Container($1).ListItem.Label" | cut -d= -f2-)
		[[ $label == "$2"* ]] && return
		r Input.Down >/dev/null; sleep .15
	done
	echo "no row '$2', the last was '$label'" >&2; exit 1
}
adb -s "$TV" push "dist/$zip" /sdcard/Download/ >/dev/null
trap 'rm -rf "$work"; adb -s "$TV" shell rm -f "/sdcard/Download/$zip"' EXIT
r GUI.ActivateWindow '{"window":"addonbrowser"}' >/dev/null; sleep 2
row 5200 "Install from zip"; r Input.Select >/dev/null; sleep 2
row 450 "External storage"; r Input.Select >/dev/null; sleep 1.2
row 450 Download; r Input.Select >/dev/null; sleep 1.2
row 450 "$zip"; r Input.Select >/dev/null
for _ in $(seq 40); do
	sleep 1
	now=$(r lbl "System.AddonVersion($addon)" 2>/dev/null | cut -d= -f2-) || now=
	[[ $now == "$version" ]] && { sleep 3; echo "$addon $now is on the TV"; exit 0; }
done
echo "the TV still has $addon $now" >&2; exit 1
