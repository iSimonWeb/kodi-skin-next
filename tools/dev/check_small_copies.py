#!/usr/bin/env python3
"""Checks the small copies for Kodi's own lists (script.next.helper's
small_copies) on the host, without Kodi, with real pictures in a temporary folder: copies
are made, listed together for the cards near the focused one, and good at once
on a later visit or after a restart; a card whose art changed, a sibling's art
included, loses its copy until the file is that art's, and gets it back only
once Kodi has let go of the old picture; an item that shares its
sibling's art never shows its own file's older picture; two rows on screen are
followed at once, the focused one's copies made first; a new search drops the
last one's work; art that is dead, small or has transparency keeps the card's
own; dialogs, focus moving under a read, skin
reloads, library changes, other skins and Kodi 22 are handled; and the folder
keeps to its limit without dropping what a card shows.
Run: python3 -I tools/dev/check_small_copies.py (needs Pillow)
"""
import json
import os
import re
import shutil
import sys
import tempfile
import time
import types
from pathlib import Path

from PIL import Image

ROOT = Path(tempfile.mkdtemp(prefix="small-copies-"))
SKIN = "skin.next"
STATE = {"items": [], "at": 0, "folder": "videodb://a/", "grid": True, "skin": SKIN,
         "version": "21.3", "hidden": False, "reads": 0, "on_art": None,
         "window": "", "rows": {}, "focus": 0, "updating": False, "scrolling": False, "content": ""}
GRID = 5100
CACHE = {}        # art URL: Kodi's cached file
SOURCES = {}      # art URL: the picture Kodi would download
OPENED = []


def get_label(info):
    STATE["reads"] += 1
    if info == "System.BuildVersion":
        return STATE["version"]
    if info == "System.ScreenHeight":
        return "1080"
    if info == "Container.FolderPath":
        return STATE["folder"]
    if info.startswith("Window(Home).Property("):
        return STATE["content"]
    m = re.fullmatch(r"Container\((\d+)\)\.(.+)", info)
    cid, info = int(m.group(1)), m.group(2)
    row = STATE if cid == GRID else STATE["rows"].get(cid, {"items": [], "at": 0})
    items = row["items"]
    if info == "CurrentItem":
        return str(row["at"])
    if info == "NumItems":
        return str(len(items))
    m = re.fullmatch(r"ListItemNoWrap\((-?\d+)\)\.(.+)", info)
    n = row["at"] + int(m.group(1))
    if STATE["hidden"] or not 0 <= n < len(items):
        return ""
    value = items[n].get(m.group(2), "")
    if m.group(2).startswith("Art(") and STATE["on_art"]:
        STATE["on_art"]()
    return value


def get_cond(cond):
    if cond.endswith((".IsUpdating", ".Scrolling")):
        return STATE[cond.rpartition(".")[2].lower().replace("is", "")]
    if (m := re.fullmatch(r"Control\.HasFocus\((\d+)\)", cond)):
        return STATE["focus"] == int(m.group(1))
    if (m := re.fullmatch(r"Window\.IsActive\((\w+)\)", cond)):
        return STATE["window"] == m.group(1)
    assert cond == small_copies.GRID_SHOWN, cond
    return STATE["grid"]


def rpc(text):
    """The helper's batched reads (reads.py), which count as one."""
    reads = STATE["reads"]
    reply = [{"id": call["id"], "result": {key: read(key) for key in call["params"][kind]}}
             for call in json.loads(text)
             for kind, read in (("booleans", get_cond), ("labels", get_label)) if kind in call["params"]]
    STATE["reads"] = reads + 1
    return json.dumps(reply)


xbmc = types.ModuleType("xbmc")
xbmc.LOGDEBUG = xbmc.LOGINFO = xbmc.LOGWARNING = 0
xbmc.log = lambda *a: None
xbmc.getInfoLabel = get_label
xbmc.getCondVisibility = get_cond
xbmc.executeJSONRPC = rpc
xbmc.getSkinDir = lambda: STATE["skin"]
xbmc.Monitor = lambda: None


