"""Our keymap: Space plays the focused item in Next's non-video library
windows, the keys and clicks Kodi maps to its context menu run our
script first, so the menu can open beside the card
(resources/lib/menu_anchor.py), the wheel and swipes turn our pages of rows
and of text, and other flicks tell us that the device is touched (touch.py).

Kodi loads keymaps from system/keymaps, then the master profile's and the
profile's keymaps folders, each folder's files sorted by name, and a later
file's mapping of the same key wins. So the user's own keymaps for these keys
win over ours when their file name sorts after script.next.helper.xml (a
"zz-..." or "user.xml"), and lose when it sorts before (keyboard.xml,
remote.xml, gen.xml): those keys then open Kodi's menu in Kodi's place."""
import os

import xbmc
import xbmcvfs

from resources.lib import reads

PATH = "special://profile/keymaps/script.next.helper.xml"
MARKER = "<!-- Written by the Next helper; it removes this file when another skin is active. -->"
WINDOWS = ("Music", "MusicPlaylist", "RadioChannels", "RadioGuide",
           "RadioRecordings", "RadioSearch")

CONTEXT_MENU = "RunScript(script.next.helper,contextmenu)"
# Kodi's global context-menu keys, from its system keymaps (keyboard.xml,
# remote.xml). Kodi 22 adds key names Kodi 21's key table lacks (ok, select,
# context_menu, option, in xbmc/input/keyboard/XBMC_keytable.cpp), so those
# are written only from 22 on.
CONTEXT_KEYS = {
    "keyboard": ("c", "menu", 'return mod="longpress"', 'enter mod="longpress"'),
    "remote": ("menu", "title"),
}
CONTEXT_KEYS_22 = {
    "keyboard": ("context_menu", "option", 'ok mod="longpress"', 'select mod="longpress"'),
}


# The mouse's ways to a context menu, from Kodi's mouse.xml, which open it
# centred. Windows with their own meaning for them (the player, the slideshow,
# the menu itself) keep it. Touch keeps Kodi's own RightClick: on Android a
# finger landing selects nothing (docs/decisions.md, "Touch"), and only an
# action of Kodi's carries where it is, so a script would open the menu of
# the item that had focus before.
POINTER_MENU = "RunScript(script.next.helper,pointer_menu)"
POINTER_KEYS = {
    "mouse": ("rightclick", 'longclick id="0"'),
}
# Pages of rows, and the skin's buttons that step them (Includes_Next.xml's
# NextPageStep). Kodi would turn a wheel over a row into a sideways scroll. A
# finger moving up asks for what is below.
WHEEL = "NotifyAll(script.next.helper,wheel,{})"      # wheel.py paces it
PAGES = {"Home": (2990, 2991), "window1107": (4990, 4991), "MovieInformation": (5990, 5991)}

# The text viewers, by the scrollbar whose pages their text turns
# (Includes_NextTextViewer.xml): Kodi's text boxes take no drags.
TEXTS = {"TextViewer": 3000, "window1102": 3000}
# Flicks that mean nothing to Kodi where we map them: a list scrolls by the drag
# itself. The slideshow turns its pictures by them, so there they stay Kodi's.
TOUCH = "NotifyAll(script.next.helper,touch)"


def _flicks():
    texts = "".join(
        f"  <{w}>\n    <touch>\n"
        f'      <swipe direction="down">PageUp({bar})</swipe>\n'
        f'      <swipe direction="up">PageDown({bar})</swipe>\n'
        f"    </touch>\n  </{w}>\n"
        for w, bar in TEXTS.items())
    return (
        "  <global>\n    <touch>\n"
        f'      <swipe direction="down">{TOUCH}</swipe>\n'
        f'      <swipe direction="up">{TOUCH}</swipe>\n'
        "    </touch>\n  </global>\n"
        "  <SlideShow>\n    <touch>\n"
        '      <swipe direction="down">SwipeDown</swipe>\n'
        '      <swipe direction="up">SwipeUp</swipe>\n'
        "    </touch>\n  </SlideShow>\n" + texts)


def _paging():
    return "".join(
        f"  <{w}>\n    <mouse>\n"
        f"      <wheelup>{WHEEL.format(up)}</wheelup>\n"
        f"      <wheeldown>{WHEEL.format(down)}</wheeldown>\n"
        "    </mouse>\n    <touch>\n"
        f'      <swipe direction="down">SetFocus({up})</swipe>\n'
        f'      <swipe direction="up">SetFocus({down})</swipe>\n'
        f'      <swipe direction="left">{TOUCH}</swipe>\n'
        f'      <swipe direction="right">{TOUCH}</swipe>\n'
        f"    </touch>\n  </{w}>\n"
        for w, (up, down) in PAGES.items())


def _kodi_major():
    try:
        return int(reads.label("System.BuildVersion").split(".")[0])
    except ValueError:
        return 0


def _context_menu_keys():
    keys = {device: list(names) for device, names in CONTEXT_KEYS.items()}
    if _kodi_major() >= 22:
        for device, names in CONTEXT_KEYS_22.items():
            keys.setdefault(device, []).extend(names)
    actions = [(device, names, CONTEXT_MENU) for device, names in keys.items()]
    actions += [(device, names, POINTER_MENU) for device, names in POINTER_KEYS.items()]
    devices = "".join(
        f"    <{device}>\n"
        + "".join(f"      <{key}>{action}</{key.split()[0]}>\n" for key in names)
        + f"    </{device}>\n"
        for device, names, action in actions)
    return f"  <global>\n{devices}  </global>\n"


def _content():
    body = _context_menu_keys() + _flicks() + _paging() + "".join(
        f"  <{w}>\n    <keyboard>\n      <space>PlayPause</space>\n    </keyboard>\n  </{w}>\n"
        for w in WINDOWS)
    return f"{MARKER}\n<keymap>\n{body}</keymap>\n"


def _read(path):
    try:
        with open(path, encoding="utf-8") as f:
            return f.read()
    except OSError:
        return None


def install():
    path = xbmcvfs.translatePath(PATH)
    content = _content()
    if _read(path) == content:
        return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    xbmc.executebuiltin("Action(reloadkeymaps)")


def remove():
    path = xbmcvfs.translatePath(PATH)
    text = _read(path)
    if text is None or MARKER not in text:
        return
    os.remove(path)
    xbmc.executebuiltin("Action(reloadkeymaps)")
