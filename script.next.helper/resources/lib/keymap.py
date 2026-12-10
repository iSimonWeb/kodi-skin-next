"""Keyboard keymap: Space plays the focused item in Next's non-video library windows."""
import os

import xbmc
import xbmcvfs

PATH = "special://profile/keymaps/script.next.helper.xml"
MARKER = "<!-- Written by the Next helper; it removes this file when another skin is active. -->"
WINDOWS = ("Music", "MusicPlaylist", "RadioChannels", "RadioGuide",
           "RadioRecordings", "RadioSearch")


def _content():
    body = "".join(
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
