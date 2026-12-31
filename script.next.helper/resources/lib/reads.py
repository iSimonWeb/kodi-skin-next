# SPDX-License-Identifier: GPL-2.0-only
"""Kodi's conditions and info labels, read together once a tick.

Each xbmc.getCondVisibility and getInfoLabel waits for the lock Kodi draws
under, so a loop that asks many holds up its frames on a slow box. JSON-RPC
answers a list of either on Kodi's main thread in one go. A loop calls refresh()
at the top of its tick, which asks everything that thread asked lately, and
direct() at its end; cond(), label() and prop() answer from that in between.
What wasn't asked lately is read by itself and joins the next batch, so an
answer can be newer than the rest: values that must belong together, as an
item's label and its art, go through labels() or fetch(), which keep a kind
to one moment (_batch).

Outside a tick, and on a thread that never calls refresh(), every read goes
straight to Kodi. skin_switch.ours() comes before refresh()
(docs/decisions.md, "The service reads Kodi once a tick")."""
import json
import threading
import time

import xbmc

KEEP_S = 2.5     # a question not asked for this long leaves the batch
QUIET_AFTER_S = 3.0   # the same answers for this long: nothing goes on
QUIET_S = 1.0         # and then the longest between two ticks
PULSE_S = 0.1         # with a look at whether it still is this often
COND, LABEL = "booleans", "labels"
# What tells first that something goes on again: a key, a tap or the mouse, and
# the slide Home's hero turns to by itself.
IDLE = "System.IdleTime(1)"
SLIDE = "Container(3001).CurrentItem"
METHODS = {COND: "XBMC.GetInfoBooleans", LABEL: "XBMC.GetInfoLabels"}


class _Thread(threading.local):
    def __init__(self):
        self.on = False      # inside a tick
        self.at = 0.0        # when it began
        self.asked = {}      # (kind, expression): the last tick that asked it
        self.known = {}      # (kind, expression): Kodi's answer
        self.failed = False  # the last batch did, and we said so
        self.last = {}       # the last batch's answers
        self.changed = 0.0   # when a batch last differed from the one before


_thread = _Thread()


def _batch(keys):
    """Kodi's answers to keys, or empty when it gives none. The labels are of one
    moment and the conditions of another, up to a frame later: so a dialog that
    blanks a label is known by the condition that asks for it."""
    asked = {LABEL: [], COND: []}
    for kind, expression in keys:
        asked[kind].append(expression)
    asked = {kind: expressions for kind, expressions in asked.items() if expressions}
    if not asked:
        return {}
    found = {}
    try:
        replies = json.loads(xbmc.executeJSONRPC(json.dumps(
            [{"jsonrpc": "2.0", "id": kind, "method": METHODS[kind], "params": {kind: expressions}}
             for kind, expressions in asked.items()])))
        for reply in replies:
            kind = reply["id"]
            found.update(((kind, expression), value) for expression, value in reply["result"].items())
        _thread.failed = False
    except Exception as e:
        if not _thread.failed:
            xbmc.log(f"script.next.helper: batched reads failed, reading one by one: {e!r}",
                     xbmc.LOGWARNING)
        _thread.failed = True
        return {}
    return found


def _straight(kind, expression):
    return (xbmc.getCondVisibility if kind == COND else xbmc.getInfoLabel)(expression)


def _batches(key):
    """A label with $VAR or $INFO resolves only when read by itself."""
    return not key[1].startswith("$")


def _get(kind, expression, straight=_straight):
    key = (kind, expression)
    if not _thread.on or not _batches(key):
        return straight(kind, expression)
    if key in _thread.known:
        if key in _thread.asked:     # not one that fetch() alone wanted
            _thread.asked[key] = _thread.at
        return _thread.known[key]
    _thread.asked[key] = _thread.at
    value = _thread.known[key] = straight(kind, expression)
    return value


def refresh():
    """Begins a tick: asks Kodi again what this thread asked lately. The
    seconds that took, mostly a wait for Kodi's next frames."""
    # Against the last tick, so a slow one doesn't empty the batch.
    _thread.asked = {key: at for key, at in _thread.asked.items() if _thread.at - at < KEEP_S}
    _thread.at = time.monotonic()
    _thread.asked[LABEL, SLIDE] = _thread.at
    _thread.known = _batch(_thread.asked)
    if not _thread.known or any(_thread.last.get(key) != value for key, value in _thread.known.items()):
        _thread.changed = _thread.at
    _thread.last = dict(_thread.known)
    _thread.on = True
    return time.monotonic() - _thread.at


def direct():
    """Ends a tick: until the next, this thread's reads go straight to Kodi."""
    _thread.on = False
    _thread.known = {}


def rest(monitor, wait, busy=lambda: False):
    """The pause between two ticks, wait long. While nothing goes on it lasts up
    to QUIET_S, unless a key or a new slide comes, or busy() says there is work.
    Whether Kodi is stopping."""
    if monitor.waitForAbort(wait):
        return True
    if _thread.at - _thread.changed < QUIET_AFTER_S:
        return False
    slide = _thread.last.get((LABEL, SLIDE), "")
    calm = IDLE + (f" + Integer.IsEqual({SLIDE},{slide})" if slide.isdigit() else "")
    until = _thread.at + QUIET_S
    while time.monotonic() < until and not busy():
        # Straight: one read holds nothing up while nothing moves, and a batch
        # would have Kodi go over the whole page to answer it.
        if not xbmc.getCondVisibility(calm):
            break
        if monitor.waitForAbort(PULSE_S):
            return True
    return False


def cond(expression):
    return _get(COND, expression)


def label(expression):
    return _get(LABEL, expression)


def prop(win, name):
    """A property of Home's window, win."""
    return _get(LABEL, f"Window(Home).Property({name})", lambda *_: win.getProperty(name))


def labels(expressions):
    """Several labels as they were at one moment, for a loop that asks them on
    each tick: when one isn't in the batch yet, all are asked again."""
    keys = [(LABEL, expression) for expression in expressions]
    if _thread.on and any(key not in _thread.known for key in keys):
        _thread.known.update(_batch(keys))
        _thread.asked.update(dict.fromkeys(keys, _thread.at))
    return [label(expression) for expression in expressions]


def fetch(labels=(), conds=()):
    """Asks many at once for this tick alone, before cond() and label() read
    them. Whether each kind's answers are of one moment."""
    if not _thread.on:
        return False
    keys = [(LABEL, expression) for expression in labels] + [(COND, expression) for expression in conds]
    found = _batch(keys)
    _thread.known.update(found)
    return all(key in found for key in keys)


def still(expression):
    """Whether a condition holds, and still does as we look: for what acts on
    it, as moving focus does, since the batch can be a moment old."""
    return cond(expression) and (not _thread.on or xbmc.getCondVisibility(expression))


def wiped(win, name):
    """Whether a property we set on Home's window, win, is gone, as after a skin
    reload. The batch may be older than our setting it."""
    return not prop(win, name) and not win.getProperty(name)
