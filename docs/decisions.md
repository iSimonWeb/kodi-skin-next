# Decisions

The Phase 0 spikes come first, then the decisions taken while polishing
(from "Dialogs cast a shadow, not a glow" on). Open work lives in
[backlog.md](backlog.md).

Each spike from [PLAN.md](PLAN.md) §7 Phase 0 step 5 gets a yes/no, what we
measured, and a screenshot. Measured on Kodi 22.0-RC2 (Windows laptop), skin.next
0.1.0 with the spike wiring in `xml/Includes_Spike.xml`, TMDb Helper 5.4.16.

The spike scaffolding has since been removed. The records below name its
files as they were; the removed ones are kept locally under the gitignored
`.scratch/phase-0/` and in the `phase-0` branch history. The pieces we kept
were renamed: `Includes_Spike.xml` is `Includes_Next.xml`, `SpikeBackdrop`
is `ColourBackdrop`, `SpikePosterCard` and `SpikePosterFocusZoom` are
`RoundedPosterCard` and `RoundedPosterFocusZoom`, and the `spike_poster`
param is `rounded_poster`. In 0.5.0 the cards of `NextPosterCard`,
`NextLandscapeCard` and `NextSquareCard` replaced those two includes, the
param, and the 250×375 `poster_mask`, `poster_ring` and `poster_mask_strip`
textures, which are gone.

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

## Our colour service on home rows

**Yes.** The look holds up across the library, timing is fine, and the cost is
a few milliseconds per new image.

How it works (`script.next.helper/service.py`, `resources/lib/colours.py`,
`SpikeBackdrop` in `xml/Includes_Spike.xml`):
This is the spike's design. Since then the glows are baked into one picture, and the
fanart has its own slots and no longer crossfades ("What Home costs at rest").

- Once focus has held on a Home item for 0.15 s, the service reads the fanart
  from Kodi's texture cache. It never downloads. It extracts a dominant hue
  plus a second hue at least 40° away, pins lightness and saturation, and
  caches the pair per image.
- Each publish writes the colour pair *and* the fanart path into the idle one
  of two slots, then flips `Next.Bias.Slot`. Each slot is an opaque black base,
  a glow from the top-right corner, a glow from the bottom-left corner and the
  fanart at 30%. The slots crossfade over 0.4 s with conditional animations,
  so the incoming fanart is already loaded at the flip and arrives together
  with its colours.
