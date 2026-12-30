# SPDX-License-Identifier: GPL-2.0-only
"""Home's bar and the rail in Kodi: the order's include file in the skin's
folder, kept in step with the saved order (Follower), and the dialog the
skin settings open to change it (choose). bar.py renders the file."""
import os
import time

import xbmc
import xbmcgui
import xbmcvfs

from resources.lib import bar

SKIN_ID = "skin.next"
# The installed skin's copy, which Kodi reads includes from; never the repo.
XML_DIR = "special://skin/xml/"
FILE = XML_DIR + bar.FILE
# Set where the skin's folder can't be written; the settings row disables.
READ_ONLY = "Next.Bar.ReadOnly"
REPLACE_RETRY_S = 0.2
# A reload would leave the screensaver's dimming on screen, or interrupt a video.
BUSY = "System.ScreenSaverActive | Player.HasVideo"

DIALOG_XML = "script-next-bar.xml"
LIST = 100
# For the pointer and touch: everything beside the panel, and the buttons over
# the rows' handles, the first of them.
OUTSIDE = 90
HANDLES = 201
SETTINGS_ROW = 112
ON_ROW = f"Window.IsActive(skinsettings) + Control.HasFocus({SETTINGS_ROW})"
# ReloadSkin opens the settings window again on its default control: focus
# leaving our row says the reload has run, and we put it back.
RELOAD_WAIT_S = 10.0
RELOAD_POLL_MS = 100
CLOSE_POLLS = 10
# The settings row's value, which the skin reads: how many entries are
# selected, in our strings.po's words ("6 selected").
SUMMARY = "Next.Bar.Summary"
SUMMARY_STRING = 31953
# Our strings.po: the dialog's count ("4 of 6 selected").
COUNT_STRING = 31957

ACTION_LEFT = 1
ACTION_RIGHT = 2
ACTION_UP = 3
ACTION_DOWN = 4
ACTION_PREVIOUS_MENU = 10
ACTION_NAV_BACK = 92
ACTION_MOUSE_MOVE = 107


def log(msg, level=xbmc.LOGDEBUG):
    xbmc.log(f"script.next.helper: {msg}", level)


def saved():
    return bar.parse(xbmc.getInfoLabel(f"Skin.String({bar.SETTING})"))


def _installed_marker():
    path = xbmcvfs.translatePath(FILE)
    try:
        with open(path, encoding="utf-8") as f:
            return bar.marker(f.read(512))
    except OSError:
        return None


def _write(order):
    """Renders order into the skin's folder in one step (tmp, then
    os.replace, tried once more as a reader can hold the file); whether it
    landed."""
    path = xbmcvfs.translatePath(FILE)
    tmp = path + ".tmp"
    try:
        with open(tmp, "w", encoding="utf-8", newline="\n") as f:
            f.write(bar.render(order))
        try:
            os.replace(tmp, path)
        except OSError:
            time.sleep(REPLACE_RETRY_S)
            os.replace(tmp, path)
        return True
    except OSError as e:
        log(f"bar include write failed: {e}", xbmc.LOGWARNING)
        try:
            os.remove(tmp)
        except OSError:
            pass
        return False


def _builtin_text(text):
    """A builtin's quoted parameter: Kodi splits parameters on commas
    outside quotes, and a quote inside would end it."""
    return '"' + text.replace('"', "'") + '"'


def _writable():
    """Whether the skin's xml folder takes a file: os.access misreports
    folders on Windows, so we write one and remove it."""
    probe = os.path.join(xbmcvfs.translatePath(XML_DIR), bar.FILE + ".probe")
    try:
        with open(probe, "w", encoding="utf-8") as f:
            f.write("")
        os.remove(probe)
        return True
    except OSError:
        return False


def _set_read_only(read_only):
    if read_only != xbmc.getCondVisibility(f"Skin.HasSetting({READ_ONLY})"):
        xbmc.executebuiltin(f"Skin.{'SetBool' if read_only else 'Reset'}({READ_ONLY})")


def _set_summary(order, changed_only=False):
    """The row's value, localised here as the skin can't put a number into
    a string; refreshed at every start, so it follows the language."""
    text = xbmc.getLocalizedString(SUMMARY_STRING).replace("%s", str(sum(t for _, t in order)), 1)
    if changed_only and xbmc.getInfoLabel(f"Skin.String({SUMMARY})") == text:
        return
    xbmc.executebuiltin(f"Skin.SetString({SUMMARY},{_builtin_text(text)})")


