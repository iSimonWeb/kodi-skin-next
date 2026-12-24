# Backlog

What is still open, in the order we mean to build it. A finished item leaves
this file in the commit that ships it: the changelog tells what we did, and
[decisions.md](decisions.md) why we chose or dropped something. The phases
are in [PLAN.md](PLAN.md) §7. Each skin item is checked on Kodi 21 and 22,
in light and dark.

## 0. New screenshots

- Retake the add-on's nine screenshots at 1920x1080, and update the site with
  them: its slideshow shows today's 1280x720 ones larger than they are. They
  ship in the skin, so it takes a version of its own, and the page's cards
  take the new size, captions and descriptions.

## 1. Settings

- A small credits section in the skin settings, with madebysimon, Estuary's
  authors and the faces and icons we use.
- A text-size setting (Phase 7).
- Settings gets a search.

## 2. Before the next phase

- A full Kodi 21 pass over everything since the last full one (2026-12-11).

## Larger pieces, not scheduled

- **Media flags.** The meta everywhere it shows (Home's hero, the info panel
  and dialogs, the player) takes [Kodi's media
  flags](https://kodi.wiki/view/Media_flags) (resolution, HDR, codecs,
  audio) in place of plain tokens, with better official logos where the
  stock ones fall short. Research comes first: what the flags cover, the
  image packs available, and their licences.
- **Touch on a device.** Home, Search and the info dialog take swipes, taps
  and long presses since 0.88.0, on what Kodi's source says: try them on an
  Android phone or tablet. The rest of the skin under a finger, the player's
  controls first, hasn't been looked at.
- **Weather video.** A full-screen short-loop backdrop with the weather of
  the focused day or hour; the clips and their licences come first.

## Parked until seen again

- Focus lost after Esc closes a dialog. The lead: windows off the library
  frame with pills in the top bar (the add-on browser, the playlists, the
  playlist editor, the file manager), with a dialog opened from a pill.
  Cases in `.scratch/esc-focus.md`.
- Add-on install: each progress update brings up the busy spinner, drops the
  focus and fades the backdrop (a Chromecast, 2026-12-10). Installs on the PC
  don't repro it. The lead is the device or a heavy add-on, as the one that
  provides our PVR channels.
- Updates: when Home loads a row in the moment the helper is being replaced,
  Kodi asks for a second whether to install it, until the skin's reload
  closes the question (once, on Kodi 22, 2026-12-22).
- First visit to our repository: Kodi 21 once hung loading its list, right
  after installing it, until it was restarted (2026-12-22).
