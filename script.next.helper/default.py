# SPDX-License-Identifier: GPL-2.0-only
"""Script entry for the Next skin: RunScript(script.next.helper,<action>)."""
import sys

import xbmc

from resources.lib import accent

MODES = ("dark", "light", "auto")

# Skin strings: the pick (a preset id or "custom"), the custom hex, the
# pick's variant for each mode as RRGGBB, which $VAR[NextAccent] reads, and the
# custom hex's variants, which colour the settings page's custom swatch.
PICK = "Next.Accent"
CUSTOM_HEX = "Next.AccentCustom"
VARIANTS = {"dark": "Next.AccentDark", "light": "Next.AccentLight"}
CUSTOM_VARIANTS = {"dark": "Next.AccentCustomDark", "light": "Next.AccentCustomLight"}

# The channels OSD's list, and how long to wait for Kodi to fill it.
OSD_LIST = 11
OSD_WAIT_TRIES = 20
OSD_WAIT_MS = 25

# Our strings.po: the hex keyboard's heading, and its heading after a bad entry.
HEX_HEADING = 32010
HEX_INVALID = 32011


def _set_string(name, value, changed_only=False):
    """Skin.SetString is queued, so a read straight after a set sees the old
    value: compare only when nothing was set earlier in this run."""
    if changed_only and xbmc.getInfoLabel(f"Skin.String({name})") == value:
        return
    xbmc.executebuiltin(f"Skin.SetString({name},{value})")


def refresh_accent(pick=None, custom=None):
    """Write each mode's variant of the pick and of the custom hex, so the skin
    never computes contrast. With no arguments (service start-up) it reads the
    stored pick and sets only the strings that differ."""
    stored = pick is None
    if stored:
        pick = xbmc.getInfoLabel(f"Skin.String({PICK})") or accent.DEFAULT
        custom = xbmc.getInfoLabel(f"Skin.String({CUSTOM_HEX})")
    base = accent.resolve(pick, custom or "")
    for mode, name in VARIANTS.items():
        _set_string(name, accent.variant(base, mode), changed_only=stored)
    if custom is None:   # a preset picked: the custom hex is unchanged
        return
    custom_base = accent.resolve(accent.CUSTOM, custom)
    for mode, name in CUSTOM_VARIANTS.items():
        _set_string(name, accent.variant(custom_base, mode), changed_only=stored)


def set_accent(value=""):
    """A preset id, "custom" for the stored custom hex, or a new custom hex
    (three or six digits, '#' optional). Anything else is logged and dropped."""
    if value in accent.PRESETS:
        _set_string(PICK, value)
        refresh_accent(value)
        return
    if value == accent.CUSTOM:
        custom = xbmc.getInfoLabel(f"Skin.String({CUSTOM_HEX})")
    else:
        custom = accent.parse_hex(value)
        if custom is None:
            xbmc.log(f"script.next.helper: bad accent {value!r}", xbmc.LOGWARNING)
            return
        _set_string(CUSTOM_HEX, custom)
    _set_string(PICK, accent.CUSTOM)
    refresh_accent(accent.CUSTOM, custom)


def input_accent():
    """Ask for a custom hex on Kodi's keyboard, prefilled with the stored one.
    A bad entry reopens it with the reason as the heading; cancel, an empty
    entry (which Kodi reports the same way) or a bare '#' changes nothing."""
    import xbmcaddon
    import xbmcgui
    addon = xbmcaddon.Addon()
    stored = accent.parse_hex(xbmc.getInfoLabel(f"Skin.String({CUSTOM_HEX})"))
    text = f"#{stored}" if stored else "#"
    heading = addon.getLocalizedString(HEX_HEADING)
    while True:
        text = xbmcgui.Dialog().input(heading, text, xbmcgui.INPUT_ALPHANUM)
        if text.strip() in ("", "#"):
            return
        if accent.parse_hex(text):
            set_accent(text)
            return
        heading = addon.getLocalizedString(HEX_INVALID)


def set_mode(mode=""):
    """Skin.String(Next.Mode); dark and light also set Next.Light, auto leaves
    it to the service."""
    if mode not in MODES:
        xbmc.log(f"script.next.helper: bad mode {mode!r}", xbmc.LOGWARNING)
        return
    xbmc.executebuiltin(f"Skin.SetString(Next.Mode,{mode})")
    if mode == "light":
        xbmc.executebuiltin("Skin.SetBool(Next.Light)")
    elif mode == "dark":
        # Not Skin.Reset: it clears a skin string of the same name instead, if
        # one exists, and leaves the bool on.
        xbmc.executebuiltin("Skin.SetBool(Next.Light,false)")


