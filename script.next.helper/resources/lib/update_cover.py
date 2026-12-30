# SPDX-License-Identifier: GPL-2.0-only
"""A full-screen picture while Kodi installs an update of our skin.

Kodi unloads the skin, takes it out of its add-ons, unpacks the new one and
reloads, with a blank screen meanwhile. No fonts are loaded then, so any text
has to be part of the picture.

A WindowDialog's show() and close() wait for Kodi's main thread without letting
other Python run. While Kodi stops any script its main thread waits for that
script, which can't end without running: Kodi then hangs for good. So the
service only notices that the skin is gone, and the picture has a script of its
own, which goes on when the helper is updated or disabled. It calls show() only
when the main thread is sure to take it at once. It closes through a queued
builtin, never close(), and drops the window only once it is off screen, since
dropping a visible one calls close() too."""
import json
import math
import threading
import time

import xbmc
import xbmcaddon
import xbmcgui
import xbmcvfs

from resources.lib import skin_switch
from resources.lib.textures import image_url

SKIN_ID = "skin.next"
ADDON_ID = "script.next.helper"
PICTURE = "resources/media/update-cover.png"
PICTURE_SHAPE = 16 / 9
WINDOW_IDS = range(13000, 13100)   # Kodi's for Python windows
HOME_WINDOW_ID = 10000
PROP_MARK = "Next.UpdateCover"
POLL_S = 0.1
HOLD = "Action(reloadkeymaps)"
HOLDS = 3
ANSWER_S = 0.5   # a later answer means the main thread was held up: ask again
# The reload takes the picture down itself, once the skin is back; past this
# it isn't coming.
RELOAD_S = 15
# An update that failed never brings the skin back.
MAX_S = 180
# Lets the new skin finish loading before we drop our window.
SETTLE_S = 5
# At Kodi's exit a queued close may never run, and a stopped script has five
# seconds to end.
EXIT_S = 2


def log(msg, level=xbmc.LOGINFO):
    xbmc.log(f"script.next.helper: update cover: {msg}", level)


def _installed():
    return xbmc.getCondVisibility(f"System.AddonIsEnabled({SKIN_ID})")


def _updating():
    """The skin is gone, and Kodi hasn't given up on it for its default one."""
    return not _installed() and xbmc.getSkinDir() == SKIN_ID


def _picture():
    """The picture's path as an image:// one. Kodi looks for a plain path in
    the skin's Textures.xbt first, and so opens it: Windows then can't move
    the old skin out of the way, and the update fails."""
    path = xbmcaddon.Addon(ADDON_ID).getAddonInfo("path")
    return image_url(xbmcvfs.translatePath(f"{path.rstrip('/')}/{PICTURE}"))


def _box(width, height):
    """Where the picture goes in a window's coordinates, as (x, y, w, h): it
    covers the whole screen in proportion, cropped where the shapes differ.
    The coordinates stretch to any screen shape, and Kodi's skin zoom scales
    every window about its centre, ours too. ControlImage's aspectRatio can't
    do it: with no skin loaded Kodi gets the screen's shape wrong."""
    reply = json.loads(xbmc.executeJSONRPC(json.dumps({
        "jsonrpc": "2.0", "id": 1, "method": "Settings.GetSettingValue",
        "params": {"setting": "lookandfeel.skinzoom"}})))
    zoom = 1 + reply.get("result", {}).get("value", 0) / 100
    wider = PICTURE_SHAPE / (xbmcgui.getScreenWidth() / xbmcgui.getScreenHeight())
    x = math.floor(width * (1 - max(wider, 1) / zoom) / 2)
    y = math.floor(height * (1 - max(1 / wider, 1) / zoom) / 2)
    return x, y, width - 2 * x, height - 2 * y


