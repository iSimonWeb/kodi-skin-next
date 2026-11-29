# SPDX-License-Identifier: GPL-2.0-only
"""Script entry for the Next skin: RunScript(script.next.helper,<action>)."""
import sys

import xbmc

ACTIONS = {
    "reload": lambda: xbmc.executebuiltin("ReloadSkin()"),
    "rescan": lambda: xbmc.executebuiltin("UpdateLocalAddons"),
    # Phase 0 font spike: the specimen window (Custom_1190_SpikeFonts.xml).
    "spike_fonts": lambda: xbmc.executebuiltin("ActivateWindow(1190)"),
}


def main(argv):
    action = argv[1] if len(argv) > 1 else ""
    run = ACTIONS.get(action)
    if run is None:
        xbmc.log(f"script.next.helper: unknown action {action!r}", xbmc.LOGWARNING)
        return
    run()


if __name__ == "__main__":
    main(sys.argv)
