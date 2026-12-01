#!/usr/bin/env python3
"""Checks which channel logos light mode inks (script.next.helper's
colours.light_logo) on the host, without Kodi, against synthetic logos.
Needs Pillow. Run: python3 -I tools/dev/check_logos.py
"""
import io
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "script.next.helper"))
from resources.lib.colours import light_logo  # noqa: E402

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


# name, logo, whether it is inked.
REFERENCE = [
    ("white mono", logo(CLEAR, *letters(WHITE)), True),
    ("grey mono", logo(CLEAR, *letters((200, 200, 204, 255))), True),
    # Like La7: white letters beside a yellow stroke.
    ("white with a yellow stroke", logo(CLEAR, *letters(WHITE)[:2],
                                       ("polygon", [(120, 20), (200, 20), (200, 112)],
                                        (250, 205, 20, 255))), False),
    ("opaque white tile, grey text", logo(WHITE, *letters((120, 120, 120, 255))), False),
    ("coloured", logo(CLEAR, ("rectangle", (30, 20, 190, 112), (40, 60, 200, 255)),
                      *letters(WHITE)), False),
]


def main():
    failed = 0
    for name, data, want in REFERENCE:
        got = light_logo(data)
        if got != want:
            failed += 1
            print(f"FAIL {name}: {got}, want {want}")
    print(f"{failed} failures" if failed else f"all {len(REFERENCE)} logos pass")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
