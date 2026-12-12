#!/usr/bin/env python3
"""Checks the helper's Next.Fanart.Pending flag (script.next.helper's
fanart_pending) on the host, without Kodi: it is set for an uncached fanart,
cleared once it is cached, replaced or timed out, and a fanart that timed out
isn't flagged again until another one is shown. tick names a fanart that just
landed, so the service measures it, and nothing else.
Run: python3 -I tools/dev/check_fanart_pending.py
"""
import sys
import types
from pathlib import Path

for name in ("xbmc", "xbmcgui", "xbmcvfs"):
    sys.modules[name] = types.ModuleType(name)

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "script.next.helper"))
from resources.lib import textures  # noqa: E402
from resources.lib.fanart_pending import (  # noqa: E402
    FanartPending, PENDING_MAX_S, PENDING_S, PROP_FANART_PENDING)

CACHED = set()
textures.cached_path = lambda url: url if url in CACHED else None


class Window:
    def __init__(self):
        self.props = {}

    def getProperty(self, key):
        return self.props.get(key, "")

    def setProperty(self, key, value):
        self.props[key] = value

    def clearProperty(self, key):
        self.props.pop(key, None)


failures = []


def expect_landed(what, got, want):
    if got != want:
        failures.append(f"{what}: tick gave {got!r}, not {want!r}")


def expect(what, win, flagged):
    got = win.getProperty(PROP_FANART_PENDING) == "1"
    if got != flagged:
        failures.append(f"{what}: flag {'set' if got else 'clear'}")


def run():
    win, p = Window(), FanartPending()

    p.shown(win, "a", 0.0)
    expect("uncached fanart shown", win, True)
    expect_landed("before the next look", p.tick(win, PENDING_S / 2), None)
    expect("before the next look", win, True)
    expect_landed("still uncached", p.tick(win, PENDING_S), None)
    CACHED.add("a")
    expect_landed("cached between looks", p.tick(win, PENDING_S + 0.01), None)
    expect("cached between looks, not looked yet", win, True)
    expect_landed("cached, looked again", p.tick(win, 2 * PENDING_S), "a")
    expect("cached, looked again", win, False)
    expect_landed("after it landed", p.tick(win, 3 * PENDING_S), None)

    p.shown(win, "a", 3.0)
    expect("cached fanart shown", win, False)
    p.shown(win, "", 3.0)
    expect("no fanart", win, False)

    p.shown(win, "b", 3.0)
    expect("uncached b shown", win, True)
    p.shown(win, "c", 4.0)
    expect("replaced by uncached c", win, True)
    p.shown(win, "a", 5.0)
    expect("replaced by cached a", win, False)

    t = 10.0
    p.shown(win, "d", t)
    p.shown(win, "d", t + PENDING_MAX_S / 2)   # republished: keeps its start
    p.tick(win, t + PENDING_MAX_S - PENDING_S)
    expect("just before the timeout", win, True)
    expect_landed("timed out", p.tick(win, t + PENDING_MAX_S), None)
    expect("timed out", win, False)
    p.tick(win, t + PENDING_MAX_S + 5)
    expect("after the timeout", win, False)
    p.shown(win, "d", t + PENDING_MAX_S + 6)
    expect("given-up fanart shown again", win, False)
    p.shown(win, "e", t + PENDING_MAX_S + 7)
    expect("another uncached fanart", win, True)
    p.shown(win, "d", t + PENDING_MAX_S + 8)
    expect("given-up fanart after another", win, True)

    p.shown(win, "f", 100.0)
    p.clear(win)
    expect("cleared for another skin", win, False)
    p.tick(win, 200.0)
    expect("no look after clear", win, False)


run()
if failures:
    print("\n".join(failures))
    sys.exit(1)
print("ok")
