# SPDX-License-Identifier: GPL-2.0-only
"""The backdrop's room and two glows as one small picture.

Drawn apart, the glows are two full-screen layers Kodi blends on every frame,
which is most of what a frame costs a TV (docs/decisions.md, "What Home costs
at rest"). They are soft enough to stretch from a small picture, so we bake one
for each pair of colours, before the flip that shows it. The library's pages
lay pools of room over theirs, so each has a second one with the room mixed in,
in the canvas's shape. Art with no hue takes the accent's colours.

The skin has two slots for them, the second over the first: one is always solid
under the other's fade, or the room would show through halfway. It shows them
while Next.Glow.Mode is its own mode, and draws the layers itself otherwise, as
when a bake fails.

They go in Kodi's temp folder, as it copies pictures from others into its
image cache, and only the latest stay."""
import os
import time

import xbmc
import xbmcvfs
from PIL import Image

from resources.lib import canvas
from resources.lib import reads

PROP_GLOW = "Next.Glow"            # set while there is a picture; .A and .B have each slot's
PROP_ROOM = "Next.Glow.Room"       # .A and .B: the library's
PROP_MODE = "Next.Glow.Mode"
PROP_SLOT = "Next.Glow.Slot"
LIGHT = "Skin.HasSetting(Next.Light)"
LITE = "Skin.HasSetting(Next.Lite)"     # it has no glows, so we bake none
FOLDER = "special://temp/next-glows/"
VERSION = 2      # in the file names: raise it when ROOM, STRENGTH or the mask change
KEEP = 400       # most first visits then find their pair, as hues go in steps (colours.py)
MEDIA = os.path.join(os.path.dirname(os.path.dirname(__file__)), "media")
MASK = os.path.join(MEDIA, "glow-mask.png")
ROOM_MASK = os.path.join(MEDIA, "room", "{}x{}_{}.png")     # tools/brand/build_room_masks.py
# The skin's own values: NextRoom, and NextBiasSlot's fade in light mode.
ROOM = {"dark": (0x14, 0x15, 0x1B), "light": (0xED, 0xEF, 0xF3)}
STRENGTH = {"dark": 1.0, "light": 0.55}
# The accent's setting, its default and the two glows' strengths, as the skin's
# NextBiasDefault and NextBiasDefault2 have them.
ACCENT = {"dark": ("Skin.String(Next.AccentDark)", "30AEE0", ("66", "3D")),
          "light": ("Skin.String(Next.AccentLight)", "177498", ("80", "4D"))}
_masks = {}


def _corners(mode):
    """The top-right and bottom-left glows' masks, at the mode's strength."""
    if mode not in _masks:
        mask = Image.open(MASK).convert("L").point(lambda v: round(v * STRENGTH[mode]))
        _masks[mode] = (mask, mask.transpose(Image.ROTATE_180))
    return _masks[mode]


def bake(pair, mode):
    """The picture for a pair of "aarrggbb" colours."""
    masks = _corners(mode)
    picture = Image.new("RGB", masks[0].size, ROOM[mode])
    for colour, mask in zip(pair, masks):
        strength, *rgb = bytes.fromhex(colour)
        picture.paste(tuple(rgb), (0, 0, *mask.size), mask.point(lambda v: round(v * strength / 255)))
    return picture


def with_room(picture, mode, size):
    """picture as the library shows it on a canvas of that size: the part Kodi's
    scale leaves on screen, with the room mixed in."""
    width = min(picture.width, round(picture.height * size[0] / size[1]))
    height = min(picture.height, round(picture.width * size[1] / size[0]))
    left, top = (picture.width - width) // 2, (picture.height - height) // 2
    picture = picture.crop((left, top, left + width, top + height))
    with Image.open(ROOM_MASK.format(*size, mode)) as mask:
        picture.paste(ROOM[mode], (0, 0, width, height), mask.resize((width, height), Image.BICUBIC))
    return picture


def _tidy(folder):
    try:
        files = sorted((f for f in os.scandir(folder) if f.is_file()), key=lambda f: f.stat().st_mtime)
        for old in files[:-KEEP]:
            os.remove(old.path)
    except OSError as e:     # one in use: the next bake tidies again
        xbmc.log(f"script.next.helper: old glows kept: {e}", xbmc.LOGDEBUG)


def paths_of(pair, mode, size):
    """Kodi's paths of the picture and of the library's, baked now unless we
    still have them."""
    name = f"{pair[0]}-{pair[1]}-{mode}-{VERSION}"
    names = (f"{name}.png", f"{name}-{size[0]}x{size[1]}.png")
    folder = xbmcvfs.translatePath(FOLDER)
    missing = []
    for file in names:
        try:
            os.utime(os.path.join(folder, file))
        except OSError:
            missing.append(file)
    if missing:
        started = time.monotonic()
        os.makedirs(folder, exist_ok=True)
        picture = bake(pair, mode)
        for file in missing:
            part = os.path.join(folder, file + ".part")
            (picture if file == names[0] else with_room(picture, mode, size)).save(part, "PNG", compress_level=1)
            os.replace(part, os.path.join(folder, file))     # Kodi never sees half a picture
        _tidy(folder)
        xbmc.log(f"script.next.helper: {len(missing)} glows baked in "
                 f"{(time.monotonic() - started) * 1000:.0f} ms", xbmc.LOGDEBUG)
    return tuple(FOLDER + file for file in names)


def accent(mode):
    """The accent's pair, for art with no hue."""
    setting, default, strengths = ACCENT[mode]
    colour = reads.label(setting) or default
    return tuple(strength + colour for strength in strengths)


class Glows:
    """Keeps the skin's pictures on the colours shown, on its mode and canvas."""

    def __init__(self):
        self.shown = None      # the pair, the mode, the canvas and whether in Lite, as last told to the skin

    def show(self, win, pair):
        """Before the flip to pair, so both land together."""
        mode = "light" if reads.cond(LIGHT) else "dark"
        lite = reads.cond(LITE)
        size = canvas.size()
        if not all(pair):
            pair = accent(mode)
        if (pair, mode, size, lite) == self.shown:
            return
        path = room = ""
        try:
            if not lite:
                path, room = paths_of(pair, mode, size)
        except Exception as e:
            xbmc.log(f"script.next.helper: glows failed: {e!r}", xbmc.LOGWARNING)
        slot = win.getProperty(PROP_SLOT) or "A"     # the skin shows A while it's empty
        if win.getProperty(PROP_GLOW):
            slot = "B" if slot == "A" else "A"
        if path:     # else the last ones stay under the skin's own fade to its layers
            win.setProperty(f"{PROP_GLOW}.{slot}", path)
            win.setProperty(f"{PROP_ROOM}.{slot}", room)
            win.setProperty(PROP_SLOT, slot)
        win.setProperty(PROP_GLOW, path)
        win.setProperty(PROP_MODE, mode)
        self.shown = (pair, mode, size, lite)

    def tick(self, win, pair):
        """After a change of mode, or a skin reload, which wipes our properties."""
        if self.shown and reads.wiped(win, PROP_MODE):
            self.shown = None
        self.show(win, pair)
