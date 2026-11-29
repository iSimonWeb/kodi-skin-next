# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/). Versions will live in
`skin.next/addon.xml` once the add-on exists.

## [Unreleased]

### Added

- Kodi brand assets built from the original horizontal and vertical logos:
  negative versions with the logotype and ™ in white, an all-white mono set,
  and the mark on its own, cropped square. Kodi can't load SVG, so the skin
  gets PNG renders. Each logo also comes as a pair of white layers on a shared
  canvas, so `colordiffuse` can tint the mark with the user's accent and the
  logotype with the current text colour. `tools/brand/build_logos.py`
  rebuilds everything with Python and ImageMagick.
