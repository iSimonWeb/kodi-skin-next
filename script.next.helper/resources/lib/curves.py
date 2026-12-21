# SPDX-License-Identifier: GPL-2.0-only
"""The weather page's temperature curves, without Kodi: reading temperatures,
placing them on a strip, and drawing the line through them as one tile per
column (weather.py publishes them, Includes_NextWeather.xml shows them).

Sizes are in the skin's 1080 pixels. Heights snap to STEP, because the skin
moves a label or a dot to its point by adding up slides, one per bit of its
height (NextWeatherRise).
"""
import hashlib
import io
import math
import re
from collections import namedtuple

VERSION = 1          # in every tile's name: bump it when the drawing changes
STEP = 4
BITS = "abcde"       # the steps of each slide, doubling
MAX_STEPS = 2 ** len(BITS) - 1
MIN_SPAN = 6.0       # degrees: a flatter forecast doesn't fill the height
LABEL_HALF = 28      # half a temperature's width
LINE_W = 4
FILL_ALPHA = 60      # the light under the line, at the strip's top
FILL_FADE = 72       # how far in from the line's ends the light comes up
SCALE = 2            # tile pixels per canvas pixel, for 4K screens
SMOOTH = 4           # the line is drawn larger still, then averaged
SAMPLE = 2

# A strip's column width, its curve area's height, and the highest and lowest
# a point can sit in it, all matched in Includes_NextWeather.xml.
Strip = namedtuple("Strip", "width height top bottom")
HOURS = Strip(112, 140, 44, 124)
DAYS = Strip(168, 210, 48, 160)

_NUMBER = re.compile(r"[-+−]?\d+(?:[.,]\d+)?")


def number(text):
    """The temperature in "14°C", "-3" or "57.2 °F", or None."""
    found = _NUMBER.search(text or "")
    if not found:
        return None
    return float(found.group().replace("−", "-").replace(",", "."))


def shown(value):
    """A temperature as the page writes it, whole and without its degree."""
    return "" if value is None else str(math.floor(value + 0.5))


def heights(strip, *series):
    """Each series' points as y in the strip, all on one scale; None where a
    value is missing."""
    known = [v for values in series for v in values if v is not None]
    if not known:
        return [[None] * len(values) for values in series]
    low, high = min(known), max(known)
    span = max(high - low, MIN_SPAN)
    floor = (low + high - span) / 2
    steps = (strip.bottom - strip.top) // STEP

    def y(value):
        return None if value is None else strip.bottom - STEP * round((value - floor) / span * steps)
    return [[y(v) for v in values] for values in series]


class Curve:
    """A line through a strip's points, one at each column's centre, that never
    swings past them (Fritsch-Carlson). It breaks at a missing point."""

    def __init__(self, ys, width):
        self.ys = ys
        self.width = width
        self.runs = []     # (first column, last column)
        self.slopes = [0.0] * len(ys)
        start = None
        for i, y in enumerate([*ys, None]):
            if y is not None and start is None:
                start = i
            elif y is None and start is not None:
                self.runs.append((start, i - 1))
                self._fit(start, i - 1)
                start = None

    def _fit(self, first, last):
        deltas = [self.ys[i + 1] - self.ys[i] for i in range(first, last)]
        for i in range(1, len(deltas)):
            a, b = deltas[i - 1], deltas[i]
            self.slopes[first + i] = 2 * a * b / (a + b) if a * b > 0 else 0.0
        if deltas:
            self.slopes[first], self.slopes[last] = deltas[0], deltas[-1]
            for end, near in ((first, first + 1), (last, last - 1)):
                if len(deltas) > 1:
                    self.slopes[end] = 1.5 * self.slopes[end] - 0.5 * self.slopes[near]

    def at(self, x):
        """y at x, or None off the line."""
        place = x / self.width - 0.5
        for first, last in self.runs:
            if first <= place <= last:
                i = min(int(place), last - 1) if last > first else first
                if last == first:
                    return float(self.ys[first])
                t = place - i
                t2, t3 = t * t, t * t * t
                return ((2 * t3 - 3 * t2 + 1) * self.ys[i] + (t3 - 2 * t2 + t) * self.slopes[i]
                        + (3 * t2 - 2 * t3) * self.ys[i + 1] + (t3 - t2) * self.slopes[i + 1])
        return None

    def pieces(self, x0, x1):
        """The line's points between x0 and x1, a list per run."""
        out = []
        for first, last in self.runs:
            a = max(x0, (first + 0.5) * self.width)
            b = min(x1, (last + 0.5) * self.width)
            if a <= b:
                # Every tile samples the same x, so neighbours draw one line.
                xs = {a, b, *range(math.ceil(a / SAMPLE) * SAMPLE, math.floor(b) + 1, SAMPLE)}
                out.append([(x, self.at(x)) for x in sorted(xs)])
        return out

    def to_end(self, x):
        """How far x is from the nearest end of a run, on the line or off it."""
        place = x / self.width - 0.5
        return min((abs(place - end) * self.width for run in self.runs for end in run), default=math.inf)

    def near(self, i):
        """The line's heights over the width of column i's label."""
        mid = int((i + 0.5) * self.width)
        ys = (self.at(x) for x in range(mid - LABEL_HALF, mid + LABEL_HALF + 1, STEP))
        return [y for y in ys if y is not None]


