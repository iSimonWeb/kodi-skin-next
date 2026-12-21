# Kodi skin "Next": plan

Status: agreed direction, 2026-11-29. Working name **Next**, addon id
`skin.next`, renamed before the first public release (see §10).

We are revamping Estuary, Kodi's default skin since v17, into a modern,
content-driven skin for **Kodi 21 "Omega" and Kodi 22 "Piers"**. The library is
the star: the chrome stays neutral and the artwork brings the colour.

Companion notes:

- [research/kodi-skinning-capabilities.md](research/kodi-skinning-capabilities.md):
  what the engine can and cannot do, and the helper add-ons that fill the gaps.
- [research/estuary-map.md](research/estuary-map.md): how stock Estuary 22 is
  built (windows, widgets, colours, OSD, settings, fonts).

---

## 1. What we are building

| | |
| --- | --- |
| Subject | A 10-foot media-centre UI driven by a remote (D-pad, OK, Back, Info, Menu). |
| Audience | People on a sofa, 2–4 m from a TV, browsing their own library. |
| Primary job | Get to something worth watching in as few presses as possible, and make the library feel alive. |
| Targets | Kodi 21.x (`xbmc.gui` 5.17.0) and Kodi 22 (5.18.0, ABI-compatible with 5.17.0). |
| Must have | Hero of recently added items, horizontal rows by category, minimal player with bottom gradient, light and dark modes, a user-picked accent that also recolours the Kodi mark, smooth and meaningful motion. |

### What we know about the dev machine

- Kodi **22.0-RC2** from the Microsoft Store on Windows 11, driven from WSL.
- Userdata is virtualised by the Store package at
  `/mnt/c/Users/<you>/AppData/Local/Packages/XBMCFoundation.Kodi_4n2hpmxwrvr6p/LocalCache/Roaming/Kodi/`
  (`addons/`, `userdata/`, `kodi.log`). Kodi reports it as
  `C:\Users\<you>\AppData\Roaming\Kodi\`.
- The app (stock Estuary included) is readable at
  `/mnt/c/Program Files/WindowsApps/XBMCFoundation.Kodi_21.90.952.0_x64__4n2hpmxwrvr6p/`.
- The video and music libraries live in a **shared MariaDB server on the NAS**
  (`userdata/advancedsettings.xml`). That gives us a real, populated library to
  design against. It also means userdata never goes into this repo: it holds
  database credentials.
- TMDb (movies and TV) scrapers are installed. No skin helper add-ons yet.
- Node 26 is installed through nvm (`~/.nvm/versions/node/v26.13.1/bin`).
  Non-interactive shells don't load it, so tools call it by path.

### The live v21 database must stay untouched

Android devices in the house still run Kodi 21 against the same NAS. Kodi
suffixes database names with the schema version and migrates by **copying**:
on first start, Kodi 22 here copied `KodiVideos131` → `KodiVideos150` and
`KodiMusic83` → `KodiMusic84` (from `kodi.log`). The v21 databases
(`KodiVideos131`, `KodiMusic83`) are the live ones the Android devices use.

So **a Kodi 21 test install must never get the NAS `advancedsettings.xml` as
is**: it would connect straight to the live databases, and library scans,
clean-ups or watched-state changes made while testing would land on every
device. Safe options, in order of preference:

1. Point the test install at a **cloned schema** under a different name
   (`<name>KodiVideosSkinTest</name>` → Kodi uses `KodiVideosSkinTest131`),
   created with a dump of `KodiVideos131` restored under the new name. The
   clone is a one-off write on the NAS, done only after we've agreed on it
   together.
2. No MySQL at all: local SQLite, populated from a library export.

Either way, the test install's `advancedsettings.xml` is written by us and
checked before Kodi 21 first starts.

---

## 2. What a Kodi skin can and can't do

The short version of the research note, and what each point means for us.

| Engine fact | Consequence for the design |
| --- | --- |
| Everything is XML on a fixed 1920×1080 coordinate canvas, plus PNG/JPG textures. **No SVG**, and no CSS-like layout. | Every visual is either a texture, a solid fill, or a label. We pre-render gradients, masks, glows and logos as PNGs (see `tools/brand/`). |
| Animations: fade, slide, zoom, rotate, with tween curves (cubic, sine, back, elastic…) and easing, on focus, visibility, window open/close and conditions. | Smooth motion is possible. We have to choreograph it explicitly per control, so the motion spec (§4.5) has to be precise. |
| `colordiffuse` tints a texture with any colour, including `$INFO[Skin.String(...)]` and window properties. | A user accent is cheap: white PNG + tint. The Kodi mark is already split into a tintable icon layer and a text layer. |
| No blur, no backdrop filter, no dominant-colour infolabel. | Colour-from-content needs a helper service: **our helper add-on** extracts a colour pair from the fanart Kodi has already cached. We design around blur: the backdrop is a colour gradient under translucent fanart. |
| A colour change through `colordiffuse` is instant; only alpha and geometry tween. | Colour transitions need a crossfade trick (two layers, alternating). This is a Phase 0 spike. |
| Rounded corners via `diffuse` masks on textures. | Rounded posters and cards are fine. Rounded *outlines* need their own border textures per radius. |
| Labels: font, size, colour, shadow, scroll, alignment, upper/lower case. **No letter-spacing, no per-word styling, no variable-font axes.** | Type personality comes from the typeface and size, not from tracking tricks. We bundle static weights. |
| A window must exist in the skin for Kodi to open it: there is no fallback to another skin. | We start from a complete skin (Estuary) and replace it screen by screen, so nothing is ever unreachable (§6). |
| Home widgets can come straight from library paths (`videodb://`, smart playlists) without add-ons. | Most rows need nothing extra. The add-ons we require (§5) add colour and the mixed hero feed, and the screen never waits on them. |

**Verdict:** we can customise the whole UI. Every screen is ours to redraw. The
limits are about how we draw (pre-rendered textures, explicit animation), not
about what we can put on screen.

---

## 3. How we work: a "Kodi-honest" web prototype first, then Kodi

We recommend **both, in that order, for the first screens only.**

1. **Web prototype** (`prototype/`) for Home, the player OSD, light/dark and
   the accent picker. Iterating on design takes minutes in a browser and
   minutes-per-change in Kodi. It also gives us something to review together
   and share.
2. **Kodi itself** for everything after that. Once a screen is built in XML,
   Kodi is the source of truth and the prototype is only a sandbox for screens
   we haven't designed yet.

The prototype stays "Kodi-honest", so nothing we design is untranslatable:

- A fixed 1920×1080 stage, scaled to the browser window, with overscan-safe
  margins.
- Keyboard D-pad navigation (arrows, Enter, Backspace for Back, `i` for Info,
  `c` for Context menu). No mouse-only affordances.
- Only Kodi primitives: images, solid fills, PNG masks, pre-rendered gradients
  and glows, labels without letter-spacing. No CSS blur: Kodi has none.
- Animations limited to fade, slide, zoom and rotate, using easing curves
  matched to Kodi's tweens. Each animation is noted with its Kodi equivalent.
- Real data: a small Python script pulls the library over Kodi's JSON-RPC
  (webserver enabled in Kodi settings) into `prototype/data/library.json`,
  with artwork cached locally. The prototype then works offline, and
  personal library data stays out of git (the cache is gitignored).
- **Vite with vanilla JS/CSS, no framework.** Hot reload keeps the review
  loop fast while we iterate together. No component library: the prototype
  has to stay as close to Kodi's primitives as the skin itself.

### Kodi dev loop (Phase 0 sets this up)

- `tools/dev/sync.sh`: rsync `skin.next/` into the Store package's
  `LocalCache/Roaming/Kodi/addons/skin.next/` (loose PNGs, no XBT during
  development).
- `tools/dev/reload.sh`: reload the skin remotely. JSON-RPC has no generic
  builtin call, so the helper's service runs `ReloadSkin()` when it gets a
  `JSONRPC.NotifyAll` from `reload.sh` (Phase 0 chose this; `Addons.ExecuteAddon`
  stopped reaching the script entry once the helper gained a plugin entry).
- `debugging="true"` in `addon.xml` while developing (Kodi's on-screen control
  inspector), turned off for release.
- `kodi.log` is tailed for skin errors after each reload.

---

## 4. Design direction: "Bias light"

**The idea.** Home-theatre people put a soft light behind the TV so the picture
seems to spill onto the wall. Our skin does the same with the library: the
focused artwork spills its colour onto the UI. The interface itself is quiet,
neutral and typographic. All colour comes from the content, plus one accent
the user picks for interactive state.

This is the one bold thing. Everything else stays disciplined.

### 4.1 Colour tokens

Neutral bases, cool rather than warm, so artwork colour reads true over them.

