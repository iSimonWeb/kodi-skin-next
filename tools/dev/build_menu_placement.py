#!/usr/bin/env python3
"""Generates the context menu's placement tables (Includes_Next.xml):
NextContextMenuAt (offsets for DialogContextMenu's <coordinates>, relative to
Kodi's centring on the focused container), NextMenuSpotAt (slides to the card's
centre, absolute, for Custom_1111_MenuSpot.xml) and NextMenuRowTop (the
page's own row's title y on Home and Search, to which the helper adds the room
to a row the pointer focused). Writes them in place; --check fails if they
are stale.

Geometry is the skin's (Home.xml rows, Includes_NextLibraryViews.xml views,
NextLauncherGrid, Custom_1107_Search.xml's rows, which are Home's and take
its home_* cells, and DialogVideoInfo.xml's seasons and cast). Cards zoom
to 108 % with a 4 px ring; the menu clears the zoomed ring by GAP, or the list row's seat by GAP, but never past the
neighbouring card's edge, so no sliver of it peeks between the menu and the
card. Where the far end would leave less than PEEK of the next card
showing, the panel reaches that card's edge instead.
"""
import re
import sys
from pathlib import Path

from build_canvas_sizes import GRID_WIDTH, canvases, grid_extra

PANEL_W = 480
GAP = 32
PEEK = 48
SAFE = 120
ZOOM = 1.08
# addon.xml's canvases, told apart by Skin.AspectRatio: the heights with the
# aspects that have them, the widths by Includes_NextCanvas.xml's names.
SCREENS = {1080: "$EXP[NextCanvas1080]", 1200: "$EXP[NextCanvas1200]",
           1280: "String.IsEqual(Skin.AspectRatio,3:2)", 1440: "String.IsEqual(Skin.AspectRatio,4:3)"}
TALLEST = max(SCREENS)
WIDTHS = sorted(canvases())
WIDEST = max(WIDTHS)


def P(name):
    return f"Window(Home).Property(Next.Menu.{name})"


def cell(c):
    return f"String.IsEqual({P('Cell')},{c})"


def eq(name, v):
    return f"Integer.IsEqual({P(name)},{v})"


def screen(s):
    return SCREENS[s]


def wide(w):
    return f"$EXP[NextCanvasWide{w}]"


def num(v):
    v = round(v, 1)
    return str(int(v)) if v == int(v) else str(v)


def panel_left(card_cx, ring_half, slot=None, card=None, width=1920):
    # slot, card: the row's pitch and card width, so the edge can stop at the
    # next card's near edge and the panel's far end leave no sliver of the
    # card it ends over (a peek under PEEK is a sliver).
    edge = ring_half + GAP
    if slot:
        edge = min(edge, slot - card / 2)
        far = edge + PANEL_W
        over = round(far / slot) * slot + card / 2 - far
        if 0 < over < PEEK and edge + over <= slot - card / 2:
            edge += over
    right = card_cx + edge
    if right + PANEL_W <= width - SAFE:
        return right
    return card_cx - edge - PANEL_W


def ring_half(ring_w, zoom=True):
    return ring_w * (ZOOM if zoom else 1) / 2


lefts, tops, spot_x, spot_y = [], [], [], []


def place_x(cond, count, cx, ring, slot, card, left, list_width):
    """The menu's x and the card's centre, by the card's place in its row, on
    every canvas width. count and list_width take the width."""
    for w in WIDTHS:
        for i in range(count(w)):
            lefts.append((f"{cond(i)} + {wide(w)}", kodi_x(
                left + list_width(w) / 2, panel_left(cx(i), ring, slot, card, w))))
    for i in range(count(WIDEST)):
        spot_x.append((cond(i), cx(i)))


def kodi_x(container_cx, panel):
    # Kodi puts the dialog's x at coord + container centre - 999's width / 2
    # (720), and the panel sits 120 into the dialog.
    return panel - (container_cx - 360 + 120)


# Home's and Search's rows, by list id and height (Home.xml,
# Custom_1107_Search.xml). The page's own row's title sits at the page's top
# (Home's 176, Search's 200) while another row shows below it; the last row
# shown sits under the one before it instead (both pages' slides), and lifts
# the page when the screen would cut it (lifts, read from the windows).
HOME_ROWS = [(2100, 393), (2200, 492), (2300, 393), (2400, 393), (2500, 418), (2600, 393), (2700, 418)]
SEARCH_ROWS = [(4100, 492), (4200, 492), (4300, 393), (4400, 393), (4500, 418), (4600, 418), (4700, 418)]
HOME_TOP, SEARCH_TOP = 176, 200
HERO_TOP = 760       # the first row's title under the resting hero
HOME_PAGE, SEARCH_PAGE = "Next.Home.Row", "Next.Search.Row"
XML = Path(__file__).resolve().parents[2] / "skin.next" / "xml"


