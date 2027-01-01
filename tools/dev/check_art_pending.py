#!/usr/bin/env python3
"""Checks the helper's Next.Art.Pending flag (script.next.helper's
art_pending) on the host, without Kodi: it is set while a card shown in the
focused container has uncached art, and only for the art its shape shows; it
clears once that art is cached, given up, or focus leaves a followed
container; it doesn't look while the container scrolls, nor while nothing
could be pending and nothing changed; and the landing slots hold the paths
of the cards whose art is pending, then just landed, one each, on Home,
Search and the grid. It also reads skin.next/xml and fails when
art_pending's copies of the skin drift from it: the art variables
(evaluated on every mix of art against the Python), Home's and Search's
row shapes and item widths, the library grid's layouts and size, and
NextCardLanding's slots. It checks
small_copies' part in it, the copies of Kodi's own lists, and that a card's
fallback never names one; check_small_copies.py has the rest. It checks art_settled, which names the window and folder once they settle, so the
skin's cards stop fading their art in, and wide_art, which names the small
copies our feeds' wide cards show on Kodi 21.
Run: python3 -I tools/dev/check_art_pending.py
"""
import itertools
import re
import sys
import types
import xml.etree.ElementTree as ET
from pathlib import Path

STATE = {"focus": "2200", "window": "home", "scrolling": False, "conds": set(),
         "items": {}, "offset": {}, "reads": 0, "labels": {}}


def get_label(info):
    STATE["reads"] += 1
    if info == "System.CurrentControlId":
        return STATE["focus"]
    if info in STATE["labels"]:
        return STATE["labels"][info]
    m = re.fullmatch(r"Container\((\d+)\)\.(.+)", info)
    if not m:
        return ""
    cid, rest = int(m.group(1)), m.group(2)
    items = STATE["items"].get(cid, [])
    if rest == "NumItems":
        return str(len(items))
    m = re.fullmatch(r"ListItemPosition\((\d+)\)\.(.+)", rest)
    if not m:
        return ""
    n = STATE["offset"].get(cid, 0) + int(m.group(1))
    if n >= len(items):
        return ""
    return items[n].get(m.group(2), "")


def get_cond(cond):
    if cond.startswith("![") and cond.endswith("]"):
        return not get_cond(cond[2:-1])
    if cond == "Window.IsActive(home)":
        return STATE["window"] == "home"
    if cond.endswith(".Scrolling"):
        return STATE["scrolling"]
    if cond.endswith(".IsParentFolder"):
        return get_label(cond) == "1"
    return cond in STATE["conds"]


xbmc = types.ModuleType("xbmc")
xbmc.LOGDEBUG = xbmc.LOGINFO = xbmc.LOGWARNING = 0
xbmc.getInfoLabel = get_label
xbmc.getCondVisibility = get_cond
xbmc.Monitor = lambda: types.SimpleNamespace(abortRequested=lambda: False)
sys.modules["xbmc"] = xbmc
for name in ("xbmcgui", "xbmcvfs"):
    sys.modules[name] = types.ModuleType(name)

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "script.next.helper"))
from resources.lib import art_pending, canvas, small_copies, textures, wide_art  # noqa: E402
sys.path.insert(1, str(Path(__file__).resolve().parent))
import build_canvas_sizes  # noqa: E402
from resources.lib.art_pending import (  # noqa: E402
    ArtPending, BLANK_S, GRID, GRID_LANDSCAPE_SHOWN, PENDING_MAX_S, PENDING_S, PROP_ART_PENDING,
    RETURN_MAX_S)
from resources.lib.art_settled import (  # noqa: E402
    ArtSettled, PROP_SETTLED, PROP_SETTLED_PATH, SETTLE_S, WINDOW_KEY)
from resources.lib.art_pending import (  # noqa: E402
    GRID_LAYOUTS, GRID_PITCH, GRID_POSTER, GRID_TOP, GRID_WIDTH, HOME_ROWS, LANDSCAPE,
    LANDED_HOLD_S, LANDING_SLOTS, POSTER, PROP_LANDING, ROW_LEFT, SEARCH, SEARCH_ROWS, SQUARE, card_art,
    cacheable)

SKIN_XML = Path(__file__).resolve().parents[2] / "skin.next" / "xml"

CACHED = set()
LOOKED = []


def cached_path(url):
    LOOKED.append(url)
    return url if url in CACHED else None


textures.cached_path = cached_path


class Window:
    def __init__(self):
        self.props = {}

    def getProperty(self, key):
        return self.props.get(key, "")

    def setProperty(self, key, value):
        if value:
            self.props[key] = value
        else:                            # Kodi stores an empty value as none
            self.props.pop(key, None)

    def clearProperty(self, key):
        self.props.pop(key, None)


