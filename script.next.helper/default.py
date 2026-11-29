# SPDX-License-Identifier: GPL-2.0-only
"""Script entry for the Next skin: RunScript(script.next.helper,<action>)."""
import re
import sys

import xbmc

# Phase 0 modes spike: the stress grid on Home draws its colours as $VARs,
# as plain colour names, or not at all.
STRESS_MODES = ("off", "var", "plain")
MODES = ("dark", "light", "auto")


def set_accent(value=""):
    """Skin.String(Next.Accent) as opaque AARRGGBB; only six hex digits pass."""
    if not re.fullmatch(r"[0-9A-Fa-f]{6}", value):
        xbmc.log(f"script.next.helper: bad accent {value!r}", xbmc.LOGWARNING)
        return
    xbmc.executebuiltin(f"Skin.SetString(Next.Accent,FF{value.upper()})")


def set_stress(mode=""):
    """Skin.String(Next.SpikeStress), then a skin reload: Home's include
    condition on it only resolves when the skin loads."""
    if mode not in STRESS_MODES:
        xbmc.log(f"script.next.helper: bad stress mode {mode!r}", xbmc.LOGWARNING)
        return
    xbmc.executebuiltin(f"Skin.SetString(Next.SpikeStress,{mode})")
    xbmc.executebuiltin("ReloadSkin()")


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
    # Phase 0 font spike: the specimen window (Custom_1190_SpikeFonts.xml).
    "spike_fonts": lambda: xbmc.executebuiltin("ActivateWindow(1190)"),
    # Phase 0 modes spike (Custom_1191_SpikeModes.xml).
    "spike_modes": lambda: xbmc.executebuiltin("ActivateWindow(1191)"),
    "toggle_light": lambda: xbmc.executebuiltin("Skin.ToggleSetting(Next.Light)"),
}
# Actions that take one argument: RunScript(script.next.helper,accent,30AEE0).
ARG_ACTIONS = {
    "accent": set_accent,
    "mode": set_mode,
    "spike_stress": set_stress,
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