class Cover(threading.Thread):
    """On its own thread: the service's loop can be slow to come round. Starts
    the picture's script once each time the skin goes."""

    def __init__(self):
        super().__init__(daemon=True, name="next-update-cover")
        self.monitor = xbmc.Monitor()

    def run(self):
        covered = True   # a skin we never saw installed isn't being updated
        while not self.monitor.waitForAbort(POLL_S):
            if skin_switch.holding():
                continue
            if _installed():
                covered = False
            elif not covered and _updating():
                covered = True
                xbmc.executebuiltin(f"RunScript({ADDON_ID},update_cover)")


class Picture(xbmcgui.WindowDialog):
    def onAction(self, action):
        """Nothing: the default closes the window on Back."""


def _window_id(mark):
    """Kodi's id for the window that carries our mark."""
    for number in WINDOW_IDS:
        try:
            if xbmcgui.Window(number).getProperty(PROP_MARK) == mark:
                return number
        except RuntimeError:   # no such window
            pass
    raise LookupError("our window has no id")


def _catch_main_thread(monitor, mark):
    """Return while Kodi's main thread is running builtins of ours: a show()
    right after joins that queue, so nothing can hold the thread up before it.
    Reloading the keymaps is harmless and slow enough: once before the answer,
    which leaves time to queue the rest, and HOLDS times after it. We look for
    the answer without a pause, as one could outlast the holds. False when the
    picture has no more reason to show, or our script has to end."""
    home = xbmcgui.Window(HOME_WINDOW_ID)
    give_up = time.monotonic() + MAX_S
    while _updating() and time.monotonic() < give_up:
        answer = f"{mark}.{time.monotonic()}"
        for builtin in (HOLD,
                        f"SetProperty({PROP_MARK},{answer},{HOME_WINDOW_ID})",
                        *[HOLD] * HOLDS):
            xbmc.executebuiltin(builtin)
        late = time.monotonic() + ANSWER_S
        while home.getProperty(PROP_MARK) != answer:
            if time.monotonic() > late and (
                    monitor.waitForAbort(POLL_S) or not _updating()
                    or time.monotonic() > give_up):
                return False
        if time.monotonic() <= late:
            return True
    return False


def _await_update(monitor, shown):
    """Until the picture is off screen or has no more reason to be there."""
    start = time.monotonic()
    back = None
    while shown():
        now = time.monotonic()
        if _installed():
            back = back or now
            if now - back > RELOAD_S:
                return "no reload"
        elif now - start > MAX_S:
            return "no skin"
        # Kodi gave up on ours and loads its default skin.
        if xbmc.getSkinDir() != SKIN_ID:
            return "another skin"
        if monitor.waitForAbort(POLL_S):
            return "stopped"
    return "reloaded"


def show():
    """The picture's script: RunScript(script.next.helper,update_cover)."""
    start = time.monotonic()
    monitor = xbmc.Monitor()
    mark = str(time.time_ns())
    dialog = Picture()
    dialog.setProperty(PROP_MARK, mark)
    number = _window_id(mark)
    box = _box(dialog.getWidth(), dialog.getHeight())
    dialog.addControl(xbmcgui.ControlImage(*box, _picture()))
    if not _catch_main_thread(monitor, mark):
        xbmcgui.Window(HOME_WINDOW_ID).clearProperty(PROP_MARK)
        return

    def shown():
        return xbmc.getCondVisibility(f"Window.IsVisible({number})")

    why = "failed"
    dialog.show()   # nothing between the catch and this
    try:
        xbmcgui.Window(HOME_WINDOW_ID).clearProperty(PROP_MARK)
        log(f"shown at {box}, {(time.monotonic() - start) * 1000:.0f} ms")
        # A skin that came back meanwhile may have reloaded before we showed.
        why = "too late" if _installed() else _await_update(monitor, shown)
    finally:
        xbmc.executebuiltin(f"Dialog.Close({number},true)")
        while shown() and not monitor.waitForAbort(POLL_S):
            pass
        exit_by = time.monotonic() + EXIT_S
        while shown() and time.monotonic() < exit_by:
            time.sleep(POLL_S)
        log(f"closed after {(time.monotonic() - start) * 1000:.0f} ms: {why}")
        monitor.waitForAbort(SETTLE_S)
