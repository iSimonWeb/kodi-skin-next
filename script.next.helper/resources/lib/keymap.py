"""Our keymap: Space plays the focused item in Next's non-video library
windows, and the keys Kodi maps to its context menu run our script first, so
the menu can open beside the card (resources/lib/menu_anchor.py).

Kodi loads keymaps from system/keymaps, then the master profile's and the
profile's keymaps folders, each folder's files sorted by name, and a later
file's mapping of the same key wins. So the user's own keymaps for these keys
win over ours when their file name sorts after script.next.helper.xml (a
"zz-..." or "user.xml"), and lose when it sorts before (keyboard.xml,
remote.xml, gen.xml): those keys then open Kodi's menu in Kodi's place."""
import os

import xbmc
import xbmcvfs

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


def _kodi_major():
    try:
        return int(xbmc.getInfoLabel("System.BuildVersion").split(".")[0])
    except ValueError:
        return 0


def _context_menu_keys():
    keys = {device: list(names) for device, names in CONTEXT_KEYS.items()}
    if _kodi_major() >= 22:
        for device, names in CONTEXT_KEYS_22.items():
            keys.setdefault(device, []).extend(names)
    devices = "".join(
        f"    <{device}>\n"
        + "".join(f"      <{key}>{CONTEXT_MENU}</{key.split()[0]}>\n" for key in names)
        + f"    </{device}>\n"
        for device, names in keys.items())
    return f"  <global>\n{devices}  </global>\n"


def _content():
    body = _context_menu_keys() + "".join(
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
