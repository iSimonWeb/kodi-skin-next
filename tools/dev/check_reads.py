#!/usr/bin/env python3
"""Checks the helper's batched reads (script.next.helper's reads) on the host,
without Kodi: what a tick asks comes from one batch, what it asks for the first
time is read by itself and joins the next, values that belong together are of
one moment, and everything goes straight to Kodi outside a tick, on another
thread, for a $VAR and when the batch fails. Run:
python3 -I tools/dev/check_reads.py
"""
import json
import sys
import threading
import types
from pathlib import Path

NOW = [0.0]
KODI = {"item": "a", "batches": [], "direct": [], "fails": False}


def answer(expression):
    return f"{expression}={KODI['item']}"


def straight(expression):
    KODI["direct"].append(expression)
    value = answer(expression)
    return value


def rpc(text):
    calls = json.loads(text)
    KODI["batches"].append([e for call in calls for e in next(iter(call["params"].values()))])
    if KODI["fails"]:
        return json.dumps({"error": {"code": -32700}, "id": None})
    return json.dumps([{"id": call["id"], "jsonrpc": "2.0", "result": {
        e: answer(e) for e in next(iter(call["params"].values()))}} for call in calls])


xbmc = sys.modules["xbmc"] = types.ModuleType("xbmc")
xbmc.LOGWARNING = 2
xbmc.log = lambda msg, level=0: None
xbmc.getInfoLabel = xbmc.getCondVisibility = straight
xbmc.executeJSONRPC = rpc
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "script.next.helper"))
from resources.lib import reads  # noqa: E402

reads.time = types.SimpleNamespace(monotonic=lambda: NOW[0])
failures = []


def expect(what, got, wanted):
    if got != wanted:
        failures.append(f"{what}: {got!r}, not {wanted!r}")


def tick(item, later=0.1):
    """The next tick, with the focus on item. What the batch asked, beside
    what it always asks."""
    NOW[0] += later
    KODI.update(item=item, batches=[], direct=[])
    reads.refresh()
    return sorted(e for e in KODI["batches"][0] if e != reads.SLIDE)


class Window:
    props = {}

    def getProperty(self, name):
        KODI["direct"].append(name)
        return self.props.get(name, "")


reads.label("early")
expect("outside a tick", (KODI["direct"], KODI["batches"]), (["early"], []))

expect("a first tick asks nothing", tick("a"), [])
expect("a miss", reads.label("L"), "L=a")
reads.cond("C")
expect("a miss is read by itself", KODI["direct"], ["L", "C"])
expect("and joins the batch", tick("b"), ["C", "L"])
KODI["item"] = "c"
expect("the batch answers", (reads.label("L"), reads.cond("C"), KODI["direct"]), ("L=b", "C=b", []))
expect("still looks again", (reads.still("C"), KODI["direct"]), ("C=c", ["C"]))

tick("a")
reads.label("$VAR[X]")
reads.label("$VAR[X]")
expect("a variable is read each time", KODI["direct"], ["$VAR[X]"] * 2)
expect("and never batched", tick("a"), ["C", "L"])

# "L" is in the batch and "M" isn't: both come from a second one.
KODI["item"] = "b"
expect("together", reads.labels(("L", "M")), ["L=b", "M=b"])
expect("in one more batch", (len(KODI["batches"]), KODI["direct"]), (2, []))
expect("remembered", tick("a"), ["C", "L", "M"])
reads.labels(("L", "M"))
expect("then from the tick's own", (len(KODI["batches"]), KODI["direct"]), (1, []))

expect("fetched", (reads.fetch(["F1", "F2"], ["F3"]), reads.label("F1"), reads.cond("F3")),
       (True, "F1=a", "F3=a"))
expect("for one tick", ("F1" in tick("a"), KODI["direct"]), (False, []))

for _ in range(40):
    reads.label("L")
    asked = tick("a")
expect("what isn't asked drops out", asked, ["L"])
reads.label("L")
expect("a slow tick empties nothing", tick("a", 60), ["L"])
reads.label("L")

win = Window()
expect("a property not set", (reads.prop(win, "P"), KODI["direct"]), ("", ["P"]))
expect("joins as a label", tick(""), ["L", "Window(Home).Property(P)"])
expect("one read", (reads.prop(win, "P"), KODI["direct"]), ("Window(Home).Property(P)=", []))

seen = []
other = threading.Thread(target=lambda: seen.append((reads.label("L"), KODI["direct"][:])))
other.start()
other.join()
expect("another thread", seen, [("L=", ["L"])])

KODI["fails"] = True
tick("d")
expect("a failed batch", (reads.label("L"), reads.fetch(["F"]), KODI["direct"]), ("L=d", False, ["L"]))
KODI["fails"] = False
expect("and the next", tick("e"), ["L", "Window(Home).Property(P)"])

reads.direct()
KODI.update(item="f", direct=[])
expect("after the tick", (reads.label("L"), reads.fetch(["F"]), KODI["direct"]), ("L=f", False, ["L"]))



CALM = {"now": True, "asked": ""}


def calm(expression):
    CALM["asked"] = expression
    return CALM["now"]


xbmc.getCondVisibility = calm


class Monitor:
    """Kodi's, on our clock; at the given time a key comes."""
    moves_at = None

    def waitForAbort(self, seconds):
        NOW[0] += seconds
        CALM["now"] = self.moves_at is None or NOW[0] < self.moves_at
        return False


def rested(moves_after=None, busy=lambda: False):
    start, monitor = NOW[0], Monitor()
    monitor.moves_at = None if moves_after is None else start + moves_after
    reads.rest(monitor, 0.1, busy)
    return round(NOW[0] - start, 1)


tick("g")
expect("something went on: a plain pause", rested(), 0.1)
for _ in range(40):
    tick("g")
expect("nothing does: a long one", rested() >= 1.0, True)
tick("g")
expect("a key comes", rested(moves_after=0.45), 0.5)
expect("no hero, no slide to ask", CALM["asked"], reads.IDLE)
answer_as_ever, answer = answer, lambda e: "4" if e == reads.SLIDE else answer_as_ever(e)
for _ in range(40):
    tick("h")
rested()
expect("the hero's slide", CALM["asked"], f"{reads.IDLE} + Integer.IsEqual({reads.SLIDE},4)")
answer = answer_as_ever
tick("moved")
expect("and the pace is back", rested(), 0.1)
for _ in range(40):
    tick("g")
expect("work to do", rested(busy=lambda: True), 0.1)

print("reads: FAIL\n  " + "\n  ".join(failures) if failures else "reads: ok")
sys.exit(bool(failures))
