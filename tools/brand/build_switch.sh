#!/usr/bin/env bash
# Builds the settings switch (next/switch_on.png, next/switch_off.png), white
# for the skin to tint. On is a solid track with the knob cut out, so the row
# behind shows through as the knob; off is a faint track under a solid knob.
# Drawn at twice the 64 by 36 the radio buttons show it at.
set -euo pipefail
out="$(cd "$(dirname "$0")/../.." && pwd)/skin.next/media/next"
w=128 h=72 r=36     # track size and corner radius
knob=26             # knob radius
track_off=0.3       # the off track's alpha
cy=$((h / 2))

# On: the track, minus the knob at the right end.
convert -size "${w}x${h}" xc:none -fill white \
  -draw "roundrectangle 0,0 $((w - 1)),$((h - 1)) $r,$r" \
  \( -size "${w}x${h}" xc:none -fill white \
     -draw "circle $((w - r)),$cy $((w - r)),$((cy - knob))" \) \
  -compose DstOut -composite "$out/switch_on.png"

# Off: the faint track, with the knob at the left end on top.
convert -size "${w}x${h}" xc:none -fill "rgba(255,255,255,$track_off)" \
  -draw "roundrectangle 0,0 $((w - 1)),$((h - 1)) $r,$r" \
  -fill white -draw "circle $r,$cy $r,$((cy - knob))" "$out/switch_off.png"
