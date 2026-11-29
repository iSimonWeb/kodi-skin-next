# Next — a Kodi skin

A content-driven revamp of Estuary for Kodi 21 "Omega" and Kodi 22 "Piers".
Working name; see [docs/PLAN.md](docs/PLAN.md) for the plan, design direction
and open questions.

## Layout

- `skin.next/`: the Kodi add-on
- `brand/`: Kodi logo masters (`src/`) and generated SVG variants
- `script.next.helper/`: our helper add-on (for now, the dev reload action)
- `tools/dev/`: the dev loop, see below
- `tools/brand/build_logos.py`: rebuilds the logo variants and the skin's PNG
  textures (`python3 -I tools/brand/build_logos.py`, needs ImageMagick)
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

`tools/dev/clone-db.sh` copies the live Kodi 21 databases on the NAS into
`Kodi21Test*` copies for the Kodi 21 test install (`--replace` rebuilds them).
It needs the `KODI_DB_*` values in `.env` and `mariadb-client`. Run it while
the other Kodi devices are idle.

## Credits

Derived from Estuary by phil65 and Ichabod Fletchman, and released under
Estuary's licences (CC BY-SA 4.0 for artwork, GPL-2.0 for code); see
[LICENSE.md](LICENSE.md) for what each covers. Kodi® and the Kodi logo are
trademarks of the XBMC Foundation.
