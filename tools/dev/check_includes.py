#!/usr/bin/env python3
"""Checks that every <nested /> in the skin sits where Kodi fills it in: at
the top of its include, or straight under one of the controls there. Deeper
ones stay empty without a word in the log, and the caller's nodes (a button's
onclicks) are lost. Run: python3 tools/dev/check_includes.py
"""
import sys
from pathlib import Path
from xml.etree import ElementTree

XML = Path(__file__).resolve().parents[2] / "skin.next" / "xml"


def misplaced(body):
    """How many <nested /> under body are too deep for Kodi."""
    reached = len(body.findall("nested")) + len(body.findall("*/nested"))
    return sum(1 for _ in body.iter("nested")) - reached


failures = []
for path in sorted(XML.glob("*.xml")):
    for include in ElementTree.parse(path).getroot().iter("include"):
        if not include.get("name"):
            continue
        body = include.find("definition")
        if misplaced(include if body is None else body):
            failures.append(f"{path.name}: {include.get('name')} has a <nested /> too deep")
for f in failures:
    print(f"FAIL {f}")
print("includes: ok" if not failures else f"includes: {len(failures)} failed")
sys.exit(1 if failures else 0)
