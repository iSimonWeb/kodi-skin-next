#!/usr/bin/env python3
"""Check the skin's fonts: every fontset defines the same names, and every
font the XML uses is defined. Run: python3 -I tools/dev/check_fonts.py"""
import glob
import os
import sys
import xml.etree.ElementTree as ET

XML = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                   "..", "..", "skin.next", "xml")


def main():
    sets = {}
    for fs in ET.parse(os.path.join(XML, "Font.xml")).getroot().iter("fontset"):
        sets[fs.get("id")] = {f.findtext("name") for f in fs.iter("font")}
    union = set().union(*sets.values())
    fails = 0
    for sid, names in sets.items():
        for n in sorted(union - names):
            print(f"fontset {sid}: missing {n}")
            fails += 1
    used = {}
    for path in sorted(glob.glob(os.path.join(XML, "*.xml"))):
        base = os.path.basename(path)
        if base == "Font.xml":
            continue
        for el in ET.parse(path).getroot().iter():
            if el.tag == "font" and el.text and el.text.strip():
                used.setdefault(el.text.strip(), set()).add(base)
            if el.get("font"):
                used.setdefault(el.get("font"), set()).add(base)
    for n, files in sorted(used.items()):
        if n.startswith("$"):
            continue  # a variable or include parameter, resolved at load
        if n not in union:
            print(f"undefined font {n}: {', '.join(sorted(files))}")
            fails += 1
    print("fonts: FAIL" if fails else f"fonts: ok ({len(union)} names, {len(sets)} fontsets)")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