- On items without fanart the service takes the colours from the next art
  Kodi has cached (poster, cover, thumb, then a channel's icon or logo),
  passing over art with no hue. With none left (genres, categories) it
  publishes an empty pair, and the slots draw a default glow in the accent
  at low strength, so the room never drops to flat `room`.
- Showing the backdrop runs a single fade: the first publish fills the active
  slot rather than crossfading. While a fanart is still uncached the slot
  shows it over the best pair found so far, which makes Kodi cache it, and
  the fanart's own colours crossfade in once the service can read them.

What we measured:

- Extraction takes 3–7 ms per new image, and a cached pair publishes at once.
  The service waits out a running fade (0.5 s minimum between swaps).
- The hues follow the art: rust and purple for The Big Lebowski, indigo and
  gold for Alice in Wonderland, rust and blue for Civil War.
- Corners matter. The first glow sat top-left, under Estuary's side menu, and
  barely showed. At reach 1100 px and power 1.0 the two glows merged into a
  flat tint over the whole screen. Reach 750 / power 1.3 leaves a dark middle
  so the posters stand out.
- At 45% the fanart buried the glows. At 30% the colours lead.

Still weak: very bright, pale fanart (Envy's white background and a big face)
still beats the glows at 30%. The service already reads the image, so it can
publish the image's brightness, and the skin can lower the fanart's opacity
for bright images. We'll decide that when the backdrop moves into the real
includes.

| The look working (The Big Lebowski) | Bright fanart still wins (Envy) | No fanart: Estuary's backdrop |
| --- | --- | --- |
| ![lebowski](decisions/spike-colour-service-lebowski.jpg) | ![envy](decisions/spike-colour-service-envy.jpg) | ![fallback](decisions/spike-colour-service-fallback.jpg) |

## Rounded posters, accent ring and focus zoom

**Yes.** The corners are clean, the ring stays on the poster through the zoom,
nothing clips, and scrolling holds 120 fps. One catch: the mask needs posters
drawn with `aspectratio` stretch.

How it works (`SpikePosterCard` and `SpikePosterFocusZoom` in
`xml/Includes_Spike.xml`, switched on per row with `spike_poster` on Home's
movie rows; masks from `tools/brand/build_masks.sh`):

- The poster is a 250×375 image with `diffuse="next/poster_mask.png"`, a white
  rounded rect (radius 14) at exactly that size, so at 1080p the mask is drawn
  1:1.
- The focused card adds `next/poster_ring.png`, 258×383 and 4 px wide (inner
  radius 14, outer 18), tinted with `button_focus`. Its alpha comes from the
  same signed distance as the mask, so the poster's edge and the ring's inner
  edge are exact complements: no seam and no halo.
- Poster and ring sit in one group with one zoom (100→108, 240 ms, cubic out,
  centred on the poster), so they can't drift apart.
- Estuary's status strip along the bottom edge gets its own mask, cut from the
  bottom of the poster mask, so its corners follow the poster's.
- The spiked rows drop Estuary's `overlays/shadow.png` around the poster. Items
  without a poster keep Estuary's card but now zoom 100→108 about the poster's
  centre, instead of Estuary's 110.

Kodi 22's screenshots here come out dim (white tops out near 143/255 while the
screen itself looks normal), so the shots understate brightness. Capture under
Windows HDR is the likely cause, unconfirmed.

What we measured (laptop panel at 2560×1600, so the skin draws at 4/3 scale):

- Edges: antialiased over one to two pixels, with no stair-stepping, on the
  focused and unfocused cards. The ring draws 5–6 px wide and meets the poster
  with one blended pixel. We couldn't look at a true 1080p screen; there the
  textures draw unscaled, which can only be cleaner.
- `diffuse` with `aspectratio` scale maps the mask wrongly: the corners came
  out about 5 px on screen instead of about 19. With stretch the radius is
  right. We didn't try a poster off the 2:3 ratio; stretch will squash one.
- Through the zoom the ring hugs the poster on every frame we caught,
  including one early in the zoom. The card that loses focus shrinks back
  without its ring.
- Clipping: none. At 108% the card plus ring grows about 14 px each side into
  the 60 px gap between posters, `DepthContentPopout` keeps it above its
  neighbours, and the top of the ring stays inside the row.
- Fast scrolling (about 12 moves a second for 6 s along a 15-poster row):
  `System.FPS` held at 120 throughout.

Still to settle in the real includes: the ring fades in over Estuary's 200 ms
focus fade, so it is faint early in the 240 ms zoom; it could fade with the
zoom instead. Estuary's resume progress line draws just below the card, not
inside it, and needs a place on the rounded card.

| The focused card on a home row | Corners at 6×: focused, bottom with status strip, unfocused | Early in the zoom |
| --- | --- | --- |
| ![row](decisions/spike-poster-row.jpg) | ![corners](decisions/spike-poster-corners.jpg) | ![zoom](decisions/spike-poster-zoom.jpg) |

## Bricolage and Atkinson Next at our sizes

**Yes.** Both faces render sharp down to 22 px, sit centred in labels and
buttons, and the real Bold beats Kodi's synthetic one. The catch is coverage:
Kodi falls back to nothing, so a missing glyph draws as a box.

How it works (`xml/Font.xml`, `Custom_1190_SpikeFonts.xml`, `SpikeFontSpecimen`
in `xml/Includes_Spike.xml`, opened with `RunScript(script.next.helper,spike_fonts)`):

- Static TTFs from upstream, since Kodi reads no variable axes: Bricolage
  Grotesque 1.001 SemiBold and ExtraBold from `ateliertriay/bricolage`
  (`fonts/ttf`, commit `84745e5`, the default optical size), and Atkinson
  Hyperlegible Next 2.001 Regular, Medium and Bold from
  `googlefonts/atkinson-hyperlegible-next` (`fonts/ttf`, commit `7925f50`).
  Their OFL texts sit next to them in `skin.next/fonts`.
- They join the Default fontset as `next_display<size>`, `next_display_xb<size>`,
  `next_body<size>`, `next_body_medium<size>` and `next_body_bold<size>`.
  `next_body_fakebold<size>` is the Regular cut with `<style>bold</style>`, for
  the comparison only. Estuary's fonts and the Arial fontset are untouched.
- The specimen has two pages, picked by the tab in focus. Every label sits on a
  faint box of its own height with `aligny` center, so an off-centre face
  shows against the box.

What we measured (panel at 2560×1600, so the skin draws at 4/3; offsets below
are screen pixels):

- Sharpness: at 22 and 26 px both faces are crisp, accents included
  (àèéìòù), with no smeared stems at 3× zoom. As with the posters we couldn't
  check a true 1080p screen, where 22 px draws at 22.
- Vertical alignment: Atkinson lands within 3 px of the box centre at every
  step from 22 to 120. Bricolage sits low, 2–5 px at 22–88 and 9 px at 120
  (about 7 px on the 1080 canvas), so the big clock wants a small upward nudge.
  Neither face trips Kodi's ascent and descent handling: nothing clips, and
  button labels centre within 1–4 px at heights 64 and 80.
- Bold: the real Bold has heavier stems at the Regular's widths. Kodi's
  synthetic bold thickens the outline evenly, sets wider and still reads
  lighter than the Bold. We use the shipped cuts and never `<style>bold</style>`.
- Missing glyphs: boxes, not a fallback. Neither face has ★, Cyrillic or CJK;
  Atkinson also lacks ← and →, and has only a few Greek letters (Ω, μ). The
  rating star in PLAN.md §4.3 needs an icon, and the Arial fontset stays for
  other scripts.
- Plot length: 700 px of Regular 26 holds 57–62 characters per line.

Also worth knowing: Atkinson Next draws a slashed zero, so years and runtimes
in metadata show `2024` with a slash. Bricolage's zero is plain, which suits
the clock. A first try with plain `System.Time` followed the region's 12-hour
format and the AM/PM suffix overflowed a 400 px clock at 120 px, so the
specimen uses `System.Time(HH:mm)`; the real clock still needs its format and
width settled together.

| The scale, Bricolage left and Atkinson right | Bold vs synthetic bold, missing glyphs, plot, buttons |
| --- | --- |
| ![scale](decisions/spike-fonts-scale.jpg) | ![weights](decisions/spike-fonts-weights.jpg) |

## Light and dark: colour themes or $VARs, and the accent

**$VARs, for both.** A colour theme switch reloads the whole skin: Home blanks,
its rows spin and refill, and the focused row jumps back to its first item.
A `$VAR` on `Skin.HasSetting(Next.Light)` recolours on the next frame with
nothing reloaded, for controls outside containers; inside a container's
layouts it takes the control-level form (see "Live recolour inside
containers" below). Colour entries take only literal hex, so the accent has to be
a `$VAR` anyway, and repointing Estuary's `button_focus` at one works everywhere
we looked at no measurable cost.

How it works (`Custom_1191_SpikeModes.xml` and `SpikeModes` in
`xml/Includes_Spike.xml`, opened with `RunScript(script.next.helper,spike_modes)`):

- `colors/dark.xml` and `light.xml` carry our tokens (`room`, `seat`, `screen`,
  `dim`, `line`, `accent`) and remap five of Estuary's names onto them
  (`background`, `dialog_tint`, `white`, `grey`, `button_focus`). The tokens
  also join `defaults.xml` with their dark values, so they resolve under the
  default theme; Estuary's own names are untouched there.
- The same tokens as `$VAR`s (`NextRoom` … `NextAccent`), switched on
  `Skin.HasSetting(Next.Light)`. `NextAccent` reads `Skin.String(Next.Accent)`
  and falls back to `#30AEE0`, or `#16729C` in light mode (4.65:1 on `room`).
- The window shows both columns side by side, three colour entries that try to
  hold a reference, `[COLOR]` tags fed three ways, and buttons tinted each way.
- JSON-RPC can't call skin builtins, so the helper gains three narrow actions:
  `toggle_light`, `accent,<hex>` (six hex digits only, stored as `FF` + hex;
  anything else is logged and dropped) and `spike_stress,<off|var|plain>`.
  Home builds the stress grid only when `Skin.String(Next.SpikeStress)` is
  `var` or `plain`, an include condition that resolves at skin load, so
  `spike_stress` reloads the skin after setting the string.
  The theme itself is set straight from JSON-RPC with
  `Settings.SetSettingValue` on `lookandfeel.skincolors`, as the helper would.

What we measured:

- Theme switch: no dialog, and the reload itself is quick (40–55 ms from
  "Unloaded skin" to "skin loaded" in the log), but it is a full `ReloadSkin`.
  Kodi keeps the window and the focused control, and nothing else: every
  container reloads, so Home shows an empty backdrop, then busy spinners, and
  its three movie rows are full again 0.56–0.64 s after the call. The focused
  row lands back on item 1, and our backdrop panel was empty in the frames we
  caught. The rows emptied on every one of four switches.
- `$VAR` switch: `toggle_light` through the helper takes about 80 ms from the
  call to the condition flipping, most of it the script starting. The window
  recolours in place: no reload, focus and list positions untouched.
- Colour entries hold literal hex only. An entry of
  `$INFO[Skin.String(Next.Accent)]` or `$VAR[NextAccent]` draws as plain white,
  and one naming another colour (`accent`) draws nothing.
- `[COLOR $INFO[Skin.String(Next.Accent)]]` and `[COLOR $VAR[NextAccent]]` in a
  label both draw in the accent.
- Repointing `button_focus`: Estuary uses it 450 times in 62 files (239
  `colordiffuse` attributes, 37 `textcolor`, 6 `controllerdiffuse`, 1
  `titlecolor`, 166 `[COLOR]` tags, and one `$VAR` value). We rewrote them all
  to `$VAR[NextAccent]` in Kodi's copy of the skin with one `sed`, not in the
  repo: no log warnings, and with `Next.Accent` set to a pink, the poster ring,
  resume bars, settings focus rows and help text all followed.
- Cost: scrolling a 15-poster Home row, median `System.FPS` was 119.5 with the
  plain names and 119.5 with the rewrite. A worst case on top, a full-screen
  grid of 864 tinted images and 864 tinted labels over Home, ran at a median
  135–136 fps with plain names and 129–129.5 with `$VAR`s, about 5% slower at
  many times the colour count of any real screen. (The grid's fade keeps the
  whole screen repainting, so its numbers don't compare with the plain Home
  run.)

Also worth knowing: the light remap shows how far colour names reach in
Estuary. Remapping `white` to dark text turns the side menu's labels dark on a
sidebar drawn from a texture file, which no colour name controls. That holds
for either approach: light mode needs our own surfaces, not a recolour.

Recommendation: tokens as `$VAR`s defined once, our includes using them, and
Estuary's `button_focus` (with `button_alt_focus` and `selected`) rewritten to
`$VAR[NextAccent]` in one mechanical commit. Keep `lookandfeel.skincolors` at
the skin default and drop Estuary's 13 colour themes once the accent presets
exist, so the core setting can't fight our own. Auto mode flipping at sunset
mid-browse rules out the reload on its own.

| The spike window: light theme on the left, $VARs still dark on the right | A theme switch on Home: blank, spinners, refill | `button_focus` repointed at a pink `Next.Accent` |
| --- | --- | --- |
| ![window](decisions/spike-modes-window.jpg) | ![reload](decisions/spike-modes-theme-reload.jpg) | ![accent](decisions/spike-modes-accent.jpg) |

### Live recolour inside containers

The spike's window held only plain buttons and labels, so it never met a
container. On Kodi 22, Home's focus colours kept the old accent after an
`accent` change: a tile focused again showed its old colour, a tile focused for
the first time showed the new one, and reopening the window fixed all of them.

The cause is in Kodi's `CGUIImage`. A colour set as the texture's own
attribute, `<texture colordiffuse="$VAR[..]">`, is re-read only in
`UpdateInfo()`. Inside an itemlayout or focusedlayout, `CGUIListItemLayout`
calls that only when the item is invalidated, or on the layout's `infoupdate`
timer, which is off by default. Each item keeps its own layout, so each one
keeps the colour it had when it was first drawn. Two things recolour every
frame, in layouts too: a control-level `<colordiffuse>` (`UpdateVisibility`
calls `UpdateColors`) and label `textcolor`. Buttons and progress bars push
their texture colours in `UpdateColors`, so their texture attributes stay live
as well. Outside containers, `UpdateInfo` runs every frame, so every form is
live there. Whether the condition or the string changed makes no difference.

We tried two levers on Home without a reload:

- A control-level `<colordiffuse>$VAR[NextAccent]</colordiffuse>` in place of
  the texture attribute. It recolours in place, focused or not. It means the
  same thing, because a texture uses its own attribute only when it has one.
  We chose this one and rewrote every image texture that carries a
  `$VAR[Next*]` inside a layout, or inside an include used in one. None of
  them had a control-level colour that would have competed. Scrolling Home's
  poster row, `System.FPS` showed no difference we could measure: the runs
  spread wider than the gap between before and after.
- `infoupdate` on the layout. It refreshes texture colours too, but it re-runs
  `UpdateInfo` on every visible item, and it doesn't fix the next case.

`[COLOR $VAR[..]]` inside a list item's label stays stale either way. With
`infoupdate="1000"` the same label's `System.Time` ticked every second, but its
colour kept the old accent, and `[COLOR $INFO[Skin.String(..)]]` behaved the
same. Our layouts with such labels (the add-on and music info dialogs, the
Shift view, `InfoList`) keep the old accent until their window reopens.

| Before: a refocused tile keeps the old accent, a newly focused one takes the new | After: menu, Categories tile and poster ring, teal (top) and then pink (bottom), in place |
| --- | --- |
| ![stale](decisions/live-colour-layout-stale.jpg) | ![fixed](decisions/live-colour-layout-fixed.jpg) |

## The mixed recently-added feed from our helper

**Yes.** A plugin path in our helper serves movies, episodes and albums as one
list, the existing poster row shows it with art, the colour service colours
its items like any library row, and the row reloads after library changes
without reloading the skin. It takes 2–6 times as long as a native row to
load, which we accept for a row that isn't the first thing on screen, and which a cache in
the service can cut later.

How it works (`script.next.helper/plugin.py`, `resources/lib/recent.py`, the
`5700` row in `xml/Home.xml`):

- `plugin://script.next.helper/?info=recent` asks JSON-RPC for the newest
  movies, episodes and albums in parallel, merges them by `dateadded` and
  keeps the first 15. Items carry their library ids, media type, playcount
  and resume point through the InfoTag API (no `setInfo`), so Kodi treats
  them as library items: Home shows their stream details, the info dialog
  opens with the full library entry, and watched overlays work.
- Episodes of one show added in a row collapse into one show item that opens
  the show, with "watched / total" counted over the new episodes. Without
  this, one season pack fills the whole row: our newest 25 episodes are all
  The Handmaid's Tale.
- Episodes get the show's poster and fanart (the episode still stays as
  `thumb`); the art already comes with the episode, so it needs no extra
  calls. Albums take the artist's fanart; each album whose art lacks it costs
  one more call, made one after another.
- Albums open through the plugin, which activates the Music window, because
  the row opens folders in the videos window. The album item is a plain
  file item (not a folder, not playable); this path is untested.
- The service listens for `VideoLibrary`/`AudioLibrary` `OnUpdate`,
  `OnRemove`, `OnScanFinished` and `OnCleanFinished`, and once they have been
  quiet for 2 s bumps `Window(Home).Property(Next.Recent.Stamp)`. The row's
  path carries the stamp, so the new path reloads the row and nothing else.
- The pluginsource has no `<provides>`, so the helper stays out of Kodi's
  add-on menus.

What we measured, on the shared MySQL library:

- The plugin spends about 470 ms in JSON-RPC with the three calls in
  parallel (580 ms one after another), and about 890 ms when it loads at skin
  load with every other row. The episodes query costs about 340 ms on its own,
  whatever the limit, the same as Kodi's own `videodb://recentlyaddedepisodes/`
  row. Starting the plugin at all costs about 290 ms.
- End to end over JSON-RPC the directory takes 0.78 s, against 0.13 s for
  the native recently-added movies row and 0.34 s for the episodes one. On
  Home the row fills a beat after the native rows, behind Estuary's busy
  spinner.
- Three library notifications in a row moved the stamp once, and the row
  reloaded in place with focus kept.

What we found on the way: with a pluginsource beside the script entry,
`Addons.ExecuteAddon` stops reaching the script. Kodi's `RunAddon` prefers the
plugin and, as it provides no media type, runs nothing, silently. The dev
actions now go to the service through `JSONRPC.NotifyAll` (sender
`script.next.helper`, message `run`, data `[action, arg]`), and
`tools/dev/reload.sh` uses that. `RunScript` from the skin is unaffected.

Still open: our Kodi 22 music library is empty, so the album path is untested
on real data. We didn't play from the row, since playback writes resume
points into the shared library. Kodi 21 is untested; everything used is in
the Kodi 20 InfoTag API. If the load time shows, the service can keep the
feed built in a window property, refreshed on the same notifications, and the
plugin would only read it.

| The mixed row, the grouped show focused | A movie from the feed, coloured, with its stream details |
| --- | --- |
| ![row](decisions/spike-mixed-row.jpg) | ![movie](decisions/spike-mixed-movie.jpg) |

## Solar times: where the location comes from, and switching without a flash

**Yes, with our own coordinates as the source.** The helper's service computes
sunrise and sunset offline and flips `Next.Light` at each one, in place, with
windows and dialogs left open. Kodi's weather API carries no coordinates, only
location names, so the weather add-on can't be our source in general; we
recommend a latitude and longitude in the helper's settings, with the weather
add-on read as a convenience for the few add-ons whose settings we know. A
mode that went stale while Kodi was off shows on Home for about half a second
at start-up, and only on the first start after a missed sunrise or sunset.

How it works (`resources/lib/solar.py`, `resources/lib/auto_mode.py`, the
helper's new `resources/settings.xml`):

- `solar.py` is NOAA's solar calculator in pure Python, no Kodi imports, all in
  UTC epoch seconds. Comparing instants needs no time zone, so DST never
  enters, and neither does the tz database some Kodi platforms lack. It
  evaluates the sun at the event itself rather than at noon, which matters at
  high latitudes (below). `next_change` looks for the next sunrise or sunset
  from yesterday's solar day to two days past today's, and returns `None` in
  a long polar day or night.
- `tools/dev/check_solar.py` runs it on the host against public places:
  Greenwich, New York, Sydney and Auckland on DST changes (Auckland next to
  the date line), Quito, Tokyo, Reykjavik at midsummer (sunset after UTC midnight), and Tromsø in
  midnight sun, polar night and mid-May.
- Auto mode is `Skin.String(Next.Mode)` set to `auto` (the new `mode,<dark|light|auto>`
  action sets it; dark and light also set the bool). The service checks at
  start-up, a second after each sunrise and sunset, every ten minutes against
  clock jumps, and after a settings change, and sets the bool only when it
  differs.
- Location: `location_source` picks our `latitude`/`longitude` or the weather
  add-on. For the latter we read Kodi's `weather.addon` and
  `weather.currentlocation`, then that add-on's own settings: Open-Meteo's
  `loc<n>lat`/`loc<n>lon`, Multi Weather's `loc<n>_lat`/`loc<n>_lon`, NOAA's
  `Location<n>LatLong`. Anything else, or an empty slot, falls back to ours.
  Superseded in 0.4.0: `location_source` and the typed coordinates are gone.
  A city picked by name on the skin settings' Location row (Open-Meteo's
  geocoding) comes first, then the weather add-on, and with neither, or with
  None chosen (`location_choice`), Auto keeps to default times, 06:00 to
  18:00 local.

What we found:

- No weather add-on is installed on our Kodi 22, so we read the five in the
  Kodi repository instead. `Weather.Location` and `Window(Weather)` carry the
  location's name; some add-ons also publish `Today.Sunrise` and
  `Today.Sunset`, but as formatted text and only once a forecast has been
  fetched over the network. Coordinates exist only in each add-on's private
  settings, under ids of its own choosing. Reading them works through
  `xbmcaddon.Addon(id)`, but any update can rename them, and the path is
  untested against a live add-on.
- Against the references, every sunrise and sunset came within a minute. The
  web API we took most references from was six minutes off in Tromsø in May,
  where timeanddate.com agreed with us: it takes the sun's declination at
  noon.
- A real sunset, with a placeholder location chosen to put one two minutes
  ahead and the modes spike window open: the bool flipped 1.3 s after the
  computed sunset (a second of margin plus the service's poll) and the window
  recoloured in place. A flip with Kodi's shutdown menu open over that window
  left the dialog open and recoloured the window behind it.
- Start-up: skin bools persist, so on most starts the mode is already right
  and nothing flips (we saw this). After a sunset missed while Kodi was off,
  Home draws in the stale mode until the service runs. The service starts
  70 ms after "initialize done", but its imports (PIL among them) took 0.85 s
  before its first check, 1.08 s from Home loading to the flip. Running the
  first check before those imports cut it to 0.50 s.
- Near the polar circles (from about 66.5° of latitude) the days either side
  of a polar day or night have events that one solar day's calculation can
  miss or misplace, so the scheduled flip there can be off by up to about
  45 minutes. The ten-minute recheck bounds it: `is_light` reads the sun's
  elevation directly, so the mode is never wrong for longer than that.
- Kodi stores skin bools lowercased (`next.light` in `settings.xml`).

Recommendation: our own latitude and longitude as the source of truth, with a
"take it from the weather add-on" button that copies the coordinates once
from the add-ons we know, rather than following them live; two decimals are
plenty and say less about where someone lives. Keep the first check ahead of
the service's heavy imports. To hide the remaining half second, Home can fade
in on first open at start-up. With no location, auto leaves the mode as it
was.

Still open: playback. We didn't play anything (the shared library records
resume points), and no player window uses the mode `$VAR`s yet. We'd keep the
player's windows (`VideoOSD`, `VideoFullScreen`, `DialogSeekBar`) on the dark
tokens directly, so a sunset mid-film changes nothing on screen and Home is
already right when playback stops. Kodi 21 is untested.

| The modes spike window just before a computed sunset | 1.3 s after it, recoloured in place |
| --- | --- |
| ![before](decisions/spike-solar-before.jpg) | ![after](decisions/spike-solar-after.jpg) |

## The research note's unverified facts

**Mostly confirmed, with three corrections.** We checked the
[research note](research/kodi-skinning-capabilities.md) against both installs:
`strings` on each `kodi.exe`, greps of both stock Estuarys, read-only JSON-RPC
and HTTP calls against Kodi 22, and the Kodi wiki's API and the xbmc sources on
GitHub. Facts the earlier spikes already settled (the diffuse mask,
`colordiffuse` from `$VAR`, static font cuts, `$VAR` modes, loose PNGs on 22)
are not repeated here.

Confirmed:

- An add-on that requires `xbmc.gui` 5.17.0 loads on both: Kodi 22 ships 5.18.0
  with `backwards-compatibility abi="5.17.0"`, Kodi 21 ships 5.17.0.
- Every animation trigger, effect, tween and easing in the note, and
  `reversible`, is in both binaries. Estuary itself only uses fade, slide and
  zoom with back, cubic, quadratic and sine. `videowindow` on Home is in
  Estuary 21.
- No blur and no SVG in either version: no SVG library in either binary (the
  one `.svg` string is in curl's MIME table), no imagedecoder add-ons, and
  nothing on the wiki's Kodi 22 changes page. Icons stay PNG.
- The library calls the prototype snapshot needs work on 22: `GetMovies`,
  `GetTVShows` and `GetRecentlyAddedMovies` return full `art`, and
  `/image/<urlencoded image://…>` serves the image (401 without credentials).
  Kodi sends no `Content-Type` on these, so the snapshot script names files by
  sniffing the bytes, not the header.
- Kodi 22 only: `$MAP`/`<map>`, the `ChapterOrSceneOrBigStepForward/Back`
  actions, `VideoPlayer.ParentalRatingSource` and
  `Container.Content(videoextras|videoassets)`. Forking from the Omega
  Estuary avoids all four.
- Arctic Fuse 2 (Omega branch) needs script.skinvariables, script.texturemaker
  and TMDb Helper, but not skinshortcuts.

Corrections:

- `Skin.SetNumeric` and `Skin.Numeric()` are already in Kodi 21 (Estuary 21
  uses both, `SkinSettings.xml` and `Timers.xml`), as is video extras
  management (`managevideoextras`, `ListItem.HasVideoExtras`). The Estuary map
  listed them as possibly 22-only.
- `Addons.ExecuteAddon` stopped reaching the script entry once the helper
  gained a plugin entry; dev actions go through `JSONRPC.NotifyAll` instead.
- Of the helper add-ons, only script.skinvariables is maintained (the
  official mirrors trail its GitHub releases). script.skin.helper.service has
  had no work since Nexus and isn't in the Omega mirror; embuary.helper's last
  Omega build is from 2023; colorbox isn't in the mirrors. Our own helper
  stays the plan.

The wiki's changes page covers Kodi 22 only, so "no removed controls" for
21 → 22 rests on the strings and Estuary diff above.

## The skin and helper on Kodi 21

**Yes: skin.next 0.1.0 and the helper run unchanged on Kodi 21.3.** We synced
both into the portable install, enabled them once by hand and restarted Kodi.

- The skin loads with no errors or warnings of its own in `kodi.log`: includes,
  `Font.xml`, `Timers.xml` and the custom windows. The loose `media/` PNGs draw
  (category icons, the poster mask and the glows), so no `.xbt` is needed on
  21 either.
- The helper's service starts and builds the mixed feed (15 items in under
  a second), and its plugin path fills Home's row.
- Colour extraction works on Kodi 21's Pillow 6.2.1: moving along the row
  published pairs into both slots, and the glows and swatches drew them
  through `colordiffuse="$INFO[Window(Home).Property(…)]"`. The first item
  got nothing within 2.5 s, which fits a fresh texture cache: the service only
  reads art Kodi has already cached.
- Fonts: the specimen window renders Atkinson Hyperlegible Next and Bricolage
  Grotesque, accents included, at every size, and missing glyphs show as boxes,
  as on 22.
- Modes: dark, light and the accent switch in place, as on 22. The `$VAR`
  column follows `Next.Light`, the accent reaches `[COLOR]` tags and the
  focused button, and colour entries still take literal hex only.

What we found about the tooling:

- Kodi 21's own screenshot (`Input.ExecuteAction screenshot`) kept returning
  Home after a custom window opened, though the screen and Kodi's own state
  showed the window. A Windows-side grab (PowerShell `CopyFromScreen`) shows
  the real screen, and isn't dim the way Kodi 22's captures are.
- Kodi 21 serves its web server on 8081 (Kodi 22 on 8080) but shares
  EventServer's port with 22, so only one runs at a time.

| Fonts on Kodi 21 | Light mode with a new accent, on Kodi 21 |
| --- | --- |
| ![fonts](decisions/kodi21-fonts-weights.jpg) | ![modes](decisions/kodi21-modes-accent.jpg) |

## Dialogs cast a shadow, not a glow

**Decided 2026-12-03: dialogs take a soft drop shadow, the one exception to
PLAN §4's "no drop shadows".**

In 0.34.0 the shared dialog frame was lit from behind by a glow in the
accent, as our depth elsewhere comes from glows. On screen it read as odd:
the accent is our colour for focus, and a ring of it around a whole panel
said "focused" about something that isn't a control, and fought the
focused pill inside. A dialog also has no artwork of its own, so the glow
had no content colour to carry, which is what the bias glows are for.

So a dialog casts a neutral shadow, lit from above: 24 px down, fading to
nothing 64 px past the panel and already softening under its edge
(`dialog_shadow.png`, built by `tools/brand/build_masks.sh`). It is black
in dark mode and over the player, where it has to read over the video, and
a lighter cool dark in light mode. Frames that are only a header over their
own list (the search and power menus) and Lite mode draw none. Cards, rows
and panels keep glow-lit depth.

## Menus opened inside a dialog

**Decided 2026-12-18 (0.82.10): a card's lit copy reads its own list, and
its scrim draws between the dialog and the menu.**

Inside a dialog, `ListItem` is the dialog's own item, not the focused
card's, so the copy of a season or cast card in the video info reads
`Container(5300|5400).ListItem.*` (`NextMenuCard*` in
`Includes_NextLibraryViews.xml`). Kodi stable-sorts its dialogs by zorder,
and a dialog takes 1 by default, so the menu spot window
(`Custom_1111_MenuSpot.xml`) takes zorder 1, opening after the info dialog
and so drawing over it, and `DialogContextMenu.xml` takes 2, above both.

## Kodi's stepped settings keep their carets

**Decided 2026-12-18: no option list beside a stepped setting, and no
plus or minus icons.**

Kodi draws every stepped setting, number or named option, from one
spincontrolex template (id 9). The skin can't tell those rows apart, and
can't give them a click action either: GUIControlFactory reads no onclick
for a spincontrolex. A grouplist row's place on screen isn't exposed, so a
list couldn't be placed beside it anyway. Kodi's carets stay. Our own
stepped rows (Mode, Clock) take none, since each of Kodi's carets takes
focus to step one way while our rows step forward on any press; we tried
carets on them and took them out.

## The rail's Sort by stays in Kodi's dialog

**Decided 2026-12-18: the rail's Sort by opens Kodi's selection dialog,
not a list beside its entry.**

Placing it wasn't the problem: More's entries, and the rail's own Actions
menu, are skin buttons inside their row's group, so they move with it. But
Kodi builds the list of sort methods and shows it in a separate window.
Drawing it in the row would need our own table of Kodi's methods per
content type, kept in step with 21 and 22, and add-on listings would still
need Kodi's dialog.

## Our faces draw what they lacked, at their own fraction weight

**Decided 2026-12-21 (0.83.2): we extend Atkinson and Bricolage with the
characters real metadata uses, built from glyphs they already have.**

Kodi has no per-glyph fallback, so each missing character is a box. We
audited both test libraries and every language file against each face
(the gap list stays in `.scratch/font-gaps.md`) and compose what the faces
can carry: fractions, superiors, Latin letters with one accent placed by
the face's own GPOS anchors, arrows, aliases and invisible characters.
`tools/brand/patch_fonts.py` rebuilds the shipped files from upstream at
pinned commits; the OFL allows it, as neither face reserves its name.

Fraction figures follow the face's own small figures, not its full stem:
scaled digits thin out, and designers draw them heavier than a plain
scale but still lighter than the stem. Bricolage's drawn figures serve as
components; Atkinson's missing ones come from its variable font at a
heavier weight, fitted to its drawn ¹. Figures are in the CHANGELOG.

## The fallback fontset is Kodi's Arial, chosen by the helper

**Decided 2026-12-21 (0.84.0): no Noto; the helper sets the Arial fontset
for languages our faces can't draw.**

Kodi 21 and 22 pick a fontset only from `lookandfeel.font`: the fontset
`unicode` attribute and the language add-ons' unicode flag are read and
never used (GUIFontManager.cpp, LangInfo.cpp, Omega). A font role is one
file, with no per-glyph fallback. Kodi's own `media/Fonts/arial.ttf`, a
DejaVu Sans and Droid Sans Fallback merge on every platform, covers
Greek, Cyrillic, Hebrew, Arabic and CJK at no cost to our zip, though in
one weight. Noto would look better, but CJK alone costs several MB per
region and weight, and the four regions can't share one font file.

So the helper's service watches `System.Language`, and on a change (or
with no record yet) sets Arial or Default, recording the language first
so a fontset picked by hand holds. Which languages take Arial is
`FALLBACK_LANGUAGES` in `script.next.helper/resources/lib/fontset.py`,
checked by `tools/dev/check_fallback_languages.py` against the faces and
the strings, with a threshold so a stray character in a mostly Latin
translation doesn't move it. Indic, Thai, Myanmar and Ethiopic still show
boxes, as arial.ttf lacks them too.

