# SPDX-License-Identifier: GPL-2.0-only
"""Pick a two-colour bias pair from a piece of art."""
import colorsys
import io
import itertools
import math

from PIL import Image, ImageChops, ImageFilter

from resources.lib.accent import contrast
from resources.lib.logo_verdict import COLOURED, LIGHT, MIXED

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
# Hues go in steps this wide, so that the pairs are finite and titles share the
# pictures glows.py bakes of them.
HUE_STEP_DEGREES = 15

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
# A logo that isn't light can still lose its outline on a white seat: white
# letters beside coloured ones, as in A Quiet Place Part II. Its outline is the
# alpha's edge band (dilated minus eroded) on an EDGE_SIZE copy; when this
# share of the band, and of the whole logo, is pale and colourless, the logo is
# mixed and light mode draws a soft shadow behind it.
EDGE_SIZE = 128
EDGE_MIN = 64             # band value (alpha difference) that counts as outline
LOGO_MIXED_EDGE = 0.25
LOGO_MIXED_SHARE = 0.25
# The shadow: the logo's alpha at SHADOW_HEIGHT, padded by SHADOW_PAD on every
# side (the skin widens the shadow's box by the same fraction of the logo's
# height), dilated, then blurred.
SHADOW_HEIGHT = 128
SHADOW_PAD = 16
SHADOW_BLUR = 6


def _argb(hue_degrees, lightness, saturation):
    r, g, b = colorsys.hls_to_rgb((hue_degrees % 360) / 360, lightness, saturation)
    return "FF{:02X}{:02X}{:02X}".format(round(r * 255), round(g * 255), round(b * 255))


def _step(hue_degrees):
    return round(hue_degrees / HUE_STEP_DEGREES) * HUE_STEP_DEGREES % 360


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

    return (_argb(_step(primary), PRIMARY_LIGHTNESS, PRIMARY_SATURATION),
            _argb(_step(secondary), SECONDARY_LIGHTNESS, SECONDARY_SATURATION))


def _logo_shares(img, size):
    """(lost, pale, coloured, total, clear) alpha weights over img's pixels:
    lost on the seat, lost and colourless, coloured, visible, transparent."""
    lost = pale = coloured = total = clear = 0
    for count, (r, g, b, a) in img.getcolors(size * size):
        clear += count * (255 - a)
        if not a:
            continue
        weight = count * a
        total += weight
        is_lost = contrast(f"{r:02X}{g:02X}{b:02X}", LOGO_SEAT) < LOGO_MIN_CONTRAST
        is_coloured = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)[1] > MIN_SATURATION
        lost += weight * is_lost
        coloured += weight * is_coloured
        pale += weight * (is_lost and not is_coloured)
    return lost, pale, coloured, total, clear


def logo_verdict(data):
    """LIGHT when the logo has transparency around it, no colour, and most of
    its visible pixels lost on a white seat; MIXED when it isn't light but its
    outline is still largely pale (white with colour); else COLOURED."""
    full = Image.open(io.BytesIO(data)).convert("RGBA")
    img = full.copy()
    img.thumbnail((SAMPLE_SIZE, SAMPLE_SIZE))
    lost, pale, coloured, total, clear = _logo_shares(img, SAMPLE_SIZE)
    if not total or clear / (clear + total) < LOGO_MIN_CLEAR:
        return COLOURED
    if lost / total > LOGO_LIGHT_SHARE and coloured / total <= LOGO_COLOUR_SHARE:
        return LIGHT
    if pale / total < LOGO_MIXED_SHARE:
        return COLOURED
    edge = full.copy()
    edge.thumbnail((EDGE_SIZE, EDGE_SIZE))
    alpha = edge.getchannel("A")
    band = ImageChops.subtract(alpha.filter(ImageFilter.MaxFilter(3)),
                               alpha.filter(ImageFilter.MinFilter(3)))
    edge.putalpha(ImageChops.multiply(alpha, band.point(lambda v: 255 if v >= EDGE_MIN else 0)))
    _, pale, _, total, _ = _logo_shares(edge, EDGE_SIZE)
    return MIXED if total and pale / total >= LOGO_MIXED_EDGE else COLOURED


def light_logo(data):
    """True when the logo is LIGHT: the channel cards ink only these."""
    return logo_verdict(data) == LIGHT


def logo_shadow(data):
    """PNG bytes of the logo's soft shadow: white, its blurred alpha the shape."""
    alpha = Image.open(io.BytesIO(data)).convert("RGBA").getchannel("A")
    width = max(1, round(alpha.width * SHADOW_HEIGHT / alpha.height))
    alpha = alpha.resize((width, SHADOW_HEIGHT), Image.LANCZOS)
    padded = Image.new("L", (width + 2 * SHADOW_PAD, SHADOW_HEIGHT + 2 * SHADOW_PAD))
    padded.paste(alpha, (SHADOW_PAD, SHADOW_PAD))
    padded = padded.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(SHADOW_BLUR))
    shadow = Image.new("RGBA", padded.size, (255, 255, 255, 0))
    shadow.putalpha(padded)
    out = io.BytesIO()
    shadow.save(out, "PNG")
    return out.getvalue()


def logo_aspect(data):
    """The logo's width over its height, as Kodi lays its texture out."""
    width, height = Image.open(io.BytesIO(data)).size
    return round(width / height, 3)
