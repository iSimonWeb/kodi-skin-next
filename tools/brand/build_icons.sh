#!/usr/bin/env bash
# Builds the icon fonts: Phosphor's Bold and Fill weights, subset to the
# glyphs listed in icons.txt, into skin.next/fonts beside Phosphor's licence.
# It fetches the pinned @phosphor-icons/web release and checks its hash;
# PHOSPHOR_TGZ points it at a tarball already on disk instead. Each name in
# icons.txt is checked against the release's stylesheets, so a codepoint that
# moved upstream fails the build rather than drawing the wrong icon.
# The committed fonts came from fonttools 4.46.0; another version may subset
# to different bytes.
set -euo pipefail
command -v pyftsubset >/dev/null \
  || { echo "pyftsubset not found: install fonttools" >&2; exit 1; }
here="$(cd "$(dirname "$0")" && pwd)"
out="$here/../../skin.next/fonts"
version=2.1.2
url="https://registry.npmjs.org/@phosphor-icons/web/-/web-$version.tgz"
sha512="rPAR9o/bEcp4Cw4DEeZHXf+nlGCMNGkNDRizYHM47NLxz9vvEHp/Tt6FMK1NcWadzw/pFDPnRBGi/ofRya958A=="

tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
tgz="${PHOSPHOR_TGZ:-$tmp/phosphor.tgz}"
[[ -n "${PHOSPHOR_TGZ:-}" ]] || curl -sSfL -o "$tgz" "$url"
[[ "$(openssl dgst -sha512 -binary "$tgz" | base64 -w0)" == "$sha512" ]] \
  || { echo "phosphor $version: hash mismatch" >&2; exit 1; }
src="$tmp/src"
mkdir "$src"
tar -xzf "$tgz" -C "$src" --no-same-owner \
  package/LICENSE package/src/bold package/src/fill
src="$src/package"

# The unicodes list, from the non-comment lines of icons.txt.
unicodes=()
while read -r line; do
  read -r name cp _ <<<"${line%$'\r'}"
  [[ -z "$name" || "$name" == \#* ]] && continue
  for w in bold fill; do
    grep -A1 -F ".ph-$w.ph-$name:before {" "$src/src/$w/style.css" \
      | grep -qF "content: \"\\$cp\";" \
      || { echo "$name is not U+$cp in Phosphor $w $version" >&2; exit 1; }
  done
  unicodes+=("U+$cp")
done < "$here/icons.txt"

# Both weights are built in $tmp first, so a failure leaves fonts/ as it was.
for w in Bold Fill; do
  # No GSUB: Phosphor's ligatures map icon names to glyphs, and we address
  # glyphs by codepoint only. The timestamp stays as shipped, so reruns match.
  (cd "$tmp" && pyftsubset "$src/src/${w,,}/Phosphor-$w.ttf" \
    --unicodes="$(IFS=,; echo "${unicodes[*]}")" \
    --layout-features= --drop-tables+=GSUB --notdef-outline --name-IDs='*' \
    --output-file="$tmp/Phosphor-$w.ttf")
done
mkdir -p "$out"
cp "$tmp/Phosphor-Bold.ttf" "$tmp/Phosphor-Fill.ttf" "$out/"
cp "$src/LICENSE" "$out/phosphor_license.txt"
