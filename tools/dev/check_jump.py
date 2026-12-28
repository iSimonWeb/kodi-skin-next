#!/usr/bin/env python3
"""Checks the jump bar's entries (script.next.helper's jump) on the host,
without Kodi; that the bar has a button for each slot and its tab the same
sorts; and that build_canvas_sizes.py measures the list the bar has.
Run: python3 -I tools/dev/check_jump.py
"""
import re
import sys
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.modules["xbmc"] = types.ModuleType("xbmc")
sys.modules["xbmcgui"] = types.ModuleType("xbmcgui")
sys.path.insert(0, str(ROOT / "script.next.helper"))
from resources.lib import jump  # noqa: E402

long_run = [str(y) for y in range(1990, 2025)]
xml = (ROOT / "skin.next/xml/Includes_NextJumpBar.xml").read_text(encoding="utf-8")
slots = re.findall(r'"NextJumpEntry"><param name="n" value="(\d+)" /><param name="id" value="(\d+)" />', xml)

sizes = dict(zip(("top", "below", "row"), map(int, re.search(
    r"JUMP_TOP, JUMP_BELOW, JUMP_ROW = (\d+), (\d+), (\d+)",
    (ROOT / "tools/dev/build_canvas_sizes.py").read_text(encoding="utf-8")).groups())))
list_top = re.search(r'id="5601">\s*<top>(\d+)<', xml)[1]
row = re.search(r'name="NextJumpEntry">.*?<height>(\d+)<', xml, re.S)[1]

cases = {
    "letters, past ..": (jump.letters([None, "1", "¡", "A", "A", "C"]),
                         [("#", 1), ("A", 3), ("C", 5)]),
    "accents under their letter": (jump.letters("EÉEF"), [("E", 0), ("F", 3)]),
    "Å after Z stands alone": (jump.letters("AZÅ"), [("A", 0), ("Z", 1), ("Å", 2)]),
    "descending": (jump.letters("ZA1"), [("Z", 0), ("A", 1), ("#", 2)]),
    "files after folders": (jump.letters("ABAC"), [("A", 0), ("B", 1), ("C", 3)]),
    "Cyrillic": (jump.letters("АБИЙ"), [("А", 0), ("Б", 1), ("И", 2), ("Й", 3)]),
    "Greek accents": (jump.letters("ΆΑΒ"), [("Α", 0), ("Β", 2)]),
    "no sort label": (jump.letters(["", "\0", "A"]), [("#", 0), ("A", 2)]),
    "years": (jump.years([None, "", "0", "1999", "1999", "2001"]), [("1999", 3), ("2001", 5)]),
    "decades": (jump.years(long_run), [("1990", 0), ("2000", 10), ("2010", 20), ("2020", 30)]),
    "decades, newest first": (jump.years(long_run[::-1])[:2], [("2020", 0), ("2010", 5)]),
    "thinned": (len(jump.thinned([(str(n), n) for n in range(900)])) <= jump.SLOTS, True),
    "not thinned": (len(jump.thinned([(str(n), n) for n in range(jump.SLOTS)])), jump.SLOTS),
    "the entry before the focus": ([jump.entry_of([("A", 1), ("C", 5)], i, ()) for i in (0, 1, 4, 5, 9)],
                                   [0, 0, 0, 1, 1]),
    "a file's entry, after the folders": (jump.entry_of(jump.letters("ACAB"), 2, ("A", "A")), 0),
    "É in focus": (jump.entry_of(jump.letters("AEÉF"), 2, ("É", "E")), 1),
    "a year in its decade": (jump.entry_of(jump.years(long_run), 12, ("2002", "2000")), 1),
    "the measured list": ((sizes["top"], sizes["row"]), (int(list_top), int(row))),
    "the tab's sorts": (sorted(int(n) for n in re.findall(r"SortMethod\((\d+)\)", re.search(
        r'name="NextJumpSorted">(.*?)<', xml)[1])), sorted((*jump.NAME_SORTS, jump.YEAR_SORT))),
    "a button a slot": (slots, [(str(n + 1), str(jump.FIRST_BUTTON + n)) for n in range(jump.SLOTS)]),
}
bad = {k: v for k, v in cases.items() if v[0] != v[1]}
print("jump: FAIL " + repr(bad) if bad else "jump: ok")
sys.exit(bool(bad))