class Window:
    def __init__(self, _id=0):
        self.props = {}

    def getProperty(self, key):
        return self.props.get(key, "")

    def setProperty(self, key, value):
        self.props[key] = value

    def clearProperty(self, key):
        self.props.pop(key, None)


def open_image(url):
    """Opening an image:// URL has Kodi cache it."""
    OPENED.append(url)
    for raw, source in SOURCES.items():
        if textures.image_url(raw) == url:
            CACHE.setdefault(raw, source)
    return types.SimpleNamespace(close=lambda: None)


xbmcvfs = types.ModuleType("xbmcvfs")
xbmcvfs.translatePath = lambda p: p.replace("special://thumbnails/", f"{ROOT}/thumbs/").replace(
    "special://profile/", f"{ROOT}/profile/")
xbmcvfs.File = open_image
xbmcgui = types.ModuleType("xbmcgui")
xbmcgui.Window = Window
xbmcgui.getCurrentWindowId = lambda: 10000
sys.modules.update(xbmc=xbmc, xbmcvfs=xbmcvfs, xbmcgui=xbmcgui)

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "script.next.helper"))
from resources.lib import skin_switch, small_copies, textures  # noqa: E402
from resources.lib.small_copies import (  # noqa: E402
    CHANGED_S, PROP_READY, REREAD_S, RETRY_S, UNLOAD_S, Follower, copy_path, listed)

textures.cached_path = CACHE.get
failures = []


def expect(what, ok, detail=""):
    if not ok:
        failures.append(f"{what} {detail}".rstrip())


def art(name, colour, size=(1920, 1080), mode="RGB"):
    url = f"http://x/{name}.jpg"
    path = ROOT / f"{name}.{'png' if mode == 'RGBA' else 'jpg'}"
    Image.new(mode, size, colour).save(path)
    SOURCES[url] = str(path)
    return url


def episode(n, url):
    return {"DBID": str(n), "DBType": "episode", "Art(thumb)": url}


def music_video(n, url, kind="fanart"):
    return {"DBID": str(n), "DBType": "musicvideo", f"Art({kind})": url, "Art(thumb)": "http://x/other.jpg"}


def show(n, **art):
    return {"DBID": str(n), "DBType": "tvshow", **{f"Art({k})": u for k, u in art.items()}}


def placed(n, dbtype="episode"):
    """The file the skin finds for an item, None when there is none."""
    path = Path(xbmcvfs.translatePath(copy_path(dbtype, n)))
    return path if path.exists() else None


def colour_of(n, dbtype="episode"):
    path = placed(n, dbtype) or Path(xbmcvfs.translatePath(copy_path(dbtype, n))).with_suffix(".parked")
    with Image.open(path) as im:
        return tuple(round(c / 85) for c in im.convert("RGB").getpixel((5, 5)))


class Run:
    """A follower ticked by hand, with a clock of our own."""

    def __init__(self):
        self.now = 1000.0
        self.f = Follower()
        expect("folder opens", self.f.copies.open())

    def tick(self, later=0.1):
        self.now += later
        self.f.tick(self.now)

    def settle(self):
        """Until the makers are idle and what they made is listed."""
        end = time.monotonic() + 20
        self.tick()
        while (self.f.makers.under_way() or self.f.makers.done) and time.monotonic() < end:
            time.sleep(0.005)
            self.tick(0.0)
        self.tick(0.0)

    def shows(self, n):
        """Whether the skin draws grid item n's copy."""
        return self.draws(STATE["items"][n])

    def draws(self, item):
        """Whether the skin draws item's copy: its art is listed and its file
        there. Its file must then hold that art, or it shows another's."""
        url = next((item[f"Art({k})"] for k in small_copies.KINDS[item["DBType"]]
                    if item.get(f"Art({k})")), "")
        path = placed(int(item["DBID"]), item["DBType"])
        if not path or not listed(url, self.f.win.getProperty(PROP_READY)):
            return False
        with Image.open(path) as im, Image.open(SOURCES[url]) as source:
            got, want = (i.convert("RGB").getpixel((5, 5)) for i in (im, source))
        expect("a card's copy is its own picture",
               all(abs(g - w) < 8 for g, w in zip(got, want)), f"{item}: {got} for {want}")
        return True


