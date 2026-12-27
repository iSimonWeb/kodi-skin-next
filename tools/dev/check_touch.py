#!/usr/bin/env python3
"""Checks which rows a touched device focuses again (script.next.helper's
touch), on the host, without Kodi. Run: python3 -I tools/dev/check_touch.py
"""
import sys
import types
from pathlib import Path

xbmc = sys.modules["xbmc"] = types.ModuleType("xbmc")
xbmc.Monitor = object
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "script.next.helper"))
from resources.lib.touch import LoneFocus  # noqa: E402


def again(*controls):
    focus = LoneFocus()
    return [c for c in map(focus.next, controls) if c]


cases = {
    "a settings row, once": (again("-179", "-179", "-179"), ["-179"]),
    "each row focus reaches": (again("-179", "-172", "-179"), ["-179", "-172", "-179"]),
    "back from a card": (again("-179", "5100", "-179"), ["-179", "-179"]),
    "our own controls": (again("5100", "9008", "3"), []),
    "no focus": (again("", "-", ""), []),
}
bad = {k: v for k, v in cases.items() if v[0] != v[1]}
print("touch: FAIL " + repr(bad) if bad else "touch: ok")
sys.exit(bool(bad))
