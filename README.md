# Next — a Kodi skin

A content-driven revamp of Estuary for Kodi 21 "Omega" and Kodi 22 "Piers".

**Our ambition is for Next to become Kodi's default skin.** Once it has proven
itself in daily use, we intend to propose it to Team Kodi as Estuary's
successor. Until then it is an independent project, not affiliated with or
endorsed by Team Kodi or the XBMC Foundation.

See [docs/PLAN.md](docs/PLAN.md) for the plan, design direction and open
questions.

## Install

Add `https://kodi.madebysimon.dev` as a source in Kodi's file manager,
install `repository.next` from it with Install from zip file, then install
Next with Install from repository. The steps are spelt out at
[kodi.madebysimon.dev](https://kodi.madebysimon.dev). Kodi keeps the skin and
its helper up to date from then on.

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
- `docs/`: plan and research notes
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

`tools/dev/grab.sh OUT [WIDTH]` captures the Windows screen (Kodi
fullscreen on any display). Kodi's own screenshots are unreliable
here: Kodi 22's come out dim, and Kodi 21's can miss a window change.

`tools/dev/k.sh` wraps the checks you repeat while looking at the skin:
`nav right 3 select` sends remote input and prints the window and focused
control, `lbl` and `bool` read info labels and booleans, `shot` grabs the
screen into the gitignored `.scratch/shots/`, and `sheet OUT "home:" "menu:
down 2"` walks through states and montages one captioned shot of each. `k.sh
help` lists the rest.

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

### Kodi 21 test install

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

### Releasing

`tools/release/publish.sh` builds our Kodi repository from the committed
versions into `dist/site`: the zips (`tools/dev/package.sh`, which needs
Kodi's packer: `sudo apt install kodi-tools-texturepacker`), the list Kodi
reads and the page at the address. With `--push`, once `main` is pushed, it
replaces the `gh-pages` branch, and every Kodi with our repository updates
itself. Before that, write the new version's What's new in
`skin.next/addon.xml`.

## Credits

Derived from Estuary by phil65 and Ichabod Fletchman, and released under
Estuary's licences (CC BY-SA 4.0 for artwork, GPL-2.0 for code); see
[LICENSE.md](LICENSE.md) for what each covers. Kodi® and the Kodi logo are
trademarks of the XBMC Foundation.