| Token | Dark | Light | Use |
| --- | --- | --- | --- |
| `room` | `#14151B` | `#EDEFF3` | Window background |
| `seat` | `#1E2029` | `#FFFFFF` | Raised surfaces: dialogs, OSD panels, cards without art |
| `screen` | `#F2F3F6` | `#15161C` | Primary text |
| `dim` | `#9A9DAB` | `#5D6070` | Secondary text, inactive icons |
| `line` | `#2C2F3A` | `#D5D8E0` | Hairlines, unfilled progress track |
| `accent` | user pick, default `#30AEE0` | same hue, darkened to keep 4.5:1 on `room` | Focus, progress fill, toggles, the Kodi icon |
| `bias` | the fanart's dominant colour from our helper (`Window(Home).Property(Next.Bias)`), falls back to `accent` | same, at lower opacity | The gradient behind focused content, hero wash |

- **Accent choices**: a curated set adapted from Estuary's 13 colour themes
  (Kodi blue as the default, plus teal, violet, rose, gold, chartreuse and
  others) and a free hex entry. Each preset carries a light-mode variant, so
  contrast holds in both modes.
- **The player is always dark**, in both modes. Video owns the screen.
- **Mode switch**: Dark, Light, or Auto. Auto goes light at local sunrise and
  dark at local sunset. Kodi has no OS dark-mode signal, so our helper add-on
  computes the solar times offline from a location (taken from the weather
  location or set by hand) and flips the mode (§5).

### 4.2 Typography

Kodi bundles its own fonts, and legibility at 3 m decides everything.

- **Display: Bricolage Grotesque** (OFL). A grotesque with real character in
  the heavier weights. Used for row titles, hero fallback titles, window
  headings and big clock digits. Static SemiBold and ExtraBold cuts.
- **UI and body: Atkinson Hyperlegible Next** (OFL, 2025). Designed by the
  Braille Institute for distinguishable letterforms. Used for metadata, plots,
  settings and lists. Regular, Medium and Bold cuts.
- **Titles prefer artwork over type**: the hero and info screens show the
  item's **clearlogo** where one exists, and fall back to Bricolage. The
  library's own lettering is the most characteristic type we can show.
- **Second fontset** "Arial-based" falls back to the system font for CJK and
  other scripts, as Estuary does.
- **Scale** (px on the 1080 canvas), roughly a 1.25 ratio: 22 small meta ·
  26 body · 32 list item · 40 row title · 56 window heading · 88 hero fallback
  title · 120 big clock. The OSD's times and clock stay at 32, under the
  video rather than over it. Line length capped near 60 characters for plots.

### 4.3 Layout

Canvas 1920×1080. Safe margins: **120 px** left and right, 72 px top and
bottom. Content is left-aligned on one vertical axis at x=120.

Home, at rest:

```
┌────────────────────────────────────────────────────────────────────────┐
│ ◆KODI   Home  Movies  TV shows  Music  Live TV  Add-ons      ⌕  ⚙ 18:22 │ top bar, 96px
│                                                                        │
│  [ clearlogo ]                                  full-bleed fanart,     │
│  2024   2 h 12 m   ★ 7.8   4K  HDR              slow push-in, bias     │
│  Two lines of plot at most, never more                light behind it  │
│  than sixty characters per line…                                       │
│  ( ▶ Play )  ( Details )                                               │
│  ▬ ▭ ▭ ▭ ▭    slideshow progress                                       │
│                                                                        │
│  Continue watching                                                     │
│  [▮▮▮▮▮▮▮] [▮▮▮▮▮▮▮] [▮▮▮▮▮▮▮] [▮▮▮▮▮▮▮]   ← first row peeks in         │
└────────────────────────────────────────────────────────────────────────┘
```

Home, after pressing Down into the rows. The hero hands off: it slides away,
the top bar compacts, and the background becomes a gradient in the focused
item's bias colours under its fanart, slightly transparent.

```
┌────────────────────────────────────────────────────────────────────────┐
│ ◆  Movies                                                         18:22 │ compact bar
│                                                                        │
│  Recently added movies                                                 │
│  ╔═══════╗ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐ ┌──                  │
│  ║ focus ║ │     │ │     │ │     │ │     │ │     │ │                    │ posters 2:3
│  ║ ×1.08 ║ │     │ │     │ │     │ │     │ │     │ │                    │ 216×324
│  ╚═══════╝ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └──                  │
│  Title of focused item · only the focused card is labelled             │
│                                                                        │
│  TV shows                                                              │
│  ┌───────────┐ ┌───────────┐ ┌───────────┐ ┌───────────┐ ┌──            │ landscape 16:9
│  └───────────┘ └───────────┘ └───────────┘ └───────────┘ └──            │ 400×225
│  Radio                                                                 │
│  ┌────┐ ┌────┐ ┌────┐ ┌────┐ ┌────┐ ┌────┐ ┌────┐                      │ square 1:1
└────────────────────────────────────────────────────────────────────────┘
```

- **Top navigation, not a side rail.** The hero gets the full width, and Left
  and Right stay free for moving along rows.
- **Card shapes follow the content**: posters for films, landscape for
  episodes and continue-watching, square for albums, radio and channels. Each
  shape has its own corner radius (posters 14, landscape 18, square 14,
  buttons fully round, panels 28). One radius on everything is a template
  tell.
- **No drop shadows.** Depth comes from the bias glow and from scale. The
  one exception is dialogs (decided 2026-12-03, see
  [decisions.md](decisions.md)): a dialog floats over a window it has no
  colour of its own to glow from, so it casts a soft neutral shadow, lit
  from above.
- **Metadata as discrete tokens** (year, runtime, rating, media flags such as
  4K, HDR and Atmos from Kodi's stream info), spaced apart rather than joined
  with separators.
- Row titles in sentence case, with no eyebrow labels or all-caps.
- **Empty states are centred on the screen**, as Home's is (`Home.xml`
  3210): a display title, a dim line of what to do, and a centred row of
  pills under it, at Home's heights, whatever the window's own heading.

**Player OSD** (always dark):

```
┌────────────────────────────────────────────────────────────────────────┐
│                                                                  18:22 │ clock only while OSD is up
│                                                                        │
│                         (video)                                        │
│░░░░░░░░░░░░░░░░░░░░░░░░░ bottom gradient, 0→80% black over 440px ░░░░░░│
│  [ clearlogo / title ]                                                 │
│  S02 E05  The episode title                                            │
│  00:42:27                                                     -1:12:03 │ times above the bar's ends
│  ━━━━━━━━━━━━━━━━━━━━━━━━●───────────────────────────────────────────  │ accent fill
│  (⏸) (■) (⏮) (⏭)                                         (CC) (★) (⚙) │ play/pause 88, others 72
└────────────────────────────────────────────────────────────────────────┘
```

- A pending step seek lifts the times and the item 40 px, so its offset
  label sits just above the bar over a dot marking the target.
- Pause shows the same layout plus the plot, dimming the video slightly.
- The seek bar alone (DialogSeekBar) appears for quick skips without the full
  OSD.

**Other screens** borrow their layout, not their look, from the references:
settings as a few large category tiles over a soft background (settings-inspo; the reference images live in `.assets/`, outside git),
and Live TV as three columns: groups, channels, now playing with fanart and a
progress bar (livetv-inspo).

### 4.4 Focus: the most-used element

- **Focused card**: zooms to 1.08, gets a 4 px accent outline (a rounded
  border texture per card shape), and casts its bias glow. Its title fades in
  beneath it. Unfocused cards show no labels at all.
- **Buttons and pills**: an accent fill with `room` text when focused, a
  `seat` fill when not.
- **Lists** (settings, menus): an accent bar at the left edge plus a `seat`
  highlight, sliding between items with the list's scroll animation.
- **Menus** (More panels, context menus): a menu opens beside
  what opened it (Home's More hangs under its pill's edge; the info
  screens' More and a card's menu sit at its side, centred on it) and
  takes the other side when it doesn't fit inside the safe margins. The
  anchor keeps its focused look while the menu is open, so it marks where
  the menu came from.

### 4.5 Motion

One orchestrated moment, the **hero-to-rows handoff**. Everything else is
quick, functional feedback.

| Event | Animation (Kodi terms) | Timing |
| --- | --- | --- |
| Focus a card | zoom 100→108, tween cubic, easing out | 240 ms |
| Row scroll | container `scrolltime`, cubic out | 300 ms |
| Hero slide change | fanart crossfade (`fadetime`); clearlogo slides 40 px from the left and fades in | 900 ms; 450 ms after a 150 ms delay |
| Hero push-in | zoom 100→106 on fanart, sine, `pulse` | 14 s |
| Hero → rows handoff | hero slides up 420 px and fades out, rows slide up, top bar compacts | 450 ms, cubic in-out |
| Bias colour change | the two backdrop slots, glows and fanart, crossfade (`Conditional` fade per slot); Lite swaps at once | 400 ms |
| Window open/close | fade, plus zoom 98→100 | 200 ms |
| OSD in/out | gradient fades; controls slide 24 px up and fade | 220 ms |