def lifts(window):
    """{expression: px} of a page's Low slides, which lift its last row."""
    return {f"Next{when}": int(y) for when, y in re.findall(
        r'<param name="when" value="(\w+Low\w+)" />\s*<param name="y" value="(\d+)" />', (XML / window).read_text())}


ROW_GAP = 24
HOME_MENU_DY = -36   # the menu's centre above its row's


def row_tops(rows, top, page):
    """(condition, title y) for the page's row, the first that holds wins."""
    at = lambda rid: f"String.IsEqual(Window(Home).Property({page}),{rid})"
    out = []
    for i, (rid, _) in enumerate(rows[:-1]):
        below = " | ".join(f"Control.IsVisible({r + 10})" for r, _ in rows[i + 1:])
        out.append((f"{at(rid)} + [{below}]", top))
    for i, (rid, _) in enumerate(rows):
        for prid, ph in reversed(rows[:i]):
            out.append((f"{at(rid)} + Control.IsVisible({prid + 10})", top + ph + ROW_GAP))
    return out


def lifted_tops(window, rows, top):
    # Only a poster row, a page's tallest, sits above a lifted one.
    under = top + max(h for _, h in rows) + ROW_GAP
    return [(f"$EXP[{name}]", under - y) for name, y in lifts(window).items()]


def shown_tops(window, rows, top):
    """Every y a row's title can have with its art on the screen, whichever
    rows show and wherever the page is: the pointer reaches them all."""
    out = set()
    for mask in range(1, 1 << len(rows)):
        starts, y = [], 0
        for i, (_, h) in enumerate(rows):
            if mask >> i & 1:
                starts.append(y)
                y += h + ROW_GAP
        pages = [top - s for s in starts[:-1]] or [top]
        if len(starts) > 1:     # the last row lifts the page
            pages += [top - starts[-2] - y for y in lifts(window).values()]
        if window == "Home.xml":
            pages.append(HERO_TOP)
        out |= {p + s for p in pages for s in starts}
    return {y for y in out if 0 <= y and y + 48 + 24 < TALLEST}


ROW_TOPS = (lifted_tops("Custom_1107_Search.xml", SEARCH_ROWS, SEARCH_TOP) + row_tops(SEARCH_ROWS, SEARCH_TOP, SEARCH_PAGE)
            + lifted_tops("Home.xml", HOME_ROWS, HOME_TOP) + row_tops(HOME_ROWS, HOME_TOP, HOME_PAGE))

# Their cards: list x 96, to the right edge, card at 24 in its slot.
HOME = [("home_landscape", 448, 400, 225, 408),
        ("home_poster", 264, 216, 324, 224),
        ("home_square", 298, 250, 250, 258)]
HOME_TOPS = sorted(shown_tops("Home.xml", HOME_ROWS, HOME_TOP)
                   | shown_tops("Custom_1107_Search.xml", SEARCH_ROWS, SEARCH_TOP))
for name, iw, cw, ch, rw in HOME:
    place_x(lambda p: f"{cell(name)} + {eq('Position', p)}", lambda w: (w - 96) // iw,
            lambda p: 96 + 24 + p * iw + cw / 2, ring_half(rw), iw, cw, 96, lambda w: w - 96)
    for t in HOME_TOPS:
        spot_y.append((f"{cell(name)} + {eq('RowTop', t)}", t + 48 + 24 + ch / 2))
# Kodi centres the menu on the focused row as if the rows above it took no
# room: a grouplist places its rows only as it draws them. The helper notes
# that room as Shift (menu_anchor.py's ROW_PITCH), any sum of the pitches of
# the rows above.
def shifts(rows):
    sums = {0}
    for _, h in rows[:-1]:
        sums |= {s + h + ROW_GAP for s in sums}
    return sorted(sums)


for s in sorted(set(shifts(HOME_ROWS)) | set(shifts(SEARCH_ROWS))):
    tops.append((f"String.StartsWith({P('Cell')},home_) + {eq('Shift', s)}", HOME_MENU_DY + s))

# The library Grid (5100): x 124, top 152, to the screen's bottom, as wide as
# build_canvas_sizes.py has it.
GRID = [("poster", 264, 444, 216, 324, 224),
        ("square", 264, 360, 216, 216, 224),
        ("landscape", 448, 345, 400, 225, 408)]
