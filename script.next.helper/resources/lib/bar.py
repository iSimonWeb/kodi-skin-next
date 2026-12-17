# SPDX-License-Identifier: GPL-2.0-only
"""Home's bar and the library rail, in the order our skin settings save.

The order is one skin string, Next.Bar.Order: every entry's key in list
order, an unticked one prefixed with "-". Ticked entries are pills on Home's
bar and rows in the rail; the rest wait in More, which is always last and
isn't in the string. Kodi can't reorder static XML, so we render the order
into the skin's xml/Includes_NextBar.xml, whose second line marks the order
it holds. The repo tracks that file rendered for the default order.

No Kodi imports, so the host can run it:
  python3 bar.py --write PATH   render the default order into PATH
  python3 bar.py --check PATH   fail when PATH differs from that render
"""
import itertools
import re
import sys

SETTING = "Next.Bar.Order"
FILE = "Includes_NextBar.xml"
# Home's bar holds this many pills before More on the narrowest canvas.
MAX_TICKED = 6
MORE_ROW = 9008
GUEST_ROW = 9007     # the rail's row for an unticked entry's page while it is open
LOGO_ROW = 9010
# Probe j (1-based, j-th collapsible pill) is 9176 - j: TV shows' 9175 when
# the default order collapses TV shows last.
PROBE_BASE = 9176
# The rail's More list (Includes_NextLibrary.xml, NextRailMore) opens upward
# when it would pass the safe bottom: More's top in the rail with no section
# row above it, a row's step, and the list's panel, which starts above More's
# top and holds its padding and a row of 80 for each of up to seven rows.
RAIL_MORE_TOP = 146
RAIL_ROW_STEP = 64
RAIL_MORE_ROWS = 7
RAIL_MORE_PANEL_RISE = 26     # the panel's top above More's
RAIL_MORE_PANEL_PAD = 32      # the panel's height past its rows
RAIL_MORE_ROW = 80
SAFE_BOTTOM = 1032

_WEATHER_ON = "!String.IsEmpty(Weather.Plugin)"
_WEATHER_OFF = "String.IsEmpty(Weather.Plugin)"


def _go(builtin, target):
    """The same target as Home's ActivateWindow and the rail's ReplaceWindow."""
    return f"{builtin}({target})"


class Entry:
    """One of the bar's entries: its pill's and rail row's ids, label and
    glyph; targets, (condition, window and path) pairs that Home opens with
    ActivateWindow and the rail with ReplaceWindow; current, the rail's
    expression for the entry's page; more, the builtin its More entry uses
    (as before customising); shown, any condition it needs to show at all."""

    def __init__(self, key, pill, row, label, glyph, targets, current,
                 more="ActivateWindow", shown=""):
        self.key = key
        self.pill = pill
        self.row = row
        self.label = label
        self.glyph = glyph
        self.targets = targets
        self.current = current
        self.more = more
        self.shown = shown

    def actions(self, builtin):
        return [(cond, _go(builtin, target)) for cond, target in self.targets]