## The release packs its images

**Decided 2026-12-21 (0.84.3): `package.sh` packs `media/` into
`Textures.xbt` with Kodi 20's packer, and leaves the animated `.apng` files
loose beside it.**

Kodi 21 opens only format 2 of the pack; Kodi 22's own packer writes format 3
and still reads 2 (XBTF.h, XBTFReader.cpp, Omega and Piers). Ubuntu's
`kodi-tools-texturepacker` is Kodi 20.5's and writes 2, so one zip serves
both, and `package.sh` stops if a newer packer changes that.

The packer has no reader for `.apng` and skips what it can't read without
failing. `tools/dev/check_xbt.py` compares the pack with the folder, so
nothing else can go missing that way. Both Kodis look in the pack first and
then on disk (TextureManager.cpp), which is what lets the loose files work.
The dev loop keeps the loose images: `sync.sh` never packs.

## Our own Kodi repository

**Decided 2026-12-22 (0.85.0): `repository.next` points at
kodi.madebysimon.dev, which GitHub Pages serves from this repository's
`gh-pages` branch.**

The address is the part we can't take back: it is written in the add-on on
every device. On our own domain, the files can move to another host without
anyone reinstalling. The website's repository stays out of it, as each of
its pushes redeploys the site and the zips would pile up in its history.
`gh-pages` is a single commit that `tools/release/publish.sh` replaces, with
the last few versions of each zip, so a Kodi holding an older list still
finds what it names.

