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
import re
import sys

SETTING = "Next.Bar.Order"
FILE = "Includes_NextBar.xml"
# Home's bar holds this many pills before More on the narrowest canvas.
MAX_TICKED = 6
MORE_ROW = 9008
GUEST_ROW = 9007     # the rail's row for an unticked entry's page while it is open
LOGO_ROW = 9010
# Probe j (1-based, j-th collapsible pill) is 9176 - j: Series's 9175 when
# the default order collapses Series last.
PROBE_BASE = 9176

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


ENTRIES = [
    Entry("movies", 9103, 9003, "$LOCALIZE[342]", "&#xE792;",
          [("Library.HasContent(movies)", "Videos,videodb://movies/titles/,return"),
           ("!Library.HasContent(movies)", "Videos,sources://video/,return")],
          "$EXP[NextRailMovies]"),
    Entry("tvshows", 9104, 9004, "$LOCALIZE[31861]", "&#xE754;",
          [("Library.HasContent(tvshows)", "Videos,videodb://tvshows/titles/,return"),
           ("!Library.HasContent(tvshows)", "Videos,sources://video/,return")],
          "$EXP[NextRailTVShows]"),
    Entry("music", 9105, 9005, "$LOCALIZE[2]", "&#xE340;",
          [("", "Music,root,return")], "$EXP[NextRailMusic]"),
    Entry("livetv", 9106, 9006, "$LOCALIZE[31862]", "&#xE0F2;",
          [("", "TVChannels")], "$EXP[NextRailTV]"),
    Entry("radio", 9107, 9031, "$LOCALIZE[19021]", "&#xE77E;",
          [("", "RadioChannels")], "$EXP[NextRailRadio]", more="ReplaceWindow"),
    # The add-on launcher is a dialog-like window over the area: it opens on
    # top from the rail too.
    Entry("addons", 9109, 9032, "$LOCALIZE[24001]", "&#xE596;",
          [("", "1100")], "$EXP[NextRailPageAddons]"),
    Entry("musicvideos", 9111, 9033, "$LOCALIZE[20389]", "&#xE740;",
          [("", "Videos,musicvideos,return")], "$EXP[NextRailPageMusicVideos]",
          more="ReplaceWindow"),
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
    # Our icon font has no weather glyph yet: moon-stars stands in.
    Entry("weather", 9116, 9038, "$LOCALIZE[8]", "&#xE58E;",
          [(_WEATHER_ON, "Weather"), (_WEATHER_OFF, "servicesettings,weather")],
          "Window.IsActive(weather)", more="ReplaceWindow"),
]
BY_KEY = {e.key: e for e in ENTRIES}
DEFAULT = "movies,tvshows,music,livetv,radio,addons,-musicvideos,-games,-pictures,-files,-favourites,-weather"


def parse(text):
    """The saved string as [(key, ticked)], every entry once: unknown and
    repeated keys drop out, missing ones join at the end unticked, ticks past
    MAX_TICKED come off, and an order with none ticked is the default."""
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
    if not count:
        return parse(DEFAULT)
    return order


def serialise(order):
    return ",".join(key if ticked else f"-{key}" for key, ticked in order)


def first_pill(order):
    return next(BY_KEY[k].pill for k, t in order if t)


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


def render(order):
    order = parse(serialise(order))
    ticked = [BY_KEY[k] for k, t in order if t]
    unticked = [BY_KEY[k] for k, t in order if not t]
    collapsible = ticked[1:]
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
          "\t     The first pill always fits, and the unticked never show. -->"]
    for e in ENTRIES:
        if e is ticked[0]:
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
        if e is not ticked[0]:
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
    o += ['\t<include name="NextBarLogoRight">',
          f"\t\t<onright>{ticked[0].pill}</onright>",
          "\t</include>"]

    # Probes: probe j lays out the pills up to the j-th collapsible one.
    o.append('\t<include name="NextHomeBarProbes">')
    for j in range(1, len(collapsible) + 1):
        o.append('\t\t<include content="NextHomeBarProbe">')
        _param(o, "\t\t\t", "id", str(PROBE_BASE - j))
        for e in ticked[:j + 1]:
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
        if e is ticked[0]:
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
        o.append('\t\t\t<include content="NextRailSectionRow">')
        _param(o, "\t\t\t\t", "id", str(e.row))
        _param(o, "\t\t\t\t", "up", str(rows[i - 1] if i else LOGO_ROW))
        _param(o, "\t\t\t\t", "down", str(rows[i + 1]))
        _param(o, "\t\t\t\t", "glyph", e.glyph)
        _param(o, "\t\t\t\t", "label", e.label)
        _param(o, "\t\t\t\t", "current", e.current)
        _param(o, "\t\t\t\t", "view", "$PARAM[view]")
        if e.shown:
            _param(o, "\t\t\t\t", "visible", e.shown)
        _clicks(o, "\t\t\t\t", e.actions(_rail_builtin(e)))
        o.append("\t\t\t</include>")
    o.append('\t\t\t<include content="NextRailSectionRow">')
    _param(o, "\t\t\t\t", "id", str(GUEST_ROW))
    _param(o, "\t\t\t\t", "up", str(rows[-2]))
    _param(o, "\t\t\t\t", "down", str(MORE_ROW))
    _param(o, "\t\t\t\t", "glyph", "$VAR[NextRailGuestGlyph]")
    _param(o, "\t\t\t\t", "label", "$VAR[NextRailGuestLabel]")
    _param(o, "\t\t\t\t", "current", "true")
    _param(o, "\t\t\t\t", "view", "$PARAM[view]")
    _param(o, "\t\t\t\t", "visible", "$EXP[NextRailGuest]")
    for e in unticked:
        _clicks(o, "\t\t\t\t", [(_both(e.current, c), a)
                                for c, a in e.actions(_rail_builtin(e))])
    o += ["\t\t\t</include>", "\t\t</definition>", "\t</include>"]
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
        o.append("\t</variable>")
    o.append("</includes>")
    return "\n".join(o) + "\n"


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
