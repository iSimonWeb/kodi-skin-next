#!/usr/bin/env bash
# Builds the white masks for rounded cards: for each card shape (poster,
# landscape, square) a diffuse mask at the card's on-screen size and the focus
# ring that hugs it, plus a mask for the bottom strip of status icons on
# posters. Edges are antialiased from a signed distance, so a card's edge and
# its ring's inner edge are exact complements and leave no seam.
set -euo pipefail
out="$(cd "$(dirname "$0")/../.." && pwd)/skin.next/media/next"
pw=250      # poster width and height on screen, at 1080p (Phase 0 spike rows)
ph=375
hw=216      # Home's poster rows (PLAN §4.3)
hh=324
radius=14   # poster corner radius
lw=400      # landscape width, height and corner radius
lh=225
lradius=18
sw=250      # square side and corner radius
sradius=14
ring=4      # ring thickness; its outer radius is the card's radius + ring
strip=50    # height of the status strip along the poster's bottom edge
mkdir -p "$out"

# sdf VAR W H INSET R [DY]: sets VAR to the distance from each pixel centre
# (shifted down by DY) to a W x H rounded rect inset by INSET, negative inside.
sdf() {
  local dy="${6:-0}"
  echo "qx=abs(i+0.5-$2/2)-($2/2-$4-$5); qy=abs(j+$dy+0.5-$3/2)-($3/2-$4-$5);" \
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

card poster $pw $ph $radius
card poster216 $hw $hh $radius
card landscape $lw $lh $lradius
card square $sw $sw $sradius

# The strip is the bottom of the poster mask, so its corners match.
white poster_mask_strip $pw $strip \
  "$(sdf d $pw $ph 0 $radius $((ph - strip))) min(max(0.5-d,0),1)"

# Discs and a ring for the skin settings page: swatches, dots, toggles, and
# pills drawn as a disc stretched with border="D/2". Each is drawn at the size
# it shows at, so nothing is scaled.
disc() {
  white "disc$1" "$1" "$1" "$(sdf d "$1" "$1" 0 $(($1 / 2))) min(max(0.5-d,0),1)"
}
for d in 6 8 16 20 24 28 36 44 60 64 72 88; do disc $d; done
# The swatch's focus ring: 11 px outside an 88 px swatch, 4 px thick.
white ring110 110 110 \
  "$(sdf outer 110 110 0 55) $(sdf inner 110 110 4 51)
   min(max(0.5-outer,0),1)*min(max(0.5+inner,0),1)"