failures = []


def expect(what, win, flagged):
    got = win.getProperty(PROP_ART_PENDING) == "1"
    if got != flagged:
        failures.append(f"{what}: flag {'set' if got else 'clear'}")


def movie(n, **art):
    item = {"Label": f"m{n}", "DBID": str(n), "DBType": "movie"}
    item.update({f"Art({k})": v for k, v in art.items()})
    return item


def run():
    win, p = Window(), ArtPending()
    # Home's poster row: seven shown; the eighth is off screen.
    row = [movie(i, poster=f"http://x/p{i}.jpg", fanart=f"http://x/f{i}.jpg") for i in range(9)]
    CACHED.update(f"http://x/p{i}.jpg" for i in range(7))
    STATE["items"][2200] = row
    p.tick(win, 0.0)
    expect("cached row, fanart and off-screen poster uncached", win, False)
    LOOKED.clear()
    STATE["reads"] = 0
    p.tick(win, 5.0)
    if LOOKED or STATE["reads"] > 8:
        failures.append(f"nothing changed: looked again ({len(LOOKED)} urls, {STATE['reads']} reads)")

    row[3]["Art(poster)"] = "http://x/p3b.jpg"   # new art, not cached yet
    CACHED.add("http://x/p7.jpg")
    STATE["offset"][2200] = 1          # scrolled one on
    STATE["scrolling"] = True
    p.tick(win, 6.0)
    expect("while scrolling", win, False)
    STATE["scrolling"] = False
    p.tick(win, 6.1)
    expect("uncached poster on screen", win, True)
    p.tick(win, 6.1 + PENDING_S / 2)
    CACHED.add("http://x/p3b.jpg")
    p.tick(win, 6.1 + PENDING_S / 2)
    expect("cached between looks", win, True)
    p.tick(win, 6.1 + PENDING_S)
    expect("cached, looked again", win, False)

    # A skin reload wipes the property while flagged.
    row[4]["Art(poster)"] = "http://x/p4b.jpg"
    STATE["offset"][2200] = 0
    p.tick(win, 10.0)
    expect("uncached again", win, True)
    win.props.clear()
    p.tick(win, 10.0 + PENDING_S)
    expect("set again after a reload wiped it", win, True)

    # Art that never lands is given up, and not flagged again.
    p.tick(win, 10.0 + PENDING_MAX_S)
    expect("given up", win, False)
    STATE["focus"] = "3100"
    p.tick(win, 79.0)
    STATE["focus"] = "2200"
    p.tick(win, 80.0)
    expect("given-up art shown again", win, False)
    CACHED.add("http://x/p4b.jpg")

    # Art that had its chance isn't waited for again when its row comes back,
    # nor art seen for a moment each time, once the moments add up.
    leave = lambda at: (STATE.update(focus="3100"), p.tick(win, at), STATE.update(focus="2200"))
    hidden = dict(STATE["items"])
    STATE["items"][2200] = [movie(1, poster="http://x/dead.jpg")]
    STATE["items"][2100] = STATE["items"][2300] = []
    p.tick(win, 81.0)
    expect("dead art, first visit", win, True)
    p.tick(win, 81.0 + RETURN_MAX_S)
    leave(100.0)
    p.tick(win, 101.0)
    expect("dead art, second visit", win, False)
    leave(105.0)
    STATE["items"][2200] = [movie(1, poster="http://x/dead2.jpg")]
    for visit in range(3):
        p.tick(win, 110.0 + 10 * visit)
        expect(f"dead art, short visit {visit + 1}", win, True)
        p.tick(win, 112.0 + 10 * visit)
        leave(113.0 + 10 * visit)
    p.tick(win, 140.0)
    expect("dead art, after three short visits", win, False)
    # A long scroll away isn't time on screen: art seen for a moment before
    # it is still waited for when it comes back.
    slow = [movie(1, poster="http://x/slow.jpg")]
    STATE["items"][2200] = slow
    p.tick(win, 150.0)
    STATE["scrolling"] = True
    for second in range(1, 9):
        p.tick(win, 150.0 + second)
    STATE["scrolling"] = False
    STATE["items"][2200] = [movie(2, poster="http://x/p1.jpg")]
    p.tick(win, 159.0)
    STATE["items"][2200] = slow
    p.tick(win, 160.0)
    expect("slow art back after a long scroll", win, True)
    STATE["items"].clear()
    STATE["items"].update(hidden)

    # Glyph cards and the skin's own images are never waited for.
    STATE["items"][2200] = [
        {"Label": "..", "IsParentFolder": "1", "Art(thumb)": "http://x/up.jpg"},
        {"Label": "More", "Property(node.type)": "target_folder", "Art(thumb)": "http://x/more.jpg"},
        {"Label": "g", "Property(Next.Glyph)": "x", "Art(poster)": "http://x/g.jpg"},
        {"Label": "s", "Art(thumb)": "DefaultVideo.png"},
        {"Label": "r", "Art(thumb)": "resource://resource.images/x.png"},
    ]
    STATE["offset"][2200] = 0
    p.tick(win, 90.0)
    expect("glyphs and skin images", win, False)

    # An episode's Home poster is its season's.
    STATE["items"][2200] = [dict(movie(1, poster="http://x/own.jpg"), DBType="episode",
                                 **{"Art(season.poster)": "http://x/season.jpg"})]
    CACHED.add("http://x/own.jpg")
    p.tick(win, 91.0)
    expect("episode's season poster uncached", win, True)

    # Focus leaving a followed container clears the flag.
    STATE["focus"] = "3100"
    p.tick(win, 92.0)
    expect("focus on the hero", win, False)
    STATE["focus"] = "2200"
    STATE["window"] = "videos"
    p.tick(win, 93.0)
    expect("a row id outside Home", win, False)

    # The library grid: landscape cards show the landscape, not the poster.
    STATE["focus"] = str(GRID)
    STATE["conds"] = {GRID_LANDSCAPE_SHOWN}
    STATE["items"][GRID] = [movie(i, poster=f"http://x/gp{i}.jpg", landscape=f"http://x/gl{i}.jpg")
                            for i in range(3)]
    CACHED.update(f"http://x/gl{i}.jpg" for i in range(3))
    p.tick(win, 94.0)
    expect("grid landscapes cached, posters not", win, False)
    STATE["conds"] = set()
    p.tick(win, 95.0)
    expect("grid as posters, uncached", win, True)

    p.clear(win)
    expect("cleared for another skin", win, False)
    if art_pending.cacheable("DefaultFolder.png") or not art_pending.cacheable("image://x%2f/"):
        failures.append("cacheable")


