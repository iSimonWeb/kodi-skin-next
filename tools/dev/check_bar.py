#!/usr/bin/env python3
"""Checks script.next.helper's bar.py on the host, without Kodi: parse's
lenient reading of the saved order, the first pill that always shows, the
lock on the last one, and that every render is well-formed XML. Run:
python3 tools/dev/check_bar.py
"""
import os
import sys
from xml.dom import minidom

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..",
                                "script.next.helper", "resources", "lib"))
import bar  # noqa: E402

KEYS = [e.key for e in bar.ENTRIES]
DEFAULT = bar.parse(bar.DEFAULT)


def ticked(order):
    return [k for k, t in order if t]


def check():
    fails = []

    def expect(name, got, want):
        if got != want:
            fails.append(f"{name}: got {got!r}, want {want!r}")

    expect("default round trip", bar.serialise(DEFAULT), bar.DEFAULT)
    expect("empty is the default", bar.parse(""), DEFAULT)
    expect("none is the default", bar.parse(None), DEFAULT)
    expect("all unticked is the default", bar.parse(",".join("-" + k for k in KEYS)), DEFAULT)
    expect("games alone is the default", bar.parse("games"), DEFAULT)
    order = bar.parse(" radio , bogus,-movies,radio,music,,-")
    expect("unknown, repeated and blank parts drop",
           [k for k, _ in order[:3]], ["radio", "movies", "music"])
    expect("first spelling of a key wins", ticked(order), ["radio", "music"])
    expect("missing keys join unticked, in table order",
           order[3:], [(k, False) for k in KEYS if k not in ("radio", "movies", "music")])
    expect("every entry once", sorted(k for k, _ in order), sorted(KEYS))
    expect("ticks past the cap come off", len(ticked(bar.parse(",".join(KEYS)))), bar.MAX_TICKED)
    expect("ticks past the cap: the first stay", ticked(bar.parse(",".join(KEYS))),
           KEYS[:bar.MAX_TICKED])

    expect("first pill: the first ticked", bar.first_pill(bar.parse("radio,movies")),
           bar.BY_KEY["radio"].pill)
    games_first = bar.parse("games,music,radio")
    expect("first pill skips games", bar.first_pill(games_first), bar.BY_KEY["music"].pill)
    expect("last that always shows is locked", bar.locked(games_first, "music"), False)
    expect("lock with games beside", bar.locked(bar.parse("games,music"), "music"), True)
    expect("games never locks", bar.locked(bar.parse("games,music"), "games"), False)
    expect("two ticked, none locked", bar.locked(bar.parse("movies,music"), "movies"), False)

    dialog = minidom.parse(os.path.join(os.path.dirname(__file__), "..", "..",
                                        "skin.next", "xml", "script-next-bar.xml"))
    handles = [p.getAttribute("value") for i in dialog.getElementsByTagName("include")
               if i.getAttribute("content") == "NextBarDialogHandle"
               for p in i.getElementsByTagName("param") if p.getAttribute("name") == "id"]
    expect("a handle per entry in the dialog", handles, [str(201 + i) for i in range(len(KEYS))])

    for text in (bar.DEFAULT, "games,music,radio", "radio,movies,music,pictures,addons,tvshows",
                 "weather", ",".join(KEYS), ",".join(reversed(KEYS))):
        order = bar.parse(text)
        xml = bar.render(order)
        try:
            minidom.parseString(xml.encode("utf-8"))
        except Exception as e:
            fails.append(f"render {text!r}: {e}")
            continue
        expect(f"render {text!r} marker", bar.marker(xml), bar.serialise(order))
        for key in KEYS:
            if f'name="NextBarFits_{key}"' not in xml:
                fails.append(f"render {text!r}: no NextBarFits_{key}")
    logo = bar.render(games_first).split('name="NextBarLogoRight">', 1)[1].split("</include>", 1)[0]
    expect("logo right goes to games or music", logo.count("<onright"), 2)
    return fails


if __name__ == "__main__":
    failures = check()
    for f in failures:
        print(f"FAIL {f}")
    print("bar: ok" if not failures else f"bar: {len(failures)} failed")
    sys.exit(1 if failures else 0)