The page people add as a source and the files Kodi reads must not share a
folder: once Kodi has listed a web folder, it won't open a file there that
the listing lacked (File.cpp, DirectoryCache.cpp), and the page lists only
the installer. So everything else sits under `repo/`. We found this
following our own steps, which ended in "Could not connect to repository".

Kodi checks a zip against the `.sha256` file beside it and the list against
its own (Repository.cpp), so both are published. A published version must
never change content: the build stops if one would.

Kodi looks for updates once a day, unless the answer to
`repo/addons.xml.sha256` carries `X-Kodi-Recheck-After`, in seconds, from an
hour to a week. Since 2026-12-29 ours asks for six hours, so a fix doesn't
wait a day. GitHub Pages can't add headers: a Response Header Transform Rule
in Cloudflare does, for that one file, and moving the site elsewhere means
setting it again. A device follows it from its next check on.

An add-on installed from a zip has no origin, and Kodi looks for its updates
in the official repository only (AddonRepos.cpp, DoAddonUpdateCheck). So
such a copy has to be installed once from ours. Its helper comes along only
if the skin asks for a newer one than it has (AddonInstaller.cpp), so 0.85.0
requires the first helper we published. With Next as the skin in use, that
install goes through Versions, which writes over the old copy: Install
removes it first (GUIDialogAddonInfo.cpp, OnInstall), and Kodi can't draw
its next question.

