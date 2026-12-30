#!/usr/bin/env python3
"""Checks when the service holds off for a skin switch (script.next.helper's
skin_switch), on the host, without Kodi. Run:
python3 -I tools/dev/check_skin_switch.py
"""
import sys
import types
from pathlib import Path

sys.modules["xbmc"] = types.ModuleType("xbmc")
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "script.next.helper"))
from resources.lib.skin_switch import GIVE_UP_S, SETTLE_S, SKIN, Switch  # noqa: E402

OTHER = "skin.estuary"


def run(*steps):
    """Each step is (seconds since the last, a skin to ask about or "loaded")."""
    now = [0.0]
    switch = Switch(lambda msg: None, lambda: now[0])
    said = []
    for wait, what in steps:
        now[0] += wait
        if what == "loaded":
            switch.loaded()
        else:
            said.append(switch.ours(lambda: what))
    return said


cases = {
    "ours from the start": (run((0, SKIN), (1, SKIN)), [True, True]),
    "another skin": (run((0, OTHER), (1, OTHER)), [False, False]),
    "a switch waits for Home, then settles": (
        run((0, OTHER), (1, SKIN), (5, SKIN), (0, "loaded"), (0, SKIN),
            (SETTLE_S / 2, SKIN), (SETTLE_S / 2, SKIN)),
        [False, False, False, False, False, True]),
    "Home in before we looked again": (
        run((0, OTHER), (1, "loaded"), (0, SKIN), (SETTLE_S, SKIN)), [False, False, True]),
    "No goes back": (run((0, OTHER), (1, SKIN), (5, OTHER), (60, SKIN)),
                     [False, False, False, False]),
    "no word from the skin": (run((0, OTHER), (1, SKIN), (GIVE_UP_S, SKIN)),
                              [False, False, True]),
    "a word outside a switch": (run((0, SKIN), (0, "loaded"), (0, SKIN)), [True, True]),
}
bad = {k: v for k, v in cases.items() if v[0] != v[1]}
print("skin switch: FAIL " + repr(bad) if bad else "skin switch: ok")
sys.exit(bool(bad))
