# Backlog

What is still open, in the order we mean to build it. A finished item leaves
this file in the commit that ships it: the changelog tells what we did, and
[decisions.md](decisions.md) why we chose or dropped something. The phases
are in [PLAN.md](PLAN.md) §7. Each skin item is checked on Kodi 21 and 22,
in light and dark.

## 1. Storefront

Nothing here needs Kodi, and it is what a newcomer sees first.

- The repository add-on takes its own logo (`brand/next-repo-logo.png`).
- The site's footer spans the page, not just the left column's width.
- The README sells the skin: badges on top, what Next does with screenshots,
  and the layout and dev loop moved to a development page of their own.

## 2. Small fixes on what we look at daily

- The miniplayer's cover has square corners when the art isn't square, as an
  episode's or a film's; music covers are right.
- A notification that carries art shows it with rounded corners and without
  the round info icon behind it. Only the plain icons keep the disc.
- Home's hero: the plot fades where it is cut, with the library panel's fade
  (`NextInfoPlotSlice`). How many lines it shows could then follow the
  logo's height, as the panel does.
- Home's blank screens, the empty library and the helper's message: check
  that they carry the room's default accent glow, and add it if not.
- Search: the last row doesn't fit a 16:9 screen when it is the one in
  view; the rows' place follows the canvas.
- Weather: when light and dark switch while the page is open, the focused
  hour keeps the old mode's fill until the page is opened again.

## 3. Home's rows

Both are the helper's feeds, so they go together.

- Continue watching includes the next episode of a series being watched,
  not only episodes stopped halfway.
- The TV and radio rows mark the channel now playing, as every other row
  does since 0.83.0. Their items are the helper's plugin paths, which Kodi
  never reports as playing.

## 4. Settings

- A small credits section in the skin settings, with madebysimon, Estuary's
  authors and the faces and icons we use.
- A text-size setting (Phase 7).
- Settings gets a search.

## 5. Before the next phase

- A full Kodi 21 pass over everything since the last full one (2026-12-11).
- The site's hero plays the skin instead of showing one still: a short,
  silent loop, or a slideshow of the screenshots. Last, so that it films
  the finished rows, and new screenshots come from the same session.

## Larger pieces, not scheduled

- **Media flags.** The meta everywhere it shows (Home's hero, the info panel
  and dialogs, the player) takes [Kodi's media
  flags](https://kodi.wiki/view/Media_flags) (resolution, HDR, codecs,
  audio) in place of plain tokens, with better official logos where the
  stock ones fall short. Research comes first: what the flags cover, the
  image packs available, and their licences.
- **Mouse and touch.** Moving the mouse on Home scrolls the rows, as Kodi
  focuses the control under the pointer, the focused row slides the stack,
  and a new row lands under the pointer. Estuary's lists misbehave too. From
  Kodi 21's source: a zero-size `<hitrect>` stops hover focus but also wheel
  and clicks; the wheel goes to the control under the pointer, and a list
  turns it into a sideways scroll; only a keymap turns the wheel into Up and
  Down, one the helper could install for our windows. A spike picks the
  approach on both versions. It also covers right-click, long-press and the
  two-finger tap, which open Kodi's context menu centred and without the
  card's spot, as Kodi maps them to its own rightclick action. Mapping that
  to the helper isn't enough: over empty space a right-click means Back,
  while focus stays on the last card hovered.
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
