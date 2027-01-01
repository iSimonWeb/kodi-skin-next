#!/usr/bin/env python3
"""Folds the library's room glows (Includes_NextLibraryGlows.xml) into the
backdrop's own pictures, one pair of masks per canvas and mode.

The glows are room at w over the fanart, itself at a over the bias glows. Three
layers over a full screen are dear on a TV, so nothing lies on top any more:
- the helper mixes the room, at w, into the library's picture of the bias glows
  (script.next.helper/resources/media/room), which is exact where no fanart is;
- the fanart's diffuse (skin.next/media/next/room) takes w off its own light.
  SHARE of it comes off its alpha and the rest off its colour: all off the alpha
  lets the glows through a little, and all off the colour loses the room's own
  light. docs/decisions.md, "What Home costs at rest", has the sums.

Needs Pillow. --check fails if a mask on disk differs.
"""
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
SKIN = ROOT / "skin.next"
FANART = SKIN / "media" / "next" / "room"
HELPER = ROOT / "script.next.helper" / "resources" / "media" / "room"
LIGHT = "Skin.HasSetting(Next.Light)"
STEP = 4                   # canvas pixels to one of a mask's
TEXEL = 2                  # canvas pixels to one of a glow texture's (build_glows.sh)
SHARE = {"dark": 0.6, "light": 1.0}


def canvases():
    """[(width, height)], from addon.xml."""
    text = (SKIN / "addon.xml").read_text()
    return [(int(w), int(h)) for w, h in re.findall(r'<res width="(\d+)" height="(\d+)"', text)]


def variable(name):
    """A colour variable's alpha and colour, by mode."""
    root = ET.parse(SKIN / "xml" / "Includes_Next.xml").getroot()
    values = next(v for v in root.iter("variable") if v.get("name") == name).findall("value")
    found = {"light" if v.get("condition") == LIGHT else "dark": v.text for v in values}
    return {mode: (int(v[:2], 16) / 255, tuple(bytes.fromhex(v[2:]))) for mode, v in found.items()}


def glows(height):
    """[(texture, left, top, width, height)] on a canvas of that height."""
    out = []
    for image in ET.parse(SKIN / "xml" / "Includes_NextLibraryGlows.xml").getroot().iter("control"):
        if image.get("type") != "image":
            continue
        left, top, bottom, w, h = (image.findtext(k) for k in ("left", "top", "bottom", "width", "height"))
        top = int(top) if top is not None else height - int(bottom) - int(h)
        out.append((image.findtext("texture"), int(left), top, int(w), int(h)))
    assert len(out) == 3, f"the room glows changed: {out}"
    return out


def room(canvas, strength):
    """The room's share w of each of a mask's pixels, in rows."""
    across, down = -(-canvas[0] // STEP), -(-canvas[1] // STEP)
    left_through = [[1.0] * across for _ in range(down)]
    for texture, x, y, w, h in glows(canvas[1]):
        alpha = Image.open(SKIN / "media" / texture).getchannel("A")
        assert alpha.size == (w // TEXEL, h // TEXEL) and x % STEP == y % STEP == 0, texture
        alpha = alpha.reduce(STEP // TEXEL)
        pixels, x, y = alpha.load(), x // STEP, y // STEP
        for row in range(max(y, 0), min(y + alpha.height, down)):
            for col in range(max(x, 0), min(x + alpha.width, across)):
                left_through[row][col] *= 1 - pixels[col - x, row - y] / 255 * strength
    return [[1 - v for v in row] for row in left_through]


def grey(rows):
    picture = Image.new("L", (len(rows[0]), len(rows)))
    picture.putdata([round(v * 255) for row in rows for v in row])
    return picture


def masks():
    """{path: picture}"""
    out = {}
    for canvas in canvases():
        for mode, (strength, _) in variable("NextRoomWash").items():
            w = room(canvas, strength)
            alpha = [[1 - SHARE[mode] * v for v in row] for row in w]
            light = [[(1 - v) / a for v, a in zip(*rows)] for rows in zip(w, alpha)]
            name = f"{canvas[0]}x{canvas[1]}_{mode}.png"
            out[FANART / name] = Image.merge("LA", (grey(light), grey(alpha)))
            out[HELPER / name] = grey(w).reduce(2)     # the helper's picture is small too
    return out


def main():
    stale = []
    for path, picture in masks().items():
        if "--check" in sys.argv:
            if not path.exists() or Image.open(path).tobytes() != picture.tobytes():
                stale.append(path.name)
            continue
        path.parent.mkdir(exist_ok=True)
        picture.save(path, optimize=True)
    if stale:
        sys.exit(f"stale masks: run tools/brand/build_room_masks.py ({', '.join(stale)})")
    print("room masks: ok")


if __name__ == "__main__":
    main()
