# SPDX-License-Identifier: GPL-2.0-only
"""Accent presets and each mode's variant, as the prototype's accent.js has
them. No Kodi imports, so the host can run it."""
import math
import re

# Kept in step with prototype/src/accent.js; the first is the default.
PRESETS = {
    "kodi": "30AEE0",
    "teal": "009688",
    "green": "24CA7A",
    "chartreuse": "4FAF00",
    "gold": "CFA700",
    "orange": "FF9800",
    "brown": "83513F",
    "maroon": "C40300",
    "rose": "FF8EC4",
    "pink": "E91E63",
    "violet": "C050FF",
    "midnight": "2866A4",
    "concrete": "607D8B",
}
DEFAULT = "kodi"
CUSTOM = "custom"
# The presets' names, as accent.js has them; tools/brand/build_swatches.py
# writes them into the skin.
NAMES = {
    "kodi": "Kodi blue",
    "teal": "Teal",
    "green": "Green",
    "chartreuse": "Chartreuse",
    "gold": "Gold",
    "orange": "Orange",
    "brown": "Brown",
    "maroon": "Maroon",
    "rose": "Rose",
    "pink": "Pink",
    "violet": "Violet",
    "midnight": "Midnight",
    "concrete": "Concrete",
}

# `room` in each mode, as kodi.css and NextRoom have it.
ROOM = {"dark": "14151B", "light": "EDEFF3"}
# Focused buttons draw `room` text on the accent, so the accent holds this
# against `room` in both modes.
MIN_CONTRAST = 4.5
STEP = 0.005   # lightness step while searching


def parse_hex(text):
    """RRGGBB from three or six hex digits, with or without '#'; None otherwise."""
    m = re.fullmatch(r"#?([0-9A-Fa-f]{3}|[0-9A-Fa-f]{6})", text.strip())
    if not m:
        return None
    digits = m.group(1)
    if len(digits) == 3:
        digits = "".join(c * 2 for c in digits)
    return digits.upper()


def _rgb(hex6):
    n = int(hex6, 16)
    return (n >> 16) & 255, (n >> 8) & 255, n & 255


def _hex(rgb):
    # round() halves to even, JS's Math.round up; match the prototype.
    return "".join(f"{int(c + 0.5):02X}" for c in rgb)


def _luminance(hex6):
    def linear(c):
        c /= 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (linear(c) for c in _rgb(hex6))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    la, lb = _luminance(a), _luminance(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def _to_hsl(rgb):
    r, g, b = (c / 255 for c in rgb)
    hi, lo = max(r, g, b), min(r, g, b)
    light = (hi + lo) / 2
    if hi == lo:
        return 0.0, 0.0, light
    d = hi - lo
    sat = d / (2 - hi - lo) if light > 0.5 else d / (hi + lo)
    if hi == r:
        hue = (g - b) / d + (6 if g < b else 0)
    elif hi == g:
        hue = (b - r) / d + 2
    else:
        hue = (r - g) / d + 4
    return hue / 6, sat, light


def _from_hsl(hue, sat, light):
    if sat == 0:
        return (light * 255,) * 3
    q = light * (1 + sat) if light < 0.5 else light + sat - light * sat
    p = 2 * light - q

    def channel(t):
        t = math.fmod(math.fmod(t, 1) + 1, 1)   # as JS's ((t % 1) + 1) % 1
        if t < 1 / 6:
            return p + (q - p) * 6 * t
        if t < 1 / 2:
            return q
        if t < 2 / 3:
            return p + (q - p) * (2 / 3 - t) * 6
        return p
    return tuple(channel(t) * 255 for t in (hue + 1 / 3, hue, hue - 1 / 3))


def variant(hex6, mode):
    """The accent for a mode: in light mode darkened until it holds
    MIN_CONTRAST on `room`, in dark mode lightened the same way, keeping hue
    and saturation. The same arithmetic as accent.js, so both agree."""
    room = ROOM[mode]
    hue, sat, light = _to_hsl(_rgb(hex6))
    step = -STEP if mode == "light" else STEP
    while (contrast(_hex(_from_hsl(hue, sat, light)), room) < MIN_CONTRAST
           and (light > 0 if step < 0 else light < 1)):
        light = max(0.0, min(1.0, light + step))
    return _hex(_from_hsl(hue, sat, light))


def resolve(pick, custom=""):
    """The base RRGGBB for a pick (a preset id or CUSTOM), falling back to the
    default preset."""
    if pick == CUSTOM:
        found = parse_hex(custom)
        if found:
            return found
    return PRESETS.get(pick, PRESETS[DEFAULT])