- **Reduce motion** skin setting: removes push-in, zooms and slides, and
  keeps short fades.
- **Lite mode** skin setting for low-power boxes (Fire TV, Raspberry Pi): no
  colour crossfade, no glow, fewer layered textures.

### 4.6 Review against the brief (what we changed and why)

- **Typed hero title, Netflix-style → clearlogo artwork.** A big typed title
  over fanart is what every streaming clone does. The library already contains
  better lettering.
- **Dark navy with one bright accent → neutral base, colour from content.** A
  fixed accent-on-dark scheme is a common default, and it would fight the
  artwork. The accent is limited to interactive state.
- **Warm cream light mode → cool daylight neutral (`#EDEFF3`).** Cream bases
  are a cliché of generated design, and they shift poster colours warm.
- **Uniform rounded cards with grey shadows → radius by content shape, no
  shadows, glow-lit depth.** Dialogs alone cast a shadow (§4).
- **Left side rail (Estuary, and the category-sections reference) → top bar.** It gives the hero the
  whole width and frees Left and Right for the rows.

---

## 5. Add-ons: use the gold ones, build only what's missing

**One hard dependency**: our own helper add-on, which drives the colouring,
the core of the design. Everything else is optional. Until the helper has
computed a colour for the focused item, `bias` falls back to the accent, so the
screen never waits on the service. (TMDb Helper was the first choice; the
Phase 0 spike dropped it, see `docs/decisions.md`.)

| Need | Choice | Status |
| --- | --- | --- |
| Colour from artwork | **Our helper add-on**: a service that extracts a dominant colour pair from the focused item's cached fanart once focus settles, cached per image (needs `script.module.pil`) | **Required**, ours |
| Clearlogos, extra artwork, ratings, trailers | The library, as filled by the installed scrapers (TMDb, fanart.tv) | No add-on; typed title when an item has no clearlogo |
| Mixed "recently added" hero feed (movies + episodes + albums in one list) | **Our helper add-on**: a plugin path merging JSON-RPC results into one directory, sorted by date added | **Required**, ours |
| Auto light/dark at sunrise and sunset | **Our helper add-on**: a service computing solar times offline (the sunrise equation) from a location, setting the mode at each transition and on start-up | Ours |
| Dev skin reload | Our helper add-on: its service runs the script entry's actions, `ReloadSkin()` among them, sent with `JSONRPC.NotifyAll` | Ours, dev only |
| Home row customisation | **Deferred.** Phase 2 ships fixed rows toggled in skin settings. Later: script.skinshortcuts 2.0.3 (in both Omega and Piers repos). The v3 rewrite is Piers-only. | Optional, later |
| Accent colour picker | A custom skin dialog of swatches plus hex entry, calling **our helper add-on** (`accent,<preset or hex>`): the skin can't compute the contrast variant, so the helper writes each mode's variant to `Skin.String(Next.AccentDark)` and `Next.AccentLight` | Ours |

**Our helper add-on** (working id `script.next.helper`, renamed with the skin)
lives in this repo next to the skin, is versioned with it, and is a single
Python add-on with three entry points: the plugin (feeds), the service
(colour extraction, solar mode switch), and the script (dev actions). It
targets the Python API shipped with Kodi 21 and 22 (`xbmc.python` 3.0.1, to
verify in Phase 0).

---

## 6. Strategy: fork Estuary, replace screen by screen

- **Base**: Estuary from the **Omega (v21) branch** of `xbmc/xbmc`
  (`addons/skin.estuary`), not the 22 RC copy. It targets 5.17.0, so v21
  compatibility comes for free. Kodi 22-only additions are added behind
  version conditions (for example `String.StartsWith(System.BuildVersion,22)`).
  The Estuary map lists what the 22 copy does differently.
- **Licence**: Estuary is CC BY-SA 4.0 (artwork) and GPL-2.0 (code). Our fork
  keeps both licences, credits the original authors in `addon.xml` and the
  README, and states that it is derived from Estuary.
- **Replace in priority order** (§7). Untouched windows keep working with
  Estuary's look, recoloured to our tokens early on, so the seams don't jar.
- **Shared foundations first**: tokens (`colors/`), fonts, the focus system,
  card includes and animation includes. The new screens are built only from
  these.

### What the Estuary map tells us

- **Accent today** is the colour name `button_focus` (plus `button_alt_focus`,
  `selected`), applied as `colordiffuse` on white textures throughout. Our
  first move is to point those names, and our own `accent`, at
  `Skin.String(Next.Accent)` via `$VAR`s. That recolours every untouched
  Estuary window at once.
- **Colour themes** are picked by Kodi's core setting
  `lookandfeel.skincolors`, which layers `colors/<theme>.xml` on top of
  `defaults.xml`. Two ways to do light and dark: ship `dark.xml` and
  `light.xml` as colour themes, or switch colour names with `$VAR`s on
  `Skin.HasSetting(Next.Light)`. Phase 0 tries both. Themes are cleaner but
  live in a core setting; `$VAR`s let our own settings screen flip the mode.
- **Widgets** are parameterised includes (`WidgetListPoster`, `…Episodes`,
  `…Square`, `…Categories`, `…PVR`) fed by `content_path`. We kept the
  pattern with our own card layouts: a Home row is one `NextHomeRow` call,
  and Estuary's widget includes are gone.
- **Home** is a vertical main menu (`fixedlist 9000`) switching widget groups.
  Ours becomes a horizontal top bar driving one vertical stack of rows, so
  Home.xml is a rewrite, not an edit.
- **The OSD is spread** over DialogSeekBar, Custom_1109_TopBarOverlay,
  VideoOSD, Custom_1101 and Timers.xml. The minimal player redesign touches
  all five together.
- **22-only constructs** in the RC copy: `<map>`/`$MAP[]` lookup tables,
  RetroAchievements and other game dialogs, and video extras/assets. Our
  Omega-branch base avoids them. We add them back later behind version
  conditions, if they're worth it.

### Repo layout

```
kodi-skin-next/
├─ .assets/            reference images and original logos (gitignored)
├─ brand/              Kodi mark: SVG masters (src/) and generated variants
├─ docs/               this plan, research notes, decision log
├─ prototype/          Kodi-honest web prototype (Vite, vanilla JS/CSS)
├─ script.next.helper/ our helper add-on: mixed feeds, solar mode, dev actions
├─ skin.next/          the Kodi add-on itself
│  ├─ addon.xml
│  ├─ colors/          dark.xml, light.xml (+ accent presets)
│  ├─ fonts/
│  ├─ language/
│  ├─ media/           loose PNGs in development, packed to .xbt for release
│  │  └─ logo/         generated by tools/brand/build_logos.py
│  ├─ resources/       icon, fanart, screenshots
│  └─ xml/
└─ tools/
   ├─ brand/           build_logos.py
   └─ dev/             sync.sh, reload.sh, tail-log.sh, package.sh
```

---

## 7. Phases

Each phase ends with something we can look at. Each step is one commit.

### Phase 0: foundations and spikes (prove the risky parts first)

1. `git init`, README, CHANGELOG, licence files.
2. Import Estuary (Omega branch) as `skin.next`, rename the id, and install it
   on Kodi 22 RC2 via the sync script. It must load cleanly.
3. Dev loop: `sync.sh`, `reload.sh`, log tail. Target: under 5 s from save to
   seeing the change.
4. **Kodi 21 test install**: the Windows Kodi 21.x build in portable mode
   (`kodi.exe -p`) next to the Store build, with its own userdata. **Never with
   the NAS `advancedsettings.xml` as is**: it would open the live v21
   databases the Android devices use (§1). We agree on a cloned schema or
   local SQLite before it first starts.
5. Spikes, each answered in `docs/decisions.md` with a yes/no and a
   screenshot:
   - TMDb Helper colours and blur on home rows and the hero, and their cost
     while scrolling fast. (Answered: dropped for our own colour service.)
   - Our helper's colour service: gradient backdrop under translucent fanart,
     and its cost while scrolling fast.
   - The bias-colour crossfade with two layers. Does it look smooth?
   - Rounded mask + accent outline + zoom on a focused poster.
   - Bricolage and Atkinson Next rendering in Kodi at our sizes.
   - Light/dark as core colour themes versus `$VAR` switching, and repointing
     `button_focus` at `Skin.String(Next.Accent)`.
   - Helper add-on skeleton: the mixed recently-added plugin path, listed as
     a home row, with artwork and our colours working on its items.
   - Solar times: the location source (weather add-on location versus a
     manual setting) and switching the mode without a visible flash.
   - Confirm the unverified facts in the research note.

### Phase 1: design in the web prototype

1. Library snapshot script (JSON-RPC → `prototype/data/`, gitignored).
2. Tokens, type and the focus system on a test page.
3. Home: hero, handoff, rows, top bar, dark and light.
4. Player OSD, pause state, seek bar.
5. Accent picker and mode switch.
6. Review together, adjust, and **freeze the design** for Home and the player.
   (Done 2026-11-30: see §10, decision 6.)

