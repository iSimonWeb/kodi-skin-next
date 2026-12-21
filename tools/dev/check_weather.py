#!/usr/bin/env python3
"""Checks script.next.helper's curves.py and outlook.py on the host, without
Kodi: reading temperatures, missing and flat values, labels clear of the line,
tiles that meet without a seam, and a glyph in our font for every outlook code.
Run: python3 tools/dev/check_weather.py [PREVIEW_DIR]
With PREVIEW_DIR it also writes both strips there, on a dark ground.
"""
import io
import os
import sys

REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
sys.path.insert(0, os.path.join(REPO, "script.next.helper", "resources", "lib"))
import curves  # noqa: E402
import outlook  # noqa: E402
from PIL import Image  # noqa: E402

HOURS = [10, 6, 5, 5, 4, 4, 4, 4, 4, 3, 3, 2, 3, 5, 8, 11, 13, 13, 14, 14, 13, 12]
HIGHS = [14, 14, 16, 17, 16, 16, 14, 14, 12, 13]
LOWS = [2, 7, 11, 13, 12, 10, 7, 7, 6, 5]
SEAM_MAX = 40   # most a pixel may differ from its neighbour across a seam
SERIES = {
    "real": HOURS, "flat": [7] * 5, "zigzag": [0, 30, 0, 30, 0], "one": [12], "two": [3, 9],
    "gaps": [None, 5, 6, None, None, 9, None, 4], "none": [None, None], "empty": [],
}


def lift(bits):
    return sum(2 ** curves.BITS.index(b) for b in bits) * curves.STEP


def alpha(png):
    return Image.open(io.BytesIO(png)).getchannel("A")