# A library section with nothing in it opens its sources instead, where
# Kodi offers to add one.
ENTRIES = [
    Entry("movies", 9103, 9003, "$LOCALIZE[342]", "&#xE792;",
          [("Library.HasContent(movies)", "Videos,videodb://movies/titles/,return"),
           ("!Library.HasContent(movies)", "Videos,sources://video/,return")],
          "$EXP[NextRailMovies]"),
    Entry("tvshows", 9104, 9004, "$LOCALIZE[20343]", "&#xE754;",
          [("Library.HasContent(tvshows)", "Videos,videodb://tvshows/titles/,return"),
           ("!Library.HasContent(tvshows)", "Videos,sources://video/,return")],
          "$EXP[NextRailTVShows]"),
    Entry("music", 9105, 9005, "$LOCALIZE[2]", "&#xE340;",
          [("Library.HasContent(music)", "Music,root,return"),
           ("!Library.HasContent(music)", "Music,sources://music/,return")],
          "$EXP[NextRailMusic]"),
    Entry("livetv", 9106, 9006, "$LOCALIZE[19020]", "&#xE0F2;",
          [("", "TVChannels")], "$EXP[NextRailTV]"),
    Entry("radio", 9107, 9031, "$LOCALIZE[19021]", "&#xE77E;",
          [("", "RadioChannels")], "$EXP[NextRailRadio]", more="ReplaceWindow"),
    # The add-on launcher is a dialog-like window over the area: it opens on
    # top from the rail too.
    Entry("addons", 9109, 9032, "$LOCALIZE[24001]", "&#xE596;",
          [("", "1100")], "$EXP[NextRailPageAddons]"),
    Entry("musicvideos", 9111, 9033, "$LOCALIZE[20389]", "&#xE740;",
          [("Library.HasContent(musicvideos)", "Videos,musicvideos,return"),
           ("!Library.HasContent(musicvideos)", "Videos,sources://video/,return")],
          "$EXP[NextRailPageMusicVideos]", more="ReplaceWindow"),
    Entry("games", 9112, 9034, "$LOCALIZE[15016]", "&#xE26E;",
          [("", "Games")], "Window.IsActive(games)", more="ReplaceWindow",
          shown="System.GetBool(gamesgeneral.enable)"),
    Entry("pictures", 9113, 9035, "$LOCALIZE[1]", "&#xE2CA;",
          [("", "Pictures")], "$EXP[NextRailPagePictures]", more="ReplaceWindow"),
    Entry("files", 9114, 9036, "$LOCALIZE[3]", "&#xE24A;",
          [("", "Videos,root")], "$EXP[NextRailPageFiles]", more="ReplaceWindow"),
    Entry("favourites", 9115, 9037, "$LOCALIZE[10134]", "&#xE46A;",
          [("", "favouritesbrowser")], "Window.IsActive(favouritesbrowser)",
          more="ReplaceWindow"),
    Entry("weather", 9116, 9038, "$LOCALIZE[8]", "&#xE540;",
          [(_WEATHER_ON, "Weather"), (_WEATHER_OFF, "servicesettings,weather")],
          "Window.IsActive(weather)", more="ReplaceWindow"),
]
BY_KEY = {e.key: e for e in ENTRIES}
DEFAULT = "movies,tvshows,music,livetv,radio,addons,-musicvideos,-games,-pictures,-files,-favourites,-weather"


def parse(text):
    """The saved string as [(key, ticked)], every entry once: unknown and
    repeated keys drop out, missing ones join at the end unticked, ticks past
    MAX_TICKED come off, and an order with no ticked entry that always shows
    (not Games alone) is the default."""
    order, seen = [], set()
    for part in (text or "").split(","):
        part = part.strip()
        ticked = not part.startswith("-")
        key = part.lstrip("-")
        if key in BY_KEY and key not in seen:
            seen.add(key)
            order.append((key, ticked))
    order += [(e.key, False) for e in ENTRIES if e.key not in seen]
    count = 0
    for i, (key, ticked) in enumerate(order):
        if ticked:
            count += 1
            if count > MAX_TICKED:
                order[i] = (key, False)
    if not any(t and not BY_KEY[k].shown for k, t in order):
        return parse(DEFAULT)
    return order


def serialise(order):
    return ",".join(key if ticked else f"-{key}" for key, ticked in order)


def _anchor(ticked):
    """The pill that always shows: the first ticked entry with no condition
    of its own, so a bar led by Games still has one with games off."""
    return next(e for e in ticked if not e.shown)


def first_pill(order):
    return _anchor([BY_KEY[k] for k, t in order if t]).pill


def locked(order, key):
    """Whether unticking key would leave no ticked entry that always shows."""
    return not any(t and k != key and not BY_KEY[k].shown for k, t in order)


def _esc(text):
    """Attribute-safe text; character references (a glyph's &#xE792;) stay."""
    return re.sub(r"&(?!#x[0-9A-Fa-f]+;)", "&amp;", text).replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def _both(*conds):
    conds = [c for c in conds if c]
    if len(conds) == 1:
        return conds[0]
    return " + ".join(f"[{c}]" if "|" in c else c for c in conds)


