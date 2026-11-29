# Decisions from the Phase 0 spikes

Each spike from [PLAN.md](PLAN.md) §7 Phase 0 step 5 gets a yes/no, what we
measured, and a screenshot. Measured on Kodi 22.0-RC2 (Windows laptop), skin.next
0.1.0 with the spike wiring in `xml/Includes_Spike.xml`, TMDb Helper 5.4.16.

## TMDb Helper colours and blur on home rows

**Timing and cost: yes. Colour quality as shipped: no.**

How it works (read from `resources/tmdbhelper/lib/monitor/images.py`):

- The skin turns it on with `Skin.SetBool(TMDbHelper.EnableColors)` and
  `TMDbHelper.EnableBlur`, and picks the source art with
  `Window(Home).Property(TMDbHelper.Colors.SourceImage)` / `Blur.SourceImage`
  (`fanart`, `poster`, `landscape` or an `Art(...)|Art(...)` list).
- Home is not a media window, so the poller ignores it unless the skin sets
  `Window(Home).Property(TMDbHelper.WidgetContainer)` to the focused row's id.
  We do that in `WidgetListCommon`'s `onfocus`/`onunfocus`, which covers every
  home row at once.
- Output lands on Home: `TMDbHelper.ListItem.Colors.Main` / `.Comp` as
  `FFrrggbb`, and `TMDbHelper.ListItem.BlurImage` as a cached file path.
- `.Main` is the **mean RGB** of a 128 px thumbnail, not a dominant colour.
  `.Comp` is its hue shifted by a third. `Skin.String(TMDbHelper.Colors.Luminance)`
  and `.Saturation` replace L and S and keep only the hue.
- Colour changes are already animated: the service steps the property from the
  old to the new value, 20 steps 50 ms apart.

What we measured, sampling the properties over JSON-RPC while driving input:

- Items the service has seen: blur swaps 15–90 ms after focus, colour starts
  moving within ~150 ms, the gradient takes ~1.1 s. A cold item took 3.9 s; the
  fanart here is remote (TMDb and fanart.tv originals), so the first colour waits
  on a full-size download.
- Fast scrolling (~8 keys/s): no thrash. Each new target interrupts the running
  gradient, so the colour drifts behind focus; blur keeps swapping per item.
- Kodi's CPU time over one run of 24 keys (about 3 s of key presses, then 2 s
  of settling): ~1.1 s with the service paused, 1.4–1.9 s active (three rounds
  each), so +0.3–0.8 s per run on this laptop. Low-end ARM boxes will pay
  several times that.
- The gradient snaps at its end (integer steps leave a residual jump, e.g.
  `FF957968 → FFa28c6e`). Small, but visible on a large wash.
- On Hot Milk the screen twice drew `.Main` and `.Comp` swapped (swatches,
  hex labels and wash), while JSON-RPC read the correct values at the same moment
  (pinned screenshot below). The GUI and JSON-RPC disagreed about the same window
  property; we haven't found why. Other films looked right.

Colour quality:

- Raw mean colours are muddy: olive, mauve, near-black (`FFa5a073`, `FF816568`,
  `FF110d08` for Pirates of the Caribbean). A 40% wash of them just greys the screen.
- Pinning L 0.35 / S 0.55 makes them vivid but collapses the hue: six of eight
  films in a row came out acid yellow-green (`FF558a28`, `FF5e8a28`, `FF378a28`…).
  The hue of a mostly neutral average is noise, and pinning S amplifies it.

So `bias` can't take `.Main` as is. Options for the next step:

1. Our helper computes a saturation-weighted dominant hue (ignore near-grey
   pixels, then pin L/S), reading TMDb Helper's own 128 px thumbnails from its
   `colors_v2` cache, so we don't download anything twice. TMDb Helper stays for
   blur, art and timing.
2. Keep TMDb Helper's colour, unpinned, at low opacity only (subtle, often
   muddy).
3. Take the hue from the poster instead of the fanart (not yet tried).

**Decision (2026-11-29): we write our own colour service and drop TMDb Helper.**
The look we're after is a colour gradient backdrop under slightly transparent
fanart, so we no longer need blur, and the colour pair is all we'd take from
TMDb Helper. Getting a usable colour means replacing its algorithm anyway. Our
helper extracts a dominant hue from the fanart Kodi has already cached, once
focus settles, caches it per image, and sets one property per change. Kodi
crossfades the layers itself instead of us streaming property values. It
imports `script.module.pil` from Kodi's repo, as TMDb Helper does. The swap
glitch above is about how Kodi displays window properties, so it stays on our
list.

| Raw mean colour, 40% wash | Pinned L 0.35 / S 0.55, showing the swap (JSON-RPC: Main `FF628a28`) |
| --- | --- |
| ![raw](decisions/spike-tmdb-colours-raw.jpg) | ![pinned](decisions/spike-tmdb-colours-pinned.jpg) |