for name, iw, ih, cw, ch, rw in GRID:
    grid_width = lambda w: GRID_WIDTH + grid_extra(w)
    place_x(lambda c: f"{cell(name)} + {eq('Column', c)}", lambda w: grid_width(w) // iw,
            lambda c: 124 + c * iw + 24 + cw / 2, ring_half(rw), iw, cw, 124, grid_width)
    for s in SCREENS:
        for r in range((s - 152) // ih):
            cy = 152 + r * ih + 24 + ch / 2
            cond = f"{cell(name)} + {eq('Row', r)} + {screen(s)}"
            tops.append((cond, cy - (152 + (s - 152) / 2)))
            spot_y.append((cond, cy))

# The add-on launcher's grids (5101-5107): x 96, top 296, to the right edge.
place_x(lambda c: f"{cell('launcher')} + {eq('Column', c)}", lambda w: (w - 96) // 264,
        lambda c: 96 + c * 264 + 24 + 108, ring_half(224), 264, 216, 96, lambda w: w - 96)
for s in SCREENS:
    for r in range((s - 296) // 360):
        cy = 296 + r * 360 + 24 + 108
        cond = f"{cell('launcher')} + {eq('Row', r)} + {screen(s)}"
        tops.append((cond, cy - (296 + (s - 296) / 2)))
        spot_y.append((cond, cy))

# The library List (5200): x 148, top 176, 1058 wide; rows don't zoom.
rows_cond = f"[{cell('row72')} | {cell('row88')}]"
lefts.append((rows_cond, kodi_x(148 + 529, panel_left(148 + 529, 529))))
spot_x.append((rows_cond, 148 + 529))
for name, h in (("row72", 72), ("row88", 88)):
    for s in SCREENS:
        for p in range((s - 176) // h):
            cy = 176 + p * h + h / 2
            cond = f"{cell(name)} + {eq('Position', p)} + {screen(s)}"
            tops.append((cond, cy - (176 + (s - 176) / 2)))
            spot_y.append((cond, cy))

# The video info's rows (DialogVideoInfo.xml): lists as Home's (x 96, to
# the right edge, card at 24 in its slot), 444 tall, in a page anchored to the
# screen's bottom whose first row's title sits at 712, lifted 536 while a
# poster row has focus. The seasons are always its first row and lift; the
# show's cast under a season lies below the cast (list 50, a 328 row with
# its gap) when that shows, which the helper notes as Shift.
INFO_TOP, INFO_LIFT, INFO_LIST_H = 712, 536, 444
INFO = [("info_poster", 264, 216, 324, 224, (0,), True),
        ("info_cast", 208, 160, 160, 168, (0, 352), False)]
for name, iw, cw, ch, rw, shifts_, lifted in INFO:
    place_x(lambda p: f"{cell(name)} + {eq('Position', p)}", lambda w: (w - 96) // iw,
            lambda p: 96 + 24 + p * iw + cw / 2, ring_half(rw), iw, cw, 96, lambda w: w - 96)
    for sh in shifts_:
        tops.append((f"{cell(name)} + {eq('Shift', sh)}", 24 + ch / 2 - INFO_LIST_H / 2 + sh))
        for s in SCREENS:
            title = s - 1080 + INFO_TOP - (INFO_LIFT if lifted else 0) + sh
            spot_y.append((f"{cell(name)} + {eq('Shift', sh)} + {screen(s)}", title + 48 + 24 + ch / 2))


def block(name, entries, tag):
    out = []
    for cond, v in entries:
        out.append(f'\t\t<include content="NextContextMenu{tag}" condition="{cond}">'
                   f'<param name="{"x" if tag == "Left" else "y"}" value="{num(v)}" /></include>')
    return "\n".join(out)


def tables():
    out = ['\t<include name="NextContextMenuAt">', block("at", lefts, "Left"), block("at", tops, "Top"), '\t</include>',
           '\t<include name="NextMenuSpotAt">']
    out += [f'\t\t<animation effect="slide" end="{num(v)},0" time="0" condition="{cond}">Conditional</animation>'
            for cond, v in spot_x]
    out += [f'\t\t<animation effect="slide" end="0,{num(v)}" time="0" condition="{cond}">Conditional</animation>'
            for cond, v in spot_y]
    out += ['\t</include>', '\t<variable name="NextMenuRowTop">']
    out += [f'\t\t<value condition="{cond}">{y}</value>' for cond, y in ROW_TOPS]
    out += [f'\t\t<value condition="Window.IsActive(1107)">{SEARCH_TOP}</value>',
            f'\t\t<value condition="$EXP[NextHeroRest]">{HERO_TOP}</value>',
            f'\t\t<value>{HOME_TOP}</value>', '\t</variable>']
    return "\n".join(out)


def patched(xml):
    """Includes_Next.xml with its three blocks replaced, each where it stands."""
    new = tables()
    for tag, name in (("include", "NextContextMenuAt"), ("include", "NextMenuSpotAt"), ("variable", "NextMenuRowTop")):
        shape = re.compile(rf'\t<{tag} name="{name}">.*?\n\t</{tag}>', re.S)
        xml, found = shape.subn(lambda _: shape.search(new).group(0), xml)
        if found != 1:
            sys.exit(f"{name}: found {found} times in Includes_Next.xml")
    return xml


if __name__ == "__main__":
    target = XML / "Includes_Next.xml"
    old = target.read_text()
    new_text = patched(old)
    if "--check" in sys.argv:
        if new_text != old:
            sys.exit("the menu tables are stale: run tools/dev/build_menu_placement.py")
        print("menu placement: ok")
    else:
        target.write_text(new_text)