# --- Drift from the skin ---------------------------------------------------

def skin_defs():
    """Every <variable> as its (condition, value) branches, and every
    <expression>, by name, across the skin's xml."""
    variables, expressions = {}, {}
    for path in SKIN_XML.glob("*.xml"):
        root = ET.parse(path).getroot()
        for var in root.iter("variable"):
            variables[var.get("name")] = [(v.get("condition"), (v.text or "").strip())
                                          for v in var.findall("value")]
        for exp in root.iter("expression"):
            expressions[exp.get("name")] = (exp.text or "").strip()
    return variables, expressions


ATOM = re.compile(r"[A-Za-z]+(?:\.[A-Za-z]+)*\((?:[^()]|\([^()]*\))*\)")


def holds(condition, item, spoilers):
    """A skin condition on item, for the atoms the art variables use."""
    def atom(m):
        a = m.group(0)
        if (k := re.fullmatch(r"String\.IsEmpty\(ListItem\.Art\(([^)]+)\)\)", a)):
            return str(not item.get(f"Art({k.group(1)})"))
        if (k := re.fullmatch(r"String\.IsEmpty\(ListItem\.Property\(([^)]+)\)\)", a)):
            return str(not item.get(f"Property({k.group(1)})"))
        if (k := re.fullmatch(r"String\.IsEqual\(ListItem\.DBType,(\w+)\)", a)):
            return str(item.get("DBType") == k.group(1))
        if a == "Integer.IsEqual(ListItem.Playcount,0)":
            return str(int(item.get("Playcount") or 0) == 0)
        if a == "System.Setting(hideunwatchedepisodethumbs)":
            return str(spoilers)
        if (k := re.fullmatch(r"String\.Contains\(Window\(Home\)\.Property\((.+?)\),ListItem\.Art\((\w+)\)\)", a)):
            ready = STATE["labels"].get(f"Window(Home).Property({k.group(1)})", "")
            return str(item.get(f"Art({k.group(2)})", "").lower() in ready.lower())
        if a == "String.StartsWith(Container.FolderPath,plugin://)":
            return str(a in STATE["conds"])
        if a == "String.IsEmpty(ListItem.DBID)":
            return str(not item.get("DBID"))
        raise ValueError(f"no rule for {a}")
    expr = ATOM.sub(atom, condition)
    expr = expr.replace("[", "(").replace("]", ")").replace("+", " and ").replace("|", " or ")
    return eval(expr.replace("!", " not "))