def bits(steps):
    """Steps above the strip's lowest point, as the letters of their bits."""
    steps = max(0, min(MAX_STEPS, steps))
    return "".join(b for i, b in enumerate(BITS) if steps >> i & 1)


def places(strip, curve, above=True):
    """[(point, label)] per column, as bits: a label clears the line over its
    whole width, above it or below it. Empty strings where a value is missing."""
    out = []
    for i, y in enumerate(curve.ys):
        if y is None:
            out.append(("", ""))
            continue
        near = curve.near(i)
        label = (math.ceil((strip.bottom - min(near)) / STEP) if above
                 else math.floor((strip.bottom - max(near)) / STEP))
        out.append((bits((strip.bottom - y) // STEP), bits(label)))
    return out


def digest(strip, *ys):
    """A name for a strip's tiles: another forecast gives another."""
    return hashlib.sha1(repr((VERSION, tuple(strip), ys)).encode()).hexdigest()[:16]


def tile(strip, curve, i, floor=None, fill=True):
    """Column i's piece of the line as PNG bytes, white on clear, with a fading
    light under it: down to the floor curve, or to the strip's end where
    there is none."""
    from PIL import Image, ImageChops, ImageDraw   # only when there's work
    size = (strip.width * SCALE, strip.height * SCALE)
    x0 = i * strip.width
    x1 = x0 + strip.width
    k = SCALE * SMOOTH
    big = Image.new("L", (strip.width * k, strip.height * k))
    draw = ImageDraw.Draw(big)
    radius = LINE_W * k / 2
    for piece in curve.pieces(x0 - 2 * LINE_W, x1 + 2 * LINE_W):
        points = [((x - x0) * k, y * k) for x, y in piece]
        if len(points) > 1:
            draw.line(points, fill=255, width=LINE_W * k)
        for x, y in points:     # round joints and ends
            draw.ellipse((x - radius, y - radius, x + radius, y + radius), fill=255)
    alpha = big.resize(size, Image.BOX)     # Kodi 21's Pillow has no reduce()
    if fill:
        mask = Image.new("L", size)
        draw = ImageDraw.Draw(mask)
        for piece in curve.pieces(x0 - SAMPLE, x1 + SAMPLE):
            if len(piece) < 2:
                continue
            under = []
            for x, _ in piece:
                y = floor.at(x) if floor else None
                under.append((x, strip.height if y is None else y))
            draw.polygon([((x - x0) * SCALE, y * SCALE) for x, y in piece + under[::-1]], fill=255)
        light = Image.new("L", (1, size[1]))
        light.putdata([round(FILL_ALPHA * (1 - y / size[1])) for y in range(size[1])])
        ends = Image.new("L", (size[0], 1))
        # The light also dips where the floor breaks, so the break has no edge.
        near = (min(c.to_end(x0 + x / SCALE) for c in (curve, floor) if c) for x in range(size[0]))
        ends.putdata([round(255 * min(1, d / FILL_FADE)) for d in near])
        mask = ImageChops.multiply(mask, ends.resize(size))
        alpha = ImageChops.lighter(alpha, ImageChops.multiply(mask, light.resize(size)))
    out = io.BytesIO()
    Image.merge("LA", (Image.new("L", size, 255), alpha)).save(out, "PNG")
    return out.getvalue()