def _clicks(out, pad, actions, tag="onclick"):
    for cond, action in actions:
        attr = f' condition="{_esc(cond)}"' if cond else ""
        out.append(f"{pad}<{tag}{attr}>{action}</{tag}>")


def _param(out, pad, name, value):
    out.append(f'{pad}<param name="{name}" value="{_esc(value)}" />')


def _fits(key):
    return f"$EXP[NextBarFits_{key}]"


def _rail_row(o, row, up, down, glyph, label, current, visible, actions):
    """One of the rail's section rows: its button, then its front. The button
    is an include of its own as Kodi fills in <nested /> only straight under
    an include's outermost control: any deeper, the onclicks are lost."""
    pad = "\t\t\t\t"
    o += ['\t\t\t<control type="group">', f"{pad}<width>440</width>", f"{pad}<height>60</height>"]
    if visible:
        o.append(f"{pad}<visible>{_esc(visible)}</visible>")
    o.append(f'{pad}<include content="NextRailSectionButton">')
    for name, value in (("id", row), ("up", up), ("down", down), ("view", "$PARAM[view]")):
        _param(o, pad + "\t", name, str(value))
    _clicks(o, pad + "\t", actions)
    o += [f"{pad}</include>", f'{pad}<include content="NextRailRowFront">']
    for name, value in (("id", row), ("glyph", glyph), ("label", label), ("current", current)):
        _param(o, pad + "\t", name, str(value))
    o += [f"{pad}</include>", "\t\t\t</control>"]


