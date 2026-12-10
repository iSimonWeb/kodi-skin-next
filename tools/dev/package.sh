#!/usr/bin/env bash
# Zips the skin and its helper for Kodi's "Install from zip file", named
# after each add-on's version, into dist/. Built from the committed tree
# (git archive), so local edits, caches and scratch files stay out.
# Install the helper's zip first: the skin requires it, and Kodi can't fetch
# it from a repository. Kodi fetches the helper's own dependency
# (script.module.pil) from the official repository.
set -euo pipefail

root=$(git -C "$(dirname "$0")" rev-parse --show-toplevel)
cd "$root"
mkdir -p dist

if ! git diff --quiet HEAD -- skin.next script.next.helper; then
	echo "note: uncommitted changes in the add-ons are not in the zips" >&2
fi

for addon in script.next.helper skin.next; do
	version=$(grep -oP "<addon id=\"$addon\" version=\"\K[0-9.]+" "$addon/addon.xml")
	out="dist/$addon-$version.zip"
	git archive --format=zip -o "$out" HEAD "$addon"
	echo "$out"
done
