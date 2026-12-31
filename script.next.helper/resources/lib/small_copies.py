# SPDX-License-Identifier: GPL-2.0-only
"""Small copies of the wide cards' art for the lists that come straight from
Kodi, on Kodi 21 (wide_art has the why, and does our own feeds). A skin can't
name Kodi's own resized copies there, as it can't encode a URL, so we save
ours under a name it can build, the item's type and library id, in a folder
Kodi reads images from in place.

The id alone doesn't say whose picture a file holds: art gets changed, and a
rebuilt library deals its ids out again. So Next.Small.Ready lists the URLs
whose copies we have checked, one a line, and a card shows its copy only while
the art it has now is listed (skin NextSmallReady). A card whose art isn't
listed, for whatever reason, shows its own art as before.

Items can share a picture, as an artist's music videos do, so a card can find
its art listed on a sibling's account while its own file holds an older picture.
So a file bears the name the skin builds only while its item is listed, and is
parked under another the rest of the time: such a card finds no file, and the
skin falls back on its own art.

Copies does the files and needs no list on screen; Follower keeps it on the
cards around the focused ones. Both belong to the follower's thread, except
make(), which the workers run."""
import json
import os
import threading
import time
from collections import OrderedDict, namedtuple

import xbmc
import xbmcgui
import xbmcvfs

from resources.lib import reads
from resources.lib import skin_switch
from resources.lib import textures

PROP_READY = "Next.Small.Ready"     # the skin's NextSmallReady reads it
READY = f"Window(Home).Property({PROP_READY})"
FOLDER = "special://thumbnails/next/"
DATA_DIR = "special://profile/addon_data/script.next.helper/"
MANIFEST = "small_copies.json"
SHOWN, PARKED = ".jpg", ".parked"   # a copy's extension while listed, and otherwise
VERSION = 2                # of the manifest and of how we make a copy
LIMIT_BYTES = 200 << 20    # past this the copies used longest ago go...
KEEP_BYTES = LIMIT_BYTES * 9 // 10   # ...down to this
QUALITY = 90
READY_MAX = 64             # URLs listed: each card on screen searches them every frame
UNLOAD_S = 3.0             # Kodi keeps a picture no card shows for 2 s, by its file name
RETRY_S = 300              # before another go at art that couldn't be had
USED_S = 86400             # how stale a copy's last use may get, to spare writes

# The art a wide card shows of each type we copy: the first its item has, as the
# skin's NextLandscapeOwnArt picks it. An episode without a still borrows its
# show's art, which isn't worth a copy for each episode.
KINDS = {"episode": ("thumb",),
         "tvshow": ("landscape", "fanart", "thumb"),
         "musicvideo": ("landscape", "fanart", "thumb")}
# What we read of each item.
READ = ("DBID", "DBType", *(f"Art({kind})" for kind in KINDS["tvshow"]))

# The lists followed, all that show at once: when, the container, how many items
# make a chunk (we look after the focused one's and its neighbours), a label that
# changes with the list's content, and how long that must rest before we look.
Source = namedtuple("Source", "shown cid chunk content quiet")
GRID_SHOWN = ("Window.IsActive(videos) + Control.IsVisible(5100)"
              " + [Container.Content(episodes)"
              " | [Container.Content(musicvideos) + !Skin.HasSetting(show_musicvideoposter)]]"
              " + !String.StartsWith(Container.FolderPath,plugin://)")
GRID_CHUNK, ROW_CHUNK = 16, 4
RECENT = "Window(Home).Property(Next.Recent.Stamp)"
SEARCH_QUIET_S = 0.5
LISTS = (
    Source(GRID_SHOWN, 5100, GRID_CHUNK, "Container.FolderPath", 0.0),
    Source("Window.IsActive(home)", 2300, ROW_CHUNK, RECENT, 0.0),
    Source("Window.IsActive(home)", 2400, ROW_CHUNK, RECENT, 0.0),
    Source("Window.IsActive(1107)", 4300, ROW_CHUNK,
           "Window(Home).Property(Next.Search.Episodes)", SEARCH_QUIET_S),
    Source("Window.IsActive(1107)", 4400, ROW_CHUNK,
           "Window(Home).Property(Next.Search.MusicVideos)", SEARCH_QUIET_S),
)
NEAR = 8                   # the items nearest the focused one: their copies show together
REACH = 6                  # how far from the focused one a card on screen can be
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
    return f"{FOLDER}{copy_name(dbtype, dbid)}{SHOWN}"


