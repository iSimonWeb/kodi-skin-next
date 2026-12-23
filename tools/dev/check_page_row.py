#!/usr/bin/env python3
"""Checks which row takes a hidden one's place on Home's and Search's page
(script.next.helper's page_row), on the host, without Kodi.
Run: python3 -I tools/dev/check_page_row.py
"""
import sys
import types
from pathlib import Path

sys.modules["xbmc"] = types.ModuleType("xbmc")
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "script.next.helper"))
from resources.lib.page_row import PAGES, stand_in  # noqa: E402

rows = PAGES[0][2]
cases = [(2100, {2200, 2300}, 2200),    # the next row closes up into its place
         (2300, {2100, 2600}, 2600),    # over hidden ones too
         (2700, {2100, 2500}, 2500),    # nothing below: the last above
         (2100, set(), None)]           # nothing at all
bad = [c for c in cases if stand_in(c[0], rows, c[1].__contains__) != c[2]]
print("page row: FAIL " + repr(bad) if bad else "page row: ok")
sys.exit(bool(bad))
