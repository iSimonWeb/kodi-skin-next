# Development

How this repository is laid out, how we work on the skin, and how we release
it. The plan and design rules are in [PLAN.md](PLAN.md), what is open in
[backlog.md](backlog.md), and what we settled in [decisions.md](decisions.md).

## Layout

- `skin.next/`: the Kodi add-on
- `brand/`: Next's logo, fanart and update screen masters (`next-logo.png`,
  `next-fanart.png`, `update-screen.png`), Kodi logo masters (`src/`) and
  generated SVG variants
- `script.next.helper/`: our helper add-on (colour service, the mixed
  recently-added feed and Home's hero feed cut from it, Auto's light and dark
  by sunrise and sunset, the hero's Details action, which opens Kodi's info
  dialog for a slide, and dev actions such as the skin reload). Auto's location is set on the skin
  settings' Location row: a city searched by name through Open-Meteo's
  geocoding API, or the weather add-on's location when the helper can read
  its coordinates. Home's Live TV and Radio rows show PVR's channels plus
  those of the add-ons picked on the skin settings' Live TV sources and Radio
  sources rows, which the helper's service lists in the background
- `repository.next/`: the Kodi repository add-on that keeps both up to date
- `tools/release/`: builds and publishes that repository, see Releasing
- `prototype/`: the Kodi-honest web prototype (Vite, vanilla JS and CSS)
- `tools/dev/`: the dev loop, see below
- `tools/brand/build_logos.py`: rebuilds the logo variants and the skin's PNG
  textures (`python3 -I tools/brand/build_logos.py`, needs ImageMagick)
- `tools/brand/build_icon.py`: rebuilds the add-on icon from the logo master
  (needs ImageMagick)
- `tools/brand/build_swatches.py`: writes the skin settings' accent swatches
  from the helper's `accent.py` into `skin.next/xml/Includes_NextSwatches.xml`;
  rerun it after changing the presets (`--check` fails when it is stale)
- `docs/`: this page, the plan, the backlog, decisions and research notes
- `.assets/`: reference images, not in git

## Dev loop

Works against the Microsoft Store build of Kodi from WSL.

1. In Kodi, Settings → Services → Control: allow remote control via HTTP
   (set a password) and from applications on other systems. WSL counts as
   another system. Kodi then listens on every interface, over plain HTTP:
   use a password you use nowhere else, and allow Kodi through the Windows
   firewall on private networks only.
2. Copy `tools/dev/.env.example` to `tools/dev/.env` and set `KODI_PASS`.
3. `tools/dev/sync.sh`, restart Kodi, and enable Next under Add-ons → My
   add-ons → Look and feel → Skin.

Then `tools/dev/reload.sh` after each edit (it syncs first; `--full` also
removes deleted files) and `tools/dev/tail-log.sh` in a second terminal.
`KODI_HOME` overrides the Kodi profile folder the scripts find.

`tools/dev/ratio.sh 4:3` shows the skin at one of the screen shapes
`addon.xml` declares, in a window on the second display, and `ratio.sh full`
goes back to full screen. Every canvas is at least 1920 wide: the narrow
shapes are taller, not narrower.

`tools/dev/grab.sh OUT [WIDTH]` captures Kodi's window, full screen or not, as
Windows shows it. Kodi's own screenshots are unreliable
here: Kodi 22's come out dim, and Kodi 21's can miss a window change.

`tools/dev/k.sh` wraps the checks you repeat while looking at the skin:
`nav right 3 select` sends remote input and prints the window and focused
control, `lbl` and `bool` read info labels and booleans, `shot` grabs the
screen into the gitignored `.scratch/shots/`, and `sheet OUT "home:" "menu:
down 2"` walks through states and montages one captioned shot of each. `k.sh
help` lists the rest.

`tools/dev/mouse.sh` gives Kodi mouse input without touching the real
cursor, by posting messages to its window: `mouse.sh move 700 400 wheel 2
rclick 700 800`, in the skin's 1920-wide pixels, `glide 25` for a
trackpad's flick, and `sweep 700 400` to cross what lies between as a hand
does, which `move` jumps over. Wait for the page to settle between a wheel and a click.
With `-` it reads steps from stdin.

`python3 tools/dev/snapshot.py` saves the library as JSON, with its artwork,
into the gitignored `prototype/data/`; reruns only fetch new artwork. Against
Kodi 21 use `KODI_PORT=8081 python3 tools/dev/snapshot.py`.