def first_art(item, kinds):
    """The first art of kinds that item, an info label prefix, has, else ""."""
    for kind in kinds:
        url = reads.label(f"{item}.Art({kind})")
        if url:
            return url
    return ""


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
    box = textures.small_box()
    with Image.open(source) as picture:
        # Kodi's cache keeps what has transparency as PNG, the rest as JPEG.
        if picture.format != "JPEG" or (picture.width <= box[0]
                                        and picture.height <= box[1]):
            return signature, None
        picture.thumbnail(box, Image.LANCZOS)
        tmp = path + ".tmp"
        picture.convert("RGB").save(tmp, "JPEG", quality=QUALITY)
    os.replace(tmp, path)
    return signature, _signature(path)


class Copies:
    """The folder, its manifest, and which copies are listed as ready."""

    def __init__(self):
        self.folder = xbmcvfs.translatePath(FOLDER)
        self.file = os.path.join(xbmcvfs.translatePath(DATA_DIR), MANIFEST)
        self.box = list(textures.small_box())   # JSON's kind of pair
        self.items = {}              # name: url, copy, source (signatures), used
        self.dirty = False
        self.ready = OrderedDict()   # name: url, the last used last
        self.text = ""               # what Next.Small.Ready holds
        self.placed = set()          # names whose file the skin can find
        self.gone = {}               # name: when it was last taken off the list
        self.hold = {}               # name: until when it can't be listed
        self.skip = {}               # (name, url): until when its own art has to do

    def open(self):
        """Reads the manifest, drops files it doesn't know and parks the rest.
        False when the thumbnails aren't on a local disk, where we don't work."""
        if "://" in self.folder:
            return False
        os.makedirs(self.folder, exist_ok=True)
        os.makedirs(os.path.dirname(self.file), exist_ok=True)
        try:
            with open(self.file, encoding="utf-8") as f:
                data = json.load(f)
            # Copies made for another screen are made again.
            if data["version"] == VERSION and data["box"] == self.box:
                self.items = data["items"]
        except FileNotFoundError:
            pass
        except (OSError, ValueError, KeyError, TypeError) as e:
            log(f"manifest unreadable, starting over: {e}", xbmc.LOGWARNING)
        for entry in os.listdir(self.folder):
            name, ext = os.path.splitext(entry)
            if name not in self.items or ext not in (SHOWN, PARKED):
                self._delete(entry)
            elif ext == SHOWN:
                self.placed.add(name)
        self._park()
        return True

    def close(self, win):
        self.ready.clear()
        self.show(win)
        self.save()

    def _delete(self, entry):
        try:
            os.remove(os.path.join(self.folder, entry))
        except FileNotFoundError:
            pass
        except OSError as e:
            log(f"can't delete {entry}: {e}", xbmc.LOGWARNING)
            return False
        return True

    def path(self, name, ext=PARKED):
        return os.path.join(self.folder, name + ext)

    def _place(self, name):
        """Gives name's file the name the skin builds. Whether it has it."""
        try:
            os.replace(self.path(name), self.path(name, SHOWN))
        except FileNotFoundError:
            return name in self.placed
        except OSError:
            return False             # Windows, while something reads it
        self.placed.add(name)
        return True

    def _park(self):
        """Takes that name from the files whose items aren't listed."""
        for name in [n for n in self.placed if n not in self.ready]:
            try:
                if os.path.exists(self.path(name)):   # a newer copy, not shown yet
                    os.remove(self.path(name, SHOWN))
                else:
                    os.replace(self.path(name, SHOWN), self.path(name))
            except FileNotFoundError:
                pass
            except OSError:
                continue             # Windows, while Kodi reads it: next time
            self.placed.discard(name)

    def save(self):
        if not self.dirty:
            return
        tmp = self.file + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump({"version": VERSION, "box": self.box, "items": self.items}, f)
        os.replace(tmp, self.file)
        self.dirty = False

    def good(self, name, url):
        """Whether name's file is a whole copy of url as Kodi has it cached now.
        Kodi caches local art again under the same URL when its file changes."""
        item = self.items.get(name)
        if not item or item["url"] != url:
            return False
        if (_signature(self.path(name)) or _signature(self.path(name, SHOWN))) != item["copy"]:
            return False
        source = textures.cached_path(url)
        return source is None or _signature(xbmcvfs.translatePath(source)) == item["source"]

    def skipped(self, name, url, now):
        return self.skip.get((name, url), 0.0) > now

    def unlist(self, name, now):
        if self.ready.pop(name, None) is not None:
            self.gone[name] = now

    def made(self, name, url, result, now):
        """Notes what make() returned for name. Whether there is a copy."""
        source, copy = result
        if copy is None:
            # The original does, until Kodi restarts, or it can't be had for now.
            self.skip[(name, url)] = float("inf") if source else now + RETRY_S
            if self.items.pop(name, None):
                self._delete(name + PARKED)
                self._delete(name + SHOWN)
                self.dirty = True
            return False
        self.items[name] = {"url": url, "copy": copy, "source": source, "used": int(time.time())}
        if name in self.gone:        # Kodi may still hold the old picture
            self.hold[name] = self.gone[name] + UNLOAD_S
        self.dirty = True
        return True

    def publish(self, ready, waiting, on_screen, now):
        """Lists ready, (name, url) pairs that are good, beside what is listed
        already. An entry the URL of a waiting pair, one on screen whose copy
        isn't good, would be found in goes: that card may still show the file's
        old picture. Takes effect with show(). Whether none had to be held back."""
        stamp = int(time.time())
        held = []
        for name, url in ready:
            if (name in on_screen and name not in self.placed and listed(url, self.text)
                    and self.hold.get(name, 0.0) <= now):
                # Listed for a sibling: this card looked for its file in vain, and
                # looks again only once its art has been off the list.
                self.hold[name] = now + TICK_S
            if self.hold.get(name, 0.0) > now:
                held.append((name, url))
            elif not self._place(name):
                self.hold[name] = now + REREAD_S
                held.append((name, url))
            else:
                self.ready[name] = url
                self.ready.move_to_end(name)
                if stamp - self.items[name]["used"] > USED_S:
                    self.items[name]["used"] = stamp
                    self.dirty = True
        while len(self.ready) > READY_MAX:
            self.unlist(next(iter(self.ready)), now)
        late = [url for name, url in waiting + held if name in on_screen]
        for name in [n for n, url in self.ready.items() if any(listed(u, url) for u in late)]:
            self.unlist(name, now)
        return not held

    def show(self, win):
        """Publishes the list. Whether it changed."""
        # Set again when missing: a skin reload wipes Home's properties.
        text = "\n".join(dict.fromkeys(self.ready.values()))
        changed = text != self.text or bool(text and reads.wiped(win, PROP_READY))
        if changed:
            win.setProperty(PROP_READY, text)
            self.text = text
        self._park()
        return changed

    def keep(self, names, now):
        """After a library change: only names, those on screen, stay listed."""
        for name in [n for n in self.ready if n not in names]:
            self.unlist(name, now)

    def evict(self, keep):
        """Holds the folder to its limit, sparing the names in keep."""
        total = sum(item["copy"][1] for item in self.items.values())
        if total <= LIMIT_BYTES:
            return
        for name in sorted(self.items, key=lambda n: self.items[n]["used"]):
            if total <= KEEP_BYTES:
                break
            if (name not in self.ready and name not in keep
                    and self._delete(name + PARKED) and self._delete(name + SHOWN)):
                total -= self.items.pop(name)["copy"][1]
                self.placed.discard(name)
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
        """Drops what hasn't begun. Returns the names being made, or made and
        not taken yet."""
        with self.cond:
            self.queue = []
            return self.busy | {job[0] for job in self.done}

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


