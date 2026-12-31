# SPDX-License-Identifier: GPL-2.0-only
"""The skin's canvas on this screen: the sizes skin.next/addon.xml declares,
by the shape Kodi names as the closest (Skin.AspectRatio)."""
from resources.lib import reads

BASE = (1920, 1080)
SIZES = {"4:3": (1920, 1440), "3:2": (1920, 1280), "16:10": (1920, 1200), "17:9": (2040, 1080),
         "16:9": BASE, "18:9": (2160, 1080), "19.5:9": (2338, 1080), "21:9": (2560, 1080)}


def size():
    return SIZES.get(reads.label("Skin.AspectRatio"), BASE)