### Phase 2: skin core and Home

Colours and modes, accent system, fonts, includes (cards, focus, animations),
top bar, hero on the helper add-on's mixed feed, rows with fixed widgets, the
logo pair tinted by the accent, skin settings for mode (Light, Dark, Auto by
sunrise and sunset), accent, reduce motion and lite mode. The prototype is
the spec (§10, decision 6); `docs/decisions.md` holds what Phase 0 proved.

1. Colour core: the tokens as `$VAR`s, Estuary's focus colours repointed at
   the accent, its colour themes dropped, and the mode (Light, Dark, Auto by
   the sun, switched live by the helper) and accent (presets and custom hex)
   stored as skin settings.
2. Skin settings: our own page for mode, accent, reduce motion and lite mode,
   as `settings.html` lays it out, with the sun bar.
3. Type: every text font of §4.2 in both fontsets (the Arial set lacks them).
4. Includes: the three card shapes with masks at the frozen sizes (posters
   216×324), the focus ring, zoom and label, the bias glow, and the §4.5
   animations with their reduce-motion and lite variants.
5. Top bar: full and compact, the sections, search and settings, the clock,
   and the logo pair tinted by the accent.
6. Hero: the helper's mixed feed, clearlogo or Bricolage fallback, meta
   tokens, two-line plot, Play and Details, slideshow progress and push-in.
7. Rows and the handoff: fixed widget rows on the colour backdrop, the
   hero-to-rows handoff, and light mode's own surfaces. The info labels
   whose values step 1 left in a named `[COLOR white]` get rethemed there.
8. Channel rows: "Live TV" and "Radio" rows on Home that also draw channels
   from add-ons, not only from PVR. Kodi's radio and channels windows read
   PVR alone, so a video add-on of live streams (World Live TV) or a music
   add-on of stations (SomaFM) never reaches them today. We aggregate every
   source that has channels, on square cards, and a row with no content is
   hidden. The sources are picked on our skin settings page (Live TV and
   Radio, each a multi-select of installed add-ons; PVR always counts),
   decided over the helper guessing. Open: which other sections the same
   aggregation could feed.
9. A pass on Kodi 22 and 21 against the prototype, side by side.

### Phase 3: player

VideoOSD, DialogSeekBar, VideoFullScreen info, pause, a basic music OSD and
visualisation overlay, subtitle and audio selection dialogs styled to match.
`player.html` is the spec; `docs/player-map.md` maps each of its parts to
the Kodi window, control and info labels it becomes, and surveys Estuary's
player windows. Kodi shows DialogSeekBar whenever VideoOSD is up, so the
seek bar window draws everything but the buttons, and VideoOSD draws only
the buttons and the focusable slider. The player stays dark in light mode.

1. Dark tokens: fixed dark variants of the colour `$VAR`s and the accent
   for the player windows, so light mode never puts dark text over video.
2. Seek bar: DialogSeekBar rebuilt from the prototype: gradients, clock,
   clearlogo or title, meta line, the track with chapter marks, times, and
   the nub. Estuary's top bar overlay (Custom_1109) goes.
3. Step seek: the pending span, the target dot, the 40 px lift, and the
   offset label over the target, placed by a generated include of slides
   on `Player.SeekBar`, as the swatches are generated.
4. Pause: the plot and the dim. The OSD auto-closes after 5 s unless paused.
5. VideoOSD: play/pause, stop, previous and next on the left; on the
   right only audio and subtitles, bookmarks, and a three-dot button. No
   rewind or forward: the arrows step along the bar. Details, the same
   pill as the hero's on Home, sits under the item (logo, meta, plot) and
   above the times, reached by moving up from the bar; it opens the
   video's info, and later the programme's (step 7) or the album's (step
   8). It lives in VideoOSD, so while the OSD is up the seek bar window
   moves the item up by its height, and it rises with the item on a
   pending seek. The three-dot button opens a single-column menu above it,
   in the style of the audio and subtitles menu: zoom and view mode,
   playback speed, the video track when there is a choice, 3D mode on 3D
   files, the playlist, and Kodi's full audio, subtitle and video settings
   under Advanced, which keep what the menus leave out, "set as default
   for all media" included. Record, channels, guide and teletext during
   live TV, and the disc menu on DVD and Blu-ray, join the top of that
   menu when they apply (to confirm when the step starts). The buttons'
   in and out motion, with the reduce-motion variant.
6. Audio and subtitles: the button opens a two-column menu above it, the
   same on Kodi 21 and 22. Audio on the left: offset on top, then the
   audio tracks. Subtitles on the right: on/off (Kodi's toggle, which keeps
   the chosen track), offset, download and browse on top, then the
   subtitle tracks. The actions come first so a long track list never
   pushes them out of reach; the lists scroll. The helper lists the tracks
   from Kodi's JSON-RPC (language, name, channels, forced and SDH) and sets
   the one picked; it also runs browse, a file dialog filtered to subtitle
   files. Offset opens Kodi's slider, restyled as a bar along the top.
   Download opens Kodi's subtitle search.
7. Live TV: the timeshift branch of the seek bar (channel, programme times
   and progress) in the same style, as Home's Live TV rows lead there.
8. Music: the same bar, times and buttons with the album art in place of
   the clearlogo, previous/play/next/repeat/shuffle, and the
   visualisation's now-playing card on our tokens and square card.
9. Around the player: the buffering ring, the volume bar and the process
   info overlay restyled, the dialogs that open over video (slider, tempo,
   subtitle search) on the dark accent; Home holds still behind the busy
   dialog while the player opens (no hero slide change, no brightening).