class Followed:
    """What we know of one list on screen."""

    def __init__(self, source):
        self.source = source
        self.box = f"Container({source.cid})"
        self.place = None      # its content, its length and the chunk we look after
        self.at = 0            # the focused item
        self.wanted = {}       # the chunk's (name, url) pairs: their items' places
        self.good = set()      # of those, the ones whose copy is checked
        self.fresh = True      # not read since its place changed
        self.stale = False     # not read since the library changed
        self.next_read = 0.0
        self.quiet_until = 0.0
        self.settled_by = 0.0
        self.changed_until = 0.0

    def nearest(self):
        return sorted(self.wanted, key=lambda pair: abs(self.wanted[pair] - self.at))

    def names(self):
        return {name for name, _url in self.wanted}

    def on_screen(self):
        return {name for (name, _url), n in self.wanted.items() if abs(n - self.at) <= REACH}


class Follower(threading.Thread):
    """On its own thread: reading a list and checking its copies would hold the
    service's loop up."""

    def __init__(self):
        super().__init__(daemon=True, name="next-small-copies")
        self.monitor = xbmc.Monitor()
        self.win = xbmcgui.Window(10000)
        self.copies = Copies()
        self.makers = Makers()
        self.library = threading.Event()   # set by the service on a library change
        self.lists = []        # Followed, the focused one first
        self.unlisted = False  # something to list, or to take off the list

    def run(self):
        if not textures.shrinks_badly():
            return
        opened = False
        try:
            self.win.clearProperty(PROP_READY)   # a helper that crashed left it
            opened = self.copies.open()
            if not opened:
                log("thumbnails aren't on a local disk, cards keep their own art", xbmc.LOGINFO)
                return
            wait = TICK_S
            while not self._rest(wait):
                try:
                    wait = TICK_S if self.tick(time.monotonic()) else AWAY_S
                except Exception as e:
                    wait = AWAY_S
                    if str(e) not in WARNED:     # said once, not every tick
                        WARNED.add(str(e))
                        log(f"{type(e).__name__}: {e}", xbmc.LOGWARNING)
        finally:
            self.makers.stop()
            if opened:
                self.copies.close(self.win)
            self.win.clearProperty(PROP_READY)

    def _rest(self, wait):
        if wait != TICK_S:
            return self.monitor.waitForAbort(wait)
        return reads.rest(self.monitor, wait, lambda: (
            self.library.is_set() or self.unlisted or self.makers.done or self.makers.under_way()))

    def tick(self, now):
        """False when another skin is on, or ours is still loading."""
        ours = skin_switch.ours()
        if skin_switch.holding():
            return False
        if ours:
            reads.refresh()
        try:
            self._look_after(ours, now)
        finally:
            reads.direct()
        return ours

    def _look_after(self, ours, now):
        self._collect(now)
        self._find_lists([s for s in LISTS if ours and reads.cond(s.shown)], now)
        if self.library.is_set():
            self.library.clear()
            self.copies.keep(self._names(), now)
            for lst in self.lists:
                lst.stale = True
                lst.next_read = now
                lst.changed_until = now + CHANGED_S
        for lst in self.lists:
            self._follow(lst, now)
        if self.unlisted:
            self._list(now)
        else:
            self.copies.show(self.win)

    def _names(self):
        return {name for lst in self.lists for name in lst.names()}

    def _find_lists(self, sources, now):
        """Keeps lists to those on screen, the focused one first."""
        known = {lst.source: lst for lst in self.lists}
        lists = [known.get(source) or Followed(source) for source in sources]
        if len(lists) > 1:
            lists.sort(key=lambda lst: not reads.cond(f"Control.HasFocus({lst.source.cid})"))
        if lists == self.lists:
            return
        self.lists = lists
        self._queue(now)
        if not lists:
            self.copies.save()

    def _follow(self, lst, now):
        source = lst.source
        count, current, content = reads.labels(
            (f"{lst.box}.NumItems", f"{lst.box}.CurrentItem", source.content))
        if not count.isdigit():
            return       # a dialog hides it
        at = int(current) if current.isdigit() else 0
        place = (content, count, at // source.chunk)
        if at != lst.at:
            lst.at = at
            self.unlisted = True     # other cards are on screen now
        if place != lst.place:
            if source.quiet and lst.place and place[0] != lst.place[0]:
                # Another search: what the last one found is wanted no more.
                lst.quiet_until = now + source.quiet
                lst.wanted, lst.good = {}, set()
                self._queue(now)
            lst.place = place
            lst.fresh = True
            lst.next_read = now
            lst.settled_by = now + SETTLING_MAX_S
        if now < lst.next_read or now < lst.quiet_until:
            return
        if reads.cond(f"{lst.box}.IsUpdating"):
            lst.next_read = now + SETTLING_S     # it still shows its old items
            lst.settled_by = now + SETTLING_MAX_S
            return
        self._read_list(lst, now)

    def _read_list(self, lst, now):
        chunk = lst.source.chunk
        start = (lst.at // chunk - 1) * chunk - lst.at
        read, wanted, filled = self._read(lst.box, lst.at, range(start, start + 3 * chunk))
        settling = (now < lst.changed_until
                    or now < lst.settled_by and (lst.fresh or not read or not filled))
        lst.next_read = now + (SETTLING_S if settling else REREAD_S)
        if not read:
            return       # its items don't read yet, or a dialog hides them
        look = lst.fresh or lst.stale or wanted.keys() != lst.wanted.keys()
        left = lst.names() if lst.stale else set()
        lst.wanted, lst.fresh, lst.stale = wanted, False, False
        for name in left - self._names():
            self.copies.unlist(name, now)
        if look:
            self._look(lst, now)

    def _read(self, box, at, offsets):
        """How many of the items at offsets from the focused one, at, read, the
        places of their (name, url) pairs, and whether each has its art. Focus
        can move under us: an item that isn't the same one after its art is
        read is left out, unless they were all read at once."""
        read, pairs, filled = 0, {}, True
        items = {offset: f"{box}.ListItemNoWrap({offset})" for offset in sorted(offsets, key=abs)}
        at_once = reads.fetch([f"{item}.{field}" for item in items.values() for field in READ])
        for offset, item in items.items():
            dbid = reads.label(f"{item}.DBID")
            if not dbid.isdigit():
                continue
            read += 1
            dbtype = reads.label(f"{item}.DBType")
            if dbtype not in KINDS:
                continue
            url = first_art(item, KINDS[dbtype])
            if url and (at_once or xbmc.getInfoLabel(f"{item}.DBID") == dbid):
                pairs[(copy_name(dbtype, dbid), url)] = at + offset
            else:
                filled = False
        return read, pairs, filled

    def _look(self, lst, now):
        """Checks a list's copies and has those that aren't good made."""
        busy = self.makers.clear()   # first, or one begun now could undo a check
        lst.good = {(name, url) for name, url in lst.wanted
                    if name not in busy and self.copies.good(name, url)}
        self._queue(now)

    def _queue(self, now):
        """Has every list's missing copies made, the focused list's first."""
        taken = self.makers.clear()  # looked at again once they are done
        jobs = []
        for lst in self.lists:
            for name, url in lst.nearest():
                if (name, url) in lst.good or name in taken:
                    continue
                taken.add(name)
                self.copies.unlist(name, now)
                if textures.cacheable(url) and not self.copies.skipped(name, url, now):
                    jobs.append((name, url, self.copies.path(name)))
        self.copies.show(self.win)                 # before a file that was listed is written over
        self.makers.want(jobs)
        self.unlisted = True

    def _collect(self, now):
        done = self.makers.take()
        if not done:
            return
        for name, url, result in done:
            copied = self.copies.made(name, url, result, now)
            for lst in self.lists:
                lst.good.discard((name, url))
                if copied and (name, url) in lst.wanted:
                    lst.good.add((name, url))
        self.unlisted = True
        if not self.makers.under_way():
            self.copies.evict(self._names())
            self.copies.save()
            for lst in self.lists:
                # Art that changed while its last copy was being made.
                if any(pair not in lst.good and not self.copies.skipped(*pair, now)
                       and textures.cacheable(pair[1]) for pair in lst.wanted):
                    self._look(lst, now)

    def _list(self, now):
        """A list's copies nearest its focused item are listed together, so the
        cards on screen change at once; the others as they come."""
        under_way = self.makers.under_way()
        ready, waiting, on_screen = [], [], set()
        for lst in self.lists:
            nearest = lst.nearest()
            if not any(name in under_way for name, _url in nearest[:NEAR]):
                ready += [pair for pair in nearest if pair in lst.good]
            waiting += [pair for pair in nearest if pair not in lst.good]
            on_screen |= lst.on_screen()
        ready.reverse()      # the nearest are the last to go when the list is full
        self.unlisted = not self.copies.publish(ready, waiting, on_screen, now)
        self.copies.show(self.win)
