#!/usr/bin/env python3
"""Checks which episode Continue watching offers next (script.next.helper's
inprogress.next_episode) on the host, without Kodi.
Run: python3 -I tools/dev/check_next_episode.py
"""
import sys
import types
from pathlib import Path

for name in ("xbmc", "xbmcgui", "xbmcaddon"):
    sys.modules[name] = types.ModuleType(name)
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "script.next.helper"))
from resources.lib.inprogress import next_episode  # noqa: E402


def ep(season, episode, played="", count=None, position=0):
    return {"season": season, "episode": episode, "lastplayed": played,
            "playcount": (1 if played else 0) if count is None else count,
            "resume": {"position": position}}


# what, the show's episodes, the (season, episode) offered or None
CASES = [
    ("the one after the last watched", [ep(1, 1, "2026-01-01"), ep(1, 2), ep(1, 3)], (1, 2)),
    ("across seasons, unordered", [ep(2, 1), ep(1, 2, "2026-01-02"), ep(1, 1, "2026-01-01")], (2, 1)),
    ("past one already watched", [ep(1, 1, "2026-01-03"), ep(1, 2, "2026-01-01"), ep(1, 3)], (1, 3)),
    ("a skipped one, once none follow", [ep(1, 1, "2026-01-01"), ep(1, 2), ep(1, 3, "2026-01-02")], (1, 2)),
    ("marked as watched together", [ep(1, 1, "2026-01-01"), ep(1, 2, "2026-01-01"), ep(1, 3)], (1, 3)),
    ("watched without dates", [ep(1, 1, "", 1), ep(1, 2, "", 1), ep(1, 3), ep(1, 4)], (1, 3)),
    ("the last played stopped halfway", [ep(1, 1, "2026-01-01", 0, 300), ep(1, 2)], None),
    ("the next stopped halfway", [ep(1, 1, "2026-01-02"), ep(1, 2, "2026-01-01", 0, 300)], None),
    ("an old one halfway doesn't hold it", [ep(1, 1, "2025-01-01", 0, 300), ep(1, 2, "2026-01-01"), ep(1, 3)], (1, 3)),
    ("opened, not resumable", [ep(1, 1, "2026-01-01", 0), ep(1, 2)], (1, 1)),
    ("specials aside", [ep(0, 1), ep(1, 1, "2026-01-01"), ep(1, 2)], (1, 2)),
    ("only specials", [ep(0, 1, "2026-01-01"), ep(0, 2)], (0, 2)),
    ("all watched", [ep(1, 1, "2026-01-01")], None),
    ("no episodes", [], None),
]


def main():
    failed = 0
    for what, episodes, expected in CASES:
        found = next_episode(episodes)
        got = found and (found["season"], found["episode"])
        if got != expected:
            failed += 1
            print(f"FAIL {what}: {got}, expected {expected}")
    print(f"next episode: {len(CASES) - failed} of {len(CASES)} ok")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