def check():
    fails = []

    def expect(name, got, want):
        if got != want:
            fails.append(f"{name}: got {got!r}, want {want!r}")

    for text, want in (("14°C", 14), ("14", 14), ("-3°C", -3), ("−3", -3), ("57.2 °F", 57.2),
                       ("7,5°", 7.5), ("", None), (None, None), ("N/A", None), ("°C", None)):
        expect(f"number {text!r}", curves.number(text), want)
    for value, want in ((None, ""), (14.0, "14"), (-0.4, "0"), (2.5, "3"), (-3.0, "-3")):
        expect(f"shown {value!r}", curves.shown(value), want)

    for name, values in SERIES.items():
        for strip in (curves.HOURS, curves.DAYS):
            ys, = curves.heights(strip, values)
            expect(f"{name}: missing stay missing", [y is None for y in ys], [v is None for v in values])
            known = [y for y in ys if y is not None]
            if any(not strip.top <= y <= strip.bottom or (strip.bottom - y) % curves.STEP for y in known):
                fails.append(f"{name}: points off the strip or the grid: {ys}")
            curve = curves.Curve(ys, strip.width)
            for above in (True, False):
                for i, (point, label) in enumerate(curves.places(strip, curve, above)):
                    if ys[i] is None:
                        expect(f"{name} {i}: no place", (point, label), ("", ""))
                        continue
                    expect(f"{name} {i}: point", strip.bottom - lift(point), ys[i])
                    edge = strip.bottom - lift(label)
                    near = curve.near(i)
                    if edge > min(near) + 1e-6 if above else edge < max(near) - 1e-6:
                        fails.append(f"{name} {i}: the line crosses the label ({above=})")
            for i, y in enumerate(ys):
                if y is not None and abs(curve.at((i + .5) * strip.width) - y) > 1e-6:
                    fails.append(f"{name} {i}: the line misses its point")
            if known:
                for x in range(0, strip.width * len(ys), 3):
                    y = curve.at(x)
                    if y is not None and not min(known) - 1e-6 <= y <= max(known) + 1e-6:
                        fails.append(f"{name}: the line overshoots at {x}")
                        break
            tiles = [alpha(curves.tile(strip, curve, i)) for i in range(len(ys))]
            for i, (a, b) in enumerate(zip(tiles, tiles[1:])):
                expect(f"{name} {i}: tile size", a.size, (strip.width * 2, strip.height * 2))
                right = a.crop((a.width - 1, 0, a.width, a.height)).tobytes()
                left = b.crop((0, 0, 1, b.height)).tobytes()
                # A steep line moves within a pixel: compare with its slope.
                y0, y1 = curve.at((i + 1) * strip.width - .5), curve.at((i + 1) * strip.width + .5)
                slope = abs(y1 - y0) if y0 is not None and y1 is not None else 0
                if max(abs(p - q) for p, q in zip(left, right)) > SEAM_MAX + 255 * slope:
                    fails.append(f"{name} {i}: a seam")

    ys, = curves.heights(curves.HOURS, [7] * 3)
    expect("flat sits in the middle", ys, [84] * 3)
    highs, lows = curves.heights(curves.DAYS, HIGHS, LOWS)
    if any(h >= l for h, l in zip(highs, lows)):
        fails.append("a high at or under its low")
    if curves.digest(curves.HOURS, highs) == curves.digest(curves.HOURS, lows):
        fails.append("two forecasts share a name")

    # The light under the highs, with every low missing, then some of them.
    highs = [14, 14, 16, 17, 16, 16]
    for name, lows in (("no lows", [None] * 6), ("last lows missing", [2, 7, 11, None, None, None]),
                       ("first low missing", [None, 7, 11, 13, 12, 10]),
                       ("a low missing", [2, 7, None, 13, 12, 10])):
        high, low = (curves.Curve(y, curves.DAYS.width) for y in curves.heights(curves.DAYS, highs, lows))
        for i in range(len(highs)):
            lit = alpha(curves.tile(curves.DAYS, high, i, floor=low))
            bare = alpha(curves.tile(curves.DAYS, high, i, fill=False))
            if sum(lit.histogram()[1:]) <= 1.5 * sum(bare.histogram()[1:]):
                fails.append(f"{name}, column {i}: no light under the line")

    with open(os.path.join(REPO, "tools", "brand", "icons.txt"), encoding="utf-8") as f:
        font = {line.split()[1] for line in f if line.strip() and not line.startswith("#")}
    for code in map(str, range(48)):
        if code not in outlook.GLYPH or code not in outlook.FAMILY:
            fails.append(f"outlook {code}: no glyph or family")
    for glyph in {*outlook.GLYPH.values(), outlook.UNKNOWN}:
        if f"{ord(glyph):x}" not in font:
            fails.append(f"glyph {ord(glyph):x} is not in icons.txt")
    expect("na", (outlook.glyph("na"), outlook.family("na")), (outlook.UNKNOWN, ""))
    expect("no code", (outlook.glyph(""), outlook.family(None)), ("", ""))
    return fails


def preview(folder):
    def strip(shape, layers):
        n = len(layers[0][0].ys)
        sheet = Image.new("RGB", (n * shape.width * 2, shape.height * 2), "#14151B")
        for curve, colour, drawing in layers:
            for i in range(n):
                a = alpha(curves.tile(shape, curve, i, **drawing))
                sheet.paste(Image.new("RGB", a.size, colour), (i * a.width, 0), a)
        return sheet
    ys, = curves.heights(curves.HOURS, HOURS)
    strip(curves.HOURS, [(curves.Curve(ys, curves.HOURS.width), "#30AEE0", {})]).save(
        os.path.join(folder, "hours.png"))
    high, low = (curves.Curve(y, curves.DAYS.width) for y in curves.heights(curves.DAYS, HIGHS, LOWS))
    strip(curves.DAYS, [(high, "#30AEE0", {"floor": low}), (low, "#9A9DAB", {"fill": False})]).save(
        os.path.join(folder, "days.png"))


if __name__ == "__main__":
    failures = check()
    for f in failures:
        print(f"FAIL {f}")
    if len(sys.argv) > 1:
        preview(sys.argv[1])
    print("weather: ok" if not failures else f"weather: {len(failures)} failed")
    sys.exit(1 if failures else 0)