def expand(expressions, condition):
    while "$EXP[" in condition:
        condition = re.sub(r"\$EXP\[(\w+)\]", lambda m: f"[{expressions[m.group(1)]}]", condition)
    return condition


def var_value(variables, name, item, spoilers):
    for condition, value in variables[name]:
        if condition is None or holds(condition, item, spoilers):
            if (m := re.fullmatch(r"\$VAR\[(\w+)\]", value)):
                return var_value(variables, m.group(1), item, spoilers)
            if (m := re.fullmatch(r"\$INFO\[ListItem\.((?:Art|Property)\([^)]+\))\]", value)):
                return item.get(m.group(1), "")
            labels = re.findall(r"\$INFO\[ListItem\.(DBType|DBID),([^,\]]*),([^,\]]*)\]", value)
            if labels:
                return "".join(f"{before}{item[label]}{after}" for label, before, after in labels)
            if value == "$INFO[ListItem.Icon]":
                return item.get("Icon", "")
            if "$" in value:
                raise ValueError(f"{name}: no rule for {value}")
            return value
    return ""


ART_KINDS = ("poster", "thumb", "season.poster", "tvshow.poster", "landscape", "fanart",
             "tvshow.landscape", "tvshow.fanart")
SHAPE_VARS = {POSTER: "NextPosterArt", LANDSCAPE: "NextLandscapeArt", SQUARE: "NextSquareArt",
              GRID_POSTER: "NextGridPosterArt", "grid_landscape": "NextGridLandscapeArt"}
CARD_SHAPES = {"NextPosterCard": POSTER, "NextLandscapeCard": LANDSCAPE, "NextSquareCard": SQUARE}


def check_variables(variables):
    item_prefix = "Container(9).ListItemPosition(0)"
    for shape, name in SHAPE_VARS.items():
        wrong = 0
        for dbtype, dbid, playcount, spoilers, plugin, wide, ready in itertools.product(
                ("movie", "episode", "tvshow", "musicvideo"), ("7", ""), ("", "0", "1"), (False, True),
                (False, True), ("", "image://x/transform?width=1"),
                ("", "http://x/other\nhttp://x/THUMB\nhttp://x/fanart", "http://x/landscape")):
            if ((not dbid and (plugin or spoilers or playcount))
                    or ("Landscape" not in name and (plugin or wide or ready))):
                continue     # nothing new, and the mix is large
            STATE["conds"] = {art_pending.IN_PLUGIN} if plugin else set()
            STATE["labels"][small_copies.READY] = ready
            for mask in range(1 << len(ART_KINDS)):
                item = {"Label": "x", "DBID": dbid, "DBType": dbtype, "Playcount": playcount,
                        "Icon": "http://x/icon" if mask & 1 else "",
                        "Property(Next.Wide)": wide}
                item.update({f"Art({k})": f"http://x/{k}" for i, k in enumerate(ART_KINDS)
                             if mask >> i & 1})
                want = var_value(variables, name, item, spoilers)
                STATE["items"][9] = [item]
                got = card_art(item_prefix, shape, spoilers)
                # A small copy is no art to wait for, yet both must name it.
                if (any((url or "").startswith(small_copies.FOLDER) and want != got for url in (want, got))
                        or (want if cacheable(want) else "") != (got if cacheable(got) else "")):
                    if not wrong:
                        failures.append(f"{name} drifted: {item} spoilers={spoilers}:"
                                        f" skin {want!r}, helper {got!r}")
                    wrong += 1
        STATE["labels"].pop(small_copies.READY)
    STATE["conds"] = set()


def check_own_art(variables):
    """The fallbacks, for when a copy's file is gone, name no copy; and what a
    copy is made of is what the skin would show without it."""
    STATE["labels"][small_copies.READY] = "\n".join(f"http://x/{k}" for k in ART_KINDS)
    for dbtype, spoilers, mask in itertools.product(
            (*small_copies.KINDS, "movie"), (False, True), range(1 << len(ART_KINDS))):
        item = {"DBID": "7", "DBType": dbtype, "Property(Next.Wide)": "image://x/transform?width=1"}
        item.update({f"Art({k})": f"http://x/{k}" for i, k in enumerate(ART_KINDS) if mask >> i & 1})
        own = var_value(variables, "NextLandscapeOwnArt", item, spoilers)
        for url in (own, var_value(variables, "NextGridLandscapeOwnArt", item, spoilers)):
            if url.startswith((small_copies.FOLDER, "image://")):
                failures.append(f"a fallback names a copy: {item}: {url}")
                return
        STATE["items"][9] = [item]
        copied = small_copies.first_art("Container(9).ListItemPosition(0)",
                                        small_copies.KINDS.get(dbtype, ()))
        if copied and copied != own:
            failures.append(f"KINDS drifted: {item}: skin {own!r}, helper {copied!r}")
            return
    STATE["labels"].pop(small_copies.READY)


