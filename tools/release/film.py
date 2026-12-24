#!/usr/bin/env python3
"""Films the skin for the install page's TV: plays STORY in Kodi, records its
window, and writes film-dark and film-light (.webm and .mp4) with their first
frames, hero-dark.jpg and hero-light.jpg, next to this file.
Kodi 21 must be running on our test library, and FFmpeg installed on Windows
(winget install Gyan.FFmpeg) and here, with SVT-AV1 and x264. Leave the PC alone while it films: Kodi comes to
the main display in a window, and goes back when done.
Run: python3 tools/release/film.py [dark] [light] [--encode]
--encode only cuts and encodes the last recording again.
"""
import base64
import json
import os
import subprocess
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEV = HERE.parent / "dev"

# The story, on the film's clock. It opens on Home's slide OPENING, which
# turns to the next one, and with it the room's colour, at TURN.
OPENING = "Dark Waters"
TURN = 2.0
STORY = [
    (4.2, "Down"),     # to the rows
    (5.1, "Down"),     # the films
    (6.0, "Right"),
    (6.5, "Right"),
    (7.6, "menu"),     # the card's context menu
    (8.5, "Information"),
    (9.8, "Select"),   # the film's page
    (12.5, "Back"),
    (13.3, "Back"),    # Home's hero again
    (14.5, "Up"),      # the bar, on Movies
    (15.4, "Select"),  # the film library
    (17.1, "Right"),
    (19.1, "weather"),
]
MENU_STEP = 0.28       # between the menu's entries, on the way to Information
END = 22.1
CITY = "San Francisco"  # what the weather page must show
# The end fades into the start as one hero slide does into the next.
FADE = 0.9

SLIDE_TIME = 9.0       # the hero's autoscroll, Home.xml's list 3001
PLAY, BAR = 3101, 9100  # Home.xml's ids
LIBRARY = "videodb://movies/titles/"
SLIDE = "Container(3001).ListItem.Label"
WIDTH, HEIGHT, FPS = 1920, 1080, 60
LONGEST = 60           # stops the recorder should Kodi fail halfway
# The page's roll() names the .webm's codec, level and depth: change them together.
ENCODERS = {
    ".webm": ["-c:v", "libsvtav1", "-preset", "4", "-crf", "46", "-pix_fmt", "yuv420p10le", "-g", "300"],
    # For browsers without AV1. The dark-biased aq-mode keeps blocks out of the backdrops.
    ".mp4": ["-c:v", "libx264", "-preset", "slow", "-crf", "27", "-x264-params", "aq-mode=3", "-level", "4.2",
             "-s", "1600x900", "-pix_fmt", "yuv420p", "-movflags", "+faststart"],
}
BT709 = ["-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv"]


def run(*command, **options):
    return subprocess.run([str(c) for c in command], check=True, text=True, **options)


def powershell(*arguments):
    done = run("powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", *arguments, capture_output=True)
    return done.stdout.strip()


def move_window(left, top, width, height):
    """Moves Kodi's window; returns where it was, for moving it back."""
    script = run("wslpath", "-w", DEV / "window.ps1", capture_output=True).stdout.strip()
    done = subprocess.run(
        ["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", script, "-left", str(left),
         "-top", str(top), "-width", str(width), "-height", str(height)], capture_output=True, text=True)
    if done.returncode:
        print(f"Kodi's window didn't settle at {left},{top} {width}x{height}", file=sys.stderr)
    return [int(n) for n in done.stdout.split()]