def choose_location():
    """The Location row's dialogs, imported only when asked for."""
    from resources.lib import location
    location.choose()


def choose_sources(kind=""):
    """The Live TV or Radio sources row's multi-select: tv or radio."""
    from resources.lib import channels
    channels.choose(kind)


def show_details(value=""):
    """Kodi's info dialog for a hero slide or the playing item: kind.dbid, as
    hero.py writes it; a song opens its album."""
    from resources.lib import details
    details.show(value)


def pick_stream(value=""):
    """The OSD menu's audio or subtitle track: kind.index."""
    from resources.lib import streams
    streams.pick(value)


def browse_subtitle():
    from resources.lib import streams
    streams.browse()


def focus_playing_channel():
    """The channels OSD opens on the channel last selected in the channels
    window (unless Kodi's preselect setting is on): move it to the playing one.
    Kodi fills list 11 before the onload that runs us, so a short wait covers
    only a slow start."""
    count = 0
    for _ in range(OSD_WAIT_TRIES):
        if not xbmc.getCondVisibility("Window.IsActive(pvrosdchannels)"):
            return
        count = int(xbmc.getInfoLabel(f"Container({OSD_LIST}).NumItems") or 0)
        if count:
            break
        xbmc.sleep(OSD_WAIT_MS)
    if xbmc.getCondVisibility(f"Container({OSD_LIST}).ListItem.IsPlaying"):
        return
    for index in range(count):
        if xbmc.getCondVisibility(f"Container({OSD_LIST}).ListItemAbsolute({index}).IsPlaying"):
            xbmc.executebuiltin(f"SetFocus({OSD_LIST},{index},absolute)")
            return


def context_menu():
    """The keymap's context-menu keys: Kodi's menu, beside the card that
    opened it (resources/lib/menu_anchor.py)."""
    from resources.lib import menu_anchor
    menu_anchor.open_menu()


def pointer_menu():
    """The same for a right-click or a long click of the mouse."""
    from resources.lib import menu_anchor
    menu_anchor.open_pointer_menu()


def choose_skin():
    from resources.lib import look
    look.choose_skin()


def choose_bar():
    """The skin settings' Home's bar and the rail (resources/lib/bar_ui.py)."""
    from resources.lib import bar_ui
    bar_ui.choose()


def update_cover():
    """The service's: a picture while Kodi installs an update of the skin."""
    from resources.lib import update_cover as cover
    cover.show()


def search():
    """Home's search and the results window's query pill: the keyboard, then
    the results (resources/lib/search.py)."""
    from resources.lib import search as results
    results.run()


def search_action(name):
    """1107's other search pills, which search the add-ons or YouTube for the
    query, and the skin settings' Clear recent searches."""
    def act():
        from resources.lib import search as results
        getattr(results, name)()
    return act


def jump_bar(clicked=""):
    """Right at the edge of a library's view, or a click on the tab there ("1"):
    its jump bar (resources/lib/jump.py)."""
    from resources.lib import jump
    jump.open_bar(clicked == "1")


ACTIONS = {
    "accent_input": input_accent,
    "bar": choose_bar,
    "browse_subtitle": browse_subtitle,
    "contextmenu": context_menu,
    "location": choose_location,
    "pointer_menu": pointer_menu,
    "osd_channel": focus_playing_channel,
    "reload": lambda: xbmc.executebuiltin("ReloadSkin()"),
    "refresh_accent": lambda: refresh_accent(),
    "rescan": lambda: xbmc.executebuiltin("UpdateLocalAddons"),
    "search": search,
    "search_addons": search_action("search_addons"),
    "search_clear": search_action("clear_recents"),
    "search_youtube": search_action("search_youtube"),
    "skin": choose_skin,
    "toggle_light": lambda: xbmc.executebuiltin("Skin.ToggleSetting(Next.Light)"),
    "update_cover": update_cover,
}
# Actions that take one argument: RunScript(script.next.helper,accent,teal).
ARG_ACTIONS = {
    "accent": set_accent,
    "details": show_details,
    "jump": jump_bar,
    "mode": set_mode,
    "sources": choose_sources,
    "stream": pick_stream,
}


def main(argv):
    action = argv[1] if len(argv) > 1 else ""
    if action in ARG_ACTIONS:
        ARG_ACTIONS[action](argv[2] if len(argv) > 2 else "")
        return
    run = ACTIONS.get(action)
    if run is None:
        xbmc.log(f"script.next.helper: unknown action {action!r}", xbmc.LOGWARNING)
        return
    run()


if __name__ == "__main__":
    main(sys.argv)
