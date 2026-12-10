#!/usr/bin/env bash
# Builds the keyboard and number pad's control glyphs (next/key_*.png):
# Phosphor drawn white on a clear square at the size the keys show them, so
# the skin tints them. They are images rather than icon-font labels because
# shift, caps and symbols are radio buttons, and only a radio button's state
# images change with the toggle: the Fill weight marks a toggle that is on.
set -euo pipefail
export LC_ALL=C.UTF-8
here="$(cd "$(dirname "$0")" && pwd)"
out="$here/../../skin.next/media/next"
fonts="$here/../../skin.next/fonts"
size=40              # canvas side and glyph size in px, as drawn at 1080p

glyph() {  # glyph WEIGHT CODEPOINT OUT
  convert -size "${size}x${size}" xc:none -font "$fonts/Phosphor-$1.ttf" \
    -pointsize "$size" -fill white -gravity center -annotate +0+0 "$(printf "\\u$2")" \
    -define png:color-type=6 -define png:exclude-chunks=date,time "$out/$3"
}
glyph Bold e52e key_shift.png
glyph Fill e52e key_shift_on.png
glyph Bold e522 key_caps.png
glyph Fill e522 key_caps_on.png
glyph Bold e2a2 key_symbols.png
glyph Bold e6ee key_letters.png
glyph Bold e138 key_left.png
glyph Bold e13a key_right.png
glyph Bold e0ae key_backspace.png
