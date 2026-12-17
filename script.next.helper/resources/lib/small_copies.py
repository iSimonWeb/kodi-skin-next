# SPDX-License-Identifier: GPL-2.0-only
"""Small copies of the wide cards' art for the lists that come straight from
Kodi, on Kodi 21 (wide_art has the why, and does our own feeds). A skin can't
name Kodi's own resized copies there, as it can't encode a URL, so we save
ours under a name it can build, the item's type and library id, in a folder
Kodi reads images from in place.

The id alone doesn't say whose picture a file holds: art gets changed, and a
rebuilt library deals its ids out again. So Next.Small.Ready lists the URLs
whose copies we have checked, one a line, and a card shows its copy only while
the art it has now is listed (skin NextGridLandscapeArt). A card whose art
isn't listed, for whatever reason, shows its own art as before.

Copies does the files and needs no list on screen; Follower keeps it on the
cards around the focused one. Both belong to the follower's thread, except
make(), which the workers run."""
import json
import os
import threading
import time
from collections import OrderedDict

import xbmc
import xbmcgui
import xbmcvfs

from resources.lib import textures

PROP_READY = "Next.Small.Ready"     # the skin's NextGridLandscapeArt reads it
READY = f"Window(Home).Property({PROP_READY})"
FOLDER = "special://thumbnails/next/"
DATA_DIR = "special://profile/addon_data/script.next.helper/"
MANIFEST = "small_copies.json"
VERSION = 1                # of the manifest and of how we make a copy
LIMIT_BYTES = 200 << 20    # past this the copies used longest ago go...
KEEP_BYTES = LIMIT_BYTES * 9 // 10   # ...down to this
QUALITY = 90
READY_MAX = 96             # URLs listed: each card on screen searches them every frame
UNLOAD_S = 3.0             # Kodi keeps a picture no card shows for 2 s, by its file name
RETRY_S = 300              # before another go at art that couldn't be had
USED_S = 86400             # how stale a copy's last use may get, to spare writes

# The lists followed: where, the container, and the art of each type we copy.
EPISODE_GRID = ("Window.IsActive(videos) + Control.IsVisible(5100) + Container.Content(episodes)"
                " + !String.StartsWith(Container.FolderPath,plugin://)")
LISTS = ((EPISODE_GRID, 5100, {"episode": "thumb"}),)
CHUNK = 16                 # items; we look after the focused one's chunk and its neighbours
NEAR = 8                   # the items nearest the focused one: their copies show together
WORKERS = 2
TICK_S = 0.1
AWAY_S = 1.0               # between looks under another skin
SETTLING_S = 0.2           # between reads while Kodi still fills in a list's art
SETTLING_MAX_S = 5.0
CHANGED_S = 3.0            # how long after a library change Kodi may still refill the list
REREAD_S = 2.0             # between reads of a list at rest, for art changed under us
WARNED = set()


def log(msg, level=xbmc.LOGDEBUG):
    xbmc.log(f"script.next.helper: small copies: {msg}", level)


def copy_name(dbtype, dbid):
    return f"{dbtype}-{dbid}"


def copy_path(dbtype, dbid):
    """The copy's path, as the skin spells it."""
    return f"{FOLDER}{copy_name(dbtype, dbid)}.jpg"


def listed(url, ready):
    """Whether the skin finds url in ready, Next.Small.Ready's text: its
    String.Contains ignores case."""
    return bool(url) and url.lower() in ready.lower()


def _signature(path):
    """A file's time and size, None when it isn't there."""
    try:
        st = os.stat(path)
    except OSError:
        return None
    return [int(st.st_mtime), st.st_size]


def make(url, path):
    """Saves url's copy at path from Kodi's cached original, which Kodi caches
    first when it isn't. Returns the original's signature and the copy's;
    the copy's is None when the original does as it is, and both are when it
    can't be had."""
    from PIL import Image   # only when there's work
    # Opening it caches it, and waits while Kodi is still writing it for a card.
    xbmcvfs.File(textures.image_url(url)).close()
    source = textures.cached_path(url)
    if source is None:
        return None, None
    source = xbmcvfs.translatePath(source)
    signature = _signature(source)
    with Image.open(source) as picture:
        # Kodi's cache keeps what has transparency as PNG, the rest as JPEG.
        if picture.format != "JPEG" or (picture.width <= textures.SMALL_WIDTH
                                        and picture.height <= textures.SMALL_HEIGHT):
            return signature, None
        picture.thumbnail((textures.SMALL_WIDTH, textures.SMALL_HEIGHT), Image.LANCZOS)
        tmp = path + ".tmp"
        picture.convert("RGB").save(tmp, "JPEG", quality=QUALITY)
    os.replace(tmp, path)
    return signature, _signature(path)


