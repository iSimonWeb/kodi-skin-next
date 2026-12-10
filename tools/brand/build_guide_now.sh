#!/usr/bin/env bash
# Builds the guide's now line (next/epg_now.png): the epggrid stretches its
# progress texture from the grid's start to the current time, so the texture
# is a faint wash over what has aired, ending in a solid line. The skin draws
# it with border="0,0,3,0" so the line keeps its width, and tints it.
set -euo pipefail
out="$(cd "$(dirname "$0")/../.." && pwd)/skin.next/media/next"
w=16     # texture width; the last `line` columns are the line
h=8
line=3
wash=0.07  # the wash's alpha
convert -size "${w}x${h}" xc:black -depth 8 \
  -fx "i>=$((w - line)) ? 1 : $wash" -colorspace Gray -alpha off "$out/epg_now.alpha.png"
convert -size "${w}x${h}" xc:white "$out/epg_now.alpha.png" \
  -compose CopyOpacity -composite "$out/epg_now.png"
rm "$out/epg_now.alpha.png"
