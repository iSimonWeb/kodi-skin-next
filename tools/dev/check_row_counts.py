#!/usr/bin/env python3
"""Checks Home's row counts (script.next.helper's row_counts) on the host,
without Kodi: rows.json survives a save and a load, a bad file reads as no
counts, and a tick records only once Home's lists have gone quiet.
Run: python3 -I tools/dev/check_row_counts.py
"""
import os
import sys
import tempfile
import types
from pathlib import Path

for name in ("xbmc", "xbmcgui", "xbmcvfs"):
    sys.modules[name] = types.ModuleType(name)
xbmc, xbmcgui, xbmcvfs = (sys.modules[n] for n in ("xbmc", "xbmcgui", "xbmcvfs"))
xbmc.LOGDEBUG, xbmc.LOGINFO, xbmc.LOGWARNING = 0, 1, 2
xbmc.log = lambda msg, level=0: None


class File:
    def __init__(self, path, mode="r"):
        self.f = open(path, mode, encoding="utf-8")

    def read(self):
        return self.f.read()

    def write(self, text):
        self.f.write(text)
        return True

    def close(self):
        self.f.close()


xbmcvfs.File = File
xbmcvfs.exists = os.path.exists
xbmcvfs.delete = os.remove
xbmcvfs.mkdirs = lambda path: os.makedirs(path, exist_ok=True) or True
xbmcvfs.rename = lambda a, b: os.rename(a, b) or True

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "script.next.helper"))
from resources.lib import row_counts  # noqa: E402


class Window:
    def __init__(self, *_):
        self.props = {}

    def getProperty(self, key):
        return self.props.get(key, "")

    def setProperty(self, key, value):
        self.props[key] = value


# What Kodi reports: Home alone, the containers updating, and each one's count.
STATE = {"home": True, "updating": set(), "items": {}}
xbmcgui.Window = Window
xbmc.getCondVisibility = lambda cond: (
    STATE["home"] if cond == row_counts.HOME_ALONE
    else bool(STATE["updating"]) if cond == row_counts.ANY_UPDATING
    else int(cond[10:14]) in STATE["updating"] if cond.endswith(".IsUpdating")
    else cond.startswith("Control.IsVisible("))
xbmc.getInfoLabel = lambda label: str(STATE["items"].get(int(label[10:14]), ""))

failed = 0


def check(what, got, want):
    global failed
    if got != want:
        failed += 1
        print(f"FAIL {what}: {got!r}, want {want!r}")


def main():
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "next", "rows.json")
        counts = {"2100": 4, "2200": 15, "2600": 0}
        check("save", row_counts.save(counts, path), True)
        check("load", row_counts.load(path), counts)
        check("no tmp left", os.path.exists(path + ".tmp"), False)
        os.rename(path, path + ".tmp")
        check("load from tmp", row_counts.load(path), counts)
        os.remove(path + ".tmp")
        check("no file", row_counts.load(path), {})
    check("not json", row_counts.parse("{"), {})
    check("other version", row_counts.parse('{"version": 0, "rows": {"2100": 3}}'), {})
    check("bad values", row_counts.parse(
        '{"version": 1, "rows": {"2100": -1, "2200": "3", "2300": true, "2400": 2}}'), {"2400": 2})

    saved = []
    row_counts.load = lambda: {"2100": 3}
    row_counts.save = lambda c: saved.append(dict(c)) or True
    rows = row_counts.RowCounts()
    win = Window()
    rows.publish(win)
    check("published", win.getProperty("Next.Row.2100.Count"), "3")
    # Loaders hold one item at most; 2200's loader found none, and 2300's,
    # never seen updating, may not have run.
    STATE["items"] = {2100: 5, 2101: 1, 2200: 0, 2201: 0, 2300: 0, 2301: 0}
    STATE["updating"] = {2100, 2101, 2201}
    rows.tick(win, 0.0)
    rows.tick(win, 1.0)
    check("nothing while updating", saved, [])
    STATE["updating"] = set()
    rows.tick(win, 1.1)
    rows.tick(win, 1.2)
    check("nothing before settling", saved, [])
    rows.tick(win, 1.7)
    check("recorded", saved, [{"2100": 5, "2200": 0}])
    check("2100 set", win.getProperty("Next.Row.2100.Count"), "5")
    check("2200 set", win.getProperty("Next.Row.2200.Count"), "0")
    STATE["items"][2100] = 7
    rows.tick(win, 5.0)
    check("idle until a stamp moves", len(saved), 1)
    win.setProperty("Next.Recent.Stamp", "2")
    rows.tick(win, 6.0)
    rows.tick(win, 6.6)
    check("re-recorded", saved[-1], {"2100": 7, "2200": 0})
    STATE["items"][2100], STATE["updating"] = 2, {2100}   # Home's lists reload by themselves
    rows.tick(win, 7.0)
    STATE["updating"] = set()
    rows.tick(win, 7.1)
    rows.tick(win, 7.7)
    check("recorded after an update", saved[-1], {"2100": 2, "2200": 0})
    win.props.clear()   # a skin reload
    rows.tick(win, 8.0)
    check("republished", win.getProperty("Next.Row.2100.Count"), "2")

    print("ok" if not failed else f"{failed} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