class Copies:
    """The folder, its manifest, and which copies are listed as ready."""

    def __init__(self):
        self.folder = xbmcvfs.translatePath(FOLDER)
        self.file = os.path.join(xbmcvfs.translatePath(DATA_DIR), MANIFEST)
        self.items = {}              # name: url, copy, source (signatures), used
        self.dirty = False
        self.ready = OrderedDict()   # name: url, the last used last
        self.text = ""               # what Next.Small.Ready holds
        self.shown = set()           # names listed since we started
        self.hold = {}               # name: when Kodi has surely let go of its old picture
        self.skip = {}               # (name, url): until when its own art has to do

    def open(self):
        """Reads the manifest and drops files it doesn't know. False when the
        thumbnails aren't on a local disk, where we don't work."""
        if "://" in self.folder:
            return False
        os.makedirs(self.folder, exist_ok=True)
        os.makedirs(os.path.dirname(self.file), exist_ok=True)
        try:
            with open(self.file, encoding="utf-8") as f:
                data = json.load(f)
            if data["version"] == VERSION:
                self.items = data["items"]
        except FileNotFoundError:
            pass
        except (OSError, ValueError, KeyError, TypeError) as e:
            log(f"manifest unreadable, starting over: {e}", xbmc.LOGWARNING)
        for entry in os.listdir(self.folder):
            name, ext = os.path.splitext(entry)
            if ext != ".jpg" or name not in self.items:
                self._delete(entry)
        return True

    def _delete(self, entry):
        try:
            os.remove(os.path.join(self.folder, entry))
        except FileNotFoundError:
            pass
        except OSError as e:
            log(f"can't delete {entry}: {e}", xbmc.LOGWARNING)
            return False
        return True

    def path(self, name):
        return os.path.join(self.folder, name + ".jpg")

    def save(self):
        if not self.dirty:
            return
        tmp = self.file + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump({"version": VERSION, "items": self.items}, f)
        os.replace(tmp, self.file)
        self.dirty = False

    def good(self, name, url):
        """Whether name's file is a whole copy of url as Kodi has it cached now.
        Kodi caches local art again under the same URL when its file changes."""
        item = self.items.get(name)
        if not item or item["url"] != url or _signature(self.path(name)) != item["copy"]:
            return False
        source = textures.cached_path(url)
        return source is None or _signature(xbmcvfs.translatePath(source)) == item["source"]

    def skipped(self, name, url, now):
        return self.skip.get((name, url), 0.0) > now

    def begin(self, name, now):
        """Before name's file is written over: no card may show it meanwhile."""
        self.ready.pop(name, None)
        if name in self.shown:
            self.hold[name] = now + UNLOAD_S

    def made(self, name, url, result, now):
        """Notes what make() returned for name. Whether there is a copy."""
        source, copy = result
        if copy is None:
            # The original does, until Kodi restarts, or it can't be had for now.
            self.skip[(name, url)] = float("inf") if source else now + RETRY_S
            if self.items.pop(name, None):
                self._delete(name + ".jpg")
                self.dirty = True
            return False
        self.items[name] = {"url": url, "copy": copy, "source": source, "used": int(time.time())}
        self.dirty = True
        return True

    def publish(self, win, ready, waiting, now):
        """Lists ready, (name, url) pairs that are good, beside what is listed
        already. An entry the URL of a waiting pair would be found in goes: that
        card's file isn't its picture yet. Whether none had to be held back."""
        stamp = int(time.time())
        held = [pair for pair in ready if self.hold.get(pair[0], 0.0) > now]
        waiting = waiting + held
        for name, url in ready:
            if (name, url) in held:
                continue
            self.shown.add(name)
            self.ready[name] = url
            self.ready.move_to_end(name)
            if stamp - self.items[name]["used"] > USED_S:
                self.items[name]["used"] = stamp
                self.dirty = True
        while len(self.ready) > READY_MAX:
            self.ready.popitem(last=False)
        for name in [n for n, url in self.ready.items()
                     if any(listed(late, url) for _name, late in waiting)]:
            del self.ready[name]
        self.show(win)
        return not held

    def show(self, win):
        # Set again when missing: a skin reload wipes Home's properties.
        text = "\n".join(dict.fromkeys(self.ready.values()))
        if text != self.text or (text and not win.getProperty(PROP_READY)):
            win.setProperty(PROP_READY, text)
            self.text = text

    def keep(self, names):
        """After a library change: only names, those on screen, stay listed."""
        for name in [n for n in self.ready if n not in names]:
            del self.ready[name]

    def evict(self, keep):
        """Holds the folder to its limit, sparing the names in keep."""
        total = sum(item["copy"][1] for item in self.items.values())
        if total <= LIMIT_BYTES:
            return
        for name in sorted(self.items, key=lambda n: self.items[n]["used"]):
            if total <= KEEP_BYTES:
                break
            if name not in self.ready and name not in keep and self._delete(name + ".jpg"):
                total -= self.items.pop(name)["copy"][1]
                self.dirty = True


