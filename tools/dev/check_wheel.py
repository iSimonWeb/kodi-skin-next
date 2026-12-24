#!/usr/bin/env python3
"""Checks which wheel events turn a page of rows (script.next.helper's wheel),
on the host, without Kodi. Run: python3 -I tools/dev/check_wheel.py
"""
import sys
import types
from pathlib import Path

xbmc = sys.modules["xbmc"] = types.ModuleType("xbmc")
xbmc.Monitor = object
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "script.next.helper"))
from resources.lib.wheel import Pacer  # noqa: E402


def turns(*bursts):
    """Rows turned by bursts of (step, events, ms apart, ms of rest after)."""
    pacer, now, out = Pacer(), 1.0, 0
    for step, count, gap, rest in bursts:
        for _ in range(count):
            out += pacer.turns(step, now)
            now += gap / 1000
        now += rest / 1000
    return out


cases = {
    "a notch": (turns(("d", 1, 0, 0)), 1),
    "slow notches": (turns(("d", 5, 250, 0)), 5),
    "a fast wheel keeps turning": (turns(("d", 14, 30, 0)) >= 2, True),
    "a trackpad's scroll and its glide": (turns(("d", 80, 8, 0), ("d", 15, 90, 0)), 1),
    "one at 60 events a second": (turns(("d", 60, 16, 0)), 1),
    "two scrolls": (turns(("d", 60, 10, 300), ("d", 60, 10, 0)), 2),
    "a scroll straight back": (turns(("d", 40, 10, 0), ("u", 40, 10, 0)), 2),
}
bad = {k: v for k, v in cases.items() if v[0] != v[1]}
print("wheel: FAIL " + repr(bad) if bad else "wheel: ok")
sys.exit(bool(bad))
