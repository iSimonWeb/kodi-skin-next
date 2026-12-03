#!/usr/bin/env python3
"""Checks how light mode shows logos (script.next.helper's
colours.logo_verdict: inked, shadowed or as they are) on the host, without
Kodi, against synthetic logos, and that logo_shadow pads as the skin expects.
Where Kodi's profile is reachable (KODI_HOME, else the Store install's), it
also checks a few clearlogos from Kodi's texture cache, skipping any not cached.
Needs Pillow. Run: python3 -I tools/dev/check_logos.py
"""
import glob
import io
import os
import sqlite3
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "script.next.helper"))
from resources.lib.colours import (  # noqa: E402
    SHADOW_HEIGHT, SHADOW_PAD, logo_shadow, logo_verdict)
from resources.lib.logo_verdict import COLOURED, LIGHT, MIXED  # noqa: E402

SIZE = (220, 132)
CLEAR = (0, 0, 0, 0)
WHITE = (255, 255, 255, 255)


def logo(background, *shapes):
    """PNG bytes of a logo: shapes are (kind, box, fill) drawn on background."""
    img = Image.new("RGBA", SIZE, background)
    draw = ImageDraw.Draw(img)
    for kind, box, fill in shapes:
        getattr(draw, kind)(box, fill=fill)
    out = io.BytesIO()
    img.save(out, "PNG")
    return out.getvalue()


LETTERS = [("rectangle", (30 + i * 45, 36, 52 + i * 45, 96), None) for i in range(4)]


def letters(fill):
    return [(kind, box, fill) for kind, box, _ in LETTERS]


# name, logo, verdict.
REFERENCE = [
    ("white mono", logo(CLEAR, *letters(WHITE)), LIGHT),
    ("grey mono", logo(CLEAR, *letters((200, 200, 204, 255))), LIGHT),
    # Like La7: white letters beside a yellow stroke.
    ("white with a yellow stroke", logo(CLEAR, *letters(WHITE)[:2],
                                       ("polygon", [(120, 20), (200, 20), (200, 112)],
                                        (250, 205, 20, 255))), MIXED),
    # Like A Quiet Place Part II: white letters beside a red block.
    ("white letters beside a red block", logo(CLEAR, *letters(WHITE)[:3],
                                              ("rectangle", (165, 36, 200, 96),
                                               (210, 20, 30, 255))), MIXED),
    ("opaque white tile, grey text", logo(WHITE, *letters((120, 120, 120, 255))), COLOURED),
    # White letters inside a blue block: the outline is blue.
    ("coloured, white centre", logo(CLEAR, ("rectangle", (30, 20, 190, 112), (40, 60, 200, 255)),
                                    *letters(WHITE)), COLOURED),
]

# Clearlogos in Kodi's texture cache: name, a fragment of the url, verdict.
CACHED = [
    ("A Quiet Place Part II", "hdmovielogo%a-quiet-place-2-", MIXED),
    ("A Quiet Place", "hdmovielogo%a-quiet-place-5a844", LIGHT),
    ("Back to the Future Part II", "hdmovielogo%back-to-the-future-part-ii-", COLOURED),
]


def cached_logos():
    """(name, bytes or None, verdict) per CACHED, or nothing without a profile."""
    homes = [os.environ["KODI_HOME"]] if os.environ.get("KODI_HOME") else glob.glob(
        "/mnt/c/Users/*/AppData/Local/Packages/XBMCFoundation.Kodi_*/LocalCache/Roaming/Kodi")
    for home in homes:
        # The newest schema is the one this Kodi uses.
        dbs = sorted(glob.glob(os.path.join(home, "userdata", "Database", "Textures*.db")),
                     key=lambda p: int("".join(c for c in os.path.basename(p) if c.isdigit()) or 0))
        if not dbs:
            continue
        db = dbs[-1]
        con = sqlite3.connect(f"file:{db}?mode=ro&immutable=1", uri=True)
        try:
            for name, fragment, want in CACHED:
                row = con.execute("SELECT cachedurl FROM texture WHERE url LIKE ?",
                                  (f"%{fragment}%",)).fetchone()
                path = row and os.path.join(home, "userdata", "Thumbnails", row[0])
                data = Path(path).read_bytes() if path and os.path.exists(path) else None
                yield name, data, want
        finally:
            con.close()
        return


def main():
    failed = checked = 0
    for name, data, want in [*REFERENCE, *cached_logos()]:
        if data is None:
            print(f"skip {name}: not in Kodi's texture cache")
            continue
        checked += 1
        got = logo_verdict(data)
        if got != want:
            failed += 1
            print(f"FAIL {name}: {got}, want {want}")
    # The shadow is the logo's alpha at SHADOW_HEIGHT, padded on every side.
    shadow = Image.open(io.BytesIO(logo_shadow(REFERENCE[0][1])))
    width = round(SIZE[0] * SHADOW_HEIGHT / SIZE[1])
    want_size = (width + 2 * SHADOW_PAD, SHADOW_HEIGHT + 2 * SHADOW_PAD)
    checked += 1
    if shadow.format != "PNG" or shadow.size != want_size:
        failed += 1
        print(f"FAIL shadow: {shadow.format} {shadow.size}, want PNG {want_size}")
    print(f"{failed} failures" if failed else f"all {checked} checks pass")
    return 1 if failed else 0

if __name__ == "__main__":
    sys.exit(main())
