#!/usr/bin/env bash
# Builds the settings rows' textures, white for the skin to tint.
# next/setting_focus.png: the focused row, one texture because Kodi's
# setting controls take one: a faint plate with the dialogs' 6 px bar at its
# left edge, so tinted with the accent it reads as NextDialogRowFocus does.
# Stretched with border 24: the bar runs through the middle band.
# next/slider_track.png: the slider's 8 px track centred in the 24 px the
# nib needs, as Kodi scales the nib by the track texture's height.
# next/setting_divider.png: the line Kodi puts between groups of settings,
# 2 px near the top of a 40 px strip, so the group's title below it gets room.
# next/colour_swatch.png: a colour setting's 32 px dot, 16 px clear on its
# left, as Kodi ends the hex right where the swatch starts.
set -euo pipefail
out="$(cd "$(dirname "$0")/../.." && pwd)/skin.next/media/next"
plate=0.16   # the plate's alpha under the accent

convert -size 64x80 xc:none -fill "rgba(255,255,255,$plate)" \
  -draw "roundrectangle 0,0 63,79 12,12" \
  -fill white -draw "roundrectangle 0,16 5,63 3,3" "$out/setting_focus.png"

convert -size 48x24 xc:none -fill white \
  -draw "roundrectangle 0,8 47,15 4,4" "$out/slider_track.png"

convert -size 48x32 xc:none -fill white \
  -draw "circle 31.5,15.5 31.5,0" "$out/colour_swatch.png"

convert -size 4x40 xc:none -fill white -draw "rectangle 0,8 3,9" \
  -define png:color-type=4 "$out/setting_divider.png"
