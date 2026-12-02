#!/usr/bin/env bash
# Builds the library's room glows: soft discs of white the skin tints with the
# room's wash, over the bias backdrop, so the title and rail, the clock and the
# info panel each sit on a pool of room instead of a straight gradient's box.
# Coordinates are the 16:10 canvas's (1920x1200). Each texture is its glow's
# crop at half size, which Kodi scales up, taken big enough that the glow is
# gone at every crop edge facing into the screen: the views are left-anchored,
# so on wider canvases (up to 2560) and taller ones (up to 1440) the glows stay
# on the clock and the panel and fade out instead of ending in a line. Alpha is
# solid inside r0, then falls as (1-t^2)^2 to nothing at r, with no slope at
# either end so no edge shows; a triangular dither of one step, seeded so a
# rebuild is byte-stable, breaks up the 8-bit bands.
set -euo pipefail
out="$(cd "$(dirname "$0")/../.." && pwd)/skin.next/media/next"
scale=2   # texture pixels are this many screen pixels
seed=1    # the dither's seed
mkdir -p "$out"

# glow NAME X Y W H CX CY R0 R PEAK [TALL]: NAME.png covers the screen rect
# X,Y W x H; the disc centres on CX,CY (screen pixels, may lie off the crop),
# its alpha peaks at PEAK, and TALL stretches it down into an ellipse.
glow() {
  local w=$(($4 / scale)) h=$(($5 / scale))
  convert -limit thread 1 -seed "$seed" -size "${w}x${h}" xc:black -depth 16 \
    -fx "dd=hypot(($2+(i+0.5)*$scale)-$6,(($3+(j+0.5)*$scale)-$7)/${11:-1});
         tt=min(max((dd-$8)/($9-$8),0),1); aa=${10}*(1-tt*tt)^2;
         min(max(aa+(aa>0)*(rand()+rand()-1)/255,0),1)" \
    -colorspace Gray -alpha off "$out/$1.mask.png"
  convert -size "${w}x${h}" xc:white "$out/$1.mask.png" \
    -compose CopyOpacity -composite -depth 8 \
    -define png:color-type=4 -strip "$out/$1.png"
  rm "$out/$1.mask.png"
}

# Top left, behind the title and the rail, reaching down the List's rows; the
# skin anchors it to the top, and it is gone by the 4:3 canvas's bottom (1440).
glow glow_tl 0 0 1240 1440 220 120 120 1020 0.9 1.25
# Top right, smaller and fainter, behind the clock; anchored to the top.
glow glow_tr 1100 0 1380 780 1790 80 40 680 0.65
# Bottom right, behind the info panel, reaching up into the clock's; the skin
# anchors it to the bottom, so its crop starts above the canvas, where it ends.
glow glow_br 520 -260 2040 1460 1620 840 360 1100 0.9