While an update runs, nothing may open the old skin's `Textures.xbt`, as
Windows can't move a folder with an open file. Any picture with a plain
path does (GUITextureManager::HasTexture); one with an `image://` path
doesn't.

## The pointer lights cards, and never moves the page

Kodi focuses whatever is under the pointer, on every mouse move and as a
finger lands, and unfocuses it when the pointer leaves. Our pages of rows
took their position from the focused row, so hovering slid the page, which
put another card under the pointer, and so on. Read in the source of 21 and
22, and measured on both.

- **The page keeps a place of its own**, a property of Home's window:
  `Next.Home.Row`, `Next.Search.Row` and `Next.Info.InRows`. The rows'
  `<onup>` and `<ondown>` set it as they move focus, so only the keys, the
  wheel and swipes change it. We didn't ask instead whether the pointer
  shows (`Window.IsActive(10099)`): Kodi updates that a frame after the
  event, so the first hover and the first key would each count as the other.
- **The wheel and swipes focus a hidden button** (`NextPageStep`), through
  the helper's keymap. Its `<onfocus>` puts focus back on the page's row and
  presses Up or Down, so hidden rows are skipped as for the keys, with no
  Python run per notch. A keymap can't click a skin button or run a
  condition, but it can move focus. Kodi hides the pointer on a wheel mapped
  this way, until it moves again.