def _file_state():
    """Changes whenever the installed file is replaced; None while missing."""
    try:
        st = os.stat(xbmcvfs.translatePath(FILE))
    except OSError:
        return None
    return st.st_mtime_ns, st.st_size, st.st_ino


class Follower:
    """Keeps the installed file on the saved order: looks at the service's
    start, and again whenever the file changes, as a skin update brings the
    default back while we keep running."""

    def __init__(self):
        self.seen = ()   # no file's state, so the first tick looks

    def tick(self):
        state = _file_state()
        if state == self.seen:
            return
        # Kodi takes a skin out of its add-ons while it installs the update,
        # and a reload then fails and falls back to its default skin.
        if (not xbmc.getCondVisibility(f"System.AddonIsEnabled({SKIN_ID})")
                or xbmc.getCondVisibility(BUSY)):
            return
        self.seen = state
        sync()
        self.seen = _file_state()   # our own write isn't a change to look at


def sync():
    """When the installed file holds another order than the saved one, or is
    missing, write it and reload the skin."""
    order = saved()
    _set_summary(order, changed_only=True)
    if _installed_marker() == bar.serialise(order):
        _set_read_only(not _writable())
        return
    ok = _write(order)
    _set_read_only(not ok)
    if ok:
        log("bar include rewritten for the saved order, reloading the skin")
        xbmc.executebuiltin("ReloadSkin()")


def _refocus():
    """Puts focus back on the settings row as the dialog closes: a tap beside
    the panel took it off. Whether it landed."""
    for _ in range(CLOSE_POLLS):
        if xbmc.getCondVisibility(ON_ROW):
            return True
        # The dialog may still be closing, and then this finds no such row.
        xbmc.executebuiltin(f"SetFocus({SETTINGS_ROW})")
        xbmc.sleep(RELOAD_POLL_MS)
    return False


def _apply(order, on_row):
    """Saves and renders order, reloads the skin, and, if focus was on the
    settings row, puts it back there once the settings window is back."""
    # Waits for the string to be saved: the service compares it with the file
    # as soon as that changes.
    xbmc.executebuiltin(f"Skin.SetString({bar.SETTING},{_builtin_text(bar.serialise(order))})", True)
    _set_summary(order)
    # A failed write leaves the saved order ahead of the file: the service's
    # next start renders it again.
    if not _write(order):
        _set_read_only(True)
        return
    xbmc.executebuiltin("ReloadSkin()")
    if not on_row:
        return
    monitor = xbmc.Monitor()
    deadline = time.monotonic() + RELOAD_WAIT_S
    reloaded = False
    while time.monotonic() < deadline and not monitor.abortRequested():
        if not reloaded:
            reloaded = not xbmc.getCondVisibility(ON_ROW)
        elif xbmc.getCondVisibility(ON_ROW):
            return
        elif xbmc.getCondVisibility("Window.IsActive(skinsettings)"):
            xbmc.executebuiltin(f"SetFocus({SETTINGS_ROW})")
        xbmc.sleep(RELOAD_POLL_MS)
    log("settings row not focused after the reload", xbmc.LOGWARNING)