class FeedItem:
    """A feed's ListItem, as far as wide_art uses one."""

    def __init__(self, item):
        self.item, self.props = item, {}

    def getArt(self, kind):
        return self.item.get(f"Art({kind})", "")

    def getVideoInfoTag(self):
        return self

    def getMediaType(self):
        return self.item["DBType"]

    def setProperty(self, key, value):
        self.props[key] = value


def check_wide_art(variables):
    """Next.Wide names a copy of the art the skin would show without it, only
    on a Kodi that needs one, and keeps the URL's owner and path whole."""
    for dbtype, mask in itertools.product(("movie", "episode", "tvshow", "musicvideo"), range(1 << len(ART_KINDS))):
        item = {"DBType": dbtype}
        item.update({f"Art({k})": f"http://x/{k}" for i, k in enumerate(ART_KINDS) if mask >> i & 1})
        want, got = var_value(variables, "NextLandscapeOwnArt", item, False), wide_art.own_art(FeedItem(item))
        if want != got:
            failures.append(f"own_art drifted: {item}: skin {want!r}, helper {got!r}")
            break
    # A 4K screen whose Kodi draws at 1080p takes the small ones.
    STATE["labels"]["System.ScreenHeight"] = "2160"
    for height, box in ((1080, textures.SMALL_BOX), (720, textures.SMALL_BOX),
                        (2160, textures.TALL_BOX), (0, textures.TALL_BOX)):
        textures.xbmcgui.getScreenHeight = lambda: height
        textures._box = None    # it keeps the first height it reads
        if textures.small_box() != box:
            failures.append(f"small_box() at {height!r}: {textures.small_box()}")
    textures.xbmcgui.getScreenHeight = lambda: 1080
    textures._box = None
    size = "/transform?width={}&height={}".format(*textures.small_box())
    url = "http://x/A b@2~(é).jpg"
    encoded = "http%3a%2f%2fx%2fA%20b%402%7e(%c3%a9).jpg"
    for version, art, want in (("21.3 (21.3.0)", url, f"image://{encoded}{size}"),
                               ("21.3", "image://http%3A%2F%2Fx%2FA%20b%402~(%C3%A9).jpg/", f"image://{encoded}{size}"),
                               ("21.3", f"image://video@{encoded}/", f"image://video@{encoded}{size}"),
                               ("21.3", f"image://{encoded}/transform?size=thumb", None),
                               ("21.3", "", None), ("22.0-BETA1", url, None), ("", url, None)):
        STATE["labels"]["System.BuildVersion"] = version
        textures._major = 0     # it keeps the first version it reads
        if (got := textures.small_copy(art)) != want:
            failures.append(f"small_copy({art!r}) on {version!r}: {got!r}")
    STATE["labels"]["System.BuildVersion"] = "21.3"
    textures._major = 0
    small = textures.small_copy(url)
    opened = []
    wide_art.xbmcvfs.File = lambda u: opened.append(u) or types.SimpleNamespace(close=lambda: None)
    for cached, ready_only, named in ((False, False, True), (False, True, False), (True, True, True)):
        CACHED.discard(small)
        if cached:
            CACHED.add(small)
        opened.clear()
        li = FeedItem({"DBType": "movie", "Art(fanart)": url})
        with wide_art.WideArt([li], ready_only):
            pass
        if li.props != ({wide_art.PROP_WIDE: small} if named else {}) or opened != ([] if cached else [small]):
            failures.append(f"WideArt cached={cached} ready_only={ready_only}: {li.props}, made {opened}")
    STATE["labels"].pop("System.BuildVersion")


def include_params(root, card):
    """The params of each <include content=card> under root."""
    for inc in root.iter("include"):
        if inc.get("content") == card:
            yield {p.get("name"): p.get("value") for p in inc.findall("param")}


