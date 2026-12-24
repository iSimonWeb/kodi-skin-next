#!/usr/bin/env bash
# Publishes the committed versions to our Kodi repository: builds the zips and
# the site, and replaces the gh-pages branch GitHub serves at
# kodi.madebysimon.dev. Every Kodi with our repository add-on then updates
# itself, so nothing goes out without --push; without it the site is only
# built, in dist/site.
# The branch is one commit, replaced each time: old zips would pile up in the
# history, and main has the source of every version.
set -euo pipefail

root=$(git -C "$(dirname "$0")" rev-parse --show-toplevel)
cd "$root"
push=
case "${1:-}" in
	"") ;;
	--push) push=1 ;;
	*) echo "usage: $0 [--push]" >&2; exit 2 ;;
esac

git fetch -q --prune origin
if [[ -n $push ]]; then
	# What we publish must be what the public source says.
	[[ -z $(git status --porcelain) ]] || { echo "commit or drop local changes first" >&2; exit 1; }
	for addon in skin.next script.next.helper; do
		version=$(grep -oP "<addon id=\"$addon\" version=\"\K[0-9.]+" "$addon/addon.xml") \
			|| { echo "no version in $addon/addon.xml" >&2; exit 1; }
		grep -qF "<news>$version:" "$addon/addon.xml" || { echo "write $version's What's new in $addon/addon.xml" >&2; exit 1; }
	done
	[[ $(git rev-parse HEAD) == $(git rev-parse origin/main) ]] || { echo "push main first" >&2; exit 1; }
fi

mapfile -t zips < <(tools/dev/package.sh | grep '\.zip$')
[[ ${#zips[@]} -eq 3 ]] || { echo "expected three zips, got ${#zips[@]}" >&2; exit 1; }

site="$root/dist/site"
rm -rf "$root/dist/site"
mkdir -p "$site"
parent=$(git rev-parse -q --verify origin/gh-pages || true)
[[ -z $parent ]] || git archive "$parent" | tar -x -C "$site"
python3 tools/release/build_site.py "$site" "${zips[@]}"
echo "built $site"
[[ -n $push ]] || exit 0

index=$(mktemp -u)
trap 'rm -f "$index"' EXIT
GIT_INDEX_FILE="$index" git --work-tree="$site" add -A -f .
tree=$(GIT_INDEX_FILE="$index" git write-tree)
commit=$(git commit-tree "$tree" -m "publish: $(basename -a "${zips[@]}" | sed 's/\.zip$//' | paste -sd' ')")
# The lease stops us from replacing a publish made from elsewhere since the fetch.
git push -q --force-with-lease="gh-pages:$parent" origin "$commit:refs/heads/gh-pages"
echo "published ${zips[*]##*/}"
