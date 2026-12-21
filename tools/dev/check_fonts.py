#!/usr/bin/env python3
"""Check the skin's fonts: every fontset defines the same names, every font
the XML uses is defined, and our text faces cover what
tools/brand/patch_fonts.py adds to them. Run: python3 -I tools/dev/check_fonts.py"""
import glob
import importlib.util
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
    fails += coverage()
    print("fonts: FAIL" if fails else f"fonts: ok ({len(union)} names, {len(sets)} fontsets)")
    return 1 if fails else 0


def coverage():
    """Every text face maps every codepoint patch_fonts.py promises."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "brand", "patch_fonts.py")
    spec = importlib.util.spec_from_file_location("patch_fonts", path)
    patch = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(patch)
    except ImportError:
        print("coverage: FAIL, fontTools missing")
        return 1
    fails = 0
    for name in patch.FACES:
        cmap = patch.TTFont(os.path.join(XML, "..", "fonts", name)).getBestCmap()
        gaps = patch.missing(cmap)
        if gaps:
            print(f"coverage: {name} lacks " + " ".join("U+%04X" % cp for cp in gaps))
            fails += 1
    if not fails:
        print(f"coverage: ok ({len(patch.FACES)} faces)")
    return fails

if __name__ == "__main__":
    sys.exit(main())
