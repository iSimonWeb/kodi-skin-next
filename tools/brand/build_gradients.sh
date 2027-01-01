#!/usr/bin/env bash
# Builds the white gradients the skin tints: the home backdrop's glows, the hero
# fanart's fade and the player's bottom gradient.
# Each is white with an alpha falloff; the skin applies colordiffuse.
set -euo pipefail
out="$(cd "$(dirname "$0")/../.." && pwd)/skin.next/media/next"
w=960
h=540
reach=750    # falloff radius in pixels, measured from the corner
power=1.3    # higher keeps the glow tighter to the corner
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

glow bias_glow_tr $((w - 1)) 0
glow bias_glow_bl 0 $((h - 1))
# The top-right one's alpha alone, small, for the helper to bake the glows in a
# title's colours into one picture (script.next.helper's glows.py), which turns
# it round for the other corner.
convert "$out/bias_glow_tr.png" -alpha extract -resize 480x270! -depth 8 -strip \
  "$out/../../../script.next.helper/resources/media/glow-mask.png"

# The hero fanart's diffuse mask: opaque right of centre, falling to `hero_floor`
# under the text column on the left, to `hero_top` under the top bar and to
# nothing at the bottom, so the bias glow and the room show through wherever
# the bar, the hero's text and the first row sit.
hero_floor=0.12
hero_top=0.25
hero_x0=0.22   # horizontal ramp, as a share of the width
hero_x1=0.68
hero_t0=0.04   # top ramp
hero_t1=0.3
hero_y0=0.55   # bottom ramp
hero_y1=1.0
convert -size "${w}x${h}" xc:black -depth 16 \
  -fx "sx=min(max((i/w-$hero_x0)/($hero_x1-$hero_x0),0),1); sy=min(max((j/h-$hero_y0)/($hero_y1-$hero_y0),0),1);
       st=min(max((j/h-$hero_t0)/($hero_t1-$hero_t0),0),1);
       ($hero_floor+(1-$hero_floor)*sx*sx*(3-2*sx))*($hero_top+(1-$hero_top)*st*st*(3-2*st))*(1-sy*sy*(3-2*sy))" \
  -colorspace Gray -alpha off "$out/hero_fade.mask.png"
convert -size "${w}x${h}" xc:white "$out/hero_fade.mask.png" \
  -compose CopyOpacity -composite "$out/hero_fade.png"
rm "$out/hero_fade.mask.png"

# The player's bottom gradient: white, alpha 0 at the top edge rising along a
# smoothstep to full alpha at `osd_full` (70%) of the height and staying there,
# so it has no visible top edge and the bottom rows sit on the full darkness.
# The OSD draws it 440 px high with colordiffuse black at 80%, and the seek bar
# alone draws it shorter, and Home's light wash draws it upside down. It is
# wide, not one column: Kodi 21 samples half a texel past the right edge into
# transparency, so a narrow strip stretched across the screen fades out there.
osd_w=256
osd_h=440
osd_full=0.7
convert -size "${osd_w}x${osd_h}" xc:black -depth 16 \
  -fx "ty=min((j+0.5)/h/$osd_full,1); ty*ty*(3-2*ty)" \
  -colorspace Gray -alpha off "$out/osd_fade.mask.png"
convert -size "${osd_w}x${osd_h}" xc:white "$out/osd_fade.mask.png" \
  -compose CopyOpacity -composite "$out/osd_fade.png"
rm "$out/osd_fade.mask.png"
