# Kodi 21/22 skinning capabilities

Research snapshot, 2026-11-29. Many kodi.wiki and docs.kodi.tv pages refused
automated fetches, so items marked **[unverified]** come from background
knowledge and must be confirmed in Phase 0 of the plan (on the real Kodi 22 RC2
install, and on a Kodi 21 install).

**Status:** checked in Phase 0. The answers, and three corrections, are in
[decisions.md](../decisions.md#the-research-notes-unverified-facts); the
markers below now say confirmed or corrected.

## 1. Engine primitives [confirmed on 21 and 22]

- Animation triggers: `Conditional`, `WindowOpen`/`WindowClose`,
  `Visible`/`Hidden`, `Focus`/`Unfocus`. Effects: `fade`, `slide`, `zoom`,
  `rotate`, `rotatex`/`rotatey`, `tile`.
- Tweens: `linear`, `quadratic`, `cubic`, `sine`, `back`, `circle`, `bounce`,
  `elastic`, each with `easing="in|out|inout"`, plus `delay` and `reversible`.
- Rounded corners: `<texture diffuse="mask.png">`. Tinting: `colordiffuse`
  accepts `$VAR[]`, `$INFO[]` (so `Skin.String(...)` and window properties).
- Expressions, variables, includes with `<param>`, constants.
- **No blur or backdrop shader.** Skins show pre-blurred images produced by
  helper services (§3).
- `videowindow` works on Home while video plays.
- References: https://kodi.wiki/view/Skinning_Manual ,
  https://kodi.wiki/view/Animating_Your_Skin

## 2. 5.17.0 (Kodi 21) → 5.18.0 (Kodi 22)

- `xbmc.gui` is 5.18.0 on master and declares
  `backwards-compatibility abi="5.17.0"`, so **an addon.xml requiring 5.17.0
  should run on both**. Source:
  https://raw.githubusercontent.com/xbmc/xbmc/master/addons/xbmc.gui/addon.xml
- Kodi 22 additions seen in secondary sources: PVR multi-client infolabels,
  `VideoPlayer.ParentalRatingSource`, image-fade changes, XBT v3 read support,
  a Weather skinning API. No removed controls found. **[confirmed for the
  22 additions; the wiki page lists Kodi 22 only]** See
  https://kodi.wiki/view/Changes_To_The_Skinning_Engine in a browser.
- Stock Estuary in Kodi 22 RC2 requires 5.18.0 (read from the installed
  `addon.xml`), so its XML may use 22-only bits: check before borrowing.

## 3. Content-derived colour

- Nothing native: Kodi exposes no dominant-colour infolabel.
- **TMDb Helper service monitor (verified)**, jurialmunkey,
  https://github.com/jurialmunkey/plugin.video.themoviedb.helper/wiki/Service-Monitor
  - Enable: `Skin.SetBool(TMDbHelper.EnableColors)` (check whether
    `TMDbHelper.Service` is also required).
  - Read: `Window(Home).Property(TMDbHelper.ListItem.Colors.Main)` and
    `...Colors.Comp` (triadic, 120° hue shift).
  - Source image: `SetProperty(TMDbHelper.Colors.SourceImage,poster|fanart|thumb|landscape,Home)`.
  - Tuning: `Skin.SetString(TMDbHelper.Colors.Luminance|Saturation, 0.0–1.0)`.
  - A blur monitor works the same way (pre-blurred fanart for glass panels).
- script.colorbox: window properties `ImageColor` / `ImageCColor`. Only a
  forum thread found (https://forum.kodi.tv/printthread.php?tid=303846);
  maintenance status unknown.
- script.embuary.helper, script.skin.helper.service, script.skinvariables:
  status **[checked: only script.skinvariables is maintained]**.

## 4. Widgets and home customisation

- script.skinshortcuts 2.0.3 is in both the Omega and Piers repos
  (https://mirrors.mit.edu/kodi/addons/omega/script.skinshortcuts ,
  https://mirrors.mit.edu/kodi/addons/piers/script.skinshortcuts).
- v3 rewrite: https://github.com/MikeSiLVO/script.skinshortcuts (GPL-2.0,
  "kodi-piers+" badge, v2→v3 porting guide; templates, widgets, per-item
  backgrounds, view locking, custom-property pickers). **Piers-only**, so a
  v21+v22 skin either uses 2.0.3 or makes shortcuts optional.
- **[corrected: Arctic Fuse 2 needs skinvariables, texturemaker and TMDb
  Helper, not skinshortcuts]** Arctic Fuse / Horizon skins depend on skinshortcuts,
  TMDb Helper and script.skinvariables.
- Native widget sources need no add-on: `videodb://`, `musicdb://`, smart
  playlists (`special://skin/playlists/*.xsp`), plugin paths.

## 5. Light/dark and accent [answered by the modes spike: $VARs, not themes]

- Common pattern: colour themes in `colors/*.xml` (switched by
  `lookandfeel.skincolors`) plus `Skin.String` values set from a picker
  (`Skin.SetString(name)` opens a text input; a custom select dialog or
  `DialogColorPicker` is nicer). `colordiffuse="$INFO[Skin.String(accent)]"`.

## 6. Dev workflow

- `ReloadSkin()` builtin exists (SkinBuiltins.cpp,
  https://sources.debian.org/src/kodi/2%3A20.1%2Bdfsg-1/xbmc/interfaces/builtins/SkinBuiltins.cpp).
- `kodi-send -a ReloadSkin` (EventServer) works remotely
  (https://discourse.coreelec.org/t/refresh-skin/17093).
- JSON-RPC has no documented generic builtin call
  (https://forum.kodi.tv/showthread.php?tid=365098). `Addons.ExecuteAddon`
  of a tiny helper script that calls `xbmc.executebuiltin('ReloadSkin()')` is
  a workaround **[corrected: it stops working once the add-on has a plugin
  entry; we use `JSONRPC.NotifyAll`]**.
- **[confirmed on 22, no SVG in either]** Loose PNGs in `media/` work during development; `.xbt` via
  TexturePacker is for release. Kodi does not load SVG textures.
- **[confirmed on 22; no Content-Type header]** `VideoLibrary.GetMovies` / `GetTVShows` /
  `GetRecentlyAddedMovies` with `art` properties; artwork served at
  `http://<host>:<port>/image/<urlencoded image://...>`.

## 7. Fonts [confirmed by the fonts spike]

- TTF/OTF in `fonts/`, declared per fontset in `xml/Font.xml`. Variable-font
  axes are not addressable: bundle static weights. Prefer OFL-licensed faces.