10. Miniplayer: Back from the player hides it while the media plays on,
    and Estuary leaves only a status line by the clock, which can't take
    focus, so the way back is hard to find. A focusable pill by the clock,
    in the top bar full and compact and in every window's header (one
    include, so Phase 4's windows take it too), shows whenever something
    plays and the player isn't up: a play/pause glyph first, then the
    cover or channel icon (with none, a tile with a glyph for the kind of
    media: film, episode, song, live TV, radio), and two lines:
    the title over the artist, show or channel, each scrolling when it
    overflows. Selecting it reopens the player: the
    fullscreen video, or the visualisation for music. Space already pauses
    and plays from any window (Kodi's keymap), and the glyph follows it.
    The pill leads the bar's right-hand group, before search, so search,
    settings and the clock keep their seats. To make room, Add-ons moves
    into the More list, and two pills take shorter names: TV shows becomes
    "Series" and Live TV becomes "TV" (confirmed 2026-12-01). Undone in
    0.79.3: the bar collapses into More by itself since 0.72.0, so the bar,
    the rail and the headings take Kodi's own names, "TV shows" and "TV".
10b. Home's own pill goes: every other pill opens a library window, and
    Home is where the bar already lives, so the logo leads straight to
    Movies and Back returns to the top. Add-ons comes back out of More
    into the freed seat. Up from the hero lands on Movies the first time.
11. A pass on Kodi 22 and 21 against the prototype.

The flashes on play, resume and stop are not ours: stock Estuary shows them
too. Kodi switches the refresh rate (`videoplayer.adjustrefreshrate`) and
toggles Windows HDR (`winsystem.ishdrdisplay`), and each display reset
blanks the screen.

Dropped: a preview frame over the seek target. Kodi's own frame extraction
takes no time: it gives a frame a third of the way in, or the start of
chapter N (`CDVDFileInfo::ExtractThumbToTexture`, Omega and master), and
caches each one in the texture cache until its slow sweep removes it.
Frames at any point would need ffmpeg or a media server, which Android
and most boxes lack; chapter frames alone are too coarse for the machinery
they'd need. No Kodi skin or add-on does it today. Reopen only with a new
way to get frames.

### Phase 4: library browsing and info

MyVideoNav views (list and grid), DialogVideoInfo
(content-tinted, cast row, seasons), music library views and album info.
There is no prototype page for this phase: we design straight in Kodi, on
Home's tokens, cards and focus (decided 2026-12-01). `docs/library-map.md`
maps each window to the Kodi controls and info labels it needs, and surveys
Estuary's library windows.
The library keeps two views, List and Grid (decided 2026-12-02): Estuary's
others aren't worth revamping, and leave Videos and Music in step 4.

0. Map: what MyVideoNav and MyMusicNav show per content type, Estuary's
   views and which we keep, the side media menu, the two info dialogs, the
   info labels each needs, and where Kodi 21 and 22 differ.
1. Default backdrop: a glow for any item without fanart or colours, shared
   by the library views and Home, where the hero and rows fall back to it
   in place of the plain room colour.
2. Library frame: a slim icon rail on the left that widens with labels
   when focused, in place of a header (Up from deep in a grid is many
   presses away) and of Estuary's side menu. Top to bottom: the Kodi logo
   (Home), the sections of Home's bar, then the view's actions (search,
   sort, filter, the list/grid toggle, and a three-dot menu for the rare
   ones), and the miniplayer (button 9190) at the foot, cover only when
   collapsed. Left from the first column or any list, or the Menu key from
   anywhere, reaches it; Back still goes up a folder. Over the content, a
   title and item count (not focusable) and the clock. The toggle is
   remembered per window and content type. The info dialogs stay full
   screen, without the rail (decided 2026-12-02).
3. Grid: Estuary's InfoWall rebuilt as a grid of Home's cards (same shapes,
   focus and labels), at most four or five posters a row, beside a smaller
   floating rounded panel on the right with the focused item's quick info.
   The panel is shared with the List.
4. List: Estuary's WideList rebuilt, a list on the left whose rows carry
   meta, and the info panel on the right, the column ratio chosen so the
   list is never too wide. Row variants for songs, files and sources. The
   rail's toggle switches List and Grid, remembered per window and content
   type, and Estuary's views leave Videos and Music; MyPics, MyPrograms and
   the other windows keep them until Phase 5. Until toggled, movies, sets,
   shows, seasons, a single season's episodes, music videos and add-ons
   open in the Grid; mixed episode lists (all seasons, a flattened show,
   recently added, custom nodes), files, sources, genres and other folder
   lists in the List, where a mixed list's rows name the show over the
   episode's number and title (decided 2026-12-02).
5. DialogVideoInfo: content-tinted backdrop, clearlogo, meta, play/resume,
   trailer and more, the cast row, and seasons for a show.
6. Music: artists and albums as square cards, songs as the list, and
   DialogMusicInfo (album info with its tracks).
7. A pass on Kodi 22 and 21.
   (Done 2026-12-03: fixes 0.32.2 to 0.32.6 came out of it.)

### Phase 5: everything else

Settings (tile layout), Live TV and radio (three-column layout, guide, and
the add-on channel sources of Phase 2 step 8 alongside PVR), the
add-on browser, search, and system dialogs (select, context menu, keyboard,
busy, notifications, yes/no, progress), plus profiles, weather and the
shutdown menu. Like Phase 4 it has no prototype page: we design straight in
Kodi. `docs/phase-5-map.md` surveys each window, its Kodi-owned controls and
its Kodi 21/22 differences. Steps (agreed 2026-12-03):

1. The helper is required (the side task below, moved here): skin.next
   declares it in `<requires>`, and Home shows a message with a button to
   re-enable it when it is disabled.
2. Dialog frame: `DialogBackgroundCommons` and `DefaultDialogButton`, which
   frame most system dialogs, then yes/no, OK, progress, notifications and
   the text viewer.
3. Menus: context menu, select, the shutdown menu, in the idiom of our rail
   and player menus.
4. Live TV and radio: three columns on the channels window, the guide,
   recordings, timers, PVR search, PVR info and the channel OSD. The first
   window outside the libraries to reuse their frame, so the library
   includes take a window parameter here. Decided 2026-12-03: the groups
   column is Kodi's own group list 11, which every PVR window fills and
   which switches container 50 natively (a helper list from JSON-RPC was
   the first choice, but switching a group from outside reopens the window
   on a path that needs the PVR client id, which JSON-RPC doesn't give).
   The add-on channel sources are one extra group pinned at the foot of
   that column, as Kodi's list takes no extra items, and their channels are
   a plain list on the helper's plugin path, so PVR groups keep Kodi's own
   container (context menu, number input, timers).
   Test data is IPTV Simple Client, already set up on both Kodis. Built in
   four pieces: (a) the channels window, (b) the guide, (c) recordings,
   timers and PVR search, (d) PVR info and the channel OSD.
5. Keyboard and number pad, in two parts. (a) Restyled keys on Kodi's fixed
   grid. (b) Comfort on a remote: a staggered QWERTY with big keys, a wide
   space bar, Done, backspace and the cursor keys one press away, and
   hand-written up/down links between the staggered rows (Kodi fixes only
   which character each key id 100-179 carries, row*20+col+100; positions
   and sizes are ours, and keys the layout leaves empty are hidden).
   A suggestion row from the helper (library titles, past searches) fills
   Kodi's 9010 panel. The spike (2026-12-04, Kodi 22) showed what it rests
   on: `Control.GetLabel(312).index(1)` reads the typed text live, and
   `Input.SendText` with done=false replaces it with the dialog left open
   (the cursor goes to the end, fine for a suggestion). We dropped accents:
   in this dialog a keymap's long Enter runs only actions Kodi's keyboard
   knows (voice, by default), so a RunScript there is swallowed, and a long
   OK mapped on a remote stops short presses typing. Moving voice to a
   button wouldn't free it, and an accent key didn't seem worth it alone.
   Long Enter stays voice as Kodi ships it; accents stay on the layouts'
   base, shift and symbol layers. No swipe typing. Kodi 22 on Android
   and tvOS uses the platform keyboard by default
   (`input.useapplicationkeyboard`), and the Android TV remote and a PC
   keyboard type straight into fields, so our keyboard matters most on
   Windows, Linux and Kodi 21.
6. Settings: tiles for the sections, categories, dialog and add-on settings,
   system info, calibration. Built in three pieces (agreed 2026-12-04):
   (a) the tile window, keeping Estuary's set (the four shortcuts and the
   section tiles) restyled, with the Games tile shown only when a game
   add-on is installed (Kodi enables games by default, and no skin
   condition sees game add-ons, so the helper sets a flag); (b) the
   settings frame: `DefaultSettingButton`'s templates, SettingsCategory,
   DialogSettings and DialogAddonSettings; (c) system info and
   calibration. In (b), Interface's Skin category becomes a door to our
   own skin settings: its Kodi rows are hidden behind a card, and Right or
   OK opens SkinSettings, so there is one page. That page gains
   a last "Change skin" entry, through the helper (no builtin opens the
   skin picker), and had Zoom until 0.82.3; a spike opens (b) to see whether Kodi still
   asks to keep a skin set from outside. Font, Theme, Colours,
   stereoscopic strength and RSS leave view: Theme and Colours are
   Estuary leftovers, and the rest isn't worth a row.
7. Add-on browser and add-on info, mapped in `docs/phase-5-map.md` §1.3.
   Built in three pieces (agreed 2026-12-04): (a) the add-on browser
   (10040) on the library frame, through a new `addons` param as `pvr` was:
   the video and music rows hide, search moves off id 8 (Kodi's
   hide-incompatible radio here), and the three-dot menu carries Check for
   updates (9), Add-on settings (5) and the two repository filters (7, 8),
   shown only while Kodi enables them. Lists of add-ons default to the
   `NextAddonCard` grid with the library's grid/list toggle, under one
   addonbrowser view key, and Kodi counts the repositories level as add-ons
   too; folder levels (the root, the type folders under My add-ons or a
   repository) are always the icon-row list. (b) Add-on info on the video
   info layout: the icon in the poster slot, name and "version by creator",
   pills for the main action (Run, Install or Update), Enable or Disable and
   Configure, the rest under More (auto-update, dependencies, versions,
   uninstall, the changelog). Fanart when the add-on has one, else a colour
   field from the icon; screenshots as a row only when there are any. (c)
   The launcher (1100), kept as our page as Settings kept its tiles:
   category pills on top, that category's add-ons as a grid, and Install,
   Updates and My add-ons as shortcuts. The helper-required button keeps
   `EnableAddon`: no add-on path opens one add-on's info directly, and
   enabling in place is the shorter way back (step 1's "button to
   re-enable" stands).
8. Profiles and weather, mapped in `docs/phase-5-map.md` §1.6 and §1.7.
   Built in four pieces (agreed 2026-12-05): (a) SettingsProfile on the
   settings frame: General and Profiles as the left column (the shape of
   SettingsSystemInfo's 9000), the login rows or the profile cards on the
   right, `NextSquareCard` with `DefaultUser.png` as the avatar fallback,
   and Kodi's "Add profile..." item as a card with a plus, since it is an
   item of Kodi's panel. (b) LoginScreen as a bar-less Home room: room and
   glows, the logo pair, the clock, a centred row of square avatar cards
   with the last login under the focused one, and Power as a pill to the
   shutdown menu. It has no bar because nothing should open before a
   login, so Home's bar stays inline in Home.xml. Home's bar shows the
   active profile's round avatar beside the clock when `System.ProfileCount`
   is more than one, with no setting. (c) The weather window as a Home-like
   hero band (temperature, condition, place, feels-like, pills for wind,
   humidity, sunrise and sunset, last updated on 22) over a daily row of
   square cards and an hourly row, with the maps as a row of landscape cards
   only when Kodi has fetched any. Labels read 21's `Window(weather).Property`
   names, which 22 still fills, with `$VAR`s for the two temperatures' unit
   and 22's `Weather.LastUpdated` and `Weather.IsUpdating`. Icons came from
   Kodi's weathericons resource; Phosphor glyphs have since replaced them
   (the weather rework, Phase 6). Button 20
   stays one "Next location" pill, shown only when the add-on has more than
   one location. The backdrop is our room with its glows tinted by the
   current condition's family (clear, cloud, rain, storm, snow, fog, night)
   instead of fanart. Focus falls back to whatever is visible, since today
   it opens on the hidden 15100 and lands nowhere. With no weather add-on
   the window is an empty state with a pill to pick one, and Home's More
   entry keeps sending straight to the service settings. (d) A weather chip
   in Home's bar (icon and temperature, a button that opens Weather) in the
   mini player's place: the mini player wins while media plays, and the chip
   shows otherwise when a weather add-on is set and a new skin setting,
   on by default, allows it. Test data still missing, to add by hand: a
   profile with a picture and one with a lock (a), a second weather
   location (c), and a provider with maps (c, optional).
9. Search: a results window in the skin's style, on the library views with
   a search bar on top, replacing the search menu that sends "Search in
   library" to Global Search (an add-on we don't ship, so Kodi offers to
   install it). Its keyboard is the first over Home, so check there that
   the suggestion row offers every kind (kind=all, untested on screen).
   Built in two pieces (agreed 2026-12-05). (a) The results window keeps
   id 1107, which Home's search already opens, as a window in Home's
   idiom rather than a dialog: room and glows, the query as a pill on top
   (OK reopens the keyboard), then one row per kind that has hits (Movies,
   TV shows, Episodes, Music videos, Artists, Albums, Songs) on Home's
   cards. Each row is an xsp-filtered `videodb://` or `musicdb://` path
   with a "contains" rule, as Home's rows are, so the items are Kodi's own
   (info, context menu, play). Skin XML can't URL-encode typed text, so
   the helper opens the keyboard, builds the encoded paths into Home
   window properties and opens 1107. A row with more hits than it shows
   ends in a "See all" card, which opens the library window on the same
   path, so long lists get the library views. No hits at all is an empty
   state at Home's heights. Global Search goes. (b) Recent searches and
   add-on search. The helper keeps the last few queries in its
   addon_data (the suggestion row still keeps nothing); the keyboard's
   suggestion row offers them before any typing, and 1107 shows them as a
   row of pills under the results, ending in one that clears them. Above
   that row, pills search the add-ons with the same query: Kodi's add-on
   search, and YouTube when it's installed.
10. The other windows: Pictures, Programs, Favourites, Games, playlists, the
    file manager and the event log, on the library frame. With the file
    manager go the file browser dialog (Install from zip, path pickers in
    settings) and Add source (DialogMediaSource): step 2 gave them only the
    dialog frame, and their lists and buttons are still Estuary's (noted
    2026-12-05).
11. A pass on Kodi 22 and 21.
   (Done 2026-12-10: nothing broke on Kodi 21 alone; fixes 0.67.3 to 0.67.8
   came out of it. Left for later: the picture info dialog and the game OSD
   are still Estuary's, the game OSD to go with the player's OSD; the
   guide's first time label clips at the left edge once the ruler scrolls,
   which is Kodi's own, see the backlog. Picture info and the game screens
   went in 0.70.0 to 0.70.6, and passed on Kodi 21 with the guide fixes on
   2026-12-11.)

The screensaver stays Kodi's own (Dim or Black): Estuary has none, and ours
would need a screensaver extension in the helper (decided 2026-12-03).

### Phase 6: polish

The backlog below, worked through in its order; the release follows as
Phase 7, translations as Phase 8, and later polish as Phase 9.

#### Polish backlog (noted 2026-12-10)

Gathered while using the skin through Phases 2 to 5, with what step 11's
pass left over. Fixes come first, then Home and the rail together with the
side task "Home's visual polish" below, then the rest. Each item is checked
on both versions, in light and dark.

Fixes:

- Radio playback: the seek bar dances, and both the current time and the
  elapsed time show the clock. Radio takes Live TV's player OSD (back to
  live and the rest) instead. Done in 0.67.9.