The web prototype reads that snapshot: `npm install` and `npm run dev` in
`prototype/` (Node from nvm), then open http://127.0.0.1:5199/tokens.html,
or http://127.0.0.1:5199/home.html for the Home screen, where D flips dark and light.
Play or Resume on the hero opens http://127.0.0.1:5199/player.html, the video
player over a fanart still: Enter opens the OSD, Space pauses, Left and Right
step-seek, Up and Down skip chapters, and Backspace closes the OSD, then
returns home.
The gear on Home's top bar opens http://127.0.0.1:5199/settings.html, the skin
settings: mode (Dark, Light or Auto by sunrise and sunset), the accent, with
a keyboard dialog for a custom hex code, reduce motion and lite mode. Every
page shares these settings, and Backspace returns home. `npm test` in
`prototype/` runs the unit tests (Node's built-in runner, no dependencies;
the accent test also runs `python3` on the helper's copy of the contrast rule).
The server listens on every interface, so a Windows browser reaches it from
WSL too. It serves the fonts and textures straight from `skin.next/`, and takes only
the keyboard: arrows, Enter, Backspace for Back, `i` for Info, `c` for the menu.

`tools/dev/clone-db.sh` copies the live Kodi 21 databases on the NAS into
`Kodi21Test*` copies for the Kodi 21 test install (`--replace` rebuilds them).
It needs the `KODI_DB_*` values in `.env` and `mariadb-client`. Run it while
the other Kodi devices are idle.

## Kodi 21 test install

A portable Kodi 21.3 lives in `C:\Kodi21`. It's extracted from the official
installer with `7z x`, without the installer's own files, so it has no Start
menu entry or uninstaller. Start it with `C:\Kodi21\kodi.exe -p`; its
profile is `C:\Kodi21\portable_data`. Its own `advancedsettings.xml` names the
databases `Kodi21TestVideos` and `Kodi21TestMusic`, so Kodi opens the copies
`clone-db.sh` makes (it appends the schema number). Never give it the NAS
settings with the live `KodiVideos`/`KodiMusic` names. Its web server
listens on 8081, but both still want EventServer's port, so close Kodi 22
first. The dev scripts reach it with
`KODI_HOME=/mnt/c/Kodi21/portable_data KODI_PORT=8081`.

## Test builds on a TV

What is slow on a TV isn't on the PC, so a change made for one is tried there
before it is published, as a zip only our TV gets:

`TV=host:port tools/dev/beta.sh skin.next 0.91.10~beta1 --tv`

It builds the add-on from the tree, uncommitted changes included, puts the zip
in the TV's Download folder, installs it through Kodi's own "Install from zip
file" and removes it again. `script.next.helper` works the same way; install it
first when the skin needs the new one. Without `--tv` it only leaves the zip in
`dist/`, to send to a tester.

- Number it `X.Y.Z~betaN` after the version it will become: Kodi sorts it below
  that release and above the one before, so the TV updates itself once we
  publish. Raise N for each build: the script knows by the version that the new
  one is in.
- Once: turn on wireless debugging in the TV's developer options, `adb pair`,
  then `adb connect host:port`. The port changes when wireless debugging
  restarts. In Kodi, allow unknown sources and remote control from applications
  on this system.
- `tools/dev/tv_rpc.py` asks the TV's Kodi for labels and conditions, and sends
  it any JSON-RPC call.
- To find what a layer costs, build a copy with switches in it (`FROM=folder`):
  give each layer a `<visible>` on `Skin.String(Next.Test)`, and set that from
  here with `Settings.SetSkinSettingValue`, under its lower-case name. The GPU's
  time per frame is in `dumpsys SurfaceFlinger --latency`.
- Reload the skin before comparing: a switch turned on and off can leave a
  control drawn that should be hidden. Look at single frames after a key too: a
  freeze doesn't show in a median.
- **A gap between frames isn't a freeze by itself**: Kodi draws none while
  nothing on screen changes. Count a gap only by how long the render thread ran in
  it (`/proc/PID/task/TID/schedstat`, sampled on the TV every few ms; the
  thread is the one of Kodi's with the most CPU time). Even then it can be Kodi
  ticking over at rest, a few ms in every 25, so look for a gap it filled. We
  took still screens for freezes of 120 to 420 ms this way.
- Measure an emptied page beside the whole one: what stays is Kodi's own, or
  the script's mistake. And check in `kodi.log` ("Loading skin file") that the
  page was loaded again after each change, or every variant measures the same.
- Install a clean build after that, and leave the TV as it was.

## Releasing

`tools/release/publish.sh` builds our Kodi repository from the committed
versions into `dist/site`: the zips (`tools/dev/package.sh`, which needs
Kodi's packer: `sudo apt install kodi-tools-texturepacker`), the list Kodi
reads and the page at the address. With `--push`, once `main` is pushed, it
replaces the `gh-pages` branch, and every Kodi with our repository updates
itself. Before that, write the new version's What's new, the `<news>` in
`skin.next/addon.xml` and `script.next.helper/addon.xml`: one entry for
everything since the last published version, with only what matters to someone
using the skin, in their words. The changelog has the rest. `publish.sh` stops
without an entry for each version.

The page's own What's new is the ten latest changelog entries that open with a
bold sentence. Give one to each entry that matters to someone using the skin:
one sentence that reads on its own, in the What's new's plain words. The build
stops when a release has none, or when a screenshot in `skin.next/addon.xml`
has no card in `tools/release/index.html`.

The add-on's screenshots are JPEGs of 1920x1080, taken on Kodi 21 full screen
with `tools/dev/grab.sh OUT.png` and saved at quality 88. Kodi's add-on checker
takes only 1280x720 or 1920x1080, up to 750 KB each. Focus a card whose title
fits, as a longer one scrolls while it has focus.

The TV on the page plays a film of the skin, which `python3
tools/release/film.py` makes again when a page it shows changes its
look: it plays the short story at its top in Kodi 21, in dark and in
light, records the window with FFmpeg on Windows (`winget install
Gyan.FFmpeg`), cuts and encodes it with the one in WSL (`sudo apt install
ffmpeg`), and writes the films and the page's `hero-*.jpg`, their first
frames. Leave the PC alone for the few minutes it takes. Kodi's weather
must be on `CITY`: turn to it on the weather page and restart Kodi, as the
weather add-on keeps an hour of the last city until then. The story's titles
come from the test library, so change `OPENING` when that film leaves Home's
hero. `--encode` cuts and encodes the last recording again without Kodi.
