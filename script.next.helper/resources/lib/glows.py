# SPDX-License-Identifier: GPL-2.0-only
"""The backdrop's room and two glows as one small picture.

Drawn apart, the glows are two full-screen layers Kodi blends on every frame,
which is most of what a frame costs a TV (docs/decisions.md, "What Home costs
at rest"). They are soft enough to stretch from a small picture, so we bake one
for each pair of colours, before the flip that shows it. The skin shows it in
Next.Glow while Next.Glow.Mode is its own mode, and tints the glows itself
otherwise: for art with no hue, whose glows take the accent, or when a bake
fails.

They go in Kodi's temp folder, as it copies pictures from others into its
image cache, and only the latest stay."""
import os
import time

import xbmc
import xbmcvfs
from PIL import Image

from resources.lib import reads

PROP_GLOW = "Next.Glow"
PROP_MODE = "Next.Glow.Mode"
LIGHT = "Skin.HasSetting(Next.Light)"
LITE = "Skin.HasSetting(Next.Lite)"     # it has no glows, so we bake none
FOLDER = "special://temp/next-glows/"
VERSION = 1      # in the file names: raise it when ROOM, STRENGTH or the mask change
KEEP = 200       # most first visits then find their pair, as hues go in steps (colours.py)
MASK = os.path.join(os.path.dirname(os.path.dirname(__file__)), "media", "glow-mask.png")
# The skin's own values: NextRoom, and NextBiasSlot's fade in light mode.
ROOM = {"dark": (0x14, 0x15, 0x1B), "light": (0xED, 0xEF, 0xF3)}
STRENGTH = {"dark": 1.0, "light": 0.55}
_masks = {}


def _corners(mode):
    """The top-right and bottom-left glows' masks, at the mode's strength."""
    if mode not in _masks:
        mask = Image.open(MASK).convert("L").point(lambda v: round(v * STRENGTH[mode]))
        _masks[mode] = (mask, mask.transpose(Image.ROTATE_180))
    return _masks[mode]


def bake(pair, mode):
    """The picture for a pair of "FFrrggbb" colours."""
    masks = _corners(mode)
    picture = Image.new("RGB", masks[0].size, ROOM[mode])
    for colour, mask in zip(pair, masks):
        picture.paste(tuple(bytes.fromhex(colour[2:])), (0, 0, *mask.size), mask)
    return picture


def _tidy(folder):
    try:
        files = sorted((f for f in os.scandir(folder) if f.is_file()), key=lambda f: f.stat().st_mtime)
        for old in files[:-KEEP]:
            os.remove(old.path)
    except OSError as e:     # one in use: the next bake tidies again
        xbmc.log(f"script.next.helper: old glows kept: {e}", xbmc.LOGDEBUG)


def path_of(pair, mode):
    """Kodi's path of the picture, baked now unless we still have it."""
    name = f"{pair[0][2:]}-{pair[1][2:]}-{mode}-{VERSION}.png"
    folder = xbmcvfs.translatePath(FOLDER)
    path = os.path.join(folder, name)
    if os.path.exists(path):
        os.utime(path)
        return FOLDER + name
    started = time.monotonic()
    os.makedirs(folder, exist_ok=True)
    part = path + ".part"
    bake(pair, mode).save(part, "PNG", compress_level=1)
    os.replace(part, path)     # Kodi never sees half a picture
    _tidy(folder)
    xbmc.log(f"script.next.helper: glows baked in {(time.monotonic() - started) * 1000:.0f} ms", xbmc.LOGDEBUG)
    return FOLDER + name


class Glows:
    """Keeps the skin's picture on the colours shown and on its mode."""

    def __init__(self):
        self.shown = None      # the pair, the mode and whether in Lite, as last told to the skin

    def show(self, win, pair):
        """Before the flip to pair, so both land together."""
        mode = "light" if reads.cond(LIGHT) else "dark"
        lite = reads.cond(LITE)
        if (pair, mode, lite) == self.shown:
            return
        path = ""
        try:
            if all(pair) and not lite:
                path = path_of(pair, mode)
        except Exception as e:
            xbmc.log(f"script.next.helper: glows failed: {e!r}", xbmc.LOGWARNING)
        win.setProperty(PROP_GLOW, path)
        win.setProperty(PROP_MODE, mode)
        self.shown = (pair, mode, lite)

    def tick(self, win, pair):
        """After a change of mode, or a skin reload, which wipes our properties."""
        if self.shown and reads.wiped(win, PROP_MODE):
            self.shown = None
        self.show(win, pair)