class Kodi:
    def __init__(self):
        env = dict(line.split("=", 1) for line in (DEV / ".env").read_text().splitlines()
                   if "=" in line and not line.startswith("#"))
        env = {name: value.strip().strip("'\"") for name, value in env.items()} | os.environ
        host = env.get("KODI_HOST") or run("ip", "route", "show", "default", capture_output=True).stdout.split()[2]
        login = f"{env.get('KODI_USER', 'kodi')}:{env['KODI_PASS']}".encode()
        self.url = f"http://{host}:{os.environ['KODI_PORT']}/jsonrpc"
        self.headers = {"Content-Type": "application/json",
                        "Authorization": "Basic " + base64.b64encode(login).decode()}

    def rpc(self, method, **params):
        body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode()
        with urllib.request.urlopen(urllib.request.Request(self.url, body, self.headers), timeout=5) as reply:
            return json.load(reply)["result"]

    def label(self, name):
        return self.rpc("XBMC.GetInfoLabels", labels=[name])[name]

    def true(self, condition):
        return self.rpc("XBMC.GetInfoBooleans", booleans=[condition])[condition]

    def wait(self, check, seconds, what):
        limit = time.monotonic() + seconds
        while time.monotonic() < limit:
            try:
                if check():
                    return time.monotonic()
            except OSError:
                pass   # the skin is reloading
            time.sleep(0.02)
        sys.exit(f"Kodi: no {what} after {seconds} s")

    def focus_hero(self):
        """Puts focus on the hero's Play, as Kodi starts: a reload keeps the
        focus of the last take."""
        for _ in range(5):
            time.sleep(0.6)
            if self.true(f"Control.HasFocus({PLAY})"):
                return
            self.rpc("Input.Down" if self.true(f"ControlGroup({BAR}).HasFocus") else "Input.Back")
        sys.exit("Home's focus won't go to Play")

    def fresh_library(self):
        """Kodi opens the library where it was left: on its first film."""
        self.rpc("GUI.ActivateWindow", window="videos", parameters=[LIBRARY, "return"])
        self.wait(lambda: self.true("Window.IsActive(videos)") and self.true("Integer.IsGreater(Container.NumItems,1)")
                  and not self.true("Container.IsUpdating"), 20, "film library")
        time.sleep(1)
        self.rpc("Input.ExecuteAction", action="firstpage")
        time.sleep(0.5)
        if self.true("ListItem.IsParentFolder"):
            self.rpc("Input.Right")
            time.sleep(0.5)

    def fresh_home(self, mode):
        """Home as a new start shows it, each row on its first card; returns
        when the opening slide came up."""
        self.fresh_library()
        run(DEV / "k.sh", "mode", mode, stdout=subprocess.DEVNULL)
        run(DEV / "k.sh", "reload", stdout=subprocess.DEVNULL)
        self.rpc("GUI.ActivateWindow", window="home")
        self.wait(lambda: self.true("Window.IsActive(home)") and self.label(SLIDE), 20, "Home")
        self.focus_hero()
        self.wait(lambda: self.label(SLIDE) != OPENING, 15, "slide before the opening one")
        return self.wait(lambda: self.label(SLIDE) == OPENING, 60, f"hero slide {OPENING}")

    def play(self, start):
        for at, step in STORY:
            time.sleep(max(0, start + at - time.monotonic()))
            if step == "menu":
                self.rpc("Input.ButtonEvent", button="c", keymap="KB")
            elif step == "Information":
                # A film with a resume point has one entry more before it.
                for _ in range(6):
                    if self.label("System.CurrentControl") == step:
                        break
                    self.rpc("Input.Down")
                    time.sleep(MENU_STEP)
                else:
                    sys.exit(f"the context menu has no {step} near its top")
            elif step == "weather":
                self.rpc("GUI.ActivateWindow", window="weather")
            else:
                self.rpc(f"Input.{step}")
        time.sleep(max(0, start + END + FADE - time.monotonic()))
        # Where the picture always moves: the recorder gets no frames from a
        # still page, so it would neither stop there nor time its end right.
        self.rpc("GUI.ActivateWindow", window="home")


def film(kodi, ffmpeg, raw, mode):
    # Once unseen, so that every picture and its colours are at hand.
    kodi.play(kodi.fresh_home(mode) + SLIDE_TIME - TURN)
    opened = kodi.fresh_home(mode)
    # Uncapped: a cap at the film's own rate drops frames that come a hair early.
    grab = (f"gfxcapture=window_exe=(?i)^kodi\\.exe$:capture_cursor=0:max_framerate=240,hwdownload,"
            f"format=bgra,fps={FPS},scale=out_color_matrix=bt709:out_range=tv,format=yuv444p")
    # Gone until this take is whole, or --encode would cut it by the last one's.
    raw.with_suffix(".start").unlink(missing_ok=True)
    recorder = subprocess.Popen(
        [ffmpeg, "-hide_banner", "-loglevel", "error", "-y", "-filter_complex", grab, "-t", str(LONGEST),
         "-c:v", "libx264",
         "-preset", "ultrafast", "-qp", "8", *BT709, run("wslpath", "-w", raw.parent, capture_output=True).stdout.strip()
         + "\\" + raw.name], stdin=subprocess.PIPE, text=True)
    start = opened + SLIDE_TIME - TURN
    try:
        kodi.play(start)
        time.sleep(1)
    finally:
        stopped = time.monotonic()
        try:
            recorder.communicate("q", timeout=30)
        except subprocess.TimeoutExpired:
            recorder.kill()
            raise
    if recorder.returncode:
        sys.exit("the recording failed")
    length = float(run("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", raw,
                       capture_output=True).stdout)
    # Where the story starts in the recording, whose own start we can't see.
    raw.with_suffix(".start").write_text(f"{length - (stopped - start):.3f}")


