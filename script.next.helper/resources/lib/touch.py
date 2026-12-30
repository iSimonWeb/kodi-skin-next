# SPDX-License-Identifier: GPL-2.0-only
"""What a finger needs from us, on devices that have been touched.

Kodi tells a skin nothing about touch, so our keymap (keymap.py) reports the
flicks no remote can send, and we remember the first in a skin setting. A TV
never sets it, and pays one check now and then.

On a touched device the service notes the focused card for its context menu
(menu_anchor.Armed), and we keep one row lit in Kodi's settings lists: a touch
moves focus without telling the row that had it, unless that row is in sight
(CGUIControlGroupList::UnfocusFromPoint), so one dragged out of view came back
lit beside the new one. Focus asked for by id does tell all of a list's rows."""
import threading

import xbmc

from resources.lib import skin_switch

SENDER = "script.next.helper"
MESSAGE = "Other.touch"
SETTING = "Next.Touch"
TOUCHED = f"Skin.HasSetting({SETTING})"
UNTOUCHED_WAIT_S = 1.0
IDLE_WAIT_S = 0.2
LIST_WAIT_S = 0.02      # before the finger that landed has dragged far


def is_settings_row(control):
    """Kodi numbers the rows it builds itself, its settings, below zero."""
    return control.startswith("-") and control[1:].isdigit()


class LoneFocus:
    """Which row to focus again: each settings row, once, as focus reaches it."""

    def __init__(self):
        self.last = ""

    def next(self, control):
        moved = control != self.last
        self.last = control
        return control if moved and is_settings_row(control) else ""


class _Monitor(xbmc.Monitor):
    def onNotification(self, sender, method, data):
        if (sender == SENDER and method == MESSAGE and skin_switch.ours()
                and not xbmc.getCondVisibility(TOUCHED)):
            xbmc.executebuiltin(f"Skin.SetBool({SETTING})")


def _run():
    # Kodi calls a monitor back on the thread that made it (wheel.py).
    monitor = _Monitor()
    focus = LoneFocus()
    wait = UNTOUCHED_WAIT_S
    while not monitor.waitForAbort(wait):
        if not skin_switch.ours() or not xbmc.getCondVisibility(TOUCHED):
            wait = UNTOUCHED_WAIT_S
            continue
        control = xbmc.getInfoLabel("System.CurrentControlId")
        again = focus.next(control)
        if again:
            xbmc.executebuiltin(f"SetFocus({again})")
        wait = LIST_WAIT_S if is_settings_row(control) else IDLE_WAIT_S


def start():
    threading.Thread(target=_run, daemon=True).start()
