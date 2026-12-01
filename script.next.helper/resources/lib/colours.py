# SPDX-License-Identifier: GPL-2.0-only
"""Pick a two-colour bias pair from a piece of art."""
import colorsys
import io
import itertools
import math

from PIL import Image

from resources.lib.accent import contrast

# Image.open imports Pillow's format plugins on its first call, which took
# longer than the extraction itself. Pay that when the service starts instead.
Image.preinit()

SAMPLE_SIZE = 64          # longest side after thumbnailing
HUE_BINS = 36
MIN_SATURATION = 0.2      # below this a pixel is grey and says nothing about hue
MIN_VALUE = 0.15          # too dark
MAX_VALUE = 0.95          # too bright
MIN_ALPHA = 128           # a logo's or cover's pixel more transparent than this is ignored
NEUTRAL_MIN_WEIGHT = 0.02  # mean S*V per pixel under which the art has no hue
SECONDARY_MIN_DEGREES = 40
SECONDARY_MIN_SHARE = 0.15  # of the primary bin's weight, so noise doesn't win
SECONDARY_SHIFT_DEGREES = 25

PRIMARY_LIGHTNESS = 0.40
PRIMARY_SATURATION = 0.60
SECONDARY_LIGHTNESS = 0.28
SECONDARY_SATURATION = 0.55

# Art with no hue, only white, grey or black, gives this empty pair; the
# service then tries the item's next art.
NO_HUE = ("", "")

# Light mode seats logos on white. A logo pixel closer to white than this
# contrast ratio (accent.contrast, the rule the accent holds at 4.5 for text)
# blurs into the seat; 4.5 would also take brand colours whose shape still
# reads, such as mid blues and teals, so marks get a looser bar.
LOGO_SEAT = "FFFFFF"
LOGO_MIN_CONTRAST = 2.0
LOGO_LIGHT_SHARE = 0.5    # of the visible pixels, by alpha, past which the logo is light
# Only a colourless logo is inked, as tinting flattens a coloured one: a logo
# with more than this share of pixels over MIN_SATURATION keeps its colours.
LOGO_COLOUR_SHARE = 0.05
# A logo drawn on its own opaque tile, such as a .jpg icon, is inked as a whole
# tile; one with less than this share of transparency (by alpha) is left alone.
LOGO_MIN_CLEAR = 0.1


def _argb(hue_degrees, lightness, saturation):
    r, g, b = colorsys.hls_to_rgb((hue_degrees % 360) / 360, lightness, saturation)
    return "FF{:02X}{:02X}{:02X}".format(round(r * 255), round(g * 255), round(b * 255))


def _hue_distance(a, b):
    d = abs(a - b) % 360
    return min(d, 360 - d)


def _mean_hue(bins, indices):
    x = sum(bins[i][1] for i in indices)
    y = sum(bins[i][2] for i in indices)
    return math.degrees(math.atan2(y, x)) % 360


def pair_from_bytes(data):
    """Return (primary, secondary) as "FFrrggbb" strings, or NO_HUE. Greys
    never count, so art with one hue builds both from it."""
    img = Image.open(io.BytesIO(data))
    img.draft("RGB", (SAMPLE_SIZE * 2, SAMPLE_SIZE * 2))
    # A channel logo's transparent pixels hold whatever colour was left under
    # them, so only the visible ones count.
    clear = img.mode in ("RGBA", "LA", "PA") or "transparency" in img.info
    img = img.convert("RGBA" if clear else "RGB")
    img.thumbnail((SAMPLE_SIZE, SAMPLE_SIZE))
    alphas = img.getchannel("A").tobytes() if clear else itertools.repeat(255)
    hsv = img.convert("RGB").convert("HSV").tobytes()
    count = 0
    it = iter(hsv)

    # Each bin: [weight, weighted cos, weighted sin].
    bins = [[0.0, 0.0, 0.0] for _ in range(HUE_BINS)]
    total = 0.0
    for (h, s, v), a in zip(zip(it, it, it), alphas):
        if a < MIN_ALPHA:
            continue
        count += 1
        s /= 255
        v /= 255
        if s < MIN_SATURATION or v < MIN_VALUE or v > MAX_VALUE:
            continue
        w = s * v
        angle = h / 255 * 2 * math.pi
        # The hue byte spans the circle as 0-255; the bin index divides by 256.
        b = bins[int(h / 256 * HUE_BINS)]
        b[0] += w
        b[1] += w * math.cos(angle)
        b[2] += w * math.sin(angle)
        total += w

    if not count or total / count < NEUTRAL_MIN_WEIGHT:
        return NO_HUE

    top = max(range(HUE_BINS), key=lambda i: bins[i][0])
    primary = _mean_hue(bins, [(top + d) % HUE_BINS for d in (-1, 0, 1)])

    secondary = (primary + SECONDARY_SHIFT_DEGREES) % 360
    far = [i for i in range(HUE_BINS)
           if bins[i][0] >= bins[top][0] * SECONDARY_MIN_SHARE
           and _hue_distance(_mean_hue(bins, [i]), primary) >= SECONDARY_MIN_DEGREES]
    if far:
        secondary = _mean_hue(bins, [max(far, key=lambda i: bins[i][0])])

    return (_argb(primary, PRIMARY_LIGHTNESS, PRIMARY_SATURATION),
            _argb(secondary, SECONDARY_LIGHTNESS, SECONDARY_SATURATION))


def light_logo(data):
    """True when the logo has transparency around it, no colour, and most of
    its visible pixels lost on a white seat."""
    img = Image.open(io.BytesIO(data)).convert("RGBA")
    img.thumbnail((SAMPLE_SIZE, SAMPLE_SIZE))
    lost = coloured = total = clear = 0
    for count, (r, g, b, a) in img.getcolors(SAMPLE_SIZE * SAMPLE_SIZE):
        clear += count * (255 - a)
        if not a:
            continue
        weight = count * a
        total += weight
        if contrast(f"{r:02X}{g:02X}{b:02X}", LOGO_SEAT) < LOGO_MIN_CONTRAST:
            lost += weight
        if colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)[1] > MIN_SATURATION:
            coloured += weight
    if not total or clear / (clear + total) < LOGO_MIN_CLEAR:
        return False
    return lost / total > LOGO_LIGHT_SHARE and coloured / total <= LOGO_COLOUR_SHARE