- Keys: Esc in a library window goes Home; today it goes back one screen.
  Space on an entry that isn't a video plays it and brings up the
  miniplayer. Done in 0.67.10 (Esc) and 0.68.0 (Space).
- Focus lost after Esc closes a dialog (reported UI-wide, never reproduced
  in the first investigation). The lead: windows off the library frame with
  pills in the top bar (the add-on browser, the playlists, the playlist
  editor, the file manager), with a dialog opened from a pill. Notes and
  cases in `.scratch/esc-focus.md`. Parked until a repro.
- Home's More list: with something playing and More open, Back opens the
  visualisation instead of closing the list. Done in 0.68.1.
- Toast notifications draw a dark container in light mode too. (A focused
  label wrapping in a square button turned out to be the power menu's
  tile, shared with the game menu: fixed in 0.69.2.) Done in 0.68.2.
- Settings' main page: its tiles fade oddly when they lose focus. Done in
  0.68.3.
- Context menus on the info screens open far from their button; they open
  beside it, as the cards' and More's do. Done in 0.68.4 and 0.68.5.
- Kodi's context menu (cards, list rows) follows §4.4's menu rule. Kodi
  centres it on the whole container and only clamps it to the screen, and
  once it is open the skin can no longer read the card. So the helper's
  keymap sends the context-menu keys (C, Menu, the remote's Menu and Title,
  long-press OK) to a helper script that records the window, container and
  position in Home properties and then opens the menu (about 20 ms later
  than a plain key, on a PC). The menu places itself beside the card from a
  table of offsets per container (`tools/dev/build_menu_placement.py`),
  flipping left near the right edge. The helper clears the properties
  shortly after the last menu closes (token-guarded, so a Manage… submenu
  still opens beside the card), and a route we don't catch (remote apps
  through JSON-RPC) gets Kodi's centred menu. While the menu is open,
  `Custom_1111_MenuSpot.xml` dims the window and repaints the focused card
  or row above the dim from what the helper recorded. Back in a submenu
  reopens its menu. Done in 0.69.0 for keys; still to check on Kodi 21.
  Mouse right-click and touch miss it (seen on Kodi 22, 2026-12-11): the
  menu opens centred, with no spot. Kodi's mouse keymap sends a right-click
  to its own rightclick action, and its touch keymap sends long-press and a
  two-finger tap there too, so the helper never runs. Mapping it to the
  helper is not enough: over empty space a right-click means Back, and focus
  stays on the last card hovered. It goes with the mouse side spike below.
- The beside-the-anchor placement lives in one shared include, used by the
  info screens' and Home's More and later by the settings rows' option
  lists. Done in 0.68.4 for the info screens and Home's More.
- The game OSD is still Estuary's: its main menu (play, exit and the rest)
  takes the power menu's style, and the rest goes with the player's OSD.
  Done in 0.70.0, except the games library's save picker.
- The games library's save picker (`GameDialogSelectSaveLayout`, opened
  from the games library, not from the game menu) is still Estuary's: it
  takes the game menu's strip and framed previews, in the room's tones
  over the library. Done in 0.70.5.
- The save tiles (the library picker and the in-game saves) are unseen
  with a real save: 2048 plays without a file, so it can't save. Check
  them, and that picking a save loads it, with a file-based core and a
  freely licensed homebrew game. Done with Gambatte and µCity: picking a
  save loads it; the tiles took rounded corners and the game's aspect in
  0.70.6. Checked on Kodi 21 too (2026-12-11).
- The picture info dialog is still Estuary's: its white filename header is
  unreadable in light mode. Done in 0.70.1.
- The guide's first time label clips at the left edge once the ruler
  scrolls. Dropped (2026-12-10): it is Kodi's epggrid. Ruler items sit on
  the ruler unit's boundaries while the grid starts on any 5-minute block,
  so the first item starts left of the programme area and the grid's clip
  cuts its label. Ruler items carry only their time and date, and the grid
  exposes no scroll offset, so a skin can't hide the cut label. Estuary
  clips the same way.
- Add-on install: each progress update brings up the busy spinner again,
  and every time it goes the focus is dropped and set back and the backdrop
  fades out and in (seen on a Chromecast, 2026-12-10). Parked until it
  shows again: on Kodi 22 on the PC, installs from the info dialog and
  from the browser don't repro it. The lead is the device or a heavy
  add-on, as the one that provides our PVR channels.
- The miniplayer on a TV or radio channel with no programme name shows the
  channel name alone as its second row: the single line centres
  vertically, or a "Channel NN" line goes below it when the channel has a
  number. A channel without a logo gets the fallback icon as its cover.
  In the same pass, a game playing leaves the miniplayer's texts blank:
  it shows the game's title (and its platform or the game client below),
  with the game's art or a fallback as its cover. Done in 0.70.7; on Kodi
  22 a game started from a file fills no Game.* label, so its file name
  stands in.
