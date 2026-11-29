#!/usr/bin/env python3
"""Snapshots the Kodi library over JSON-RPC for the prototype.

Writes prototype/data/library.json and caches the artwork it references in
prototype/data/art/, so reruns only fetch what is new. Connection settings
come from tools/dev/.env, and values already in the environment win. Run:
python3 tools/dev/snapshot.py
KODI_PORT=8081 python3 tools/dev/snapshot.py   # Kodi 21
"""
import base64
import hashlib
import http.client
import json
import os
import shlex
import sys
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
ENV_FILE = os.path.join(ROOT, "tools", "dev", ".env")
DATA_DIR = os.path.join(ROOT, "prototype", "data")
ART_DIR = os.path.join(DATA_DIR, "art")
LIBRARY = os.path.join(DATA_DIR, "library.json")

ROW_LIMIT = 30
WORKERS = 6
TIMEOUT_S = 30
HASH_CHARS = 16

_BASE_ART = ("poster", "fanart", "clearlogo", "landscape", "thumb", "thumbnail",
             "banner", "icon")
ART_KEYS = set(_BASE_ART) | {p + k for p in ("tvshow.", "season.") for k in _BASE_ART}

# What a hero, a card or the player OSD shows. Never `file`: paths stay out.
MOVIE = ["title", "year", "runtime", "rating", "plot", "tagline", "genre", "mpaa",
         "art", "resume", "playcount", "lastplayed", "dateadded", "streamdetails"]
EPISODE = ["title", "runtime", "rating", "plot", "art", "resume", "playcount",
           "lastplayed", "dateadded", "streamdetails", "showtitle", "season",
           "episode", "firstaired"]
TVSHOW = ["title", "year", "rating", "plot", "genre", "mpaa", "art", "playcount",
          "lastplayed", "dateadded", "episode", "watchedepisodes"]
ALBUM = ["title", "artist", "year", "genre", "rating", "art", "playcount",
         "lastplayed", "dateadded"]
CHANNEL = ["channel", "channeltype", "icon", "thumbnail", "lastplayed"]

IN_PROGRESS = {"field": "inprogress", "operator": "true", "value": ""}
BY_LASTPLAYED = {"method": "lastplayed", "order": "descending"}
BY_DATEADDED = {"method": "dateadded", "order": "descending"}
LIMITS = {"start": 0, "end": ROW_LIMIT}

MAGIC = [(b"\xff\xd8\xff", "jpg"), (b"\x89PNG\r\n\x1a\n", "png"),
         (b"GIF87a", "gif"), (b"GIF89a", "gif")]


class RpcError(Exception):
    pass


class NoRedirect(urllib.request.HTTPRedirectHandler):
    # Credentials only ever go to KODI_HOST.
    def redirect_request(self, *args, **kwargs):
        return None


OPENER = urllib.request.build_opener(NoRedirect)
NET_ERRORS = (OSError, http.client.HTTPException)


def load_env():
    env = {}
    try:
        with open(ENV_FILE) as f:
            lines = f.read().splitlines()
    except OSError:
        sys.exit(f"missing {ENV_FILE} (copy .env.example)")
    for line in lines:
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip().removeprefix("export ").strip()
        # Quoting and inline comments behave as they do under bash `source`.
        try:
            env[key] = " ".join(shlex.split(value, comments=True))
        except ValueError:
            sys.exit(f"cannot parse {key} in {ENV_FILE}")
    for key in ("KODI_USER", "KODI_PASS", "KODI_PORT", "KODI_HOST"):
        if key in os.environ:
            env[key] = os.environ[key]
    if not env.get("KODI_PASS"):
        sys.exit(f"KODI_PASS is empty in {ENV_FILE}")
    env["KODI_USER"] = env.get("KODI_USER") or "kodi"
    env["KODI_PORT"] = env.get("KODI_PORT") or "8080"
    # Under WSL's NAT networking, Windows is the default gateway.
    env["KODI_HOST"] = env.get("KODI_HOST") or default_gateway()
    return env


