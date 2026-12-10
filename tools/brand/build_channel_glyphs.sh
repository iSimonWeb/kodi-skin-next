#!/usr/bin/env bash
# Builds the stand-ins for a channel without a logo (next/channel_tv.png,
# next/channel_radio.png): Phosphor's television and radio, dim on a clear
# canvas shaped like the logo box, so a tile shows the glyph small at its
# centre. They are the logo image's fallback rather than a glyph under it,
# since a logo with a clear background would let a glyph underneath show
# through. The ink is baked in: the skin can't tint a fallback alone.
set -euo pipefail
export LC_ALL=C.UTF-8
here="$(cd "$(dirname "$0")" && pwd)"
out="$here/../../skin.next/media/next"
font="$here/../../skin.next/fonts/Phosphor-Bold.ttf"
w=228 h=120          # the logo box's shape, at twice a row tile's size
size=72              # glyph size in points on that canvas
ink="rgba(154,157,171,0.55)"

glyph() {  # glyph CODEPOINT OUT
  convert -size "${w}x${h}" xc:none -font "$font" -pointsize "$size" \
    -fill "$ink" -gravity center -annotate +0+0 "$(printf "\\u$1")" \
    -define png:color-type=6 -define png:exclude-chunks=date,time "$out/$2"
}
glyph e754 channel_tv.png
glyph e77e channel_radio.png
