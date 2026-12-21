#!/usr/bin/env bash
# Draws Kodi's Default* images in skin.next/media (folders, add-on types,
# genres, sources) as Phosphor Bold glyphs, from the table in
# default_icons.txt. Each image keeps its canvas; the glyph is white on a
# clear background, centred, its em a share of the canvas's shorter side.
# White serves light and dark: NextCardLogoTint inks a Default* icon in
# NextDim on a light seat. An image the skin only shows as an untinted
# fallback takes its ink from the table instead, dim enough for either seat.
# The skin's subset fonts lack most of these glyphs, so this fetches the
# pinned @phosphor-icons/web release as build_icons.sh does (PHOSPHOR_TGZ
# points it at a tarball on disk) and looks each glyph up by name, so a
# name missing upstream fails the build rather than drawing the wrong icon.
set -euo pipefail
export LC_ALL=C.UTF-8
command -v convert >/dev/null \
  || { echo "convert not found: install ImageMagick" >&2; exit 1; }
here="$(cd "$(dirname "$0")" && pwd)"
out="$here/../../skin.next/media"
version=2.1.2
url="https://registry.npmjs.org/@phosphor-icons/web/-/web-$version.tgz"
sha512="rPAR9o/bEcp4Cw4DEeZHXf+nlGCMNGkNDRizYHM47NLxz9vvEHp/Tt6FMK1NcWadzw/pFDPnRBGi/ofRya958A=="
em=0.65              # the glyph's em, as a share of the shorter side

tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
tgz="${PHOSPHOR_TGZ:-$tmp/phosphor.tgz}"
[[ -n "${PHOSPHOR_TGZ:-}" ]] || curl -sSfL -o "$tgz" "$url"
[[ "$(openssl dgst -sha512 -binary "$tgz" | base64 -w0)" == "$sha512" ]] \
  || { echo "phosphor $version: hash mismatch" >&2; exit 1; }
tar -xzf "$tgz" -C "$tmp" --no-same-owner package/src/bold
css="$tmp/package/src/bold/style.css"
font="$tmp/package/src/bold/Phosphor-Bold.ttf"

# Every image is drawn in $tmp first, so a failure leaves media/ as it was.
mkdir "$tmp/png"
while read -r line; do
  read -r name glyph ink _ <<<"${line%$'\r'}"
  [[ -z "$name" || "$name" == \#* ]] && continue
  [[ -f "$out/$name.png" ]] || { echo "$name.png is not in media" >&2; exit 1; }
  cp=$(grep -A1 -F ".ph-bold.ph-$glyph:before {" "$css" \
    | grep -oP 'content: "\\\K[0-9a-f]+' || true)
  [[ -n "$cp" ]] || { echo "$glyph is not in Phosphor $version" >&2; exit 1; }
  read -r w h <<<"$(identify -format '%w %h' "$out/$name.png")"
  size=$(awk -v w="$w" -v h="$h" -v em="$em" \
    'BEGIN { printf "%d", (w < h ? w : h) * em }')
  convert -size "${w}x${h}" xc:none -font "$font" -pointsize "$size" \
    -fill "${ink:-white}" -gravity center -annotate +0+0 "$(printf "\\u$cp")" \
    -define png:color-type=6 -define png:exclude-chunk=tEXt,zTXt,iTXt,tIME \
    "$tmp/png/$name.png"
done < "$here/default_icons.txt"
cp "$tmp/png/"*.png "$out/"