def default_gateway():
    with open("/proc/net/route") as f:
        for line in f.read().splitlines()[1:]:
            fields = line.split()
            if len(fields) > 2 and fields[1] == "00000000":
                # The gateway is a little-endian hex word.
                return ".".join(str(b) for b in bytes.fromhex(fields[2])[::-1])
    sys.exit("no default route: set KODI_HOST")


class Kodi:
    def __init__(self, env):
        self.base = f"http://{env['KODI_HOST']}:{env['KODI_PORT']}"
        token = base64.b64encode(f"{env['KODI_USER']}:{env['KODI_PASS']}".encode())
        self.headers = {"Authorization": "Basic " + token.decode()}

    def _open(self, url, body=None, headers=None):
        req = urllib.request.Request(url, data=body,
                                     headers={**self.headers, **(headers or {})})
        with OPENER.open(req, timeout=TIMEOUT_S) as resp:
            return resp.read()

    def rpc(self, method, params=None):
        body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method,
                           "params": params or {}}).encode()
        try:
            reply = json.loads(self._open(self.base + "/jsonrpc", body,
                                          {"Content-Type": "application/json"}))
        except (*NET_ERRORS, ValueError) as e:
            raise RpcError(f"{method}: request to {self.base} failed: {e}") from None
        if "result" not in reply:
            raise RpcError(f"{method}: {json.dumps(reply.get('error', reply))[:200]}")
        return reply["result"]

    def image(self, art_url):
        return self._open(f"{self.base}/image/{urllib.parse.quote(art_url, safe='')}")


def sniff(data):
    for magic, ext in MAGIC:
        if data.startswith(magic):
            return ext
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "webp"
    return None


def stem(art_url):
    return hashlib.sha1(art_url.encode()).hexdigest()[:HASH_CHARS]


def fetch_art(kodi, art_url):
    """Returns (relative path or None, status, failure reason)."""
    name = stem(art_url)
    for f in os.listdir(ART_DIR):
        if f.rsplit(".", 1)[0] == name:
            return f"art/{f}", "cached", None
    try:
        data = kodi.image(art_url)
    except urllib.error.HTTPError as e:
        return None, "failed", f"HTTP {e.code}"
    except NET_ERRORS as e:
        return None, "failed", type(e).__name__
    ext = sniff(data)
    if ext is None:
        return None, "failed", "unknown format"
    path = os.path.join(ART_DIR, f"{name}.{ext}")
    with open(path + ".part", "wb") as f:
        f.write(data)
    os.replace(path + ".part", path)
    return f"art/{name}.{ext}", "downloaded", None


def art_urls(rows):
    for items in rows.values():
        for item in items:
            for key, url in item.get("art", {}).items():
                if key in ART_KEYS and isinstance(url, str) and url:
                    yield key, url


def localise_art(rows, paths):
    for items in rows.values():
        for item in items:
            item["art"] = {k: paths.get(u) for k, u in item.get("art", {}).items()
                           if k in ART_KEYS and isinstance(u, str) and u}


def merge_by_lastplayed(movies, episodes):
    return sorted(movies + episodes, key=lambda i: i.get("lastplayed", ""),
                  reverse=True)[:ROW_LIMIT]


def strip_ids(items, id_key, kind=None):
    for item in items:
        if kind:
            item["type"] = kind
        item.pop(id_key, None)
        item.pop("label", None)
    return items