- **A row that empties under the page hands its place to the next one**
  (the helper's `page_row.py`), as focus can't tell us any more.
- **The helper paces the wheel** (`wheel.py`): a row per notch, 200 ms apart
  at the closest, and one row per trackpad scroll, however long it glides.
  Kodi drops an event's size, so only a crowd of them tells a trackpad. The
  skin can't count them: it sees one only when focus moves, every 40 ms or
  so. Through the helper a step takes a median 46 ms against 31 for the
  keymap focusing the button itself, which we accept. That takes a 20 ms wait
  in the helper's loop, as Kodi calls back only between waits; with no pointer
  about it waits 100 ms.
- **Faded controls step off the screen**, as Kodi hit-tests what it draws at
  zero opacity. That slide takes 1 ms: Kodi never reverses a delayed slide
  of zero length.
- **Two things that take focus never overlap for the pointer.** Kodi leaves
  focus on a control while the pointer is inside it, even with another on
  top, and then sends no focus back to it, so `Control.HasFocus` keeps naming
  the one on top. That left the rail's More list open over the content, a
  rail row lit, and a library's first hovered card without its ring. So a
  row's list ends where its pager starts, and the closed rail takes the
  pointer only on its glyphs.
- **The open rail has no gaps**: its rows meet each other and the menus beside
  them, since the content behind would take the pointer and close it. More
  and Actions open with the pointer on them.
- **Beside an open rail or jump bar lies a button that only closes it**
  (`NextRailOutside`), or a tap would open the card under it. The pointer closes
  it by arriving, since hovering is what opens the rail; a finger shows no
  pointer (`Window.IsActive(10099)`), so its tap does. It leaves 200 ms after
  they close, for a tap that comes late.
- **Pages with no rail have one way out, in their bar**: the mark, Home's button
  on the rail, on those that open from Home, and an arrow back on those under
  another page. It comes in while the bar has focus and pushes the left side
  over. A bar of only a title takes focus from the pointer alone, since Up
  from the lists under it already wraps; where it has buttons, a remote
  reaches the way out too.
- **Looks inside a bar ask its groups for focus**, not `Control.HasFocus`: the
  invisible reach behind the bar's controls overlaps them, and a group's
  answer stays true to where focus is.

### Touch

Read in the source of 21 and 22, after trying the skin on an Android phone.

- **A grouplist claims every drag that starts in its box**, empty or not, even
  when it can't scroll. The library's rail is 1500 px wide so as not to clip
  its menus, and it swallowed the drags meant for the list under it. Its
  `<hitrect>` is now the closed rail's column. That limits only what the
  grouplist takes for itself: its rows and menus still take the pointer. The
  info pages had two more: the invisible row that places their More menu, and
  the menu's own list, which `allowhiddenfocus` keeps touchable while hidden.
  `.scratch/touch/overlaps.py` lists what lies over each window's lists.
- **A long press is Kodi's own RightClick, not our script.** As a finger lands,
  Android asks Kodi which gestures the control takes, and until the touch
  ends that keeps the list from selecting what is under the finger. Only an
  action of Kodi's carries the finger's place, and a script gets none, so ours
  opened the menu of the item focused before. RightClick selects the item
  pressed, and opens the menu if it was selected already: so the first press
  lights a card and the second opens its menu. The menu stands beside the
  card because the service notes the card while it has focus, as it did for
  the Resume menu. No control can take that query in the list's place, and a
  keymap runs one action per gesture. We didn't have the helper guess a press
  from the selection moving, as a tap on a slow item looks the same.
  A press where nothing has a menu goes back, a row's pagers included.
- **A touched device is one that has sent a flick** (`touch.py`). Kodi tells a
  skin nothing about touch, and "Android" would include TVs, which would pay
  for a note at every card. A remote can't flick, so our keymap reports the
  first one and a skin setting (`Next.Touch`) keeps it. Up and down on Home,
  Search and the video info don't count, as they turn the page without a stop
  at the helper. Until one does, and always in the info pages, a menu opens in
  Kodi's place.
- **On a touched device we focus each settings row again.** A touch moves focus
  without telling the row that had it, and Kodi clears only rows in sight
  (CGUIControlGroupList::UnfocusFromPoint), so one dragged out of view came
  back lit beside the new one. SetFocus by id clears all of a list's rows. We
  know Kodi's own rows by their ids, which are below zero.
- **Flicks turn the text viewer's pages**, as Kodi's text boxes take no drags.
- **What shows beside a list of rows follows the last row focused, not focus.**
  A finger takes focus away as it lands (CGUIWindow::OnMouseAction), a frame or
  more before its tap counts. The skin settings' accent swatches showed while
  one had focus, so they were gone by the second tap. The page now keeps its
  row in a property (`Next.Settings.Row`), as Home does.
- **The bar's order moves by two taps**, one on a row's handle and one where it
  goes, not by a drag: Kodi's list would take the drag for a scroll. Our dialogs
  in Python listen in `onClick`, which gets Select, clicks and taps alike;
  `onAction` sees a tap only as a mouse click.

What Kodi doesn't give us: Windows reports no vertical swipe over a row, so
the page's chevrons cover it. Library windows, the guide and dialogs keep
Kodi's own panels, which scroll under the pointer without moving to it.

## The jump bar reads the list on show

**The helper fills the bar from the view's own items when Right asks for it,
rather than from the library.**

- Kodi gives each item's sort letter (`ListItem.SortLetter`), taken from the
  current sort: articles, sort titles and filters are already in it, and the
  index is the one `SetFocus(id,index,absolute)` takes, ".." included. A
  JSON-RPC query would have to copy Kodi's sort and filters to number items.
- We read every item instead of searching for each letter's start: it is quick
  (CHANGELOG, 0.90.0), and an item out of place can't mislead it.
- Only the letters present show, so scripts other than Latin get theirs, with
  room for two alphabets in one list. A script with more first letters than
  that, as Chinese, shows every nth. Decades are plain numbers, so they need no translation.
- The open bar is the rail's panel on the other side, scrim included. Bare
  letters in the margin, our first version, looked adrift, and to fit them all
  they had to be small. Closed, the panel is off the screen, not hidden, as Kodi
  updates no button inside a hidden group and we need one ready to focus.
- The tab says it was clicked, where Right relies on the view's focus: Kodi takes
  focus from what a finger taps. The panel's glyph takes focus too, or the first
  move of the mouse after clicking the tab would land on nothing and close it.
- Select jumps, and moving along the bar doesn't: Kodi moves a list to an item
  only by giving it focus.

## The site shows the skin by itself

**The page's What's new and its film are made from the project, not kept by
hand.**

- What's new is the ten latest changelog entries that open with a bold
  sentence. The add-ons' own `<news>` is too short to hold ten, and an edit to
  it needs a new version. A list of its own would drift, so the build stops
  when the newest release has no such entry. What we haven't tried on a
  device, as touch, takes none.
- The TV plays a film that `tools/release/film.py` records from Kodi, and no
  footage of a real film is in it. It records Kodi's window on the main
  display: on our second one, wired to the laptop by HDMI, Kodi has drawn only
  25 frames a second, for a reason we haven't found. The film ends on Home,
  unseen, because Windows sends no frames of a still page and the recorder
  then neither stops nor times its end right.
- The still under the film is hidden once that plays. At 125 % and 150 %
  scaling the browser rounds the two to pixels apart, and it showed as a line
  at the edge; `object-fit` changes nothing there.

## Every canvas we declare is laid out for

**Yes: the skin fills each shape in `addon.xml`, by its edges first and by
generated numbers where edges can't say it.**

- The narrow shapes aren't narrow: 4:3, 3:2 and 16:10 are 1920 wide and
  taller. So pills and bars have at 4:3 the room they have at 16:9, and we
  didn't trade labels for glyphs. What broke was wider than 16:9, where rows,
  the library and its clock stopped at 1920, and what was placed from the top
  on a tall canvas: the player's controls.
- Kodi takes `<left>` with `<right>` and no width, the same on 21 and 22, so
  most of the skin needs no condition.
- Three things need numbers: a row's right pager, the whole columns the Grid
  takes, and the context menu's place, as Kodi centres it on the list. They
  are generated from `addon.xml`'s sizes, and picked by `Skin.AspectRatio`.
  Kodi names the closest shape there, so a screen that isn't exactly one, as
  1366x768, finds its place too; the height we worked out from the screen's
  pixels before didn't.
- The Grid gives a wide canvas more columns, and the info panel the rest. The
  List keeps its rows and widens the panel up to 860 px, a comfortable line.
  Settings keeps its four tiles a row at the left margin.

## What Home costs at rest

**Nothing that can't be seen may animate, and far rows step out.**

- Kodi draws the whole screen again whenever anything on it changed. The
  hero's push-in went on under the rows, faded to nothing: resting on a row
  took 18 % of a laptop core, and 7 % once it hides (Kodi 21, both at the same
  frame rate). Settings, at rest, takes 3 %.
- A grouplist works through all its children on every frame, on screen or not
  (`CGUIControlGroupList::Process`). Home's page is one, so a filled row far
  from the page's own hides its list, never its group, which holds the row's
  room and is what the other conditions ask about. An empty row stays, as a
  hidden list doesn't load.
- Under the hero the page still draws every frame, for the push-in and the
  running dot. That is the design's own motion, and Reduce motion and Lite
  drop the push-in.
- Kodi draws a full-screen layer even when an opaque one covers it, a playing
  film included. Home's backdrop covers everything, so Home has no video
  window and no layer under its room colour. A film plays on without one.
- Under an info dialog, which draws the whole backdrop itself, the window's own
  steps out while nothing plays behind (`NextCoveredStepsOut`), by a fade to
  nothing in no time. Kodi doesn't draw a control whose own animations leave it
  at zero opacity (`m_isCulled` in GUIControl.cpp, 21 and 22) but goes on
  processing it. So its pictures stay loaded and its two slots in step, where a
  hidden group would play a stale crossfade as the dialog closes. For the same
  reason the idle slot costs nothing at rest: hiding it would save nothing.
- A picture that fades alone inside a visible group is skipped too, but an
  animation that never ends keeps Kodi drawing the rest of the screen, so that
  one must hide.
- A label with `<scroll>true</scroll>` stops after three rounds by itself
  (`SetScrollLoopCount` in GUIListLabel.cpp and GUILabelControl.cpp).
- Kodi's share of our laptop's graphics card can't compare two versions: the card
  changes speed, and one version read 8 % and then 27 %. To see whether a layer
  is drawn, put a hundred more where it is; to see what it costs, use a TV
  ([development.md](development.md), "Test builds on a TV").
- On an Android TV a page's cost is its backdrop: hidden, a frame of Movies takes
  the GPU 4 ms in place of 25, where 60 a second leave 16.7. The cards' own
  layers don't show in the figures. A full-screen layer that blends costs 2 to
  5 ms, and twice that during a crossfade, which draws both slots.
- So the room and the two bias glows are one picture, baked by the helper for each
  pair of colours (`glows.py`; `tools/dev/check_glows.py` holds it to the skin's own
  layers). It stretches from 480x270 without showing. Three things we turned down:
  baking the fanart in as well (a decode per title, and a softer fanart); one glow
  layer whose tint moves, as its two glows would still blend on every frame, and
  `fadediffuse` takes its colours when the window loads; and smaller layers, as each
  glow reaches across some 70 % of the screen.
- The library's three pools of room were layers over everything else. They are in the
  pictures under them now (`tools/brand/build_room_masks.py`): the helper mixes room,
  at its share w, into the library's glow, and the fanart's mask takes w off its light.
  The glow has to stay solid: a mask on it, with room showing from below, cost more than
  the three layers. With a fanart at alpha a, the glow mixed that way is exact where none
  shows, and so halfway between two. Taking all of w off the fanart's alpha leaves
  a·w·(1-w) too much glow; taking it all off its colour leaves a·w too little room. Dark splits it
  60 to 40, where the two cancel out on our hues; light takes it all off the alpha, as
  its room is bright. `tools/dev/check_glows.py` compares both ways on every canvas.
- The glows have two slots, the second over the first. Crossfaded, both are see-through
  halfway and a quarter of the room shows through, which dims the page for a moment.
- Every page keeps the other kind of glow loaded too (`NextGlowKept`), as Home and the
  info dialogs show one and the library the other. Loaded only as the page opened, it
  was missing from the first frames.
- Two fanarts never show at once, so a TV never blends two full screens: the old one
  fades out, then the new one in, and the glow alone shows between them. The fanart has its own slots
  (`Next.Fanart.Slot`) beside the glows', as the helper publishes a title twice
  when its fanart is still downloading, the second time for its colours. That
  flip moved the same picture to the other slot, which a crossfade hid and turns
  showed as a second fade.
- Lightness and saturation are pinned, so a pair is two hues. In steps of 15 degrees
  they are finite, and most titles find their picture already baked. The pictures go
  in `special://temp`, which Kodi never copies into its own image cache
  (`CTextureCache::IsCachedImage`, 21 and 22): anywhere else they would pile up there.
- Kodi wraps a textbox's text again for every copy of it, on the thread that
  draws. A long plot takes a TV about 18 ms a copy, so our first
  fade, 17 slices with a copy each, froze it for a third of a second as focus
  reached a title.
  On Kodi 21 it measures the line again from its start at every character, over
  the whole text, shown or not (`CGUITextLayout::WrapText`); 22 goes word by word.
  A label without `<wrapmultiline>` never wraps: it breaks at `[CR]` alone and
  measures each line once. So a copy costs next to nothing when its lines are
  already known.
- So the helper finds the lines of each plot that fades (`plots.py`) and labels draw them
  (`Includes_NextPlot.xml`). `tools/dev/check_plots.py` holds it to a port of Kodi 21's
  wrapping: each letter's width in the font, rounded to a whole pixel of what Kodi draws, and no
  kerning. We preferred it to ending the cut in "...", which needs the same lines and
  loses the melt. A label draws only as many lines as its own height holds. The
  rounding follows the size Kodi draws at (`xbmcgui.getScreenHeight()`), as
  `System.ScreenHeight` names the screen's: a 4K TV's Kodi often draws at 1080p.
- Each place has its own slot of properties, as a dialog and the page under it can show
  the same item at two widths. The info pages' is filled from the focused item, before
  the page opens. Home's slides carry theirs, as the helper builds them.
- Kodi wraps a hidden textbox's text too, unless a group around it is hidden
  (`CGUIControl::UpdateVisibility` ends in `UpdateInfo`). So a fallback beside the lines
  must share their textbox or sit in a hidden group.
- The helper takes the plot's width from the canvas, never from the control: reading it
  with `xbmcgui.Window(id).getControl(id)` as focus reached a title hung Kodi 21, each of
  the three times we tried, and it then closed. We didn't look for why.
- Kodi 23's `groupmask` (`CGUIControlGroupMask`, read on master, 23.0 alpha 1)
  clips to a rectangle with hard edges, turned or not. It can't fade a text; it
  could only replace the grouplists that cut the fade's slices.
- A control inside a hidden group keeps the visibility it had: Kodi doesn't ask
  its condition again until the group shows, so for that frame others read the
  old answer from `Control.IsVisible`.
- Compare CPU, not `System.FPS`: the label keeps its last value when nothing
  is drawn. Where something always moves, as under the hero, the label stays
  current, and on a fast display it tells two versions apart.

## A control hides with one animation

**A control takes one Hidden animation. Where two settings want different ones,
a conditional include picks which loads.**

When a control shows again, Kodi undoes the first Hidden animation it lists,
without asking whether that is the one that ran (CGUIControl::QueueAnimation, 21
and 22). A second one that faded the control out stays applied: it is there,
takes focus, and is clear. Conditions on the animations don't help, as Kodi skips
them for this. Where the state decides at run time, as the rail's menus waiting
for a pointer, the extra fade is a Conditional one, which undoes itself.
`tools/dev/check_animations.py` finds a second.

## An open window waits for the next, and Lite cuts

**A full window opens with an animation and never closes with one; dialogs do
both. In Lite no window, page or card animates.**

- Kodi plays a window's close animations, each control's included, before it
  builds the next one. With a fade, the screen is empty while the library loads;
  with none, the old window stays until the new one draws. `check_animations.py`
  finds a full window that closes with one.
- An animation right under `<window>` plays whatever its `condition` says, so
  what a setting drops there is chosen by a conditional include
  (`NextWindowOpenClose`). `tools/dev/check_animations.py` finds a condition
  there.
- The backdrop's picture has a `fadetime` of 1 rather than 0: with one, Kodi
  holds the old picture until the new one has loaded.

## The service sits out a skin switch

**While Kodi switches to our skin, the helper's service reads nothing of its
windows, from the skin's load until two seconds after Home is in.**

- Kodi reads an info label for Python without its GUI lock (getInfoLabel in
  ModuleXbmc.cpp, 21), while its main thread may be loading Home. Another skin's
  helper (script.copacetic.helper, pull request 536) crashed Kodi 22 this way
  after Yes on "Keep this skin?", and stopped once its reads waited.
- We did this on a report of the same moment, a crash on a Shield with Kodi 21.2,
  without reproducing it. Kodi has a crash of its own there, in the add-on
  browser (xbmc issue 27552), so ours may not be the cause.
- `Startup.xml` tells the service when Home has loaded: Kodi runs its two
  `<onload>` actions in order, and the first returns once Home is in. Without
  word, the service starts after 30 s.
- It covers a switch, not a reload of our own skin, nor Kodi's start.

## The service reads Kodi once a tick

**The helper's service asks Kodi all it wants to know in one JSON-RPC batch at the
top of a tick, and works from the answers (`reads.py`).**

- `xbmc.getCondVisibility`, `getInfoLabel` and a window's `getProperty` each wait
  for the lock Kodi draws under. On a slow box a service that asks them one by
  one, many times a second, leaves Kodi few frames just after a key. Kodi
  answers `XBMC.GetInfoBooleans` and `XBMC.GetInfoLabels` on its main thread, a
  whole list in one go.
- The batch is what the thread asked in the last ticks, so nobody keeps a list.
  A new question is read directly and joins the next batch.
- Labels are of one moment, and conditions of another up to a frame later, as
  Kodi takes the two calls one after the other. Labels come first: a dialog
  that blanks an item's label is then already known by the condition.
- An item's label and its art are asked together (`reads.labels`, `reads.fetch`),
  as a direct read is newer than the batch and could be another item's.
- What acts on an answer looks again first: before moving focus (`reads.still`),
  before taking a property of ours for wiped (`reads.wiped`), and before a menu's
  note counts as whole (`menu_anchor.Armed`).
- `$VAR` labels stay direct, as the batch can't resolve them. So do the
  scripts, the update screen, which has to notice while Kodi's main thread is
  held up, and touch, which asks seldom.
- A batch waits for Kodi's next frames, so the main loop takes that off its pause.
- Once the answers have been the same for a few seconds, a tick comes once a second
  (`reads.rest`). What wakes it early is one direct read: a batch has Kodi go over the
  whole page to answer.
- Compare Kodi's load at rest on the same card, with a title that fits: a long one
  scrolls, and draws all the time. On Home, the helper off hides the rows.

## A row's title takes the room its columns leave

**In lists, titles and columns overlap on purpose, and Kodi trims them.**

- Kodi has no flexible layout: a label is as wide as we say or as its text, and
  nothing takes the rest. Inside a list there is an exception. Where a
  left-aligned label and a right-aligned one overlap, Kodi measures both and ends
  the first 20 px before the other's text (CGUILabel::CheckAndCorrectOverlap, the
  same on 21 and 22). Widths by the kind of value, a duration or a size, were our
  first try: more conditions, and wrong for everything else.
