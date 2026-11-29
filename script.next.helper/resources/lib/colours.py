# SPDX-License-Identifier: GPL-2.0-only
"""Pick a two-colour bias pair from a piece of art."""
import colorsys
import io
import math

from PIL import Image

# Image.open imports Pillow's format plugins on its first call, which took
# longer than the extraction itself. Pay that when the service starts instead.
Image.preinit()

SAMPLE_SIZE = 64          # longest side after thumbnailing
HUE_BINS = 36
MIN_SATURATION = 0.2      # below this a pixel is grey and says nothing about hue
MIN_VALUE = 0.15          # too dark
MAX_VALUE = 0.95          # too bright
NEUTRAL_MIN_WEIGHT = 0.02  # mean S*V per pixel under which the art counts as neutral
SECONDARY_MIN_DEGREES = 40
SECONDARY_MIN_SHARE = 0.15  # of the primary bin's weight, so noise doesn't win
SECONDARY_SHIFT_DEGREES = 25

PRIMARY_LIGHTNESS = 0.40
PRIMARY_SATURATION = 0.60
SECONDARY_LIGHTNESS = 0.28
SECONDARY_SATURATION = 0.55

NEUTRAL_HUE = 215
NEUTRAL_PRIMARY = (NEUTRAL_HUE, 0.34, 0.12)      # hue, lightness, saturation
NEUTRAL_SECONDARY = (NEUTRAL_HUE + 20, 0.22, 0.10)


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
    """Return (primary, secondary) as "FFrrggbb" strings."""
    img = Image.open(io.BytesIO(data))
    img.draft("RGB", (SAMPLE_SIZE * 2, SAMPLE_SIZE * 2))
    img = img.convert("RGB")
    img.thumbnail((SAMPLE_SIZE, SAMPLE_SIZE))
    hsv = img.convert("HSV").tobytes()
    count = len(hsv) // 3
    it = iter(hsv)

    # Each bin: [weight, weighted cos, weighted sin].
    bins = [[0.0, 0.0, 0.0] for _ in range(HUE_BINS)]
    total = 0.0
    for h, s, v in zip(it, it, it):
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
        return _argb(*NEUTRAL_PRIMARY), _argb(*NEUTRAL_SECONDARY)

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
