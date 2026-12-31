# SPDX-License-Identifier: GPL-2.0-only
"""Keeps Home's and Search's page on a row that shows.

The page's place is the row a property of Home's window names, which the skin
sets as the keys, the wheel and swipes move it (NextHomeInRows in
Includes_Next.xml). A row can empty and hide while the page is on it, as
Continue watching does once its last item is played: the row after it closes
up into its place, so we name that one, else the last before it, else none."""
import time

from resources.lib import reads

PAGES = (("Window.IsActive(home)", "Next.Home.Row", tuple(range(2100, 2800, 100))),
         ("Window.IsActive(1107)", "Next.Search.Row", tuple(range(4100, 4800, 100))))
HIDDEN_S = 0.4      # a row may hide for a moment as the window opens


def _hidden(window, prop, rows):
    """The page's row doesn't show. Under a modal dialog the window's controls
    can't be read."""
    shows = " | ".join(f"[String.IsEqual(Window(Home).Property({prop}),{row})"
                       f" + Control.IsVisible({row + 10})]" for row in rows)
    return (f"{window} + !System.HasActiveModalDialog"
            f" + !String.IsEmpty(Window(Home).Property({prop})) + ![{shows}]")


HIDDEN = {prop: _hidden(window, prop, rows) for window, prop, rows in PAGES}


def stand_in(row, rows, shown):
    """The row that takes a hidden one's place, or None."""
    after = [r for r in rows if r > row and shown(r)]
    before = [r for r in rows if r < row and shown(r)]
    return after[0] if after else before[-1] if before else None


class PageRow:
    def __init__(self):
        self.since = {}

    def tick(self, home):
        for _, prop, rows in PAGES:
            if not reads.cond(HIDDEN[prop]):
                self.since.pop(prop, None)
                continue
            if time.monotonic() - self.since.setdefault(prop, time.monotonic()) < HIDDEN_S:
                continue
            if not reads.still(HIDDEN[prop]):   # the page has just moved
                continue
            name = home.getProperty(prop)
            row = stand_in(int(name), rows, lambda r: reads.cond(
                f"Control.IsVisible({r + 10})")) if name.isdigit() else None
            if row:
                home.setProperty(prop, str(row))
            else:
                home.clearProperty(prop)
