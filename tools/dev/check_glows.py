#!/usr/bin/env python3
"""Checks the baked glows (script.next.helper's glows.py) on the host, without
Kodi: that the values it copies from the skin still match it, that a picture is
what the skin's own layers would draw, and that colour pairs go in hue steps.
Needs Pillow. Run: python3 tools/dev/check_glows.py
"""
import colorsys
import io
import re
import sys
import types
import xml.etree.ElementTree as ET
from pathlib import Path

from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "script.next.helper"))
sys.modules["xbmc"] = types.ModuleType("xbmc")
sys.modules["xbmcvfs"] = types.ModuleType("xbmcvfs")
from resources.lib import glows  # noqa: E402
from resources.lib.colours import HUE_STEP_DEGREES, pair_from_bytes  # noqa: E402

SKIN = ROOT / "skin.next"
MAX_OFF = 3          # levels of 255 between the picture and the skin's layers
HUE_OFF = 1          # degrees lost as a hue becomes three bytes


def skin_values():
    """The room's two colours and the glows' fade in light mode, as the skin has them."""
    root = ET.parse(SKIN / "xml" / "Includes_Next.xml").getroot()
    values = {v.get("name"): v.findall("value") for v in root.iter("variable")}
    light = next(v.text for v in values["NextRoom"] if v.get("condition") == glows.LIGHT)
    dark = values["NextRoomDark"][-1].text
    slot = next(i for i in root.iter("include") if i.get("name") == "NextBiasSlot")
    fades = [a.get("end") for a in slot.iter("animation")
             if a.get("condition") == glows.LIGHT and a.get("start") == a.get("end")]
    assert len(fades) == 1, f"NextBiasSlot's light fade not found: {fades}"
    return {"light": light, "dark": dark}, int(fades[0]) / 100


def drawn(pair, mode):
    """The skin's layers, blended as Kodi does, at the picture's size."""
    size = Image.open(glows.MASK).size
    out = Image.new("RGB", size, glows.ROOM[mode])
    for colour, name in zip(pair, ("tr", "bl")):
        alpha = Image.open(SKIN / "media" / "next" / f"bias_glow_{name}.png").getchannel("A")
        alpha = alpha.resize(size, Image.BOX).point(lambda v: round(v * glows.STRENGTH[mode]))
        out.paste(tuple(bytes.fromhex(colour[2:])), (0, 0, *size), alpha)
    return out


def art(*hues):
    """A picture in stripes of these hues, the first the widest."""
    img = Image.new("RGB", (64, 64))
    left = 0
    for i, hue in enumerate(hues):
        width = 64 - left if i == len(hues) - 1 else 40
        img.paste(tuple(round(c * 255) for c in colorsys.hsv_to_rgb(hue / 360, 0.8, 0.7)),
                  (left, 0, left + width, 64))
        left += width
    data = io.BytesIO()
    img.save(data, "PNG")
    return data.getvalue()


def hue_of(colour):
    r, g, b = bytes.fromhex(colour[2:])
    return colorsys.rgb_to_hls(r / 255, g / 255, b / 255)[0] * 360


def main():
    rooms, strength = skin_values()
    for mode, room in rooms.items():
        assert re.fullmatch("FF[0-9A-F]{6}", room), room
        assert glows.ROOM[mode] == tuple(bytes.fromhex(room[2:])), f"{mode} room is {room} in the skin"
    assert glows.STRENGTH == {"dark": 1.0, "light": strength}, f"the skin's light glows are at {strength}"

    pairs = set()
    for hue in range(0, 360, 3):
        for hues in ((hue,), (hue, (hue + 90) % 360)):
            pair = pair_from_bytes(art(*hues))
            pairs.add(pair)
            for colour in pair:
                off = hue_of(colour) % HUE_STEP_DEGREES
                assert min(off, HUE_STEP_DEGREES - off) <= HUE_OFF, f"{colour} is between two steps"
    steps = 360 // HUE_STEP_DEGREES
    assert len({pair[0] for pair in pairs}) == steps, "not every step is reached"

    worst = 0
    for pair in sorted(pairs)[::7]:
        for mode in rooms:
            diff = ImageChops.difference(glows.bake(pair, mode), drawn(pair, mode))
            worst = max(worst, max(high for _, high in diff.getextrema()))
    assert worst <= MAX_OFF, f"a picture is {worst} levels off the skin's layers"
    print(f"glows: ok, {steps} hues, pictures within {worst} levels of the skin's layers")


if __name__ == "__main__":
    main()