def encode(raw, mode):
    start = float(raw.with_suffix(".start").read_text())
    # The film runs from FADE to END and fades back into its own first FADE.
    loop = (f"[0]trim={start + FADE}:{start + END + FADE},setpts=PTS-STARTPTS[film];"
            f"[0]trim={start}:{start + FADE},setpts=PTS-STARTPTS[head];"
            f"[film][head]xfade=duration={FADE}:offset={END - FADE},format=yuv444p")
    jobs = [subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-i", raw, "-filter_complex", loop, "-an",
                              *options, *BT709, HERE / f"film-{mode}{suffix}"], stdin=subprocess.DEVNULL)
            for suffix, options in ENCODERS.items()]
    if any([job.wait() for job in jobs]):
        sys.exit("encoding failed")
    run("ffmpeg", "-v", "error", "-y", "-ss", start + FADE, "-i", raw, "-frames:v", 1,
        "-vf", "scale=in_color_matrix=bt709:in_range=tv:out_color_matrix=bt601:out_range=pc,format=yuvj444p",
        "-q:v", 3, HERE / f"hero-{mode}.jpg", stdin=subprocess.DEVNULL)


def main():
    modes = [a for a in sys.argv[1:] if a in ("dark", "light")] or ["dark", "light"]
    temp = Path(run("wslpath", powershell("-Command", "$env:TEMP"), capture_output=True).stdout.strip()) / "next-film"
    temp.mkdir(exist_ok=True)
    raws = {mode: temp / f"{mode}.mkv" for mode in modes}
    if "--encode" not in sys.argv:
        os.environ.setdefault("KODI_HOME", "/mnt/c/Kodi21/portable_data")
        os.environ.setdefault("KODI_PORT", "8081")
        # winget's link can't be run from here, only what it points at.
        target = powershell("-Command", "(Get-Item $env:LOCALAPPDATA\\Microsoft\\WinGet\\Links\\ffmpeg.exe).Target")
        ffmpeg = run("wslpath", target, capture_output=True).stdout.strip()
        kodi = Kodi()
        before = kodi.label("Skin.String(Next.Mode)") or "dark"
        if not kodi.label("Weather.Location").startswith(CITY):
            # Not from here: the add-on keeps an hour of the last city until then.
            sys.exit(f"turn Kodi's weather to {CITY} and restart Kodi first")
        windowed = "Windowed" in kodi.label("System.ScreenResolution")
        if not windowed:
            kodi.rpc("Input.ExecuteAction", action="togglefullscreen")
            time.sleep(1.5)
        place = None
        try:
            place = move_window(40, 40, WIDTH, HEIGHT)
            if f"{WIDTH}x{HEIGHT}" not in kodi.label("System.ScreenResolution"):
                sys.exit(f"Kodi's window isn't {WIDTH}x{HEIGHT}")
            for mode, raw in raws.items():
                print(f"filming {mode}", flush=True)
                film(kodi, ffmpeg, raw, mode)
        finally:
            # Each on its own: one that fails leaves the others to run.
            for restore in (lambda: place and move_window(*place),
                            lambda: windowed or kodi.rpc("Input.ExecuteAction", action="togglefullscreen"),
                            lambda: run(DEV / "k.sh", "mode", before, stdout=subprocess.DEVNULL),
                            lambda: kodi.rpc("GUI.ActivateWindow", window="home")):
                try:
                    restore()
                except (Exception, SystemExit) as error:
                    print(f"not put back: {error}", file=sys.stderr)
    print("encoding", flush=True)
    with ThreadPoolExecutor() as pool:
        list(pool.map(encode, raws.values(), raws))


if __name__ == "__main__":
    main()
