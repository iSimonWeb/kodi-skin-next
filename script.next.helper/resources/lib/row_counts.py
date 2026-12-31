# SPDX-License-Identifier: GPL-2.0-only
"""How many items each Home row showed last, so its skeleton strip shows that
many cards while it loads and a row known to be empty stays hidden (skin
NextHomeRow). Kodi gives no count before a row has loaded, so we keep them
in ROWS_FILE and publish them as Next.Row.<list id>.Count on Home at start.

Every row is recorded the same way, plugin and library feeds alike: once
Home's lists and loaders have all stopped updating for SETTLE_S after any of
them updated, a stamp moved or Home opened. A row whose loader found nothing
is 0, as its hidden list never loads; one hidden for another reason keeps its
count. A loader that hasn't run yet also reads 0, so only one we saw update
can record 0."""
import json

import xbmc
import xbmcgui
import xbmcvfs

from resources.lib import reads

HOME_WINDOW_ID = 10000
ROWS_DIR = "special://profile/addon_data/script.next.helper/"
ROWS_FILE = ROWS_DIR + "rows.json"
ROWS_VERSION = 1
# Home's rows as list, loader and group ids (Home.xml's NextHomeRow params).
ROWS = ((2100, 2101, 2110), (2200, 2201, 2210), (2300, 2301, 2310), (2400, 2401, 2410),
        (2500, 2501, 2510), (2600, 2601, 2610), (2700, 2701, 2710))
STAMPS = ("Next.Recent.Stamp", "Next.Channels.Stamp")
# Covers the frames between a stamp moving, or a loader filling, and the
# lists it reloads reporting IsUpdating.
SETTLE_S = 0.5
HOME_ALONE = "Window.IsActive(home) + !System.HasActiveModalDialog"
# A list hidden mid-load keeps reporting IsUpdating, so only a shown one counts.
ANY_UPDATING = " | ".join(
    f"Container({loader}).IsUpdating | [Container({list_id}).IsUpdating + Control.IsVisible({group})]"
    for list_id, loader, group in ROWS)


def log(msg, level=xbmc.LOGDEBUG):
    xbmc.log(f"script.next.helper: {msg}", level)


def prop(list_id):
    return f"Next.Row.{list_id}.Count"


def parse(text):
    """The counts in a ROWS_FILE's text, by list id as a string; {} for
    another format or anything unreadable."""
    try:
        data = json.loads(text)
    except ValueError:
        return {}
    if not isinstance(data, dict) or data.get("version") != ROWS_VERSION:
        return {}
    rows = data.get("rows")
    if not isinstance(rows, dict):
        return {}
    return {k: v for k, v in rows.items()
            if isinstance(v, int) and not isinstance(v, bool) and v >= 0}


def dumps(counts):
    return json.dumps({"version": ROWS_VERSION, "rows": counts}, sort_keys=True)


def load(path=ROWS_FILE):
    # A crash between save's delete and rename leaves only the tmp.
    if not xbmcvfs.exists(path):
        path += ".tmp"
        if not xbmcvfs.exists(path):
            return {}
    f = xbmcvfs.File(path)
    try:
        return parse(f.read())
    finally:
        f.close()


def save(counts, path=ROWS_FILE):
    xbmcvfs.mkdirs(path.rpartition("/")[0] + "/")
    tmp = path + ".tmp"
    f = xbmcvfs.File(tmp, "w")
    try:
        ok = f.write(dumps(counts))
    finally:
        f.close()
    if not ok:
        xbmcvfs.delete(tmp)
        return False
    # Kodi on Windows logs errors when rename hits an existing file.
    if xbmcvfs.exists(path):
        xbmcvfs.delete(path)
    return bool(xbmcvfs.rename(tmp, path))


def number(label):
    return int(label) if label.isdigit() else None


def read_counts(ran):
    """Each row's count as Home shows it now, leaving out rows we can't tell;
    ran holds the loaders seen updating, the only ones whose 0 we trust."""
    counts = {}
    reads.fetch([f"Container({i}).NumItems" for row in ROWS for i in row[:2]],
                [f"Control.IsVisible({group_id})" for *_, group_id in ROWS])
    for list_id, loader_id, group_id in ROWS:
        loaded = number(reads.label(f"Container({loader_id}).NumItems"))
        if loaded == 0 and loader_id in ran:
            counts[str(list_id)] = 0
        elif loaded and reads.cond(f"Control.IsVisible({group_id})"):
            n = number(reads.label(f"Container({list_id}).NumItems"))
            if n:     # 0 here is a list that hasn't loaded
                counts[str(list_id)] = n
    return counts


class RowCounts:
    """Call publish() first thing at start, then tick() from the service loop.
    While nothing changed a tick reads only what the batch holds (reads.py)."""

    def __init__(self):
        try:
            self.counts = load()
        except Exception as e:
            log(f"row counts load failed: {e}", xbmc.LOGWARNING)
            self.counts = {}
        self.stamps = None
        self.home = False
        self.pending = True
        self.quiet_at = None
        self.ran = set()      # loaders seen updating since the last record

    def publish(self, win=None):
        win = win or xbmcgui.Window(HOME_WINDOW_ID)
        for key, n in self.counts.items():
            win.setProperty(prop(key), str(n))

    def tick(self, win, now):
        if self.counts:
            key = next(iter(self.counts))
            if reads.wiped(win, prop(key)):   # a skin reload wiped them
                self.publish(win)
        stamps = tuple(reads.prop(win, s) for s in STAMPS)
        if stamps != self.stamps:
            self.stamps, self.pending = stamps, True
        home = reads.cond(HOME_ALONE)
        if home and not self.home:
            self.pending = True
        self.home = home
        if not home:
            self.quiet_at = None
            return
        # Asked on every tick, so they are of the same moment as the next line.
        updating = [loader for _, loader, _ in ROWS if reads.cond(f"Container({loader}).IsUpdating")]
        if reads.cond(ANY_UPDATING):
            self.pending, self.quiet_at = True, None
            self.ran.update(updating)
            return
        if not self.pending:
            return
        if self.quiet_at is None:
            self.quiet_at = now
        if now - self.quiet_at < SETTLE_S:
            return
        self.pending, self.quiet_at = False, None
        found = read_counts(self.ran)
        self.ran = set()
        changed = {k: n for k, n in found.items() if self.counts.get(k) != n}
        if not changed:
            return
        self.counts.update(changed)
        for key, n in changed.items():
            win.setProperty(prop(key), str(n))
        log(f"row counts: {changed}")
        try:
            if not save(self.counts):
                log("row counts write failed", xbmc.LOGWARNING)
        except Exception as e:
            log(f"row counts save failed: {e}", xbmc.LOGWARNING)