RED, GREEN, BLUE = (255, 0, 0), (0, 255, 0), (0, 0, 255)


def run():
    red, green, blue = art("red", RED), art("green", GREEN), art("blue", BLUE)
    small, clear = art("small", RED, (400, 225)), art("clear", (255, 0, 0, 90), mode="RGBA")
    dead = "http://x/dead.jpg"
    STATE["items"] = [{"IsParentFolder": "1"}, episode(1, red), episode(2, green),
                      episode(3, small), episode(4, clear), episode(5, dead), episode(6, "")]
    r = Run()
    r.settle()
    expect("first visit", [r.shows(n) for n in range(1, 6)] == [True, True, False, False, False],
           [r.shows(n) for n in range(1, 6)])
    expect("copies hold their pictures", (colour_of(1), colour_of(2)) == ((3, 0, 0), (0, 3, 0)))
    with Image.open(xbmcvfs.translatePath(copy_path("episode", 1))) as im:
        expect("copy's size", im.size == textures.SMALL_BOX, im.size)

    # Art that can't be had isn't asked for again at each look, but is later.
    OPENED.clear()
    r.f.library.set()
    r.settle()
    expect("dead art left alone", not OPENED, OPENED)
    r.now += RETRY_S
    r.f.library.set()
    r.settle()
    expect("dead art tried later", OPENED == [textures.image_url(dead)], OPENED)

    # At rest it reads little, and a dialog over the list changes nothing.
    r.tick(CHANGED_S + REREAD_S)
    r.tick(REREAD_S)
    STATE["reads"] = 0
    r.tick()
    expect("at rest", STATE["reads"] <= 3, STATE["reads"])
    STATE["hidden"] = True
    r.tick(REREAD_S)
    expect("under a dialog", r.shows(1) and r.f.lists[0].wanted)
    STATE["hidden"] = False
    r.f.win.props.clear()
    r.tick()
    expect("after a skin reload", r.shows(1))

    # New art: no copy until it is the new art's, and Kodi let the old one go.
    STATE["items"][1] = episode(1, blue)
    expect("changed art, at once", not r.shows(1))
    r.f.library.set()
    r.settle()
    expect("changed art, while Kodi may hold the old picture", not r.shows(1) and r.shows(2))
    expect("changed art, the copy", colour_of(1) == (0, 0, 3), colour_of(1))
    r.tick(UNLOAD_S)
    expect("changed art, at last", r.shows(1))

    # A sibling's art: listed for the sibling, so the look must take it off.
    STATE["items"][1] = episode(1, green)
    r.f.library.set()
    r.tick()
    expect("sibling's art, after the look", not r.shows(1))
    r.settle()
    r.tick(UNLOAD_S)
    expect("sibling's art, at last", r.shows(1) and r.shows(2) and colour_of(1) == (0, 3, 0))

    # Art changed and changed back while the copy for the change is under way.
    copies, makers = r.f.copies, r.f.makers
    makers.busy.add("episode-2")
    r.f.library.set()
    r.tick()
    expect("a copy being made isn't listed", ("episode-2", green) not in r.f.lists[0].good)
    makers.busy.clear()
    makers.done.append(("episode-2", blue, (None, None)))
    r.settle()
    r.tick(UNLOAD_S)
    expect("looked at again once done", r.shows(2) and colour_of(2) == (0, 3, 0))

    # Focus moving between an item's id and its art: that pair is left out.
    def move():
        STATE["on_art"] = None
        STATE["items"][1], STATE["items"][2] = STATE["items"][2], STATE["items"][1]
    STATE["on_art"] = move
    _read, pairs, filled = r.f._read("Container(5100)", 0, range(1, 2))
    expect("focus moved under a read", not pairs and not filled, pairs)
    move()

    # Local art cached again under its URL makes a new copy.
    Image.new("RGB", (1920, 1080), RED).save(CACHE[green], quality=95)
    os.utime(CACHE[green], (1, 1))
    expect("original cached again", not copies.good("episode-2", green))

    # Leaving keeps what is listed; another list adds to it.
    STATE["grid"] = False
    r.tick()
    STATE.update(grid=True, folder="videodb://b/", items=[episode(11, blue)])
    r.settle()
    expect("second list", r.shows(0) and listed(green, r.f.win.getProperty(PROP_READY)))
    # A library change off the lists forgets them: ids may be dealt out again.
    STATE["grid"] = False
    r.f.library.set()
    r.tick()
    expect("library changed off the lists", not r.f.win.getProperty(PROP_READY))
    copies.save()

    # After a restart the copies are good at the first look, and strays go.
    stray = Path(copies.folder) / "episode-99.jpg"
    stray.write_bytes(b"x")
    STATE["grid"] = True
    OPENED.clear()
    r = Run()
    r.tick()
    expect("after a restart, at the first look", r.shows(0) and not OPENED, OPENED)
    expect("strays deleted", not stray.exists())
    # A file that isn't what the manifest says is made again.
    placed(11).write_bytes(b"half")
    r.f.library.set()
    r.settle()
    expect("broken copy made again", colour_of(11) == (0, 0, 3))

    STATE["skin"] = "skin.other"
    expect("another skin", r.f.tick(r.now) is False)
    STATE["skin"] = SKIN
    skin_switch._switch = skin_switch.Switch(lambda msg: None)   # done switching
    r.f.makers.stop()


