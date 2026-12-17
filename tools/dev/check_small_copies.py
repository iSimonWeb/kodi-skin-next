#!/usr/bin/env python3
"""Checks the episode grid's small copies (script.next.helper's small_copies)
on the host, without Kodi, with real pictures in a temporary folder: copies
are made, listed together for the cards near the focused one, and good at once
on a later visit or after a restart; a card whose art changed, a sibling's art
included, loses its copy until the file is that art's, and gets it back only
once Kodi has let go of the old picture; art that is dead, small or has
transparency keeps the card's own; dialogs, focus moving under a read, skin
reloads, library changes, other skins and Kodi 22 are handled; and the folder
keeps to its limit without dropping what a card shows.
Run: python3 -I tools/dev/check_small_copies.py (needs Pillow)
"""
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
         "version": "21.3", "hidden": False, "reads": 0, "on_art": None}
CACHE = {}        # art URL: Kodi's cached file
SOURCES = {}      # art URL: the picture Kodi would download
OPENED = []


def get_label(info):
    STATE["reads"] += 1
    items = STATE["items"]
    if info == "System.BuildVersion":
        return STATE["version"]
    if info == "Container.FolderPath":
        return STATE["folder"]
    if info == "Container(5100).CurrentItem":
        return str(STATE["at"])
    if info == "Container(5100).NumItems":
        return str(len(items))
    m = re.fullmatch(r"Container\(5100\)\.ListItemNoWrap\((-?\d+)\)\.(.+)", info)
    n = STATE["at"] + int(m.group(1))
    if STATE["hidden"] or not 0 <= n < len(items):
        return ""
    value = items[n].get(m.group(2), "")
    if m.group(2).startswith("Art(") and STATE["on_art"]:
        STATE["on_art"]()
    return value


xbmc = types.ModuleType("xbmc")
xbmc.LOGDEBUG = xbmc.LOGINFO = xbmc.LOGWARNING = 0
xbmc.log = lambda *a: None
xbmc.getInfoLabel = get_label
xbmc.getCondVisibility = lambda cond: STATE["grid"]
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
sys.modules.update(xbmc=xbmc, xbmcvfs=xbmcvfs, xbmcgui=xbmcgui)

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "script.next.helper"))
from resources.lib import small_copies, textures  # noqa: E402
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


def colour_of(n):
    with Image.open(xbmcvfs.translatePath(copy_path("episode", n))) as im:
        return tuple(round(c / 85) for c in im.convert("RGB").getpixel((5, 5)))


class Run:
    """A follower ticked by hand, with a clock of our own."""

    def __init__(self):
        self.now = 1000.0
        self.f = Follower(SKIN)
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
        """Whether the skin draws item n's copy."""
        return listed(STATE["items"][n].get("Art(thumb)", ""), self.f.win.getProperty(PROP_READY))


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
        expect("copy's size", im.size == (textures.SMALL_WIDTH, textures.SMALL_HEIGHT), im.size)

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
    expect("under a dialog", r.shows(1) and r.f.wanted)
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
    expect("a copy being made isn't listed", ("episode-2", green) not in r.f.good)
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
    _read, pairs, filled = r.f._read("Container(5100)", {"episode": "thumb"}, range(1, 2))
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
    Path(r.f.copies.path("episode-11")).write_bytes(b"half")
    r.f.library.set()
    r.settle()
    expect("broken copy made again", colour_of(11) == (0, 0, 3))

    STATE["skin"] = "skin.other"
    expect("another skin", r.f.tick(r.now) is False)
    STATE["skin"] = SKIN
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
    expect("one chunk and its neighbour", len(makers.queue) == 2 * small_copies.CHUNK, len(makers.queue))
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
    copies.keep({name for name, _u in r.f.wanted})
    total = sum(i["copy"][1] for i in copies.items.values())
    for n, name in enumerate(sorted(copies.items)):
        copies.items[name]["used"] = n
    small_copies.LIMIT_BYTES, small_copies.KEEP_BYTES = total - 1, total * 9 // 10
    copies.evict({name for name, _u in r.f.wanted})
    left = sum(i["copy"][1] for i in copies.items.values())
    expect("limit kept", left <= small_copies.KEEP_BYTES, f"{left} of {total}")
    expect("shown copies spared", all(name in copies.items for name in copies.ready))
    files = {p.stem for p in Path(copies.folder).glob("*.jpg")}
    expect("files match the manifest", files == set(copies.items))
    makers.stop()


def run_kodi_22():
    textures._major = 0
    STATE["version"] = "22.0"
    f = Follower(SKIN)
    f.copies.open = lambda: failures.append("Kodi 22: the follower ran")
    f.run()
    textures._major = 0
    STATE["version"] = "21.3"


try:
    run()
    run_near_and_limit()
    run_kodi_22()
finally:
    shutil.rmtree(ROOT, ignore_errors=True)
if failures:
    print("\n".join(failures))
    sys.exit(1)
print("ok")
