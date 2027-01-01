# SPDX-License-Identifier: GPL-2.0-only
"""The library panel's plot, broken into lines for the skin.

A plot too long for its box melts away over its last line and a half, in slices
that each draw the text again (NextPanelPlot). Kodi wraps a textbox's text for
every copy, which froze a TV as focus reached a title (docs/decisions.md, "What
Home costs at rest"). A label only breaks at [CR], so we find the lines once,
as Kodi would: with the widths in the skin's own font, each rounded to a whole
pixel of what Kodi draws.

The skin shows the lines while Next.Plot.Of is the focused item's path, and the
plot as it is, cut off flat, when Next.Plot.Kind says it can't be measured."""
import re
import struct

import xbmc
import xbmcgui
import xbmcvfs

from resources.lib import canvas, reads

FONT = "special://skin/fonts/AtkinsonHyperlegibleNext-Regular.ttf"
SIZE = 26                 # next_body26 in the skin's Font.xml
# The plot's boxes (NextInfoPanel's plot_id and song_plot_id) and the lines each has.
BOXES = {5191: 10, 5192: 3, 5193: 10, 5194: 3}
# How wide they are, by the canvas (NextGridPanelPlace and NextListPanelPlace).
GRID_ROOM = {1920: 516, 2040: 636, 2160: 756, 2338: 670, 2560: 628}
LIST_ROOM = {1920: 516, 2040: 636, 2160: 756, 2338: 860, 2560: 860}
MELTING = 2               # the last lines, which the slices draw
# Each view's list, its boxes and their width: a box in the view that is out still
# says it is visible.
VIEWS = ((5100, (5191, 5192), GRID_ROOM), (5200, (5193, 5194), LIST_ROOM))
PATH, PLOT = "ListItem.FolderPath", "ListItem.Plot"
# What $VAR[NextInfoPlot] falls back to without a plot, so that we see it change.
OTHERS = ("ListItem.Property(Album_Description)", "ListItem.Property(Artist_Description)",
          "Container.ShowPlot", "ListItem.PlotOutline", "ListItem.AddonDescription")
OUR_FONTS = "String.IsEqual(Skin.Font,Default)"     # NextInfoPlotFades
PROP_OF, PROP_KIND = "Next.Plot.Of", "Next.Plot.Kind"
PROP_BODY, PROP_END, PROP_SHAPE = "Next.Plot.Body", "Next.Plot.End", "Next.Plot.Shape"
FITS, CUT, PLAIN = "fits", "cut", "plain"
BREAK = re.compile(r"\[CR\]|\r\n|\r|\n")
STYLED = re.compile(r"\[/?(B|I|LIGHT|COLOR|UPPERCASE|LOWERCASE|CAPITALIZE|TABS)\b")


def font_widths(data):
    """A TrueType font's advance for each codepoint it has, in ems."""
    tables = {}
    for i in range(struct.unpack_from(">H", data, 4)[0]):
        tag, _, offset, _ = struct.unpack_from(">4sLLL", data, 12 + 16 * i)
        tables[tag] = offset
    em = struct.unpack_from(">H", data, tables[b"head"] + 18)[0]
    metrics = struct.unpack_from(">H", data, tables[b"hhea"] + 34)[0]

    def advance(glyph):
        return struct.unpack_from(">H", data, tables[b"hmtx"] + 4 * min(glyph, metrics - 1))[0] / em

    cmap = tables[b"cmap"]
    for i in range(struct.unpack_from(">H", data, cmap + 2)[0]):
        at = cmap + struct.unpack_from(">L", data, cmap + 8 + 8 * i)[0]
        if struct.unpack_from(">H", data, at)[0] == 4:
            break
    else:
        raise ValueError("no format 4 cmap")
    double = struct.unpack_from(">H", data, at + 6)[0]      # twice the segments
    row = f">{double // 2}H"
    ends = struct.unpack_from(row, data, at + 14)
    starts = struct.unpack_from(row, data, at + 16 + double)
    deltas = struct.unpack_from(row, data, at + 16 + 2 * double)
    ranges_at = at + 16 + 3 * double
    ranges = struct.unpack_from(row, data, ranges_at)
    widths = {}
    for i, (start, end, delta, far) in enumerate(zip(starts, ends, deltas, ranges)):
        for code in range(start, min(end, 0xFFFE) + 1):
            glyph = code
            if far:
                glyph = struct.unpack_from(">H", data, ranges_at + 2 * i + far + 2 * (code - start))[0]
            if glyph or not far:
                glyph = (glyph + delta) & 0xFFFF
            if glyph:
                widths[chr(code)] = advance(glyph)
    return widths


