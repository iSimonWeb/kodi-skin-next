# SPDX-License-Identifier: GPL-2.0-only
"""Kodi's lookandfeel settings, which no builtin reaches.

We offer no zoom: it shrinks the backdrop with everything else, or cuts the
edges off. Kodi's screen calibration is what fixes a TV that cuts edges, so
reset_zoom puts the zoom back to 0 whenever our skin comes into use.

Change skin lists the installed skins and sets lookandfeel.skin. Kodi asks
whether to keep a skin set this way and goes back after a timeout, as it does
from its own settings, so we don't ask first."""
import xbmc
import xbmcgui

from resources.lib.recent import rpc

ZOOM = "lookandfeel.skinzoom"
SKIN = "lookandfeel.skin"
# Our strings.po: the skin list's heading.
SKIN_HEADING = 32038


def log(msg, level=xbmc.LOGDEBUG):
    xbmc.log(f"script.next.helper: {msg}", level)


def reset_zoom():
    """Sets Kodi's skin zoom to 0 if it isn't; errors reach the caller."""
    value = rpc("Settings.GetSettingValue", {"setting": ZOOM}).get("value", 0)
    if int(value) != 0:
        rpc("Settings.SetSettingValue", {"setting": ZOOM, "value": 0})
        log(f"skin zoom was {value}, reset to 0", xbmc.LOGINFO)


def choose_skin():
    """The Change skin row's list of installed skins, the current one picked."""
    import xbmcaddon
    try:
        skins = rpc("Addons.GetAddons", {
            "type": "xbmc.gui.skin", "enabled": True,
            "properties": ["name", "version", "summary", "thumbnail"]}).get("addons") or []
        skins = [a for a in skins if a.get("addonid")]
        if not skins:
            return
        skins.sort(key=lambda a: (a.get("name") or a["addonid"]).lower())
        current = rpc("Settings.GetSettingValue", {"setting": SKIN}).get("value", "")
    except Exception as e:
        log(f"skin list failed: {e}", xbmc.LOGWARNING)
        return
    items = []
    for a in skins:
        li = xbmcgui.ListItem(a.get("name") or a["addonid"],
                              a.get("summary") or a.get("version", ""), offscreen=True)
        li.setArt({"icon": a.get("thumbnail", ""), "thumb": a.get("thumbnail", "")})
        items.append(li)
    preselect = next((i for i, a in enumerate(skins) if a["addonid"] == current), -1)
    picked = xbmcgui.Dialog().select(xbmcaddon.Addon().getLocalizedString(SKIN_HEADING),
                                     items, preselect=preselect, useDetails=True)
    if picked < 0 or skins[picked]["addonid"] == current:
        return
    log(f"switching skin to {skins[picked]['addonid']}", xbmc.LOGINFO)
    try:
        rpc("Settings.SetSettingValue", {"setting": SKIN, "value": skins[picked]["addonid"]})
    except Exception as e:
        log(f"skin switch failed: {e}", xbmc.LOGWARNING)
