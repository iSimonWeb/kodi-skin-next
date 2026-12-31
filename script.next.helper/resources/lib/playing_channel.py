# SPDX-License-Identifier: GPL-2.0-only
"""Which PVR channel plays, by id, for the mark on Home's channel rows (skin
NextItemPlaying): their items are our plugin paths, which Kodi never reports
as playing. Names won't do, as a playlist can repeat them.

Player events carry the channel's id. We ask the player only at our start,
which can come mid-playback, and tick puts the property back after a skin
reload wipes Home's."""
import json

import xbmc
import xbmcgui

from resources.lib import reads
from resources.lib.recent import rpc

HOME_WINDOW_ID = 10000
PROP = "Next.Playing.Channel"
EVENTS = {"Player.OnPlay", "Player.OnAVStart", "Player.OnStop"}


def channel_id(item):
    """A player item's channel id as text, or "" when it isn't a channel."""
    if not isinstance(item, dict) or item.get("type") != "channel":
        return ""
    return str(item.get("id") or "")


class PlayingChannel:
    def __init__(self):
        self.id = ""
        try:
            for player in rpc("Player.GetActivePlayers", {}):
                self.id = self.id or channel_id(
                    rpc("Player.GetItem", {"playerid": player["playerid"]}).get("item"))
        except Exception as e:
            xbmc.log(f"script.next.helper: playing channel: {e}", xbmc.LOGWARNING)

    def note(self, method, data):
        """Follows a player event."""
        try:
            item = json.loads(data).get("item")
        except (ValueError, AttributeError):
            item = None
        self.id = "" if method == "Player.OnStop" else channel_id(item)
        self.tick(xbmcgui.Window(HOME_WINDOW_ID))

    def tick(self, win):
        if reads.prop(win, PROP) != self.id:
            win.setProperty(PROP, self.id)
