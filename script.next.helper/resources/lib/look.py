# SPDX-License-Identifier: GPL-2.0-only
"""The skin settings' Zoom and Change skin rows: Kodi's lookandfeel settings,
which no builtin reaches.

Zoom steps lookandfeel.skinzoom within Kodi's own limits and copies it into
Skin.String(Next.Zoom) for the row's value. Kodi 22 applies a new zoom in
place, without reloading the skin, so focus stays on the row.

Change skin lists the installed skins and sets lookandfeel.skin. Kodi asks
whether to keep a skin set this way and goes back after a timeout, as it does
from its own settings, so we don't ask first."""
import xbmc
import xbmcgui

from resources.lib.recent import rpc

ZOOM = "lookandfeel.skinzoom"
SKIN = "lookandfeel.skin"
ZOOM_STRING = "Next.Zoom"
# Our strings.po: the skin list's heading.
SKIN_HEADING = 32038


def log(msg, level=xbmc.LOGDEBUG):
    xbmc.log(f"script.next.helper: {msg}", level)


def _zoom_setting():
    """lookandfeel.skinzoom's details (value, minimum, maximum, step), or None."""
    result = rpc("Settings.GetSettings", {
        "level": "expert", "filter": {"section": "interface", "category": "skin"}})
    for s in result.get("settings") or []:
        if s.get("id") == ZOOM:
            return s
    return None


def sync_zoom(value=None):
    if value is None:
        value = rpc("Settings.GetSettingValue", {"setting": ZOOM}).get("value", 0)
    xbmc.executebuiltin(f"Skin.SetString({ZOOM_STRING},{int(value)})")


def zoom(direction=""):
    """up or down steps the zoom; anything else only refreshes the row."""
    try:
        if direction not in ("up", "down"):
            sync_zoom()
            return
        s = _zoom_setting()
        if s is None:
            log(f"no {ZOOM} setting", xbmc.LOGWARNING)
            return
        current = int(s.get("value", 0))
        step = int(s.get("step") or 1)
        value = current + (step if direction == "up" else -step)
        value = max(int(s.get("minimum", value)), min(int(s.get("maximum", value)), value))
        if value == current:
            return
        rpc("Settings.SetSettingValue", {"setting": ZOOM, "value": value})
        sync_zoom(value)
    except Exception as e:
        log(f"zoom {direction!r} failed: {e}", xbmc.LOGWARNING)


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