def render(order):
    order = parse(serialise(order))
    ticked = [BY_KEY[k] for k, t in order if t]
    unticked = [BY_KEY[k] for k, t in order if not t]
    anchor = _anchor(ticked)
    collapsible = [e for e in ticked if e is not anchor]
    o = ['<?xml version="1.0" encoding="utf-8"?>',
         f"<!-- next-bar: {serialise(order)} -->",
         "<!-- Written by script.next.helper (resources/lib/bar.py) from our skin",
         "     settings' order: edit bar.py, not this file. The repo's copy holds",
         "     the default order, kept in step by tools/dev/gen-bar.sh. -->",
         "<includes>"]

    o += ["\t<!-- Whether each entry's pill fits on Home's bar, from the probes that",
          "\t     lay the bar out with it (NextHomeBarProbes): the pills collapse into",
          "\t     More from the end. While More's dialog (1109) is open, from the",
          "\t     count More's select left in Next.Bar.Fits, as the dialog's list",
          "\t     would take its first entry before probes of its own had laid out;",
          "\t     opened some other way, the dialog takes every pill as fitting.",
          "\t     The first pill that always shows always fits, and the unticked",
          "\t     never show. -->"]
    for e in ENTRIES:
        if e is anchor:
            expr = "true"
        elif e in collapsible:
            j = collapsible.index(e) + 1
            prop = "Window(Home).Property(Next.Bar.Fits)"
            expr = (f"[!Window.IsVisible(1109) + !Container({PROBE_BASE - j}).HasNext] | "
                    f"[Window.IsVisible(1109) + [String.IsEmpty({prop}) | "
                    f"Integer.IsGreater({prop},{j - 1})]]")
        else:
            expr = "false"
        o.append(f'\t<expression name="NextBarFits_{e.key}">{_esc(expr)}</expression>')

    # Home's pills.
    o += ["\t<!-- Home's pills in our order, then More (NextBarEntryPill). -->",
          '\t<include name="NextHomeBarPills">',
          "\t\t<param name=\"ghost\">false</param>",
          "\t\t<definition>"]
    for e in ticked:
        o.append('\t\t\t<include content="NextBarEntryPill">')
        _param(o, "\t\t\t\t", "id", str(e.pill))
        _param(o, "\t\t\t\t", "label", e.label)
        _param(o, "\t\t\t\t", "ghost", "$PARAM[ghost]")
        visible = e.shown
        if e is not anchor:
            visible = _both(e.shown, f"{_fits(e.key)} | Control.HasFocus({e.pill})")
        if visible:
            _param(o, "\t\t\t\t", "visible", visible)
        _clicks(o, "\t\t\t\t", e.actions("ActivateWindow"))
        o.append("\t\t\t</include>")
    o.append('\t\t\t<include content="NextBarMorePill">')
    _param(o, "\t\t\t\t", "ghost", "$PARAM[ghost]")
    o.append("\t\t\t\t<onclick>SetProperty(Next.Bar.Fits,0,home)</onclick>")
    for j in range(1, len(collapsible) + 1):
        o.append(f'\t\t\t\t<onclick condition="!Container({PROBE_BASE - j}).HasNext">'
                 f"SetProperty(Next.Bar.Fits,{j},home)</onclick>")
    o += ["\t\t\t</include>", "\t\t</definition>", "\t</include>"]
    # Right from the logo: the first pill on show.
    o.append('\t<include name="NextBarLogoRight">')
    skipped = []
    for e in ticked[:ticked.index(anchor)]:
        o.append(f'\t\t<onright condition="{_esc(_both(*skipped, e.shown))}">{e.pill}</onright>')
        skipped.append(f"![{e.shown}]")
    if skipped:
        o.append(f'\t\t<onright condition="{_esc(_both(*skipped))}">{anchor.pill}</onright>')
    else:
        o.append(f"\t\t<onright>{anchor.pill}</onright>")
    o.append("\t</include>")

    # Probes: probe j lays out the pills up to the j-th collapsible one.
    o.append('\t<include name="NextHomeBarProbes">')
    for j in range(1, len(collapsible) + 1):
        o.append('\t\t<include content="NextHomeBarProbe">')
        _param(o, "\t\t\t", "id", str(PROBE_BASE - j))
        for e in ticked:
            if e is not anchor and e not in collapsible[:j]:
                continue
            o.append('\t\t\t<include content="NextHomeBarProbePill">')
            _param(o, "\t\t\t\t", "label", e.label)
            if e.shown:
                _param(o, "\t\t\t\t", "visible", e.shown)
            o.append("\t\t\t</include>")
        o.append("\t\t</include>")
    o.append("\t</include>")

    # More's entries, in list order: on Home the unticked and the collapsed,
    # in the rail the unticked but the one whose page the guest row shows.
    o += ["\t<!-- More's entries (NextMoreList): back runs first, rail is true",
          "\t     in the library rail. -->",
          '\t<include name="NextMoreListItems">',
          "\t\t<definition>"]
    for key, t in order:
        e = BY_KEY[key]
        if e is anchor:
            continue
        if t:
            visible = _both(e.shown, "!$PARAM[rail]", f"!{_fits(e.key)}")
        else:
            visible = _both(e.shown, f"!$PARAM[rail] | ![{e.current}]")
        o += ["\t\t\t<item>", f"\t\t\t\t<label>{e.label}</label>",
              "\t\t\t\t<onclick>$PARAM[back]</onclick>"]
        _clicks(o, "\t\t\t\t", e.actions(e.more))
        o += [f"\t\t\t\t<visible>{_esc(visible)}</visible>", "\t\t\t</item>"]
    o += ["\t\t</definition>", "\t</include>"]

    # The rail: ticked rows, the guest row, then More (static).
    rows = [e.row for e in ticked] + [GUEST_ROW]
    o += ["\t<!-- The rail's section rows in our order, then the guest row: the",
          "\t     page of an unticked entry while it is open. -->",
          '\t<include name="NextRailSections">',
          "\t\t<definition>"]
    for i, e in enumerate(ticked):
        _rail_row(o, e.row, rows[i - 1] if i else LOGO_ROW, rows[i + 1], e.glyph, e.label,
                  e.current, e.shown, e.actions(_rail_builtin(e)))
    _rail_row(o, GUEST_ROW, rows[-2], MORE_ROW, "$VAR[NextRailGuestGlyph]",
              "$VAR[NextRailGuestLabel]", "true", "$EXP[NextRailGuest]",
              [(_both(e.current, c), a) for e in unticked for c, a in e.actions(_rail_builtin(e))])
    o += ["\t\t</definition>", "\t</include>"]
    o += ['\t<include name="NextRailLogoDown">',
          f"\t\t<ondown>{ticked[0].row}</ondown>",
          "\t</include>"]

    # The rail opens on the open page's row: a ticked entry's, or the guest's.
    o += ['\t<include name="NextRailRouter">']
    for e in ticked:
        o.append(f'\t\t<onfocus condition="{_esc(e.current)}">SetFocus({e.row})</onfocus>')
    o.append(f'\t\t<onfocus condition="$EXP[NextRailGuest]">SetFocus({GUEST_ROW})</onfocus>')
    o.append("\t</include>")

    guest = " | ".join(f"[{e.current}]" for e in unticked) or "false"
    o.append(f'\t<expression name="NextRailGuest">{_esc(guest)}</expression>')
    for name, attr in (("NextRailGuestGlyph", "glyph"), ("NextRailGuestLabel", "label")):
        o.append(f'\t<variable name="{name}">')
        for e in unticked:
            o.append(f'\t\t<value condition="{_esc(e.current)}">{getattr(e, attr)}</value>')
        o.append("\t\t<value></value>")
        o.append("\t</variable>")
    o += ["\t<!-- The rail opens on its default row on a page none of the entries",
          "\t     names. -->"]
    sections = " | ".join(f"[{e.current}]" for e in ENTRIES)
    o.append(f'\t<expression name="NextRailHasSection">{_esc(sections)}</expression>')
    o += ["\t<!-- The rail's More list opens upward from More when it would pass",
          "\t     the safe bottom, from the rows on show above More and its own. -->"]
    o.append(f'\t<expression name="NextRailMoreUp">{_esc(_rail_more_up(ticked))}</expression>')
    o.append("</includes>")
    return "\n".join(o) + "\n"


