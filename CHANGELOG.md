# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/). Versions will live in
`skin.next/addon.xml` once the add-on exists.

## [Unreleased]

### Added

- Licence files: GPL-2.0 for code and CC BY-SA 4.0 for artwork, as Estuary
  has them. `LICENSE.md` says which covers what, and notes that fonts keep
  their own licences and that the Kodi mark is a trademark outside both.
- Kodi brand assets built from the original horizontal and vertical logos:
  negative versions with the logotype and ™ in white, an all-white mono set,
  and the mark on its own, cropped square. Kodi can't load SVG, so the skin
  gets PNG renders. Each logo also comes as a pair of white layers on a shared
  canvas, so `colordiffuse` can tint the mark with the user's accent and the
  logotype with the current text colour. `tools/brand/build_logos.py`
  rebuilds everything with Python and ImageMagick.
- The plan (`docs/PLAN.md`): target Kodi 21 and 22, with one `addon.xml`
  importing `xbmc.gui` 5.17.0, which Kodi 22 still accepts. We fork Estuary
  from its Omega branch and replace it screen by screen. The design direction
  is "Bias light": artwork colour from TMDb Helper tints the UI. A web
  prototype runs on real library data before the XML work starts.
- Research notes on what the Kodi 21/22 skinning engine can and can't do,
  and a structural map of the stock Estuary shipped with Kodi 22 RC2.
- We found that Kodi 22 migrates a shared MySQL library by copying it to new
  version-suffixed databases (`KodiVideos131` → `KodiVideos150`), so the
  Kodi 21 databases other devices use stay live and must be kept out of any
  test install.
