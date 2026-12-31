# SPDX-License-Identifier: GPL-2.0-only
"""Whether a game add-on is there to play with: the Settings window shows its
Games tile only then. Kodi turns games on by default and no skin condition sees
game add-ons, so we ask JSON-RPC for an enabled add-on of type kodi.gameclient
and set PROP_CLIENT on Home while there is one.

Kodi sends no notification when an add-on is installed or enabled, so we look
again every POLL_S, and at once when the Settings window opens."""
import time

import xbmc
import xbmcgui

from resources.lib import reads
from resources.lib.recent import rpc

HOME_WINDOW_ID = 10000
PROP_CLIENT = "Next.Games.Client"
POLL_S = 30.0
SETTINGS_OPEN = "Window.IsActive(settings)"


def has_client():
    result = rpc("Addons.GetAddons", {"type": "kodi.gameclient", "enabled": True})
    return bool(result.get("addons"))


class GameClients:
    def __init__(self):
        self.next_look = 0.0
        self.in_settings = False

    def tick(self):
        now = time.monotonic()
        in_settings = reads.cond(SETTINGS_OPEN)
        opened = in_settings and not self.in_settings
        self.in_settings = in_settings
        if now < self.next_look and not opened:
            return
        self.next_look = now + POLL_S
        win = xbmcgui.Window(HOME_WINDOW_ID)
        if has_client():
            win.setProperty(PROP_CLIENT, "1")
        else:
            win.clearProperty(PROP_CLIENT)
