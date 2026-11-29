# SPDX-License-Identifier: GPL-2.0-only
"""Script entry for the Next skin: RunScript(script.next.helper,<action>)."""
import sys

import xbmc

ACTIONS = {
    "reload": lambda: xbmc.executebuiltin("ReloadSkin()"),
    # Phase 0 spike: pause TMDb Helper's poller for a baseline measurement.
    "spike-pause": lambda: xbmc.executebuiltin("SetProperty(TMDbHelper.ServicePause,1,home)"),
    "spike-resume": lambda: xbmc.executebuiltin("ClearProperty(TMDbHelper.ServicePause,home)"),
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