class BarDialog(xbmcgui.WindowXMLDialog):
    """The order as a list. With a remote, Select ticks, Right picks up, Up and
    Down carry, Select (or Right, or Left) puts down, Back puts the entry back
    where it was, and Back again closes. With a finger or the pointer, a tap
    ticks, one on a handle picks up, the next goes where the entry should, and
    one beside the panel is Back."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args)
        self.order = kwargs["order"]
        self.carry = None    # the carried entry's index while one is
        self.before = None   # the order and index when it was picked up
        self.list = None
        self.touched = 0     # bumped to make Kodi redraw the picked-up row

    def onInit(self):
        if self.list is not None:
            return
        self.list = self.getControl(LIST)
        items = []
        for key, _ in self.order:
            e = bar.BY_KEY[key]
            item = xbmcgui.ListItem(_text(e.label))
            item.setProperty("glyph", _text(e.glyph))
            items.append(item)
        self.list.addItems(items)
        self._paint(0, len(self.order) - 1)
        self.setFocusId(LIST)

    def _paint(self, first, last):
        """Writes entries first..last into their rows, and every row's state,
        which the count changes."""
        ticked = sum(t for _, t in self.order)
        full = ticked >= bar.MAX_TICKED
        for i, (key, t) in enumerate(self.order):
            item = self.list.getListItem(i)
            if first <= i <= last:
                e = bar.BY_KEY[key]
                item.setLabel(_text(e.label))
                item.setProperty("glyph", _text(e.glyph))
            if t:
                state = "locked" if bar.locked(self.order, key) else "on"
            else:
                state = "capped" if full else "off"
            item.setProperty("state", state)
        self.setProperty("Next.Bar.Count", xbmc.getLocalizedString(COUNT_STRING)
                         .replace("%s", str(ticked), 1).replace("%s", str(bar.MAX_TICKED), 1))

    def onAction(self, action):
        a = action.getId()
        if a in (ACTION_PREVIOUS_MENU, ACTION_NAV_BACK):
            self._back()
        elif self.carry is not None:
            if a in (ACTION_UP, ACTION_DOWN) or (a == ACTION_MOUSE_MOVE and self._on_list()):
                self._follow(self.list.getSelectedPosition())
            elif a in (ACTION_LEFT, ACTION_RIGHT):
                self._drop()
        elif a == ACTION_RIGHT:
            self._pick(self.list.getSelectedPosition())

    def onFocus(self, control):
        """The pointer on a handle lights its row, or carries the entry there."""
        at = control - HANDLES
        if 0 <= at < len(self.order):
            self.list.selectItem(at)
            if self.carry is not None:
                self._follow(at)

    def onClick(self, control):
        """Select, a click or a tap: Kodi reports all three here."""
        if control == OUTSIDE:
            self._back()
        elif control == LIST:
            at = self.list.getSelectedPosition()
            if self.carry is None:
                self._toggle(at)
            else:
                self._follow(at)
                self._drop()
        elif 0 <= control - HANDLES < len(self.order):
            at = control - HANDLES
            self.list.selectItem(at)
            if self.carry is None:
                self._pick(at)
            else:
                self._follow(at)
                self._drop()
            self.setFocusId(LIST)

    def _on_list(self):
        try:
            return self.getFocusId() == LIST
        except RuntimeError:   # nothing has focus, as when a finger lands
            return False

    def _back(self):
        if self.carry is None:
            self.close()
        else:
            self._undo()

    def _toggle(self, i):
        key, t = self.order[i]
        if t and bar.locked(self.order, key):
            return
        if not t and sum(t for _, t in self.order) >= bar.MAX_TICKED:
            return
        self.order[i] = (key, not t)
        self._paint(i, i)

    def _pick(self, i):
        self.carry = i
        self.before = (list(self.order), self.carry)
        e = bar.BY_KEY[self.order[self.carry][0]]
        self.setProperty("Next.Bar.CarryLabel", _text(e.label))
        self.setProperty("Next.Bar.CarryGlyph", _text(e.glyph))
        self.setProperty("Next.Bar.Carry", "1")
        # Kodi reads a row's labels only when its item changes, so the first
        # pick-up would draw the carry labels unset: touching the item redraws it.
        self.touched += 1
        self.list.getListItem(i).setProperty("touched", str(self.touched))
        self._ends()

    def _ends(self):
        """Whether the carried entry can go up or down, for its carets."""
        self.setProperty("Next.Bar.CarryUp", "1" if self.carry > 0 else "")
        self.setProperty("Next.Bar.CarryDown", "1" if self.carry < len(self.order) - 1 else "")

    def _follow(self, to):
        """Kodi has moved the cursor before we run: the carried entry
        follows it, and the entries it passes shift back one."""
        if to == self.carry or to < 0:
            return
        self.order.insert(to, self.order.pop(self.carry))
        self._paint(min(to, self.carry), max(to, self.carry))
        self.carry = to
        self._ends()

    def _drop(self):
        self.carry = self.before = None
        self.clearProperty("Next.Bar.Carry")

    def _undo(self):
        self.order, at = self.before
        self._paint(0, len(self.order) - 1)
        self.list.selectItem(at)
        self._drop()


def _text(label):
    """An entry's label or glyph as the list shows it: $LOCALIZE[n] and
    &#xHEX; resolved."""
    if label.startswith("$LOCALIZE["):
        return xbmc.getLocalizedString(int(label[10:-1]))
    if label.startswith("&#x"):
        return chr(int(label[3:-1], 16))
    return label


def choose():
    """The skin settings' row: the dialog, then the new order if it changed.
    Kodi finds the dialog's XML in the active skin, which is ours."""
    import xbmcaddon
    order = saved()
    path = xbmcaddon.Addon("script.next.helper").getAddonInfo("path")
    dialog = BarDialog(DIALOG_XML, path, "Default", "1080i", order=list(order))
    dialog.doModal()
    new = dialog.order if dialog.carry is None else dialog.before[0]
    del dialog
    on_row = _refocus()
    if new != order:
        _apply(new, on_row)
