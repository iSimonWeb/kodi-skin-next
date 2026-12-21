#!/usr/bin/env bash
# Zips the skin, its helper and our repository add-on, named after each
# add-on's version, into dist/, for tools/release/publish.sh or for Kodi's
# "Install from zip file". Built from the committed tree (git archive), so
# local edits, caches and scratch files stay out.
# The skin's media goes in packed, as media/Textures.xbt, without the loose
# files the dev loop uses. Animated .apng files stay loose: the packer has no
# reader for them, and Kodi looks on disk for what the pack lacks.
# By hand, install the helper's zip before the skin's, which requires it. Kodi
# fetches the helper's own dependency (script.module.pil) from the official
# repository.
set -euo pipefail

# The format every Kodi we support reads. Kodi 21 opens no other, and Kodi
# 22's own packer writes a newer one, so a changed packer must stop us here.
XBT_FORMAT=XBTF2

root=$(git -C "$(dirname "$0")" rev-parse --show-toplevel)
cd "$root"
mkdir -p dist

if ! command -v kodi-TexturePacker >/dev/null; then
	echo "kodi-TexturePacker is missing: sudo apt install kodi-tools-texturepacker" >&2
	exit 1
fi
if ! git diff --quiet HEAD -- skin.next script.next.helper repository.next; then
	echo "note: uncommitted changes in the add-ons are not in the zips" >&2
fi

work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT

git archive HEAD skin.next/media | tar -x -C "$work"
xbt="$work/Textures.xbt"
kodi-TexturePacker -dupecheck -input "$work/skin.next/media" -output "$xbt" >"$work/pack.log" \
	|| { cat "$work/pack.log" >&2; exit 1; }
if [[ $(head -c ${#XBT_FORMAT} "$xbt") != "$XBT_FORMAT" ]]; then
	echo "Textures.xbt is not in format $XBT_FORMAT, the one Kodi 21 reads" >&2
	exit 1
fi

# The packer skips an image it can't read and still succeeds.
python3 -I "$root/tools/dev/check_xbt.py" "$xbt" "$work/skin.next/media"

for addon in script.next.helper skin.next repository.next; do
	version=$(grep -oP "<addon id=\"$addon\" version=\"\K[0-9.]+" "$addon/addon.xml")
	out="dist/$addon-$version.zip"
	packed=()
	[[ $addon == skin.next ]] && packed=(--prefix=skin.next/media/ --add-file="$xbt" --prefix=)
	git archive --format=zip -o "$out" "${packed[@]}" HEAD -- "$addon" \
		':(exclude,glob)skin.next/media/**/*.png' \
		':(exclude,glob)skin.next/media/**/*.jpg' \
		':(exclude,glob)skin.next/media/**/*.gif'
	echo "$out"
done