def run_near_and_limit():
    """The cards near the focused one change together; a long list is followed
    chunk by chunk; the folder keeps to its limit."""
    urls = [art(f"long{n}", (n, 0, 0)) for n in range(80)]
    STATE.update(items=[episode(100 + n, u) for n, u in enumerate(urls)], folder="videodb://long/", at=1)
    r = Run()
    makers = r.f.makers
    real_want, makers.want = makers.want, lambda jobs: setattr(makers, "queue", jobs)
    r.tick()
    expect("one chunk and its neighbour", len(makers.queue) == 2 * small_copies.GRID_CHUNK, len(makers.queue))
    first = makers.queue[0]
    makers.queue = makers.queue[1:]
    makers.done.append((*first[:2], small_copies.make(first[1], first[2])))
    r.tick()
    expect("near cards wait for each other", not r.f.win.getProperty(PROP_READY))
    makers.want = real_want
    makers.want(makers.queue)
    r.settle()
    expect("near cards listed", all(r.shows(n) for n in range(small_copies.NEAR)))
    expect("far cards not made", not r.shows(70))
    STATE["at"] = 70
    r.settle()
    expect("followed down the list", r.shows(70) and r.shows(75))

    copies = r.f.copies
    expect("no more listed than fit", len(copies.ready) <= small_copies.READY_MAX, len(copies.ready))
    copies.keep(r.f._names(), r.now)
    copies.show(r.f.win)
    total = sum(i["copy"][1] for i in copies.items.values())
    for n, name in enumerate(sorted(copies.items)):
        copies.items[name]["used"] = n
    small_copies.LIMIT_BYTES, small_copies.KEEP_BYTES = total - 1, total * 9 // 10
    copies.evict(r.f._names())
    left = sum(i["copy"][1] for i in copies.items.values())
    expect("limit kept", left <= small_copies.KEEP_BYTES, f"{left} of {total}")
    expect("shown copies spared", all(name in copies.items for name in copies.ready))
    files = {p.stem for p in Path(copies.folder).iterdir()}
    expect("files match the manifest", files == set(copies.items))
    expect("only listed files can be found", {p.stem for p in Path(copies.folder).glob("*.jpg")} == set(copies.ready))
    copies.close(r.f.win)
    expect("none can once we stop", not list(Path(copies.folder).glob("*.jpg")))
    makers.stop()
    small_copies.LIMIT_BYTES, small_copies.KEEP_BYTES = 200 << 20, 180 << 20


