#!/usr/bin/env python3
"""Checks that no control takes two Hidden animations, on the host, without
Kodi. When a control shows again, Kodi undoes only its first one
(CGUIControl::QueueAnimation), whichever ran: a second that faded it out leaves
it clear for good. Choose between two with conditional includes, or fade with a
Conditional animation, which undoes itself.
Also that no animation on a window itself has a condition: Kodi ignores it
there, and plays the animation always.
And that no full window closes with an animation: Kodi plays it before it
builds the next window, which leaves the screen empty meanwhile.
Not seen: an include named by a param, and what a caller puts in <nested />.
Run: python3 -I tools/dev/check_animations.py
"""
import itertools
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

XML = Path(__file__).resolve().parents[2] / "skin.next" / "xml"
SETTINGS = ("Next.ReduceMotion", "Next.Lite")
HIDES = ("hidden", "visiblechange")
# Dialogs without type="dialog" or a name that says so, and the player's parts.
OVERLAYS = {"FileBrowser.xml", "GameOSD.xml", "MusicOSD.xml", "MusicVisualisation.xml", "PlayerControls.xml",
            "SmartPlaylistEditor.xml", "SmartPlaylistRule.xml", "VideoOSD.xml", "VideoOSDBookmarks.xml"}
TERM = re.compile(r"(!?)Skin\.HasSetting\((Next\.\w+)\)$")

roots = {f.name: ET.parse(f).getroot() for f in sorted(XML.glob("*.xml"))}
includes = {i.get("name"): i for r in roots.values() for i in r.iter("include") if i.get("name")}


def loads(condition, on):
    """Whether an include loads with these settings on. What we can't tell does."""
    for term in (condition or "").split("+"):
        m = TERM.match(term.strip())
        if m and m[2] in SETTINGS and (m[2] in on) == bool(m[1]):
            return False
    return True


def hides(node, on, seen=()):
    count = 0
    for child in node:
        if child.tag == "animation":
            count += (child.get("type") or child.text or "").strip().lower() in HIDES
        elif child.tag == "include" and loads(child.get("condition"), on):
            name = child.get("content") or (child.text or "").strip()
            if name in includes and name not in seen:
                body = includes[name].find("definition")
                count += hides(includes[name] if body is None else body, on, (*seen, name))
    return count


def closes(node, on, seen=()):
    """Whether anything in node, through includes, animates as the window closes."""
    for child in node:
        if child.tag == "animation" and (child.get("type") or child.text or "").strip().lower() == "windowclose":
            return True
        if child.tag == "include" and loads(child.get("condition"), on):
            name = child.get("content") or (child.text or "").strip()
            if name in includes and name not in seen:
                body = includes[name].find("definition")
                if closes(includes[name] if body is None else body, on, (*seen, name)):
                    return True
        elif closes(child, on, seen):
            return True
    return False


def conditioned(node, on, seen=()):
    """The conditions of the animations right under node, through includes."""
    for child in node:
        if child.tag == "animation" and child.get("condition"):
            yield child.get("condition")
        elif child.tag == "include" and loads(child.get("condition"), on):
            name = child.get("content") or (child.text or "").strip()
            if name in includes and name not in seen:
                body = includes[name].find("definition")
                yield from conditioned(includes[name] if body is None else body, on, (*seen, name))


bad = set()
for size in range(len(SETTINGS) + 1):
    for on in itertools.combinations(SETTINGS, size):
        for name, root in roots.items():
            if root.tag == "window":
                for condition in conditioned(root, on):
                    bad.add(f"{name}: an animation on the window asks {condition}")
                full = root.get("type") != "dialog" and not name.startswith("Dialog") and name not in OVERLAYS
                if full and closes(root, on):
                    bad.add(f"{name}: a full window closes with an animation (use NextWindowOpen)")
            for control in root.iter("control"):
                if hides(control, on) > 1:
                    bad.add(f"{name}: {control.get('type')} {control.get('id') or ''} with {', '.join(on) or 'neither setting'}")
print("\n".join(sorted(bad)) or "animations: ok")
sys.exit(bool(bad))
