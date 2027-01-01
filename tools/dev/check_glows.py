#!/usr/bin/env python3
"""Checks the baked glows (script.next.helper's glows.py) on the host, without
Kodi: that the values it copies from the skin still match it, that a picture is
what the skin's own layers would draw, that the library's picture and fanart
mask give what its pools of room gave as layers on top, on every canvas, and
that colour pairs go in hue steps.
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
from resources.lib import canvas, glows  # noqa: E402
from resources.lib.colours import HUE_STEP_DEGREES, pair_from_bytes  # noqa: E402

sys.path.insert(1, str(ROOT / "tools" / "brand"))
import build_room_masks as masks  # noqa: E402

SKIN = ROOT / "skin.next"
MAX_OFF = 3          # levels of 255 between the picture and the skin's layers
ROOM_OFF = 5         # the same for the library's pools of room, over any fanart
SAMPLE = 60          # canvas pixels between the points compared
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
        strength, *rgb = bytes.fromhex(colour)
        alpha = alpha.resize(size, Image.BOX).point(lambda v: round(v * glows.STRENGTH[mode] * strength / 255))
        out.paste(tuple(rgb), (0, 0, *size), alpha)
    return out


def accents():
    """NextBiasDefault and NextBiasDefault2 as glows.ACCENT has them."""
    root = ET.parse(SKIN / "xml" / "Includes_Next.xml").getroot()
    out = {"dark": [], "light": []}
    for name in ("NextBiasDefault", "NextBiasDefault2"):
        values = next(v for v in root.iter("variable") if v.get("name") == name).findall("value")
        for mode in out:
            own = [v.text for v in values if (glows.LIGHT in (v.get("condition") or "")) == (mode == "light")]
            setting, strength = re.fullmatch(r"\$INFO\[(Skin\.String\([\w.]+\)),(\w\w)\]", own[0]).groups()
            assert own[1][:2] == strength, f"{name}: {own}"
            out[mode].append((setting, own[1][2:], strength))
    return {mode: (one[0], one[1], (one[2], two[2])) for mode, (one, two) in out.items()}


def mask_on_screen():
    """Whether the skin lays the fanart's mask over the screen, as room_off()
    does, rather than over the whole fanart, parts off the screen included."""
    root = ET.parse(SKIN / "xml" / "Includes_Next.xml").getroot()
    fanart = next(i for i in root.iter("include") if i.get("name") == "NextBiasFanart")
    return fanart.find(".//aspectratio").get("scalediffuse") == "false"


def at(picture, x, y, size):
    """picture, stretched over a canvas of that size, at a canvas point."""
    return picture.getpixel((min(int(x * picture.width / size[0]), picture.width - 1),
                             min(int(y * picture.height / size[1]), picture.height - 1)))


def room_off(pair, mode, size):
    """The most levels between the two ways to lay the pools of room, over a
    black, a grey and a white fanart and over none."""
    pools = [(Image.open(SKIN / "media" / t).getchannel("A"), x, y) for t, x, y, _, _ in masks.glows(size[1])]
    wash, room = masks.variable("NextRoomWash")[mode]
    most = masks.variable("NextBiasFanart")[mode][0]
    glow = glows.bake(pair, mode)
    new_glow = glows.with_room(glow, mode, size)
    mask = Image.open(masks.FANART / f"{size[0]}x{size[1]}_{mode}.png")
    zoom = max(size[0] / glow.width, size[1] / glow.height)       # Kodi's scale fills and crops
    worst = 0
    for y in range(SAMPLE // 2, size[1], SAMPLE):
        for x in range(SAMPLE // 2, size[0], SAMPLE):
            through = 1
            for alpha, left, top in pools:
                u, v = (x - left) // masks.TEXEL, (y - top) // masks.TEXEL
                if 0 <= u < alpha.width and 0 <= v < alpha.height:
                    through *= 1 - alpha.getpixel((u, v)) / 255 * wash
            under = glow.getpixel((min(int((x - size[0] / 2) / zoom + glow.width / 2), glow.width - 1),
                                   min(int((y - size[1] / 2) / zoom + glow.height / 2), glow.height - 1)))
            light, alpha = (v / 255 for v in at(mask, x, y, size))
            for fanart, a in ((0, most), (128, most), (255, most), (0, 0)):
                for old, new, r in zip(under, at(new_glow, x, y, size), room):
                    layers = (a * fanart + (1 - a) * old) * through + r * (1 - through)
                    folded = a * alpha * light * fanart + (1 - a * alpha) * new
                    worst = max(worst, abs(layers - folded))
    return worst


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

    assert glows.ACCENT == accents(), f"the skin's accent glows are {accents()}"
    assert sorted(canvas.SIZES.values()) == sorted(masks.canvases()), "canvas.py's sizes aren't addon.xml's"

    pairs = {("6630AEE0", "3D30AEE0")}
    for hue in range(0, 360, 3):
        for hues in ((hue,), (hue, (hue + 90) % 360)):
            pair = pair_from_bytes(art(*hues))
            pairs.add(pair)
            for colour in pair:
                off = hue_of(colour) % HUE_STEP_DEGREES
                assert min(off, HUE_STEP_DEGREES - off) <= HUE_OFF, f"{colour} is between two steps"
    steps = 360 // HUE_STEP_DEGREES
    assert len({pair[0] for pair in pairs if pair[0].startswith("FF")}) == steps, "not every step is reached"

    worst = 0
    for pair in sorted(pairs)[::7]:
        for mode in rooms:
            diff = ImageChops.difference(glows.bake(pair, mode), drawn(pair, mode))
            worst = max(worst, max(high for _, high in diff.getextrema()))
    assert worst <= MAX_OFF, f"a picture is {worst} levels off the skin's layers"
    print(f"glows: ok, {steps} hues, pictures within {worst} levels of the skin's layers")

    assert mask_on_screen(), "NextBiasFanart needs scalediffuse false"
    some = sorted(pairs)[::40]
    for mode in rooms:
        off = {size: max(room_off(pair, mode, size) for pair in some) for size in canvas.SIZES.values()}
        assert max(off.values()) <= ROOM_OFF, f"{mode} pools of room are off: {off}"
        print(f"pools of room, {mode}: ok, within {max(off.values()):.1f} levels on {len(off)} canvases")


if __name__ == "__main__":
    main()
