# SPDX-License-Identifier: GPL-2.0-only
"""Script entry for the Next skin: RunScript(script.next.helper,<action>)."""
import re
import sys

import xbmc

MODES = ("dark", "light", "auto")


def set_accent(value=""):
    """Skin.String(Next.Accent) as opaque AARRGGBB; only six hex digits pass."""
    if not re.fullmatch(r"[0-9A-Fa-f]{6}", value):
        xbmc.log(f"script.next.helper: bad accent {value!r}", xbmc.LOGWARNING)
        return
    xbmc.executebuiltin(f"Skin.SetString(Next.Accent,FF{value.upper()})")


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
    "rescan": lambda: xbmc.executebuiltin("UpdateLocalAddons"),
    "toggle_light": lambda: xbmc.executebuiltin("Skin.ToggleSetting(Next.Light)"),
}
# Actions that take one argument: RunScript(script.next.helper,accent,30AEE0).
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