def run_siblings():
    """Music videos sharing their artist's fanart, one listed through another."""
    shared, old, other = art("shared", (0, 200, 0)), art("old", (200, 0, 0)), art("other", (0, 0, 200))
    stale, lone, sibling = music_video(1, old), music_video(2, shared), music_video(3, shared)
    STATE.update(grid=True, folder="videodb://mv/", at=0, items=[stale, lone])
    r = Run()
    r.settle()
    expect("first of the kinds", r.shows(0) and r.shows(1) and colour_of(1, "musicvideo")[0] > 1)

    # Item 1's art becomes the one listed for item 2 while neither is followed:
    # its file holds the old picture, and the skin can't tell until we look.
    STATE["grid"] = False
    r.f.library.set()
    r.tick()
    stale = music_video(1, shared)
    STATE.update(grid=True, folder="videodb://mv2/", items=[lone])
    r.settle()
    expect("listed for its sibling alone", r.shows(0))
    expect("a stale file can't be found", not r.draws(stale) and not placed(1, "musicvideo"))
    expect("nor one never made", not r.draws(sibling))
    STATE.update(folder="videodb://mv3/", items=[lone, stale, sibling])
    for _ in range(200):
        r.tick(0.1)
        [r.shows(n) for n in range(3)]      # draws() checks the picture each time
        time.sleep(0.005)
    expect("all siblings at last", all(r.shows(n) for n in range(3)))

    # A card that looked in vain while its sibling was listed looks again only
    # when its art leaves the list for a moment.
    r.f.copies.unlist("musicvideo-3", r.now)
    r.f.copies.show(r.f.win)
    expect("parked again", not r.shows(2) and r.shows(0))
    r.f.unlisted = True
    r.tick()
    expect("off the list for a moment", not listed(shared, r.f.win.getProperty(PROP_READY)))
    r.tick()
    r.tick()
    expect("and back", all(r.shows(n) for n in range(3)))

    # A sibling far down the list doesn't take the art off the cards on screen.
    STATE.update(folder="videodb://mv4/", items=[lone] + [music_video(10 + n, other) for n in range(9)]
                 + [music_video(30, "http://x/gone.jpg"), music_video(31, shared)])
    makers = r.f.makers
    real_want, makers.want = makers.want, lambda jobs: None
    r.tick()
    expect("far sibling not made yet", r.shows(0) and not r.shows(11))
    STATE["at"] = 10
    r.tick()
    expect("until it comes near", not listed(shared, r.f.win.getProperty(PROP_READY)))
    makers.want = real_want

    makers.stop()
    r.f.copies.close(r.f.win)
    STATE.update(grid=False, at=0)


