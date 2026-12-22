#!/usr/bin/env bash
# Builds the white masks for rounded cards: for each card shape (poster,
# landscape, square) a diffuse mask at the card's on-screen size and the focus
# ring that hugs it. Edges are antialiased from a signed distance, so a card's
# edge and its ring's inner edge are exact complements and leave no seam.
set -euo pipefail
out="$(cd "$(dirname "$0")/../.." && pwd)/skin.next/media/next"
pw=216      # poster width and height on screen, at 1080p (PLAN §4.3)
ph=324
radius=14   # poster corner radius
lw=400      # landscape width, height and corner radius
lh=225
lradius=18
sw=250      # square side and corner radius
sradius=14
cw=160      # cast portrait: a disc, its radius half its side
tw=72       # a notification's art
ring=4      # ring thickness; its outer radius is the card's radius + ring
mkdir -p "$out"

# sdf VAR W H INSET R: sets VAR to the distance from each pixel centre to a
# W x H rounded rect inset by INSET, negative inside.
sdf() {
  echo "qx=abs(i+0.5-$2/2)-($2/2-$4-$5); qy=abs(j+0.5-$3/2)-($3/2-$4-$5);" \
       "$1=hypot(max(qx,0),max(qy,0))+min(max(qx,qy),0)-$5;"
}

# white NAME W H ALPHA_FX: a white image whose alpha is ALPHA_FX.
white() {
  convert -size "${2}x${3}" xc:black -depth 16 -fx "$4" \
    -colorspace Gray -alpha off "$out/$1.alpha.png"
  convert -size "${2}x${3}" xc:white "$out/$1.alpha.png" \
    -compose CopyOpacity -composite "$out/$1.png"
  rm "$out/$1.alpha.png"
}

# card NAME W H R: NAME_mask.png, a W x H rounded rect of radius R, and
# NAME_ring.png, a ring of width `ring` around it (outer radius R + ring).
card() {
  white "$1_mask" "$2" "$3" "$(sdf d "$2" "$3" 0 "$4") min(max(0.5-d,0),1)"
  local rw=$(($2 + 2 * ring)) rh=$(($3 + 2 * ring))
  white "$1_ring" $rw $rh \
    "$(sdf outer $rw $rh 0 $(($4 + ring))) $(sdf inner $rw $rh $ring "$4")
     min(max(0.5-outer,0),1)*min(max(0.5+inner,0),1)"
}

card poster216 $pw $ph $radius
card landscape $lw $lh $lradius
card square $sw $sw $sradius
card cast $cw $cw $((cw / 2))
# A notification's art: the square card's radius, drawn at the toast's size.
white toast_mask $tw $tw "$(sdf d $tw $tw 0 $sradius) min(max(0.5-d,0),1)"

# Discs and a ring for the skin settings page and Home: swatches, dots,
# toggles, and pills and panels drawn as a disc stretched with border="D/2".
# Each is drawn at the size it shows at, so nothing is scaled.
disc() {
  white "disc$1" "$1" "$1" "$(sdf d "$1" "$1" 0 $(($1 / 2))) min(max(0.5-d,0),1)"
}
for d in 6 8 16 20 24 28 32 36 44 48 56 60 64 72 88; do disc $d; done
# The swatch's focus ring: 11 px outside an 88 px swatch, 4 px thick.
white ring110 110 110 \
  "$(sdf outer 110 110 0 55) $(sdf inner 110 110 4 51)
   min(max(0.5-outer,0),1)*min(max(0.5+inner,0),1)"

# The dialog button: a 72 px pill inset 8 px across and 14 px down a 112 x 100
# canvas, so the 100 px buttons Estuary's dialogs set edge to edge stand 72
# tall with a 16 px gap; stretched with border="44,50,44,50".
white dialog_pill 112 100 \
  "qx=abs(i+0.5-56)-(56-8-36); qy=abs(j+0.5-50)-(50-14-36);
   d=hypot(max(qx,0),max(qy,0))+min(max(qx,qy),0)-36; min(max(0.5-d,0),1)"
# A key of the keyboard and number pad: a 22 px rounded square inset 8 px in
# a 100 px cell, so keys set edge to edge in a grouplist keep a 16 px gap;
# stretched with border="30" for the wider space and pad keys.
white dialog_key 100 100 "$(sdf d 100 100 8 22) min(max(0.5-d,0),1)"
# The dialog's drop shadow: a 28 px panel corner pulled in 12 px, so the
# shadow already fades under the panel's edge, then falling as (1-t)^3 to
# nothing 64 px past it. Drawn 64 px around the panel and shifted down
# (DialogBackgroundCommons); stretched with border="116".
white dialog_shadow 232 232 \
  "$(sdf d 232 232 76 16) tt=min(max((d+12)/88,0),1); (1-tt)^3"
# The text viewer's scrollbar: a 6 px disc centred in a 24 px wide target,
# stretched down into a round-ended bar with border="0,3,0,3".
white scroll24 24 6 "d=hypot(i+0.5-12,j+0.5-3)-3; min(max(0.5-d,0),1)"
# The game strip's tile (NextGameStrip): a 396 x 223 preview in a 6 px frame
# on a 408 x 235 canvas, rounded as the landscape card (18 px inside, 24 px
# outside). A live preview can't take a mask, so the frame is drawn over it
# and a cap in the band's colour covers all outside the frame's inner edge,
# so nothing under the ring shows through its antialiased outer edge.
white gamestrip_frame 408 235 \
  "$(sdf outer 408 235 0 24) $(sdf inner 408 235 6 18)
   min(max(0.5-outer,0),1)*min(max(0.5+inner,0),1)"
white gamestrip_cap 408 235 "$(sdf d 408 235 6 18) min(max(0.5+d,0),1)"
