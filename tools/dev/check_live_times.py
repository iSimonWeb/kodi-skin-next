#!/usr/bin/env python3
"""Checks live TV's times (script.next.helper's live_times.reformat) on the
host, without Kodi: Kodi's region-formatted PVR labels written again in the
skin's 12 or 24-hour clock. Run: python3 -I tools/dev/check_live_times.py
"""
import sys
import types
from pathlib import Path

for name in ("xbmc", "xbmcgui", "xbmcaddon"):
    sys.modules[name] = types.ModuleType(name)
xbmc = sys.modules["xbmc"]
xbmc.LOGDEBUG, xbmc.LOGINFO, xbmc.LOGWARNING = 0, 1, 2
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "script.next.helper"))
from resources.lib.live_times import reformat  # noqa: E402

# label, the region's meridiem, 24-hour result, 12-hour result. The 12-hour
# clock writes the region's own symbols.
REFERENCE = [
    ("9:50 AM", "AM/PM", "09:50", "09:50 AM"),
    ("1:30 PM", "AM/PM", "13:30", "01:30 PM"),
    ("12:05 PM", "AM/PM", "12:05", "12:05 PM"),
    ("12:30 AM", "AM/PM", "00:30", "12:30 AM"),
    ("9:50:00 PM", "AM/PM", "21:50", "09:50 PM"),
    # A 24-hour region whose symbols are still AM/PM.
    ("21:50", "AM/PM", "21:50", "09:50 PM"),
    ("00:10", "AM/PM", "00:10", "12:10 AM"),
    # Symbols before the time, as in Japanese.
    ("午後1:30", "午前/午後", "13:30", "01:30 午後"),
    ("午前12:15", "午前/午後", "00:15", "12:15 午前"),
    # Dotted symbols, and a dot between hours and minutes.
    ("1:30 p.m.", "a.m./p.m.", "13:30", "01:30 p.m."),
    ("11.55", "", "11:55", "11:55 "),
    ("", "AM/PM", "", ""),
    ("--", "AM/PM", "", ""),
]


def main():
    failed = 0
    for label, meridiem, want24, want12 in REFERENCE:
        xbmc.getRegion = lambda key, m=meridiem: m
        for twelve, want in ((False, want24), (True, want12)):
            got = reformat(label, twelve, meridiem)
            if got != want:
                failed += 1
                print(f"FAIL {label!r} twelve={twelve}: {got!r}, want {want!r}")
    print(f"{failed} failures" if failed else f"all {len(REFERENCE)} labels pass")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