class Makers:
    """The threads that make copies, nearest first. A new list replaces what
    hasn't begun; what has is finished and kept."""

    def __init__(self):
        self.cond = threading.Condition()
        self.queue = []      # (name, url, path)
        self.busy = set()    # names
        self.done = []       # (name, url, result)
        self.stopped = False
        self.threads = []

    def clear(self):
        """Drops what hasn't begun. Returns the names being made."""
        with self.cond:
            self.queue = []
            return set(self.busy)

    def under_way(self):
        with self.cond:
            return {job[0] for job in self.queue} | set(self.busy)

    def want(self, jobs):
        with self.cond:
            self.queue = jobs
            if self.queue and not self.threads:
                self.threads = [threading.Thread(target=self._work, daemon=True,
                                                 name=f"next-small-copies-{n}")
                                for n in range(WORKERS)]
                for thread in self.threads:
                    thread.start()
            self.cond.notify_all()

    def take(self):
        with self.cond:
            done, self.done = self.done, []
            return done

    def stop(self):
        with self.cond:
            self.stopped, self.queue = True, []
            self.cond.notify_all()

    def _work(self):
        while True:
            with self.cond:
                while not self.queue and not self.stopped:
                    self.cond.wait()
                if self.stopped:
                    return
                name, url, path = self.queue.pop(0)
                self.busy.add(name)
            result = (None, None)
            try:
                result = make(url, path)
            except Exception as e:
                log(f"{name}: {type(e).__name__}: {e}", xbmc.LOGWARNING)
            with self.cond:
                self.busy.discard(name)
                self.done.append((name, url, result))


