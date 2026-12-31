#!/usr/bin/env python3
"""JSON-RPC to the Kodi on an Android TV, through adb (adb -s HOST:PORT forward
tcp:19090 tcp:9090; RPC_PORT for another port here).
tv_rpc.py METHOD [PARAMS] | lbl LABEL... | bool COND... | run ACTION [ARG] (our helper's)"""
import json
import os
import socket
import sys

PORT = int(os.environ.get("RPC_PORT", "19090"))


def call(method, params=None):
    s = socket.create_connection(("127.0.0.1", PORT), 5); s.settimeout(8)
    s.sendall(json.dumps({"jsonrpc": "2.0", "id": 7, "method": method, "params": params or {}}).encode())
    dec, buf = json.JSONDecoder(), ""
    while True:
        d = s.recv(65536)
        if not d: raise SystemExit("closed")
        buf += d.decode("utf-8", "replace")
        while buf:
            try: o, n = dec.raw_decode(buf)
            except ValueError: break
            buf = buf[n:].lstrip()
            if o.get("id") == 7: return o.get("result", o.get("error"))


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "lbl": r = call("XBMC.GetInfoLabels", {"labels": a[1:]})
    elif a[0] == "bool": r = call("XBMC.GetInfoBooleans", {"booleans": a[1:]})
    elif a[0] == "run": r = call("JSONRPC.NotifyAll", {"sender": "script.next.helper", "message": "run", "data": a[1:]})
    else: r = call(a[0], json.loads(a[1]) if len(a) > 1 else None)
    print("\n".join(f"{k}={v}" for k, v in r.items()) if isinstance(r, dict) else r)