- With Manage… open over the movies list, the info panel's clearlogo goes
  and comes back once the main menu returns (seen on 21 and 22). Done in
  0.70.8 (helper 0.30.3).
- Menus Kodi still centres (opened from a dialog, the player or a remote
  app) land off centre, by about our safe margins. Done in 0.70.9:
  measured, they sat 120 px right of and 72 px below Kodi's aim, because
  Kodi sizes a bordered 999 inside its border but places its outer corner.
  Every menu now has the clear 999 the anchored menus use.
- Under an open context menu the focused card stays drawn under the
  spot's repaint, so its scrolling title clashes with the copy; and Home's
  backdrop blinks to the default glow as the menu closes. Done in 0.70.10
  (helper 0.30.4): the card hides while the spot shows.
- Light and dark on Kodi 22: `k.sh mode dark` resets the skin bool
  `Next.Light` (the helper's `Skin.Reset`, as auto mode does), yet the
  skin stays light. GetSkinSettings lists a skin *string* `Next.Light=""`
  beside the bool, which may shadow it (a probe may have made it). Auto
  mode goes through the same reset; the settings toggle works. Done in
  0.70.11 (helper 0.30.5): the helper sets the bool with `Skin.SetBool`,
  since `Skin.Reset` cleared a stray skin string of the same name first.
- An anchored context menu (beside a card or row) moves a few px toward
  the focused item: in grid views the next or previous card peeks out
  from under the menu. Clearest in light mode. Offsets in
  `tools/dev/build_menu_placement.py`. Done in 0.70.12: it was a side
  overlap, not a vertical one; landscape rows moved closer, poster-width
  rows a few px further out, so no card shows as a sliver.
- Home's cards clip and scroll their text as every other grid's do (the
  focused label scrolls), and so does the spot's repaint beside an open
  context menu (`Custom_1111_MenuSpot.xml`). Done in 0.70.13: the label
  takes the card's own width everywhere, so it lines up with both edges.
- The library rail: once expanded, its focused entry replays the entrance
  (fade in from the left) the first time it loses focus. Done in 0.70.14:
  the reveal sat inside a group hidden while the entry has focus, so Kodi
  held it back until focus left.

Home and the rail:

- Radio becomes the fifth item of Home's bar and of the rail, and Add-ons
  the first item of More. In the rail the fifth item shows the page opened
  from More while it is open, with Radio moving into More. The rail opens
  on the open view's entry, or on the row focus last left it on; this
  replaces today's Search or Filter default (0.67.7). Done in 0.71.0: the
  rail remembers its row per view (window and folder path), since Kodi's
  own focus memory outlives the visit and Movies, TV and Music videos
  share a window.
- Home's bar collapses pills into More by itself when the left pills would
  run into the right side, in place of the settings that pick which pills
  show. Done in 0.72.0: there were no such settings, only an expression;
  ghost grouplists measure the bar per canvas, and the gap is shorter
  while the miniplayer shows, so Radio still fits beside it.
- Home's bar and the rail become customisable: a new row in our skin
  settings opens a dialog beside it, with one list of every entry in its
  order. Select toggles an entry's place on the bar; a second action picks
  it up so up and down move it, and Select drops it. One list drives both
  Home's bar and the rail, so More holds the same pages in both. Unticked
  entries go into More, which stays last and can't be removed. The order is
  also the collapse order: the bottom of the list goes into More first. At
  least one entry stays on the bar besides More, so the last ticked
  entry's toggle disables itself. The bar, the rail and the collapse's
  ghost probes are static XML today, so the helper writes them as a
  generated include from the saved order and reloads the skin (the way
  Skin Shortcuts serves Estuary-style skins). Done in 0.73.0 (helper
  0.31.0): at most six entries are selected besides More, Back cancels a
  move, and a page opened from More gets a guest row in the rail.
- The pill around Kodi's logo, on Home and in the rail, grows a little
  taller at the same width, keeping fully round ends. Done in 0.72.1: 72
  px tall on both; Home's also widened to 36 px either side of the logo.
- Home's bar wraps focus: Right from its last item on the right side (the
  settings icon, or the profile avatar with two or more profiles) goes to
  Kodi's logo pill, and Left from the logo goes back to it. The avatar
  becomes focusable and opens the profiles page of Kodi's settings.
  Done in 0.73.1: the avatar's focus is an accent ring around it.
- The 12-hour clock's AM or PM becomes a smaller label beside the time, at
  half its size: AM in the top half of the time's height and PM in the
  bottom half, only the current one showing. The bar's ghost clock
  (`NextClockWidest`) follows, so the collapse measures the new width.
  Done in 0.73.2 (helper 0.31.1), in every window that shows the clock.
- Skeleton loading, part of the first design but never built: rows that
  take a moment to fill, such as Continue watching, show skeleton cards
  meanwhile. Artwork still downloading (a library's first start on a new
  device) gets a skeleton too, on cards and the backdrop, with the room's
  glows drifting slowly until the fanart arrives; the helper's colour glows
  already show at once, so they lead.
  Done in 0.74.0 to 0.78.0 (helper 0.33.0 and 0.34.0): skeleton strips on
  Home's rows, Search's rows and the info dialog's seasons and cast; the
  glows drift while a fanart downloads; a card's art shows its shape's sweep
  until it lands, and its progress bar fades in with it. No label bars under
  skeletons: labels arrive almost with the cards.

The rest:

- Icon sweep (noted 2026-12-05): the `Default*.png` images Kodi picks by
  name from `skin.next/media` (folders, add-on types, genres, sources) are
  still Estuary's. They become Phosphor glyphs drawn to PNG under the same
  names by a build script with a name-to-glyph table, as
  `tools/brand/build_channel_glyphs.sh` draws the channel stand-ins, in one
  pass over the whole skin rather than window by window. The glyphs are
  drawn white: cards ink Kodi's `Default*` icons in `NextDim` on a light
  seat (`NextCardLogoTint`, 0.61.2), so one set serves light and dark.
  Done in 0.79.0: `tools/brand/build_default_icons.sh` draws all of them
  from the table in `tools/brand/default_icons.txt`.
- Clean wide cards beyond Home's feeds, on Kodi 21 only (22 decodes art at
  the card's size). Lists that come straight from Kodi can't name a small
  copy, so the helper saves the copies in its own folder under names the
  skin can build from an item's type and library id, and tells the skin
  when a list's copies are ready. Done in 0.82.1 (the episode grid) and
  0.82.2 (music videos, Home's episode and TV show rows, Search); since
  0.82.4 cards already on screen change over as their copies are listed. A
  card must never show another item's picture (changed art, a rebuilt
  library), and the folder needs a size limit. We leave `fanartres` in
  `advancedsettings.xml` alone: backdrops share that one copy and would go
  soft, for about half the gain on the cards. Kodi 22's source confirms it
  needs none of this (CGUITexture asks for the control's size, and
  CImageLoader decodes to it), so we dropped the planned "Prepare artwork
  for cards" setting: a whole-library pass for one version isn't worth it.
- Fonts: the glyphs our fonts lack (½ and its kind) are made from ones they
  have (done in 0.83.2, decisions.md), and Noto replaces Arial as the
  fallback fontset. Dropped for Kodi's Arial, which the helper now sets
  for languages our faces can't draw (0.84.0, decisions.md).
- Some add-ons' backdrops fit the screen's width without filling its
  height. Dropped: every full-screen backdrop already scales to fill the
  screen and crops the rest, so the bars we saw are baked into the
  add-on's own fanart. Only the view-fanart window (Custom_1104) keeps a
  picture's shape on black, as it means to show the whole picture.
- Settings gets a search.
- Settings whose value steps with arrows open their options as a list
  beside the focused value (§4.4's menu rule), in Kodi's settings and in
  our skin settings. Dropped: Kodi draws every stepped setting, number or
  named option, from one spin template the skin can't tell apart or give a
  click action, and a settings row's place on screen isn't exposed. Kodi's
  carets stay. Our stepped rows (Mode, Clock) take no carets: each of
  Kodi's carets takes focus to step one way, while ours step forward on
  any press.
- The item now playing shows the animated bars that Live TV's channels
  show, on Home's rows and in every library view (cards and list rows),
  through one shared include (done in 0.83.0). The bars stand before the
  title, which steps aside, as on a channel row, never on the art, so a
  card shows them only where its title shows. Its text never takes the
  accent, idle or focused, though Kodi selects the playing item in the
  library's lists and grids. Still open: Home's TV and radio rows, whose
  items are the helper's plugin paths, which Kodi never reports as playing.
- The library rail's entries with more than two options (Sort by and its
  kind) open an option list beside the entry, as More does, in place of
  Kodi's big selection dialog. Dropped: More's entries are skin buttons
  inside its row, so they move with it (the rail's own Actions menu is
  built the same way, inside its row's group), but Sort by's methods come from
  Kodi, which shows them in its own dialog, a separate window. Drawing
  them in the row would need our own table of Kodi's sort methods per
  content type, kept in step with 21 and 22, and add-on listings would
  still need Kodi's dialog.
- Weather, reworked around temperature curves (done): the hours and days are
  strips of narrow columns with Phosphor glyphs and the curve running
  through them, drawn by the helper as tiles; the facts are plain text; the
  hero and the glows follow the focused hour or day. Its video backdrop
  moved to Phase 9.
- Translations moved to Phase 8.
- Weather: when light and dark switch while the page is open, the focused
  hour keeps the old mode's fill until the page is opened again (found
  2026-12-21).