class Follower(threading.Thread):
    """On its own thread: reading a list and checking its copies would hold the
    service's loop up."""

    def __init__(self, skin):
        super().__init__(daemon=True, name="next-small-copies")
        self.skin = skin
        self.monitor = xbmc.Monitor()
        self.win = xbmcgui.Window(10000)
        self.copies = Copies()
        self.makers = Makers()
        self.library = threading.Event()   # set by the service on a library change
        self.place = None      # the list and the chunk we look after
        self.wanted = []       # its (name, url) pairs, nearest first
        self.good = set()      # of those, the ones whose copy is checked
        self.unlisted = False  # something to list, or to take off the list
        self.next_read = 0.0
        self.settled_by = 0.0
        self.changed_until = 0.0

    def run(self):
        if not textures.shrinks_badly():
            return
        try:
            if not self.copies.open():
                log("thumbnails aren't on a local disk, cards keep their own art", xbmc.LOGINFO)
                return
            self.win.clearProperty(PROP_READY)   # a helper that crashed left it
            wait = TICK_S
            while not self.monitor.waitForAbort(wait):
                try:
                    wait = TICK_S if self.tick(time.monotonic()) else AWAY_S
                except Exception as e:
                    wait = AWAY_S
                    if str(e) not in WARNED:     # said once, not every tick
                        WARNED.add(str(e))
                        log(f"{type(e).__name__}: {e}", xbmc.LOGWARNING)
        finally:
            self.makers.stop()
            self.win.clearProperty(PROP_READY)
            self.copies.save()

    def tick(self, now):
        """False when another skin is on."""
        self._collect(now)
        ours = xbmc.getSkinDir() == self.skin
        found = ours and next((row for row in LISTS if xbmc.getCondVisibility(row[0])), None)
        if not found:
            if self.place is not None:
                self.place, self.wanted, self.good = None, [], set()
                self.makers.clear()
                self.copies.save()
            if self.library.is_set():
                self.library.clear()
                self.copies.keep(())
            self.copies.show(self.win)
            return ours
        _condition, cid, kinds = found
        box = f"Container({cid})"
        current = xbmc.getInfoLabel(f"{box}.CurrentItem")
        at = int(current) if current.isdigit() else 0
        place = (xbmc.getInfoLabel("Container.FolderPath"),
                 xbmc.getInfoLabel(f"{box}.NumItems"), at // CHUNK)
        fresh = place != self.place
        if fresh:
            self.place = place
            self.settled_by = now + SETTLING_MAX_S
        if fresh or self.library.is_set() or now >= self.next_read:
            self._read_list(box, kinds, at, fresh, now)
        if self.unlisted:
            self._list(now)
        else:
            self.copies.show(self.win)
        return True

    def _read_list(self, box, kinds, at, fresh, now):
        start = (at // CHUNK - 1) * CHUNK - at
        read, wanted, filled = self._read(box, kinds, range(start, start + 3 * CHUNK))
        changed = self.library.is_set()
        if changed:
            self.changed_until = now + CHANGED_S
        settling = (now < self.changed_until
                    or now < self.settled_by and (fresh or not read or not filled))
        self.next_read = now + (SETTLING_S if settling else REREAD_S)
        if not read:
            return       # its items don't read yet, or a dialog hides them
        if changed:
            self.library.clear()
            self.copies.keep({name for name, _url in wanted})
        if changed or fresh or set(wanted) != set(self.wanted):
            self.wanted = wanted
            self._look(now)

    def _read(self, box, kinds, offsets):
        """How many of the items at offsets from the focused one read, their
        (name, url) pairs, nearest first, and whether each has its art. Focus
        can move under us: an item that isn't the same one after its art is
        read is left out."""
        read, pairs, filled = 0, [], True
        for offset in sorted(offsets, key=abs):
            item = f"{box}.ListItemNoWrap({offset})"
            dbid = xbmc.getInfoLabel(f"{item}.DBID")
            if not dbid.isdigit():
                continue
            read += 1
            dbtype = xbmc.getInfoLabel(f"{item}.DBType")
            if dbtype not in kinds:
                continue
            url = xbmc.getInfoLabel(f"{item}.Art({kinds[dbtype]})")
            if url and xbmc.getInfoLabel(f"{item}.DBID") == dbid:
                pairs.append((copy_name(dbtype, dbid), url))
            else:
                filled = False
        return read, pairs, filled

    def _look(self, now):
        """Checks the wanted copies and has those that aren't good made."""
        busy = self.makers.clear()   # first, or one begun now could undo a check
        self.good = set()
        jobs = []
        for name, url in self.wanted:
            if name in busy:
                continue             # looked at again once it is done
            if self.copies.good(name, url):
                self.good.add((name, url))
                continue
            self.copies.begin(name, now)
            if textures.cacheable(url) and not self.copies.skipped(name, url, now):
                jobs.append((name, url, self.copies.path(name)))
        self.copies.show(self.win)   # before a file that was listed is written over
        self.makers.want(jobs)
        self.unlisted = True

    def _collect(self, now):
        done = self.makers.take()
        if not done:
            return
        for name, url, result in done:
            if self.copies.made(name, url, result, now) and (name, url) in self.wanted:
                self.good.add((name, url))
        self.unlisted = True
        if not self.makers.under_way():
            self.copies.evict({name for name, _url in self.wanted})
            self.copies.save()
            # Art that changed while its last copy was being made.
            if any(pair not in self.good and not self.copies.skipped(*pair, now)
                   and textures.cacheable(pair[1]) for pair in self.wanted):
                self._look(now)

    def _list(self, now):
        """The copies nearest the focused item are listed together, so the cards
        on screen change at once; the others as they come."""
        under_way = self.makers.under_way()
        near = any(name in under_way for name, _url in self.wanted[:NEAR])
        ready = [] if near else [pair for pair in self.wanted if pair in self.good]
        waiting = [pair for pair in self.wanted if pair not in self.good]
        self.unlisted = not self.copies.publish(self.win, ready, waiting, now)
