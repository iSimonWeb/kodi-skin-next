#!/usr/bin/env bash
# Builds the white gradients the home backdrop tints with the helper's colours.
# Each is white with an alpha falloff; the skin applies colordiffuse.
set -euo pipefail
out="$(cd "$(dirname "$0")/../.." && pwd)/skin.next/media/next"
w=960
h=540
reach=1100   # falloff radius in pixels, measured from the corner
power=1.6    # higher keeps the glow tighter to the corner
mkdir -p "$out"

# glow NAME CORNER_X CORNER_Y: alpha is 1 at the corner and falls to 0 at `reach`.
glow() {
  convert -size "${w}x${h}" xc:black -depth 16 \
    -fx "max(0,1-hypot(i-$2,j-$3)/$reach)^$power" \
    -colorspace Gray -alpha off "$out/$1.mask.png"
  convert -size "${w}x${h}" xc:white "$out/$1.mask.png" \
    -compose CopyOpacity -composite "$out/$1.png"
  rm "$out/$1.mask.png"
}

glow bias_glow_tl 0 0
glow bias_glow_br $((w - 1)) $((h - 1))
