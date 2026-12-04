#!/usr/bin/env bash
# Builds the spin controls' arrows (next/caret_up.png, next/caret_down.png),
# white for the skin to tint: Phosphor Bold's caret, drawn from its 256 grid
# at twice the 24 px the spins show it at, so it matches the icon font.
set -euo pipefail
out="$(cd "$(dirname "$0")/../.." && pwd)/skin.next/media/next"
size=48
s=$(awk "BEGIN { print $size / 256 }")    # Phosphor's grid to pixels
stroke=$(awk "BEGIN { print 24 * $s }")   # Bold's stroke width
p() { awk "BEGIN { print $1 * $s }"; }

caret() {   # caret NAME Y_ENDS Y_TIP
  convert -size "${size}x${size}" xc:none -fill none -stroke white \
    -strokewidth "$stroke" -draw "stroke-linecap round stroke-linejoin round \
      polyline $(p 48),$(p "$2") $(p 128),$(p "$3") $(p 208),$(p "$2")" \
    "$out/$1.png"
}
caret caret_up 160 80
caret caret_down 96 176
# The settings spins step a value left and right, so they point sideways.
caret_x() {   # caret_x NAME X_ENDS X_TIP
  convert -size "${size}x${size}" xc:none -fill none -stroke white \
    -strokewidth "$stroke" -draw "stroke-linecap round stroke-linejoin round \
      polyline $(p "$2"),$(p 48) $(p "$3"),$(p 128) $(p "$2"),$(p 208)" \
    "$out/$1.png"
}
caret_x caret_left 160 80
caret_x caret_right 96 176