def _rail_more_up(ticked):
    """When the rail's More list would pass SAFE_BOTTOM, for each mix of
    the guest row and the ticked rows that show only on a condition."""
    conditional = [e for e in ticked if e.shown]
    terms = []
    for guest, *states in itertools.product((False, True), *[(False, True)] * len(conditional)):
        rows = len(ticked) - states.count(False) + guest
        bottom = RAIL_MORE_TOP + RAIL_ROW_STEP * rows - RAIL_MORE_PANEL_RISE + RAIL_MORE_PANEL_PAD
        need = next((n for n in range(1, RAIL_MORE_ROWS + 1)
                     if bottom + RAIL_MORE_ROW * n > SAFE_BOTTOM), None)
        if need is None:
            continue
        conds = ["$EXP[NextRailGuest]" if guest else "!$EXP[NextRailGuest]"]
        conds += [e.shown if on else f"![{e.shown}]" for e, on in zip(conditional, states)]
        conds.append(f"Integer.IsGreater(Container(9310).NumItems,{need - 1})")
        terms.append(_both(*conds))
    return " | ".join(f"[{t}]" for t in terms) or "false"


def _rail_builtin(e):
    """The rail switches areas in place, so Esc leads Home; the add-on
    launcher opens on top, as it does from Home."""
    return "ActivateWindow" if e.key == "addons" else "ReplaceWindow"


def marker(text):
    """The order a rendered file holds, from its second line, or None."""
    lines = text.splitlines()
    if len(lines) > 1 and lines[1].startswith("<!-- next-bar: "):
        text = lines[1][len("<!-- next-bar: "):]
        return text[:-4] if text.endswith(" -->") else text
    return None


def _main(argv):
    if len(argv) != 3 or argv[1] not in ("--write", "--check"):
        print(__doc__, file=sys.stderr)
        return 2
    text = render(parse(DEFAULT))
    if argv[1] == "--write":
        with open(argv[2], "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        return 0
    with open(argv[2], encoding="utf-8") as f:
        if f.read() != text:
            print(f"{argv[2]} differs from bar.py's default render", file=sys.stderr)
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(_main(sys.argv))