def collect(kodi):
    rows, errors = {}, []

    def call(row, method, params, key, id_key, kind=None):
        try:
            rows[row] = strip_ids(kodi.rpc(method, params).get(key, []), id_key, kind)
        except RpcError as e:
            errors.append(str(e))
            rows[row] = []

    def in_progress(method, props, key, id_key, kind):
        params = {"properties": props, "filter": IN_PROGRESS,
                  "sort": BY_LASTPLAYED, "limits": LIMITS}
        try:
            return strip_ids(kodi.rpc(method, params).get(key, []), id_key, kind)
        except RpcError as e:
            errors.append(str(e))
            return []

    movies = in_progress("VideoLibrary.GetMovies", MOVIE, "movies", "movieid", "movie")
    episodes = in_progress("VideoLibrary.GetEpisodes", EPISODE, "episodes", "episodeid", "episode")
    rows["continue_watching"] = merge_by_lastplayed(movies, episodes)
    # GetRecentlyAdded* caps itself at Kodi's own count, so sort the full lists.
    call("recent_movies", "VideoLibrary.GetMovies",
         {"properties": MOVIE, "sort": BY_DATEADDED, "limits": LIMITS},
         "movies", "movieid", "movie")
    call("recent_episodes", "VideoLibrary.GetEpisodes",
         {"properties": EPISODE, "sort": BY_DATEADDED, "limits": LIMITS},
         "episodes", "episodeid", "episode")
    call("tvshows", "VideoLibrary.GetTVShows",
         {"properties": TVSHOW, "sort": BY_DATEADDED, "limits": LIMITS},
         "tvshows", "tvshowid", "tvshow")
    call("recent_albums", "AudioLibrary.GetRecentlyAddedAlbums",
         {"properties": ALBUM, "limits": LIMITS}, "albums", "albumid")

    # PVR may be off, which is not a failure of the snapshot.
    try:
        channels = kodi.rpc("PVR.GetChannels", {
            "channelgroupid": "allradio", "properties": CHANNEL,
            "limits": LIMITS}).get("channels", [])
        for c in channels:
            c["art"] = {k: v for k, v in
                        ((k, c.pop(k, None)) for k in ("icon", "thumbnail")) if v}
        rows["radio"] = strip_ids(channels, "channelid")
    except RpcError as e:
        print(f"radio: skipped, PVR unavailable ({e})")
        rows["radio"] = []
    return rows, errors


def main():
    kodi = Kodi(load_env())
    os.makedirs(ART_DIR, exist_ok=True)
    try:
        props = kodi.rpc("Application.GetProperties", {"properties": ["version"]})
    except RpcError as e:
        sys.exit(str(e))
    rows, errors = collect(kodi)
    v = props.get("version", {})
    version = f"{v.get('major')}.{v.get('minor')}" if v else None

    keys = {}
    for key, url in art_urls(rows):
        keys.setdefault(url, key)
    urls = sorted(keys)
    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        results = list(pool.map(lambda u: fetch_art(kodi, u), urls))
    paths = {u: r[0] for u, r in zip(urls, results)}
    totals = {"downloaded": 0, "cached": 0, "failed": 0}
    for url, (_, status, reason) in zip(urls, results):
        totals[status] += 1
        if reason:
            print(f"art failed: {keys[url]}: {reason}")
    localise_art(rows, paths)

    out = {"meta": {"kodi_version": version,
                    "snapshot": datetime.now(timezone.utc).isoformat(timespec="seconds")},
           **rows}
    tmp = LIBRARY + ".tmp"
    with open(tmp, "w") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
    os.replace(tmp, LIBRARY)

    keep = {os.path.basename(p) for p in paths.values() if p}
    pruned = 0
    if errors:
        print("prune skipped: a row failed, so the art may still be wanted")
    else:
        for f in os.listdir(ART_DIR):
            path = os.path.join(ART_DIR, f)
            if f not in keep and os.path.isfile(path):
                os.remove(path)
                pruned += 1

    for name, items in rows.items():
        print(f"{name}: {len(items)}")
    print(f"art: {totals['downloaded']} downloaded, {totals['cached']} cached, "
          f"{totals['failed']} failed, {pruned} pruned")
    for e in errors:
        print(f"error: {e}", file=sys.stderr)
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