def run_rows():
    """Home's two wide rows at once, and Search's."""
    stills = [art(f"still{n}", (0, 10 * n, 0)) for n in range(15)]
    fanarts = [art(f"fan{n}", (10 * n, 0, 0)) for n in range(15)]
    land = art("land", (0, 0, 90))
    episodes = [episode(200 + n, u) for n, u in enumerate(stills)]
    shows = [show(200 + n, fanart=u) for n, u in enumerate(fanarts)]
    shows[1] = show(201, landscape=land, fanart=fanarts[1], thumb=fanarts[2])
    STATE.update(grid=False, window="home", content="1", focus=2400,
                 rows={2300: {"items": episodes, "at": 1}, 2400: {"items": shows, "at": 1}})
    r = Run()
    makers = r.f.makers
    real_want, makers.want = makers.want, lambda jobs: setattr(makers, "queue", jobs)
    r.tick()
    kinds = [name.partition("-")[0] for name, _u, _p in makers.queue]
    half = len(kinds) // 2
    expect("both rows' jobs, the focused one's first",
           half > small_copies.NEAR - 1 and kinds == ["tvshow"] * half + ["episode"] * half, kinds)
    STATE["focus"] = 2300
    r.tick()
    expect("focus on the other row", makers.queue[0][0].startswith("episode")
           and len(makers.queue) == 2 * half, makers.queue[:1])
    STATE["rows"][2400]["at"] = 5      # one row moves on to its next chunk
    r.tick()
    names = {name for name, _u, _p in makers.queue}
    expect("one row's look keeps the other's jobs",
           names >= {f"episode-{200 + n}" for n in range(8)} and "tvshow-211" in names, names)
    STATE["rows"][2400]["at"] = 1
    makers.want = real_want
    r.tick()
    r.settle()
    expect("both rows", r.draws(episodes[0]) and r.draws(shows[0]) and r.draws(shows[1]))
    expect("same id, two types", colour_of(207) != colour_of(207, "tvshow"))
    expect("the landscape before the fanart", r.f.copies.items["tvshow-201"]["url"] == land)
    listed_now = r.f.win.getProperty(PROP_READY).count("\n") + 1
    expect("a short list", listed_now <= 6 * small_copies.ROW_CHUNK, listed_now)

    # While a row loads again its items are the old ones: no look until it's done.
    STATE.update(content="2", updating=True)
    OPENED.clear()
    r.tick()
    STATE["rows"][2300]["items"] = [episode(300, art("new", (90, 90, 0)))] + episodes[:14]
    r.tick(1.0)
    expect("not while it loads", not OPENED and r.draws(episodes[0]))
    STATE["updating"] = False
    r.tick(0.3)
    r.settle()
    expect("the new one after", r.draws(STATE["rows"][2300]["items"][0]))

    # Searches in quick succession: only the last one's copies are made.
    STATE.update(window="1107", content="a", focus=4300,
                 rows={4300: {"items": episodes[:3], "at": 1}, 4400: {"items": [], "at": 0}})
    r.settle()
    makers.want = lambda jobs: setattr(makers, "queue", jobs)
    found = [[music_video(400 + 10 * q + n, art(f"mv{q}{n}", (q * 60, 60, n * 60))) for n in range(3)]
             for q in range(3)]
    for q in range(3):
        STATE["content"] = f"q{q}"
        STATE["rows"] = {4300: {"items": [], "at": 0}, 4400: {"items": found[q], "at": 1}}
        r.tick()
        expect("nothing begun between searches", not makers.queue, makers.queue)
    r.tick(small_copies.SEARCH_QUIET_S)
    expect("the last search's only", {job[0] for job in makers.queue}
           == {f"musicvideo-{420 + n}" for n in range(3)}, makers.queue)
    makers.want = real_want
    makers.want(makers.queue)
    r.settle()
    expect("search's music videos", all(r.draws(item) for item in found[2]))
    makers.stop()
    STATE.update(window="", rows={})


def run_kodi_22():
    textures._major = 0
    STATE["version"] = "22.0"
    f = Follower()
    f.copies.open = lambda: failures.append("Kodi 22: the follower ran")
    f.run()
    textures._major = 0
    STATE["version"] = "21.3"


try:
    run()
    run_near_and_limit()
    run_siblings()
    run_rows()
    run_kodi_22()
finally:
    shutil.rmtree(ROOT, ignore_errors=True)
if failures:
    print("\n".join(failures))
    sys.exit(1)
print("ok")
