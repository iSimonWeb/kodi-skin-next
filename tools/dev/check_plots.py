#!/usr/bin/env python3
"""Checks how script.next.helper's plots.py breaks the skin's plots into lines, on the host, without Kodi: against Kodi 21's own way of wrapping, with the
widths of the skin's font, and that its places match the skin's.
Run: python3 tools/dev/check_plots.py
"""
import random
import re
import sys
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "script.next.helper"))
for name in ("xbmc", "xbmcgui", "xbmcvfs"):
    sys.modules[name] = types.ModuleType(name)
from resources.lib import plots  # noqa: E402

LINE = 34            # next_body26's line, which the skin's boxes count in
SKIN = ROOT / "skin.next"
WORDS = ("a I of the and to town who, family's forced hide-and-seek “quoted” café "
         "extraordinary 1,000 — misunderstandings… Abbott W. world's").split()


def kodi_wrap(text, widths, room):
    """CGUITextLayout::WrapText of Kodi 21, for one paragraph."""
    lines, begin, space, at, used = [], 0, None, 0, 0.0
    while at < len(text):
        if text[at] == " ":
            space = at
        used += widths[text[at]]
        if used > room:
            if space is None:
                at += at == begin
                lines.append(text[begin:at])
            else:
                lines.append(text[begin:space])
                at, space = space + 1, None
            begin, used = at, 0.0
            continue
        at += 1
    return lines + ([text[begin:]] if begin < len(text) else [])


def check_font():
    from fontTools.ttLib import TTFont
    path = SKIN / "fonts" / Path(plots.FONT).name
    ems = plots.font_widths(path.read_bytes())
    font = TTFont(path)
    em, glyphs = font["head"].unitsPerEm, font.getBestCmap()
    assert {ord(char) for char in ems} == {code for code in glyphs if code < 0xFFFF}
    for code, glyph in glyphs.items():
        assert ems[chr(code)] == font["hmtx"][glyph][0] / em, hex(code)
    return ems


def check_wrap(ems):
    random.seed(1)
    for scale in (2 / 3, 1, 4 / 3, 2):
        widths = plots.on_screen(ems, scale)
        for _ in range(150):
            text = " ".join(random.choices(WORDS, k=random.randint(1, 200)))
            room = random.choice((440, 516, 700, 860))
            kodi = [line.rstrip() for line in kodi_wrap(text, widths[0], room)]
            ours = plots.wrap(text, widths, room, 999)
            assert ours == kodi, f"{scale} {room}\n{ours}\n{kodi}"
            assert plots.wrap(text, widths, room, 3)[:3] == kodi[:3]
    widths = plots.on_screen(ems, 1)
    long = "x" * 200
    assert "".join(plots.wrap(long, widths, 300, 99)) == long
    assert plots.wrap("One.[CR]Two.\n\nThree.", widths, 500, 10) == ["One.", "Two.", "", "Three."]
    bold = plots.wrap("[B]" + "Summary words " * 9 + "[/B][CR]Then text.", widths, 300, 99)
    assert bold[-1] == "Then text." and all(re.fullmatch(r"\[B\][^\[]+\[/B\]", line) for line in bold[:-1]), bold
    for odd in ("a [B]bold[/B] word", "[COLOR red]x[/COLOR]", "日本語", "שלום"):
        assert plots.wrap(odd, widths, 500, 10) is None, odd


def check_parts():
    lines = [str(i) for i in range(12)]
    assert plots.parts(lines[:10], 10) == (plots.FITS, "[CR]".join(lines[:10]), "", "[CR]".join("\u00a0" * 10))
    kind, body, end, shape = plots.parts(lines[:11], 10)
    assert (kind, body, end) == (plots.CUT, "[CR]".join(lines[:8]), "8[CR]9")
    assert shape.count("\u00a0") == 10


def check_skin():
    """Each place's width and lines against the skin's, by slot."""
    xml = {path.name: path.read_text() for path in (SKIN / "xml").glob("*.xml")}
    views = "".join(xml.values())
    found = {}
    for box in re.findall(r'<include content="NextPlot">(.*?)</include>', views, re.S):
        params = dict(re.findall(r'name="(\w+)" value="([^"]*)"', box))
        assert int(params["melt"]) == int(params["full"]) - plots.MELTING * LINE, params
        slot = {"$PARAM[slot]": "Channel"}.get(params["slot"], params["slot"])
        found.setdefault(slot, set()).add((params["width"], int(params["full"]) // LINE))
    found["AddonChannel"] = found["Channel"]
    ours = {}
    for place in plots.PLACES:
        width = {"Panel": "$PARAM[width]"}.get(place.slot, "100%" if isinstance(place.room, dict) else str(place.room))
        ours.setdefault(place.slot, set()).add((width, place.most))
    assert ours == found, f"ours {ours}\nthe skin's {found}"
    for slot in ours:
        for name in (f"NextPlotKnown{slot}", f"NextPlotPlain{slot}", f"NextPlotRoom{slot}"):
            assert f'name="{name}"' in xml["Includes_NextPlot.xml"], name
    guide = xml["Includes_NextPVR.xml"].split('<include name="NextPVRGuideDetails">')[1]
    left, right = (int(re.search(rf"<{side}>(\d+)</{side}>", guide)[1]) for side in ("left", "right"))
    column = int(re.search(r'<control type="grouplist">\s*<left>(\d+)</left>\s*<right>0</right>', guide)[1])
    assert left + column + right == plots.GUIDE_SIDES, (left, column, right)
    hero = re.search(r'<include content="NextPlotLines">\s*<param name="width" value="(\d+)" />\s*'
                     r'<param name="full" value="(\d+)"', xml["Includes_Next.xml"])
    assert (int(hero[1]), int(hero[2]) // LINE) == (plots.SLIDE_ROOM, plots.SLIDE_MOST)
    for name, room in (("NextGridPanelPlace", plots.GRID_ROOM), ("NextListPanelPlace", plots.LIST_ROOM)):
        body = xml["Includes_NextCanvas.xml"].split(f'<include name="{name}">')[1].split("</definition>")[0]
        widths = re.findall(r'NextCanvasWide(\d+)\]">.*?name="w" value="(\d+)"', body)
        assert {int(canvas): int(width) for canvas, width in widths} == room, f"{name}: {widths}"
    font = re.search(r"<name>next_body26</name>\s*<filename>(.*?)</filename>\s*<size>(\d+)</size>",
                     xml["Font.xml"])
    assert (font[1], int(font[2])) == (Path(plots.FONT).name, plots.SIZE)
    fades = re.search(r'<expression name="NextPlotFades">(.*?)</expression>', views)[1]
    assert fades == plots.OUR_FONTS


if __name__ == "__main__":
    check_wrap(check_font())
    check_parts()
    check_skin()
    print("plots: ok")