def check_layouts(expressions):
    home = ET.parse(SKIN_XML / "Home.xml").getroot()
    search = ET.parse(SKIN_XML / "Custom_1107_Search.xml").getroot()
    wide = {int(p["list_id"]): p for p in include_params(home, "NextHomeRow")}
    wide.update({int(p["n"]) * 100: p for p in include_params(search, "NextSearchRow")})
    for source in small_copies.LISTS:
        if source.cid != GRID and (wide[source.cid]["card"] != "NextLandscapeCard"
                                   or wide[source.cid].get("fallback") != "$VAR[NextLandscapeOwnArt]"):
            failures.append(f"row {source.cid} shows small copies without a wide card's fallback")
    rows = {}
    for params in include_params(home, "NextHomeRow"):
        rows[int(params["list_id"])] = (CARD_SHAPES.get(params["card"], params["card"]),
                                        int(params["item_width"]))
    if rows != HOME_ROWS:
        failures.append(f"Home rows drifted: skin {rows}, helper {HOME_ROWS}")
    nxt = ET.parse(SKIN_XML / "Includes_Next.xml").getroot()
    row = next(i for i in nxt.iter("include") if i.get("name") == "NextHomeRow")
    lst = next(c for c in row.iter("control") if c.get("id") == "$PARAM[list_id]")
    if (lst.findtext("left"), lst.findtext("right"), lst.find("width")) != (str(ROW_LEFT), "0", None):
        failures.append("Home rows no longer run from {} to the canvas's edge".format(ROW_LEFT))

    rows = {}
    for params in include_params(search, "NextSearchRow"):
        rows[int(params["n"]) * 100] = (CARD_SHAPES.get(params["card"], params["card"]),
                                        int(params["item_width"]))
    if rows != SEARCH_ROWS:
        failures.append(f"Search rows drifted: skin {rows}, helper {SEARCH_ROWS}")
    found = ET.parse(SKIN_XML / "Includes_NextSearch.xml").getroot()
    row = next(i for i in found.iter("include") if i.get("name") == "NextSearchRow")
    lst = next(c for c in row.iter("control") if c.get("id") == "$PARAM[n]00")
    if (lst.findtext("left"), lst.findtext("right"), lst.find("width")) != (str(ROW_LEFT), "0", None):
        failures.append("Search rows no longer run from {} to the canvas's edge".format(ROW_LEFT))
    slots = re.findall(r"String\.IsEqual\(Window\(Home\)\.Property\(Next\.Art\.Landing\.(\d+)\),"
                       r"ListItem\.FolderPath\)", expressions["NextCardLanding"])
    if slots != [str(n) for n in range(1, LANDING_SLOTS + 1)]:
        failures.append(f"NextCardLanding slots drifted: skin {slots}, helper {LANDING_SLOTS}")

    most = max([art_pending.grid_count(size, *cell) for size in canvas.SIZES.values() for *_, cell in GRID_LAYOUTS]
               + [-(-(size[0] - ROW_LEFT) // width) for size in canvas.SIZES.values()
                  for _, width in [*HOME_ROWS.values(), *SEARCH_ROWS.values()]])
    if most > LANDING_SLOTS:
        failures.append(f"a canvas shows {most} cards, more than the {LANDING_SLOTS} landing slots")

    views = ET.parse(SKIN_XML / "Includes_NextLibraryViews.xml").getroot()
    panel = next(c for c in views.iter("control") if c.get("id") == str(GRID))
    if (panel.findtext("top"), panel.findtext("bottom")) != (str(GRID_TOP), "0"):
        failures.append(f"the grid no longer runs from {GRID_TOP} to the canvas's bottom")
    if (GRID_WIDTH, GRID_PITCH) != (build_canvas_sizes.GRID_WIDTH, build_canvas_sizes.GRID_PITCH):
        failures.append("the grid's width drifted from build_canvas_sizes.py")
    declared = {a: (int(w), int(h)) for w, h, a in re.findall(
        r'<res width="(\d+)" height="(\d+)" aspect="([^"]+)"', (SKIN_XML.parent / "addon.xml").read_text())}
    if declared != canvas.SIZES:
        failures.append(f"canvases drifted: skin {declared}, helper {canvas.SIZES}")

    def expand(condition):
        condition = re.sub(r"!\$EXP\[(\w+)\]", lambda m: f"![{expressions[m.group(1)]}]", condition)
        return re.sub(r"\$EXP\[(\w+)\]", lambda m: expressions[m.group(1)], condition)
    layouts = []
    for layout in panel.findall("itemlayout"):
        card = layout.find("include").get("content")
        layouts.append((expand(layout.get("condition")), card,
                        (int(layout.get("width")), int(layout.get("height")))))
    ours = [(c, card, cell) for c, _shape, card, cell in GRID_LAYOUTS]
    if layouts != ours:
        failures.append(f"grid layouts drifted:\n  skin   {layouts}\n  helper {ours}")
    # The grid's own art: grid posters and landscapes by variable, the
    # others by their card's art param.
    for card, info in (("NextPictureCard", "$INFO[ListItem.Art(thumb)]"),
                       ("NextMusicCard", "$INFO[ListItem.Art(thumb)]"),
                       ("NextAddonCard", "$INFO[ListItem.Icon]")):
        inc = next(i for i in views.iter("include") if i.get("name") == card)
        art = next((p.text for p in inc.findall("param") if p.get("name") == "art"), None)
        if art != info:
            failures.append(f"{card} art drifted: skin {art!r}, helper {info!r}")
    for _c, shape, card, _cell in GRID_LAYOUTS:
        if card in ("NextPosterCard", "NextLandscapeCard"):
            want = {"NextPosterCard": "$VAR[NextGridPosterArt]",
                    "NextLandscapeCard": "$VAR[NextGridLandscapeArt]"}[card]
            arts = {p.get("art") for p in include_params(panel, card)}
            if arts != {want} or SHAPE_VARS[shape] != want[5:-1]:
                failures.append(f"grid {card} art drifted: skin {arts}, helper {SHAPE_VARS[shape]}")


def run_blank_and_home():
    """Cards whose art Kodi hasn't filled yet are looked at again, and on
    Home with focus above the rows the first row shown is followed."""
    win, p = Window(), ArtPending()
    STATE.update(focus=str(GRID), window="videos", conds=set(), scrolling=False)
    STATE["offset"] = {}
    grid = [movie(i) for i in range(3)]          # labels first, art later
    STATE["items"][GRID] = grid
    p.tick(win, 200.0)
    if not p.unsure:
        failures.append("cards without art yet: not unsure")
    expect("cards without art yet", win, False)
    for i, item in enumerate(grid):
        item["Art(poster)"] = f"http://x/late{i}.jpg"
    p.tick(win, 200.1)
    expect("art filled in after the window showed", win, True)
    if p.unsure:
        failures.append("art filled in: still unsure")
    STATE["items"][GRID] = [movie(9)]            # an item with no art at all
    p.tick(win, 201.0)
    p.tick(win, 201.0 + BLANK_S)
    if p.unsure:
        failures.append(f"no art after {BLANK_S}s: still unsure")
    STATE["items"][GRID] = []                    # a window whose items don't read yet
    STATE["labels"]["Container(5100).NumItems"] = "4"
    p.tick(win, 205.0)
    if not p.unsure:
        failures.append("items not readable yet: not unsure")
    STATE["labels"].pop("Container(5100).NumItems")

    p = ArtPending()
    STATE.update(focus="3101", window="home", conds={"Control.IsVisible(2210)"})
    STATE["items"][2200] = [movie(1, poster="http://x/hero-below.jpg")]
    p.tick(win, 210.0)
    expect("hero focused, first row shown uncached", win, True)
    STATE["conds"] = set()
    p.tick(win, 211.0)
    expect("hero focused, no row shown", win, False)


def slots(win):
    return [win.getProperty(PROP_LANDING.format(n)) for n in range(1, LANDING_SLOTS + 2)
            if win.getProperty(PROP_LANDING.format(n))]


def run_landing():
    """Search's rows are followed, and the cards whose art is pending, then
    landed within LANDED_HOLD_S, fill the landing slots, one path each."""
    win, p = Window(), ArtPending()
    STATE.update(focus="4100", window="search", conds={SEARCH}, scrolling=False)
    STATE["offset"] = {}
    row = [dict(movie(i, poster=f"http://x/s{i}.jpg"), FolderPath=f"videodb://movies/titles/{i}")
           for i in (6, 67)]
    CACHED.add("http://x/s6.jpg")
    STATE["items"][4100] = row
    p.tick(win, 300.0)
    expect("search row, one poster uncached", win, True)
    if slots(win) != ["videodb://movies/titles/67"]:
        failures.append(f"landing: pending card not slotted alone: {slots(win)}")
    win.props.clear()                                 # a skin reload
    p.tick(win, 300.0 + PENDING_S)
    if slots(win) != ["videodb://movies/titles/67"]:
        failures.append(f"landing: slots not set again after a reload: {slots(win)}")
    CACHED.add("http://x/s67.jpg")
    t = 300.0 + 2 * PENDING_S
    p.tick(win, t)
    expect("landed", win, False)
    if slots(win) != ["videodb://movies/titles/67"]:
        failures.append(f"landing: landed card not held: {slots(win)}")
    p.tick(win, t + LANDED_HOLD_S / 2)
    if not slots(win):
        failures.append("landing: hold dropped early")
    p.tick(win, t + LANDED_HOLD_S)
    if slots(win):
        failures.append(f"landing: hold not dropped: {slots(win)}")

    # More pending cards than slots: the first LANDING_SLOTS.
    STATE["items"][4300] = [dict(movie(i, landscape=f"http://x/w{i}.jpg"),
                                 FolderPath=f"videodb://movies/titles/{100 + i}") for i in range(20)]
    STATE["focus"] = "4300"
    p.tick(win, 400.0)
    want = [f"videodb://movies/titles/{100 + i}" for i in range(min(5, LANDING_SLOTS))]
    if slots(win) != want:                       # a landscape row shows five
        failures.append(f"landing: landscape row slots {slots(win)}")

    # Focus on the query: the first row shown is followed; off Search, cleared.
    STATE["focus"] = "9001"
    STATE["conds"] = {SEARCH, "Control.IsVisible(4110)"}
    p.tick(win, 401.0)
    expect("query focused, first row's art cached", win, False)
    STATE["focus"] = "4300"
    p.tick(win, 402.0)
    STATE["conds"] = set()
    STATE["window"] = "videos"
    p.tick(win, 403.0)
    expect("left Search", win, False)
    if slots(win):
        failures.append(f"landing: slots left after leaving: {slots(win)}")


def run_settled():
    """ArtSettled names the window and folder SETTLE_S after they stop
    changing and being busy, unnames them at once on a change, and waits
    again after a skin reload wipes them. A window without a key is never
    named, and a window without a folder (Search) is named once."""
    win, s = Window(), ArtSettled()
    labels = STATE["labels"]
    labels.update({WINDOW_KEY: "MyVideoNav.xml", "Container.FolderPath": "videodb://a/"})

    def named(what, want):
        got = (win.getProperty(PROP_SETTLED), win.getProperty(PROP_SETTLED_PATH))
        if (got[0] != "") != want or (want and got != (labels[WINDOW_KEY], labels["Container.FolderPath"])):
            failures.append(f"settled, {what}: {got}")

    s.tick(win, 0.0, False)
    named("new window", False)
    s.tick(win, SETTLE_S / 2, False)
    named("before SETTLE_S", False)
    s.tick(win, 0.3, True)
    s.tick(win, 0.3 + SETTLE_S / 2, False)
    named("busy restarts the wait", False)
    s.tick(win, 0.3 + SETTLE_S, False)
    named("settled", True)
    s.tick(win, 1.0, True)
    named("busy once named", True)
    labels["Container.FolderPath"] = "videodb://b/"
    s.tick(win, 1.1, False)
    named("new folder", False)
    s.tick(win, 1.1 + SETTLE_S, False)
    named("new folder settled", True)
    win.props.clear()                    # a skin reload
    s.tick(win, 2.0, False)
    s.tick(win, 2.0 + SETTLE_S / 2, False)
    named("just after a reload", False)
    s.tick(win, 2.0 + SETTLE_S, False)
    named("after a reload", True)
    labels.update({WINDOW_KEY: "Custom_1107_Search.xml", "Container.FolderPath": ""})
    s.tick(win, 3.0, False)
    named("no folder", False)
    s.tick(win, 3.0 + SETTLE_S, False)
    named("no folder settled", True)
    sets = []
    real_set = win.setProperty
    win.setProperty = lambda k, v: (sets.append(k), real_set(k, v))
    s.tick(win, 4.0, False)
    s.tick(win, 4.0 + SETTLE_S, False)
    named("no folder stays named", True)
    if sets:
        failures.append(f"settled, no folder named again: {sets}")
    labels[WINDOW_KEY] = ""
    s.tick(win, 5.0, False)
    named("no window key", False)
    sets.clear()
    for n in range(1, 5):
        s.tick(win, 5.0 + SETTLE_S * n, False)
    named("no window key, later", False)
    if sets:
        failures.append(f"settled, no window key named: {sets}")
    win.setProperty = real_set
    labels.update({WINDOW_KEY: "MyVideoNav.xml", "Container.FolderPath": "videodb://a/"})
    s.tick(win, 6.0, False)
    s.tick(win, 6.0 + SETTLE_S, False)
    named("a key again", True)
    s.clear(win)
    named("cleared for another skin", False)
    if win.props:
        failures.append(f"settled, clear left {win.props}")
    labels.clear()


def drift():
    variables, expressions = skin_defs()
    for name in ("NextLandscapeArt", "NextLandscapeOwnArt", "NextGridLandscapeArt", "NextGridLandscapeOwnArt"):
        variables[name] = [(condition and expand(expressions, condition), value)
                           for condition, value in variables[name]]
    check_variables(variables)
    check_own_art(variables)
    check_wide_art(variables)
    check_layouts(expressions)


run()
run_blank_and_home()
run_landing()
run_settled()
drift()
if failures:
    print("\n".join(failures))
    sys.exit(1)
print("ok")
