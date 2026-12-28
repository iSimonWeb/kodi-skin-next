#!/usr/bin/env python3
"""Checks the columns of the List's rows (Includes_NextLibraryViews.xml), on
the host, without Kodi: beside a title too long for the row, each still shows
its widest text whole. Kodi cuts both where they meet, halfway between the
title's right end and the column's left (docs/decisions.md, "A row's title
takes the room its columns leave").
Run: python3 -I tools/dev/check_rows.py
"""
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from PIL import ImageFont

ROOT = Path(__file__).resolve().parents[2] / "skin.next"
FONT = ImageFont.truetype(str(ROOT / "fonts" / "AtkinsonHyperlegibleNext-Regular.ttf"), 26)
TITLE_RIGHT = 1030
GAP = "\u00a0" * 3
KODI_GAP = 10           # CheckAndCorrectOverlap's min_space, on each side
# The widest text of each column, by the param its label comes from; a number
# is the room we leave a text of any length, its gap aside.
WIDEST = {
    "year": "28/12/2026", "runtime": "10 h 58 m", "rating": "10.0/10", "percent": "100%",
    "count": "100/100", "duration": "10:02:33", "artist": 300, "label2": 320,
}
ROWS = ("NextListVideoColumns", "NextListSongRow", "NextListAlbumRow", "NextListIconRow")

views = ET.parse(ROOT / "xml" / "Includes_NextLibraryViews.xml").getroot()
bad, seen = [], set()
for row in ROWS:
    body = next(i for i in views.iter("include") if i.get("name") == row)
    for column in body.iter("include"):
        if column.get("content") != "NextListColumn":
            continue
        params = {p.get("name"): p.get("value") for p in column.iter("param")}
        name = re.fullmatch(r"\$PARAM\[(\w+)\]", params["label"])
        if not name:
            continue        # the watched check, a glyph
        seen.add(name[1])
        left, right = int(params["left"]), int(params["left"]) + int(params["width"])
        widest = WIDEST[name[1]]
        text = FONT.getlength(GAP + widest) if isinstance(widest, str) else FONT.getlength(GAP) + widest
        meet = (TITLE_RIGHT + left) / 2
        if right - text < meet + KODI_GAP:
            bad.append(f"{row} {name[1]}: {text:.0f} px, has {right - meet - KODI_GAP:.0f}")
bad += [f"no column for {name}" for name in WIDEST.keys() - seen]
print("rows: FAIL\n  " + "\n  ".join(bad) if bad else "rows: ok")
sys.exit(bool(bad))
