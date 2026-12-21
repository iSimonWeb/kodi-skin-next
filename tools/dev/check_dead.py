#!/usr/bin/env python3
"""Lists what nothing reaches: includes, variables, expressions and constants
no window leads to, and media files nothing names. A name built from a
$PARAM, or a file's from an $INFO too, keeps everything that fits its fixed
part, so the odd dead one can hide, but nothing listed is in use.
Run: python3 tools/dev/check_dead.py
"""
import re
import sys
from pathlib import Path
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[2]
SKIN = ROOT / "skin.next"
HELPER = ROOT / "script.next.helper"
KINDS = ("include", "variable", "expression", "constant")
WORD = re.compile(r"[\w.+-]+")
HOLE = "\0"
# Kodi asks for these by name itself, so no window needs to name them.
KODI_MEDIA = re.compile(r"^(Default|Overlay)[^/]*\.png$")
# The brand kit of build_logos.py ships whole (docs/PLAN.md lists it).
BRAND_KIT = "logo/"
# A licence stays with the images it covers.
LICENCE = ".txt"


def strings(node):
    for n in node.iter():
        yield from n.attrib.values()
        yield n.text or ""
        yield n.tail or ""


def filled(match, runtime):
    """What stands in for one $NAME[id,prefix,suffix]: a hole between its
    prefix and suffix, and for a $VAR or $EXP the id itself, a name we look
    for."""
    name, inner = match.groups()
    ident, _, rest = inner.partition(",")
    prefix, _, suffix = rest.partition(",")
    own = f" {ident} " if name in ("VAR", "ESCVAR", "EXP") else ""
    hole = HOLE if runtime or name == "PARAM" else " "
    return f"{own}{prefix}{hole}{suffix}"


def holed(text, runtime):
    """text with every $PARAM[…], $INFO[…] and the like filled in."""
    while True:
        new = re.sub(r"\$([A-Z]+)\[([^\[\]]*)\]", lambda m: filled(m, runtime), text)
        if new == text:
            return text
        text = new


def references(texts, runtime=True):
    """The plain words in texts, and patterns for the words with a hole.
    Without runtime only a $PARAM makes one: Kodi fills those in as it loads
    the skin, when it looks definitions up, and the rest as it draws."""
    words, patterns = set(), set()
    for text in texts:
        text = holed(text, runtime)
        words.update(WORD.findall(text))
        for piece in re.findall(r"[\w./\0-]*\0[\w./\0-]*", text):
            if piece.strip(HOLE + "./-_"):
                patterns.add("[^/]*".join(re.escape(p) for p in piece.split(HOLE)))
    return words, patterns


def main():
    defs, live_texts = {}, []
    for path in sorted((SKIN / "xml").glob("*.xml")):
        root = ElementTree.parse(path).getroot()
        for child in root:
            name = child.get("name")
            if root.tag == "includes" and child.tag in KINDS and name:
                defs.setdefault((child.tag, name), []).append((path.name, child))
            else:
                live_texts.extend(strings(child))
        live_texts.extend(root.attrib.values())
    for path in HELPER.rglob("*.py"):
        live_texts.append(path.read_text())

    live, queue, seen_text = set(), live_texts, []
    while queue:
        seen_text.extend(queue)
        words, patterns = references(queue, runtime=False)
        match = re.compile("|".join(patterns) or r"(?!)")
        queue = []
        for key, bodies in defs.items():
            if key not in live and (key[1] in words or match.fullmatch(key[1])):
                live.add(key)
                for _, body in bodies:
                    queue.extend(s for s in strings(body))

    dead = sorted(set(defs) - live)
    for kind, name in dead:
        print(f"{kind} {name} ({', '.join(f for f, _ in defs[kind, name])})")

    media = SKIN / "media"
    texts = "\n".join(seen_text)
    _, patterns = references(seen_text)
    match = re.compile("|".join(patterns) or r"(?!)", re.IGNORECASE)
    lowered = texts.lower()
    unused = [f for f in sorted(p.relative_to(media).as_posix()
                                for p in media.rglob("*")
                                if p.is_file() and p.suffix != LICENCE)
              if f.lower() not in lowered and not KODI_MEDIA.match(f)
              and not f.startswith(BRAND_KIT) and not match.fullmatch(f)]
    for f in unused:
        print(f"media {f}")
    print(f"dead: {len(dead)} definitions, {len(unused)} media files")
    return 1 if dead or unused else 0


if __name__ == "__main__":
    sys.exit(main())
