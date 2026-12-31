# SPDX-License-Identifier: GPL-2.0-only
"""The room Search's query pill (1107) has on its header line. What sits
right of it, the add-on pills and the clock, changes with the language,
YouTube and the time format, and Kodi fixes an auto-width button's cap when
it loads the window (Python's setWidth doesn't move it). So we measure the
right side as its grouplist lays it out, Kodi giving an auto-width control's
laid-out width, and keep the room as Skin.String(Next.SearchCap) in CAP_STEP
steps; the skin picks the pill's cap from it as it loads the window
(NextSearchQueryWidth), which Kodi does again when the string has changed."""
import xbmc
import xbmcgui

from resources.lib import reads

WINDOW_ID = 11107          # Custom_1107_Search.xml, as Kodi numbers custom windows
CLEAR = 9002
# The right-aligned grouplist, in order: the add-on pills, a spacer and the
# clock with its AM and PM. Each item takes its <left> plus its width, and
# RIGHT_GAP between shown items, as Kodi's grouplist with usecontrolcoords.
RIGHT_ITEMS = (4901, 4902, 4903, 4904, 4905, 4906)
RIGHT_GAP = 8
LINE_WIDTH = 1680          # the header line, between the 120 px margins
MARK_ROOM = 88             # the way home, ahead of the pill (NextBarPush in Includes_Next.xml)
PILLS_GAP = 32             # from Clear to the first add-on pill
CLOCK_SLACK = 24           # a clock a digit wider than the one measured
# Keep in step with NextSearchQueryWidth's ladder.
CAP_STEP, CAP_MIN, CAP_MAX = 20, 600, 1560
SKIN_CAP = "Next.SearchCap"
PROP_QUERY = "Next.Search.Query"


def room():
    """The widest the query pill may be, or None while the right side
    isn't laid out."""
    win = xbmcgui.Window(WINDOW_ID)
    right, shown = 0, 0
    for cid in RIGHT_ITEMS:
        if not xbmc.getCondVisibility(f"Control.IsVisible({cid})"):
            continue
        item = win.getControl(cid)
        width = item.getWidth()
        if width <= 1:     # an auto width not laid out yet reads as its minimum
            return None
        right += item.getX() + width
        shown += 1
    if not shown:
        return None
    right += RIGHT_GAP * (shown - 1)
    clear = win.getControl(CLEAR)
    return LINE_WIDTH - MARK_ROOM - right - PILLS_GAP - (clear.getX() + clear.getWidth()) - CLOCK_SLACK


class SearchFit:
    """Measures once per visit to Search with a query (with none the pills
    hide), and stores the cap when it differs: it takes effect as the window
    next loads."""

    def __init__(self):
        self.measured = False

    def tick(self, home):
        if not reads.cond(f"Window.IsActive({WINDOW_ID})"):
            self.measured = False
            return
        if self.measured or not reads.prop(home, PROP_QUERY):
            return
        space = room()
        if space is None:
            return
        self.measured = True
        cap = max(CAP_MIN, min(CAP_MAX, space // CAP_STEP * CAP_STEP))
        if xbmc.getInfoLabel(f"Skin.String({SKIN_CAP})") != str(cap):
            xbmc.executebuiltin(f"Skin.SetString({SKIN_CAP},{cap})")
