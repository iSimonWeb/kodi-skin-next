# SPDX-License-Identifier: GPL-2.0-only
"""Script entry for the Next skin: RunScript(script.next.helper,<action>)."""
import sys

import xbmc

from resources.lib import accent

MODES = ("dark", "light", "auto")

# Skin strings: the pick (a preset id or "custom"), the custom hex, and the
# pick's variant for each mode as RRGGBB, which $VAR[NextAccent] reads.
PICK = "Next.Accent"
CUSTOM_HEX = "Next.AccentCustom"
VARIANTS = {"dark": "Next.AccentDark", "light": "Next.AccentLight"}


def _set_string(name, value, changed_only=False):
    """Skin.SetString is queued, so a read straight after a set sees the old
    value: compare only when nothing was set earlier in this run."""
    if changed_only and xbmc.getInfoLabel(f"Skin.String({name})") == value:
        return
    xbmc.executebuiltin(f"Skin.SetString({name},{value})")


def refresh_accent(pick=None, custom=None):
    """Write each mode's variant of the pick, so the skin never computes
    contrast. With no arguments (service start-up) it reads the stored pick and
    sets only the strings that differ."""
    stored = pick is None
    if stored:
        pick = xbmc.getInfoLabel(f"Skin.String({PICK})") or accent.DEFAULT
        custom = xbmc.getInfoLabel(f"Skin.String({CUSTOM_HEX})")
    base = accent.resolve(pick, custom or "")
    for mode, name in VARIANTS.items():
        _set_string(name, accent.variant(base, mode), changed_only=stored)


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
        xbmc.executebuiltin("Skin.Reset(Next.Light)")


ACTIONS = {
    "reload": lambda: xbmc.executebuiltin("ReloadSkin()"),
    "refresh_accent": lambda: refresh_accent(),
    "rescan": lambda: xbmc.executebuiltin("UpdateLocalAddons"),
    "toggle_light": lambda: xbmc.executebuiltin("Skin.ToggleSetting(Next.Light)"),
}
# Actions that take one argument: RunScript(script.next.helper,accent,teal).
ARG_ACTIONS = {
    "accent": set_accent,
    "mode": set_mode,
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
