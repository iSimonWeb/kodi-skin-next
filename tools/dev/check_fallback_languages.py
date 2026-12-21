#!/usr/bin/env python3
"""Check FALLBACK_LANGUAGES in script.next.helper/resources/lib/fontset.py:
the languages whose strings, in good part, hold characters our text faces lack.

It reads two sets of strings per language:
- our skin's, skin.next/language/*/strings.po (Estuary's translations, kept
  from its Weblate project);
- Kodi's own, which most of the interface shows: the resource.language.*
  add-ons Kodi installs from its repository when the language is picked.
  Their source is github.com/xbmc/repo-resources, branch omega: both our
  Kodi 21 and Kodi 22 installed resource.language.zh_cn 11.0.105, omega's
  version, when Chinese was picked in their settings (2026-12-21).
  `--fetch` downloads them into .scratch/kodi-languages, pinned to the
  branch's commit at that moment, which the check prints; the check needs
  that copy, since our skin's files translate too little in some languages
  to tell (Kannada's skin strings are English).

The faces are the text faces tools/brand/patch_fonts.py builds, in
skin.next/fonts: a character counts as drawn only when every face has it.
A language needs the fallback when at least MIN_SHARE of its translated
strings hold a character not drawn: a script our faces lack shows in most of
them, while a stray slip (a Cyrillic o in Bosnian, an arrow in Portuguese)
shows in one or two.
Run: python3 -I tools/dev/check_fallback_languages.py [--fetch]
"""
import ast
import json
import re
import shutil
import sys
import tempfile
import urllib.error
import urllib.request
from pathlib import Path

from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[2]
FONTS = ROOT / "skin.next" / "fonts"
FACES = ["AtkinsonHyperlegibleNext-Regular.ttf", "AtkinsonHyperlegibleNext-Medium.ttf",
         "AtkinsonHyperlegibleNext-Bold.ttf", "BricolageGrotesque-SemiBold.ttf",
         "BricolageGrotesque-ExtraBold.ttf"]
SKIN_LANGUAGES = ROOT / "skin.next" / "language"
FONTSET = ROOT / "script.next.helper" / "resources" / "lib" / "fontset.py"
CACHE = ROOT / ".scratch" / "kodi-languages"
BRANCH = "omega"
KODI = CACHE / BRANCH
COMMIT_FILE = "commit.txt"   # in KODI: the commit the copy was fetched at
PREFIX = "resource.language."
CODE = re.compile(r"[a-z]{2,3}(_[a-z]{2})?(@[a-z]+)?")
API = "https://api.github.com/repos/xbmc/repo-resources"
STRINGS = ("https://raw.githubusercontent.com/xbmc/repo-resources/"
           "{sha}/" + PREFIX + "{code}/resources/strings.po")
MIN_SHARE = 0.05
MSGSTR = re.compile(r'^msgstr ((?:".*"\n?)+)', re.M)
QUOTED = re.compile(r'"(.*)"')


def get(url):
    with urllib.request.urlopen(url, timeout=30) as r:
        return r.read()


def fetch():
    """Downloads Kodi's language strings at the branch's current commit: two
    API calls (the commit, then the listing), the rest raw files. The copy
    replaces the old one only once every file has arrived."""
    sha = json.loads(get(f"{API}/branches/{BRANCH}"))["commit"]["sha"]
    names = [e["name"] for e in json.loads(get(f"{API}/contents?ref={sha}"))
             if e["name"].startswith(PREFIX)]
    CACHE.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix=f"{BRANCH}.", dir=CACHE))
    try:
        for name in names:
            code = Path(name).name[len(PREFIX):]
            if not CODE.fullmatch(code):
                print(f"skipped {name!r}: not a language code")
                continue
            (tmp / f"{code}.po").write_bytes(get(STRINGS.format(sha=sha, code=code)))
        (tmp / COMMIT_FILE).write_text(sha + "\n", encoding="utf-8")
        if KODI.exists():
            shutil.rmtree(KODI)
        tmp.rename(KODI)
    finally:
        if tmp.exists():
            shutil.rmtree(tmp)
    print(f"fetched {len(names)} languages from {BRANCH} at {sha}")


def strings_of(path):
    """The translated strings of a .po file, control characters dropped."""
    text = path.read_text(encoding="utf-8")
    for m in MSGSTR.finditer(text):
        s = "".join(c for c in "".join(QUOTED.findall(m.group(1))) if ord(c) >= 0x20)
        if s:
            yield s


def constant():
    tree = ast.parse(FONTSET.read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(
                getattr(t, "id", None) == "FALLBACK_LANGUAGES" for t in node.targets):
            return set(ast.literal_eval(node.value.args[0]))
    raise SystemExit("FALLBACK_LANGUAGES not found in fontset.py")


def main():
    if "--fetch" in sys.argv[1:]:
        try:
            fetch()
        except (urllib.error.URLError, OSError, ValueError, KeyError) as e:
            print(f"fetch failed, the old copy stays: {e}")
            return 1
    commit = KODI / COMMIT_FILE
    if not commit.is_file() or not any(KODI.glob("*.po")):
        print(f"no complete copy of Kodi's language strings in {KODI}: run with --fetch")
        return 1
    print(f"Kodi's strings: repo-resources {BRANCH} at {commit.read_text().strip()}")
    drawn = set.intersection(*(set(TTFont(FONTS / f).getBestCmap()) for f in FACES))
    strings = {}
    for d in SKIN_LANGUAGES.iterdir():
        if (d / "strings.po").is_file():
            strings.setdefault(d.name[len(PREFIX):], []).extend(strings_of(d / "strings.po"))
    for po in KODI.glob("*.po"):
        strings.setdefault(po.stem, []).extend(strings_of(po))
    expected = set()
    for code in sorted(strings):
        gapped = [s for s in strings[code] if any(ord(c) not in drawn for c in s)]
        if not gapped:
            continue
        share = len(gapped) / len(strings[code])
        gaps = sorted({c for s in gapped for c in s if ord(c) not in drawn})
        if share >= MIN_SHARE:
            expected.add(code)
        print(f"{code}: {share:.0%} of {len(strings[code])} strings, "
              f"{'fallback' if share >= MIN_SHARE else 'stray'}, e.g. "
              + " ".join(f"U+{ord(c):04X}" for c in gaps[:6]))
    have = constant()
    fails = 0
    for code in sorted(expected - have):
        print(f"FALLBACK_LANGUAGES lacks {code}")
        fails += 1
    for code in sorted(have - expected):
        print(f"FALLBACK_LANGUAGES holds {code}, which our faces draw")
        fails += 1
    print("fallback languages: FAIL" if fails
          else f"fallback languages: ok ({len(expected)} of {len(strings)})")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