- It works only between siblings in a list's layout, so `NextListTitle` puts its
  labels beside the columns, and the row behind a context menu
  (`Custom_1111_MenuSpot.xml`) is a list of one item.
- When both texts are long they meet halfway between the title's right end and the
  column's left, so a column's box starts well left of its text: far enough that
  its widest value stays whole beside any title. `tools/dev/check_rows.py` does
  the sums, spaces included; our first boxes forgot those and cut the year.
- Texts that just miss each other aren't overlapping, and Kodi would leave them
  touching. The values start with three no-break spaces, which count as text.

## Small limits we leave to Kodi

**Looked into while polishing, and left as they are.**

- The guide's first time label clips at the left edge once the ruler scrolls.
  Ruler items sit on the ruler unit's boundaries while the grid starts on any
  5-minute block, so the first one starts left of the programmes and the
  grid cuts it. The grid exposes no scroll offset, so a skin can't hide the
  cut label; Estuary clips the same way.
- "Restart Kodi" is in the power menu on Linux only. Kodi's RestartApp quits with
  a code of its own and leaves the restart to whatever launched it: `kodi.sh`
  does it, on CoreELEC and LibreELEC too, and nothing does on Windows, Android
  or webOS.
- Some add-ons' backdrops leave bars above and below. Ours scale to fill the
  screen and crop the rest, so the bars are part of the add-on's own fanart.
  Only the view-fanart window (`Custom_1104`) keeps a picture's shape, as it
  means to show the whole picture.
- Kodi 21 needs small copies of wide art for clean cards, which the helper
  makes as lists show them. We don't raise `fanartres` in
  `advancedsettings.xml`: backdrops share that one copy and would go soft,
  for about half the gain on the cards. A "Prepare artwork" pass over the
  whole library isn't worth it for one version, as Kodi 22 decodes to the
  size the card asks for (CGUITexture, CImageLoader).