def on_screen(widths, scale):
    """Those widths at SIZE, rounded as Kodi does when it draws scale times the canvas."""
    return {char: int(em * SIZE * scale + 0.5) / scale for char, em in widths.items()}


def wrap(text, widths, room, most):
    """text in lines no wider than room, and no more of them than one past most.
    None when it has styles or characters we can't measure."""
    if STYLED.search(text):
        return None
    lines = []
    space = widths[" "]
    for paragraph in BREAK.split(text.strip()):
        line, used = [], 0.0
        for word in paragraph.split(" "):
            try:
                wide = sum([widths[char] for char in word])
            except KeyError:
                return None
            while wide > room:          # a word wider than the box, cut where it ends
                if line:
                    lines.append(" ".join(line))
                    line, used = [], 0.0
                fits, taken = 0.0, 0
                while taken < len(word) and fits + widths[word[taken]] <= room:
                    fits += widths[word[taken]]
                    taken += 1
                taken = max(taken, 1)
                lines.append(word[:taken])
                word = word[taken:]
                wide = sum([widths[char] for char in word])
            if line and used + space + wide > room:
                lines.append(" ".join(line))
                line, used = [], 0.0
            used += wide + (space if line else 0.0)
            line.append(word)
        lines.append(" ".join(line))
        if len(lines) > most:
            return lines[:most + 1]
    return lines


def parts(lines, most):
    """The kind, the lines drawn plain, the ones that melt, and a text as tall
    as the whole, which gives the box its height."""
    cut = len(lines) > most
    shown = lines[:most]
    body, end = (shown[:-MELTING], shown[-MELTING:]) if cut else (shown, [])
    return (CUT if cut else FITS, "[CR]".join(body), "[CR]".join(end), "[CR]".join("." * len(shown)))


class Plots:
    """Keeps the skin's lines on the focused item."""

    def __init__(self):
        self.ems = None        # the font's widths, read once
        self.widths = {}       # by scale
        self.shown = None      # what the lines were made from
        self.failed = False    # measuring did, and we said so

    def _widths(self, scale):
        if self.ems is None:
            with open(xbmcvfs.translatePath(FONT), "rb") as font:
                self.ems = font_widths(font.read())
        if scale not in self.widths:
            self.widths = {scale: on_screen(self.ems, scale)}
        return self.widths[scale]

    def tick(self, win):
        box, rooms = next(((cid, rooms) for view, boxes, rooms in VIEWS for cid in boxes
                           if reads.cond(f"Control.IsVisible({view})")
                           and reads.cond(f"Control.IsVisible({cid})")), (None, None))
        ours = reads.cond(OUR_FONTS)
        path, plot, *others = reads.labels([PATH, PLOT, *OTHERS])
        if box is None or not ours or not path:
            return
        # What Kodi draws at: System.ScreenHeight is the screen's, and a 4K TV's
        # Kodi often draws at 1080p.
        tall = xbmcgui.getScreenHeight()
        now = (path, plot or tuple(others), box, tall, canvas.size())
        if now == self.shown and not reads.wiped(win, PROP_OF):
            return
        if not plot:       # an album's, a season's or an add-on's own text
            plot = xbmc.getInfoLabel("$VAR[NextInfoPlot]")
            if not plot or xbmc.getInfoLabel(PATH) != path:
                return     # focus moved on, and the next tick follows it
        across, high = canvas.size()
        most = BOXES[box]
        try:
            lines = wrap(plot, self._widths(tall / high), rooms[across], most)
        except Exception as e:     # the plot shows as it is, rather than not at all
            lines = None
            if not self.failed:
                xbmc.log(f"script.next.helper: plot lines failed: {e!r}", xbmc.LOGWARNING)
            self.failed = True
        kind, body, end, shape = parts(lines, most) if lines else (PLAIN, "", "", "")
        win.setProperty(PROP_BODY, body)
        win.setProperty(PROP_END, end)
        win.setProperty(PROP_SHAPE, shape)
        win.setProperty(PROP_KIND, kind)
        win.setProperty(PROP_OF, path)     # last: it shows the rest
        self.shown = now