### Phase 7: release

What stands between the polished skin and a first release, in order
(decided 2026-12-21: packaging and the repository come first):

- Packaging's final touches (done): the media is packed (decisions.md,
  "The release packs its images"), our own icon, fanart and screenshots
  are in `skin.next/resources/`, and Phosphor's icons are in throughout.
- Releases from our own GitHub repository, with a Kodi repository add-on so
  installs update themselves. The official repository comes later (§10).
- A text-size setting.
- A full Kodi 21 pass over everything since the last full one
  (2026-12-11); 2026-12-21's work had a quick check before the merge.

### Phase 8: translations

The strings we added exist in en_gb only. They go into the languages
Estuary's translators cover for at least three quarters of the strings we
kept, plus Latvian and Macedonian, whose gaps we fill too; the English
variants only where the spelling differs. Languages Estuary barely covers
stay in English rather than half translated. Languages our faces can't
draw take Kodi's Arial fontset through the helper (decisions.md, "The
fallback fontset is Kodi's Arial"); Indic scripts, Thai, Myanmar and
Ethiopic still show boxes there.

### Phase 9: later polish and further improvements

- Weather: a full-screen short-loop video backdrop showing the weather of
  the focused day or hour (the clips and their licences come first).

### Side task: Home's visual polish

Comes after Phase 5 and before media flags (decided 2026-12-03). It carries
what Phase 4 gave the library's panel and backdrop back to Home, so it is
mostly reuse, but it is designed with the frontend-design skill:

- The hero's plot fades where it is cut, as in the info screens, and how
  many lines it shows depends on the logo's shape and the height it ends up
  at, as the library panel does. The guide's programme plot, which stops
  short at its height, takes the same fade (noted 2026-12-10).
- Home's washes become the soft round glows of the room that the library
  views have (8f890ba).
- Home's blank screens, the empty library and the helper's message, get the
  default accent-based glow.

### Side task: media flags and logos

Comes after Phase 5 and Home's visual polish (decided 2026-12-03).

Enrich the meta everywhere it shows (Home's hero, the info panel and
dialogs, the player) with Kodi's media flags (https://kodi.wiki/view/Media_flags):
resolution, HDR, codecs and audio as flags in place of plain tokens, with
better official logos where the stock ones fall short. Research comes first:
what the flags cover, the image packs available, and their licences.

### Side task: the helper is required

Moved into Phase 5 as its step 1 (decided 2026-12-03).

The skin always runs with script.next.helper (decided 2026-12-02). Declare
it in skin.next's `<requires>` so Kodi installs it with the skin and won't
uninstall it alone. If it is disabled anyway, Home shows a short message in
place of its rows, with a button to the helper's add-on page to re-enable
it. Fallbacks for a missing helper then stay only where they are free.

### Side spike: mouse support

Found during Phase 2's Kodi 21 pass: on Home, moving the mouse scrolls the
rows by pointer position. Kodi focuses the control under the pointer, the
focused row slides the stack, and a new row lands under the pointer. Estuary's
library lists misbehave too (they follow the pointer down but not back up),
so this is Kodi's mouse model more than our Home. What we learnt from Kodi
21's source: a zero-size `<hitrect>` stops hover focus but also wheel and
clicks on that control; the wheel goes to the control under the pointer, not
the focused one, and a list turns it into a sideways scroll; no skin XML
turns the wheel into Up/Down, only a keymap does (one the helper could
install for our windows and remove on a skin change). A spike picks the
approach, checks Kodi 22's source and tries it on both versions. It also
routes right-click and touch long-press to the helper's context menu (see the
backlog), telling a card under the pointer from empty space, where Kodi
means Back.

---

## 8. Brand assets (done)

Built by `python3 -I tools/brand/build_logos.py` from the masters in
`brand/src/`.

| File | What it is |
| --- | --- |
| `brand/kodi-logo-{horizontal,vertical}.svg` | Original colours (ink logotype) |
| `brand/kodi-logo-{horizontal,vertical}-negative.svg` | Logotype and ™ in white, icon in Kodi blue |
| `brand/kodi-logo-{horizontal,vertical}-mono.svg` | All white, for tinting |
| `brand/kodi-icon.svg`, `kodi-icon-mono.svg` | Standalone mark, cropped square |
| `skin.next/media/logo/logo-*-icon.png` + `logo-*-type.png` | **Tintable pair** on a shared canvas: stack them at the same rect; tint the icon with `accent` and the type with `screen` |
| `skin.next/media/logo/logo-*.png`, `logo-*-negative.png` | Fixed-colour renders (splash, credits) |
| `brand/next-logo.png` | Next's own logo, the 2048 px master |
| `skin.next/resources/icon.png` | The add-on icon, 512 px, from that master (`tools/brand/build_icon.py`) |
| `brand/next-fanart.png` | Next's fanart, the 1920x1080 master |
| `skin.next/resources/fanart.jpg` | The add-on fanart: that master through ImageMagick, `-strip -sampling-factor 4:4:4 -quality 92` |
| `skin.next/media/logo/icon.png`, `icon-color.png` | 512 px mark, white (tintable) and Kodi blue |

The vertical logo is meant for the splash, about and credits screens; the
horizontal one for the top bar and everywhere else.

---

## 9. Risks

| Risk | Mitigation |
| --- | --- |
| Colour crossfades stutter on low-end boxes | Lite mode; Phase 0 spike measures it; never block navigation on the helper service |
| A 5.18-only construct sneaks in and breaks Kodi 21 | Fork from the Omega branch; Kodi 21 portable install in the test loop from Phase 0 |
| The Kodi 21 test install writes to the live v21 databases on the NAS | Cloned schema or local SQLite only; its `advancedsettings.xml` is reviewed before first start (§1) |
| Our colour service is slow on ARM boxes | Extract only once focus settles, from the small cached thumbnails, and cache per image; `bias` falls back to the accent whenever no colour is set; Lite mode |
| Estuary's 100+ XML files are a lot of surface | Shared includes first; recolour untouched windows early so the seams don't show |
| Fonts lack CJK and other scripts | Arial-based fallback fontset, as Estuary does |
| The mouse scrolls Home's rows by pointer position | A side spike (§7) picks the approach on Kodi 21 and 22 |

---

## 10. Decisions and the one open question

Decided on 2026-11-29:

1. **Name**: we start as "Next" (`skin.next`, `script.next.helper`) and rename
   before the first public release. See the shortlist below.
2. **Our helper drives the colouring** (§5). Revised the same day: TMDb Helper
   was required at first, and the Phase 0 spike dropped it (`docs/decisions.md`).
3. **Distribution**: our own GitHub repository first. We propose it to the
   official Kodi repository later, once it's stable. That brings their review
   rules and the Kodi trademark policy for the logo into scope then.
4. **Auto light/dark** follows local sunrise and sunset, alongside fixed
   Light and Dark (§4.1, §5).
5. **The hero feed is mixed** (movies, episodes, albums), served by our helper
   add-on (§5).
6. **The design is frozen** for Home, the player and the accent/mode settings
   (2026-11-30). The prototype is the spec for Phases 2 and 3: its pages
   (`home.html`, `player.html`, `settings.html`) and the values in
   `prototype/src/*.css`, whose comments name the Kodi control each part
   becomes. Where this plan and the prototype disagree, the prototype wins.
   Small tweaks from here happen directly in the skin.

### Name shortlist: an offspring of Estuary

Estuary is where a river meets the sea. These follow that water, and lean
towards cinema where they can:

| Name | Why |
| --- | --- |
| **Lido** | The sandbar between the Venice lagoon and the sea, and home of the Venice Film Festival. Water and cinema in one short, friendly word. Our pick. |
| **Delta** | Where a river fans out into many channels, like a library fanning into rows. Also "change", which suits a revamp. Common word, so harder to own. |
| **Foce** | Italian for a river mouth: Estuary's sibling. Distinctive, though English speakers will guess at the pronunciation. |
| **Tide** | The rhythm of the sea. Fits the sunrise/sunset mode switch. Short, but a crowded name in software. |
| **Lagoon** | The calm water behind the Lido. Gentle and visual, a little long for a skin name. |

Before choosing, check that the name isn't already taken by a skin in the
official repository or on the Kodi forum.
