# Next — a Kodi skin

A content-driven revamp of Estuary for Kodi 21 "Omega" and Kodi 22 "Piers".
Working name; see [docs/PLAN.md](docs/PLAN.md) for the plan, design direction
and open questions.

## Layout

- `skin.next/`: the Kodi add-on
- `brand/`: Kodi logo masters (`src/`) and generated SVG variants
- `tools/dev/sync.sh`: copies `skin.next/` into Kodi's addons folder
  (it finds the Store build's profile; `KODI_HOME` overrides it). Enable the add-on
  once in Kodi after the first sync.
- `tools/brand/build_logos.py`: rebuilds the logo variants and the skin's PNG
  textures (`python3 -I tools/brand/build_logos.py`, needs ImageMagick)
- `docs/`: plan and research notes
- `.assets/`: reference images, not in git

## Credits

Derived from Estuary by phil65 and Ichabod Fletchman, and released under
Estuary's licences (CC BY-SA 4.0 for artwork, GPL-2.0 for code); see
[LICENSE.md](LICENSE.md) for what each covers. Kodi® and the Kodi logo are
trademarks of the XBMC Foundation.
