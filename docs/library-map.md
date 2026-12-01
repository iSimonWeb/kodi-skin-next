# Phase 4 (library browsing and info): map

The survey we split Phase 4 from (PLAN §7). There is no prototype page for this
phase, so this map pairs Estuary's library windows with the Home parts we
already built. Line references are to the tree at the start of Phase 4 and will
drift as the windows are rebuilt.

Sources: X = skin.next/xml (library windows are Estuary Omega's, recoloured
only: MyVideoNav and MyMusicNav are byte-identical to stock 21 bar line
endings); E21 = `/mnt/c/Kodi21/addons/skin.estuary/xml`; E22 =
`/mnt/c/Program Files/WindowsApps/XBMCFoundation.Kodi_21.90.952.0_x64__4n2hpmxwrvr6p/addons/skin.estuary/xml`;
H = script.next.helper. Builds on docs/research/estuary-map.md (views per window,
§1) and kodi-skinning-capabilities.md; facts from Kodi's C++ that no skin file
shows are marked **(Kodi source, verify)**.

## 0. Key structural facts

- **A view is a container whose id is listed in `<views>` and which is visible
  for the current `Container.Content`.** Kodi offers, and `Container.NextViewMode`
  cycles through, only the listed ids whose container is visible. Estuary gates
  each view by content in its `<visible>`, so "which views a content type gets"
  is read straight off those conditions (§1).
- **Focus on id 50 means "the current view".** Estuary's side menu sends Right
  and Back to 50 (X/Includes_MediaMenu.xml:369-372) and the windows default to 50
  (X/MyVideoNav.xml:3, X/MyMusicNav.xml:3), yet both reach 500-series views:
  Kodi redirects focus on 50-59 to the active view **(Kodi source, verify that
  ids above 59 are covered too)**. A header's `ondown` can therefore be `50`.
- **Kodi-owned buttons stay, hidden.** Sort (3) and order (4) are hidden buttons
  the menu clicks with `SendClick` (X/Includes_MediaMenu.xml:303-310, 384-397).
  Any toolbar keeps them and drives them the same way.
- **The colour helper runs only on Home.** H/service.py:325-326 drops to the
  `AWAY_S` poll off Home and the bias properties are fed from Home's containers
  (H/service.py:75-81). Tinting library views and info dialogs needs the helper
  to read `Container.ListItem` in Videos, Music and the info dialogs: a helper
  change, step 1 or 4.
- **The library windows keep Estuary's frame**: `DefaultBackground`
  (X/Includes.xml:1221), `TopBar` with breadcrumbs and our miniplayer
  (X/Includes.xml:984, miniplayer at :1045), `BottomBar` (:1272), `MediaFlags`
  (:359), the side menu (X/MyVideoNav.xml:95-172).

## 1. Content types -> views and the labels they need

Views per window: MyVideoNav `50,51,52,53,54,55,500,501,502` (X/MyVideoNav.xml:5;
E22 adds 504 first, E22/MyVideoNav.xml:5); MyMusicNav `50,52,53,54,55,500`
(X/MyMusicNav.xml:6). Visibility per view: 50/502/503 share `ListContainer`
(X/View_50_List.xml:139), 51 (X/View_51_Poster.xml:46), 52
(X/View_52_IconWall.xml:20), 53 (X/View_53_Shift.xml:57), 54
(X/View_54_InfoWall.xml:393), 55 has no condition (X/View_55_WideList.xml:10-24),
500 (X/View_500_Wall.xml:24), 501 (X/View_501_Banner.xml:23).

| Content | Window | Estuary views offered | Labels and properties each part needs |
| --- | --- | --- | --- |
| movies | Videos | 50, 51, 53, 54, 55, 500, 502 | Art(poster), Art(fanart), Art(clearlogo), Label, Year, Duration, Rating, Mpaa, Plot/PlotOutline, Tagline, PercentPlayed, IsResumable, Playcount/Overlay, IsCollection, HasVideoVersions, HasVideoExtras (X/View_51_Poster.xml, X/Variables.xml:431-452); stream flags VideoResolution, HdrType, AudioChannels (as `NextPlayerMeta`, X/Includes_NextPlayer.xml:140) |
| sets | Videos | 50, 51, 53, 54, 55, 500, 502 | as movies, plus Property(Watched)/Property(Total) (X/Variables.xml:294); the set's movies through `InfoList` sorted by year (X/MyVideoNav.xml:67-78, X/Includes.xml:147) |
| tvshows | Videos | 50, 51, 53, 54, 55, 500, 501, 502 | Art(poster), Art(banner) (501), Art(fanart), Art(clearlogo), Label, Year, Premiered, Status, Studio, Property(WatchedEpisodes)/Property(TotalEpisodes) (X/Variables.xml:293), Plot |
| seasons | Videos | 50, 51, 53, 54, 55, 500, 502 | Art(poster) else Art(season.poster)/Art(tvshow.poster), Season, Property(WatchedEpisodes/TotalEpisodes), TVShowTitle; Kodi 22: `Container.ShowPlot` when the season has no plot (E22/MyVideoNav.xml:52-53, E22/Variables.xml:411-414) |
| episodes | Videos | 54, 55, 500 (not 50, 51, 53, 502) | Art(thumb) (spoiler rule on `hideunwatchedepisodethumbs`, X/Variables.xml:65-67), TVShowTitle, Season, Episode, Title, Plot, Duration, PercentPlayed, Premiered |
| musicvideos | Videos | 53, 54, 55, 500 | Art(thumb) or Art(poster) on `show_musicvideoposter` (X/View_500_Wall.xml:25-51), Artist, Title, Album, Year, Genre (X/Variables.xml:141) |
| videos (plugin items) | Videos | 53, 54, 55, 500 | Label, Art(thumb/fanart/poster), Plot, Duration |
| genres, years, studios, countries, tags, roles, actors | both | 52, 55 | Label, Icon; genre and studio icons from resource packs (X/Variables.xml:75-80) |
| files, sources, root (`""`), playlists, unknown | both | 52, 55 | Label, Label2 (size/date by sort, X/Variables.xml:89-98), Icon, IsFolder, IsParentFolder |
| addons | both | 55, 500 | Label, Icon, AddonDescription, AddonVersion, origin (`AddonsOriginVar`, X/View_55_WideList.xml:253-328) |
| videoassets, videoversions, videoextras | Videos | 504 only (Kodi 22, E22/View_504_MediaList.xml:10-25, `videoasset_true` E22/Includes.xml:31) | VideoVersionName, Label, Art(thumb); on 21 these lists fall to 55 |
| artists | Music | 53, 54, 55, 500 | Art(thumb), Art(fanart), Label, Genre, Property(artist_description) (X/Variables.xml:142) |
| albums | Music | 53, 54, 55, 500 | Art(thumb), Label, Artist, Year, Genre, Property(album_description) (X/Variables.xml:140) |
| songs | Music | 55 only (`SongsListLayout`, X/View_55_WideList.xml:208-252) | TrackNumber, Title, Artist, Album, Duration, Year, UserRating, Playcount, `MusicTrackInfo` (X/Variables.xml:145) |
| mixed (plugins) | Music | 53, 55 | Label, Art(thumb) |

Side panels by view: `ListThumbInfoPanel` beside 55 in Videos
(X/MyVideoNav.xml:20-26) and beside 54/55 in Music (X/MyMusicNav.xml:18-23),
showing `IconWallThumbVar`, `ListBoxInfoVar` or the episode's plot
(X/View_50_List.xml:227-356); a title-and-plot `ContentPanel` beside 50, 54 and
21:9 banners (X/MyVideoNav.xml:27-80); `RightListPanel` with poster and
`RatingCircle` for 50/503 (X/View_50_List.xml:42-119).

## 2. Estuary's views and their fate

| Id | Estuary view | Windows using it (X) | Proposal |
| --- | --- | --- | --- |
| 50 | List: fixedlist left of a poster panel (X/View_50_List.xml:3-41, 120-226) | Videos, Music, Pics, Programs, Favourites, Games, AddonBrowser, every PVR window, EventLog, playlist editor | Compact list (step 5) in Videos/Music; Estuary's 50 stays for the others until Phase 5, so the include must stay too |
| 51 | Poster: horizontal fixedlist with a large focused poster and plot (X/View_51_Poster.xml:31-60) | Videos, Games, PVR channels/guide | Fold into the poster wall |
| 52 | IconWall: 440x280 / 348x181 tiles for folders, genres, sources (X/View_52_IconWall.xml:8-160) | Videos, Music, Pics, Programs, Favourites, Games, AddonBrowser, PVR guide | Fold into the card grid as landscape cards with a glyph or icon; Estuary's 52 stays for Phase 5 windows |
| 53 | Shift: horizontal fixedlist with plot boxes and a set's movie panel (X/View_53_Shift.xml:47-120) | Videos, Music, Pics, Favourites, Games, PVR guide | Drop from Videos/Music |
| 54 | InfoWall: 320x445 panel with titles under every item (X/View_54_InfoWall.xml:379-470) | Videos, Music, Pics, Games | Fold into the card grid (labels only on focus, PLAN §4.4) |
| 55 | WideList: full-width list, the only view for songs and add-ons (X/View_55_WideList.xml:10-328) | every list window | Landscape list for video items, compact list for songs/files (step 5) |
| 500 | Wall: dense panel, 300 px cells by content (X/View_500_Wall.xml:10-140) | Videos, Music, Pics, Programs, Favourites, Games | Poster wall (step 4) |
| 501 | Banner: tvshows only, 900x220 (X/View_501_Banner.xml:10-60) | Videos | Drop (banners are rare on modern scrapes) |
| 502 | FanArt: list over a large fanart panel (X/View_502_FanArt.xml:3-76) | Videos | Drop: the landscape list carries the fanart as backdrop |
| 503 | NowPlaying (X/View_503_NowPlaying.xml) | MyPlaylist (`55,503`) | Stays, Phase 5 |
| 504 | MediaList, Kodi 22 only (E22/View_504_MediaList.xml) | Videos (versions, extras) | Compact list with a 22-only content branch; nothing on 21 |

Because Phase 5 windows (MyPics, MyPrograms, MyFavourites, MyGames,
AddonBrowser, PVR) include the same `View_*` files, our new views take new ids
or new includes rather than rewriting Estuary's in place. Kodi accepts any
container id in `<views>`, so a fresh range (for example 5100-5199) keeps both
sets apart; open question Q2.

## 3. The side media menu

Built from `MediaMenuCommon` (X/Includes_MediaMenu.xml:272-311), slid in 520 px
when `sidebar_visible` holds (X/Includes.xml:45, X/Includes_MediaMenu.xml:276),
entered by Left from a view (`onleft 9000`, X/View_50_List.xml:134) or the
mouse strip 6130 (X/Includes_MediaMenu.xml:420-430).

| Control (id) | Where | What it runs |
| --- | --- | --- |
| View (6051), label `Container.Viewmode` | X/Includes_MediaMenu.xml:377-383 | `Container.NextViewMode`, shown when `Container.ViewCount > 1` |
| Sort by (6053), label `Container.SortMethod` | :384-390 | `SendClick(3)` on hidden 3 (:303-306), which Kodi turns into a sort-method select **(Kodi source, verify)**; shown on `Control.IsEnabled(3)` |
| Order (6052), label `Container.SortOrder` | :391-397 | `SendClick(4)` on hidden 4 (:307-310) |
| Search (8) | :398, :414-419, Videos and Music only | Kodi's library search **(Kodi source, verify)** |
| Filter (19) | :399-404 | Kodi's keyboard filter, on `Container.CanFilter` |
| Filter, advanced (199) | :405-411 | `Filter` builtin (smart filter dialog), on `Container.CanFilterAdvanced` |
| Watched toggle (10), count in label2 | X/MyVideoNav.xml:102-108 | Kodi cycles all/unwatched/watched **(Kodi source, verify)**; library video content only |
| Party mode (16) | X/MyVideoNav.xml:113-118 (musicvideos), X/MyMusicNav.xml:57-60 | Kodi-handled radiobutton |
| Unlock shares (11) | X/MyVideoNav.xml:119-126 | `mastermode`, when `system.haslocks` |
| Update library (619) | X/MyVideoNav.xml:127-135, X/MyMusicNav.xml:49-56 | `UpdateLibrary(video|music)`; alt label while scanning |
| Go to playlist (612) | X/MyVideoNav.xml:136-142, X/MyMusicNav.xml:61-66 | `ActivateWindow(videoplaylist|musicplaylist)` |
| Get more (621) | X/MyVideoNav.xml:143-149, X/MyMusicNav.xml:67-72 | `ActivateWindow(addonbrowser,addons://more/…)` in add-on lists |
| Manage nodes (622) | X/MyVideoNav.xml:150-157, X/MyMusicNav.xml:79-86 | plugin.library.node.editor, install/enable/open |
| Studio icons (623) | X/MyVideoNav.xml:158-163 | `InstallAddon(resource.images.studios.white)` |
| Add-on settings (624) | X/MyVideoNav.xml:164-169, X/MyMusicNav.xml:73-78 | `Addon.OpenSettings($INFO[Container.PluginName])` |
| Now playing transport (14100) | X/Includes_MediaMenu.xml:312-360 | play, stop, next, fullscreen, playercontrols; redundant with our miniplayer |

**What a toolbar replacing it needs**: the hidden 3 and 4 kept; pills for
sort (label `Container.SortMethod`, `SendClick(3)`), order (`SendClick(4)`,
glyph on `Container.SortDirection(ascending)`), filter (19 or 199 by
`Container.CanFilterAdvanced`), search (8), watched filter (10, video only),
and the list/grid toggle (§5). The rarely used actions (update library,
playlist, node editor, get more, add-on settings, party mode, unlock) fit a
three-dot pill opening a `DialogButtonMenu` or a Custom window, as the player's
menu does (Custom_1106). The filter's typed text shows in `Container.FilterText`
**(verify name)**, which the toolbar should show as a removable chip. Kodi
also binds the remote's Menu key on these windows to the side menu via
`menucontrol 9000` (X/MyVideoNav.xml:6, X/MyMusicNav.xml:5): pointing
`menucontrol` at the toolbar keeps that key working.

## 4. The info dialogs

### DialogVideoInfo (movieinformation)

Ours is E21 recoloured (42 changed lines). Ids Kodi acts on, from X:

| Id | Role | X ref |
| --- | --- | --- |
| 8 | Play, or Browse for tvshow/season/set (togglebutton in 21) | X/DialogVideoInfo.xml:3 (default), :538 |
| 11 | Trailer, when `ListItem.Trailer` | :545 |
| 7 | User rating, enabled outside plugins and sets | :561 |
| 13 | Director's other titles, when `ListItem.Director` | :615 |
| 14 | Versions (movies) | :629 |
| 15 | Extras (movies) | :635 |
| 10 | Choose art, `Control.IsEnabled(10)` | :649 |
| 6 | Refresh, `Control.IsEnabled(6)` | :655 |
| 50 | Cast (Label = actor, Label2 = role, Art(thumb)), or the set's movies under `Container.Content(Sets)` | :303-520 (sets layout :428) |
| 441, 101, 102, 443, 999 | skin's own: CinemaVision, embuary info, fanart viewer, go to set, album | :551, :595, :607, :641, :621 |
| 138/139, 4000, 140 | skin's own plot button (opens 1102) and metadata grouplist | :83-145, :146 |

Resume is not a button: Kodi asks resume/start on Play **(Kodi source, verify;
Estuary has no id 9)**. Seasons are not in the dialog: a seasons row for a show
needs our own list on `videodb://tvshows/titles/$INFO[ListItem.DBID]/`
(proposal, verify that a list content path resolves inside the dialog).
Labels used: X/DialogVideoInfo.xml uses Art(poster/fanart/thumb/banner),
TVShowTitle, Season, Episode, Year, Premiered, Genre, Director, Writer, Studio,
Country, Mpaa, RatingAndVotes, UserRating, Set, Tag, Status, PlayCount,
LastPlayed, DateAdded, VideoVersionName, Trailer, Plot.

**Kodi 22 differences** (E22/DialogVideoInfo.xml): Kodi's buttons 6, 7, 8,
10, 11, 13, 14, 15 become hidden objects (:8-30) driven by a static list 5000
whose items `SendClick` them (:547, :642-741); focus opens on that list with
`SetFocus(5000,0,absolute)` (:3); a **Media details** item opens the new
`InfoViewerLayout` with stream info (:660-662, :833); the fanart goes to Home's
`infobackground` property on load (:4); the plot is `VideoInfoPlotVar`, a
season falling back to the show's plot (E22/Variables.xml:411-414). The
hidden-buttons-plus-list pattern also works on 21 (`SendClick` and list
`<content>` are old), so we can use one dialog for both.

### DialogMusicInfo (musicinformation, songinformation)

Ours is E21 recoloured; 21 vs 22 differ only in track-row widths and rating
circles (77 changed lines, E22/DialogMusicInfo.xml). The same file serves song
info (`songinformation`, X/DialogMusicInfo.xml:181).

| Id | Role | X ref |
| --- | --- | --- |
| 8 | Play | X/DialogMusicInfo.xml:409 |
| 6 | Refresh | :414 |
| 10 | Choose art | :419 |
| 12 | Kodi-labelled switch between artist and album info (empty label, Kodi fills it) **(Kodi source, verify)** | :424 |
| 7 | User rating (albums, songs) | :369 |
| 50 | The artist's albums, or the album's tracks under `Container.Content(songs)` | :183-195 |
| 9000 | button grouplist, default control | :3, :354 |
| 41, 400, 33333-33335 | skin's own: static metadata list (X/Includes_MusicInfo.xml:3, 70, 152), text, top bar | :448, :168, :514-530 |

Labels: Album, Artist, Year, Genre, TrackNumber, DiscNumber, Duration,
Properties Album_* and Artist_* and Role.* (X/Includes_MusicInfo.xml).

## 5. Header to 9190, and the remembered toggle

- **9190 today**: the miniplayer's button (X/Includes_Next.xml:559-574) sits in
  `TopBar` on library windows (X/Includes.xml:1045-1050) with
  `onleft/onright/ondown` only for `Window.IsActive(home)` (:568-573), and no
  view's `onup` reaches it: lists wrap to themselves (X/View_50_List.xml:136,
  X/View_55_WideList.xml:21-22). Home reaches it by Right from the sections
  (X/Home.xml:404).
- **Proposal**: a library header include (title in Bricolage 56, the toolbar
  pills, then 9190 at the right, as on Home). Every view's `onup` goes to the
  toolbar; the toolbar's `onright` from its last pill goes to 9190 when
  `$EXP[NextMiniPlayerShown]`; 9190 gains `ondown` 50 and `onleft` to the
  toolbar for `Window.IsActive(videos) | Window.IsActive(music)`. H's
  `MINI_STRANDED` rescue (H/service.py:72-74) runs only on Home and needs the
  same for library windows.
- **Per-window toggle**: Kodi already saves the view per path in its view
  database, so `Container.SetViewMode(<id>)` alone is remembered per folder
  **(Kodi source, verify on library nodes)**. Remembering per window (or per
  content) needs a skin key: `Skin.SetString(Next.View.<window>.<content>,grid|list)`
  set by the toggle, and applied with `Container.SetViewMode($VAR[NextViewFor…])`
  when content changes. Kodi has no content-changed event in XML; options are
  the window's `onload` (too early before the folder loads?), a Timers.xml timer
  on `!String.IsEqual(Container.Viewmode,…)`, or the helper. Simplest: one
  toggle pill that runs `Container.SetViewMode(5100)`/`(5101)` and a key per
  content, with the content-gated `<visible>` on each view doing the rest.
  `Container.Viewmode` gives the label, `Container.ViewCount` hides the pill
  when only one view applies.

## 6. Design direction per step (proposals)

Common ground (PLAN §4): room background, one axis at x=120, Bricolage for
headings and Atkinson for everything else, cards in their content's shape with
only the focused card labelled, metadata as spaced tokens, no shadows. The one
bold thing stays the bias light: the focused item's colours behind the grid.
Everything else on these screens is quiet, so the artwork carries them.

1. **Default backdrop.** A glow pair in `accent` at low strength (or a neutral
   `line`-tinted pair in light mode) through the existing `NextBiasSlot`
   (X/Includes_Next.xml:36-76), so an item without fanart or colours still
   lights the room rather than dropping to flat `room`. Home's hero and rows use
   it where they now show nothing. Q: accent-tinted, or a fixed neutral blue-grey
   independent of the accent pick?
2. **Library frame.** Header row at the top bar's height: a Bricolage 56 title
   (`BreadcrumbsVideoVar`, X/Variables.xml:470-477, rewritten per node), the
   item count in `dim`, the toolbar as pills right of the title, 9190 and the
   clock at the right. The side menu goes. Q: does the header compact on Down as
   Home's bar does, or stay fixed? Q: sort/filter as pills with labels, or icon
   pills with the value in a tooltip line?
3. **Card grid.** A panel of Home's cards per shape (posters 216x324, landscape
   400x225, square 250x250, X/Includes_Next.xml:78-230), with Home's focus zoom
   and ring. At a 1680 px content width that is about 7 posters, 4 landscape or
   6 squares per row. Folders and genres take landscape cards with a glyph
   (`NextCardGlyph`, X/Includes_Next.xml:354). The focused card's title, meta
   tokens and a two-line plot sit in a fixed band below the header, so the grid
   itself stays label-free. Q: band above the grid (moves the grid down) or a
   left column (narrows it)?
4. **Poster wall.** Smaller posters packed tight, the whole wall
   over the bias backdrop at full strength; the focused poster's title appears
   only in the header band. Needs the helper to follow `Container.ListItem` in
   Videos (§0). Q: is this a separate view from the grid, or the grid at a
   smaller card size?
5. **Landscape and compact lists.** Landscape list: a row of a 400x225 landscape
   card, title, meta tokens and plot, with the focused row's fanart as backdrop;
   for movies, shows and episodes. Compact list: 32 px items with the accent bar
   and `seat` highlight (PLAN §4.4) for files, sources, songs, genres and
   add-ons; Label2 right-aligned in `dim`. Q: do episodes default to the
   landscape list, as seasons are short?
6. **Views per content.** Videos: grid, poster wall, landscape list, compact
   list, each gated by content as in §1; Music: square grid for artists and
   albums, compact list for songs. Estuary's 50-55/500 stay listed for the
   Phase 5 windows only. Q: keep Estuary's views reachable in Videos/Music as a
   fallback for plugin content we don't style?
7. **DialogVideoInfo.** Full screen rather than a panel: the item's fanart and
   bias glow as backdrop, clearlogo (Bricolage 88 fallback) at x=120, meta tokens
   (year, runtime, rating, Mpaa, 4K/HDR/Atmos), plot capped at 60 characters a
   line, then a pill row (Play/Resume first, Trailer, Versions, Extras, more)
   in the Kodi 22 list-of-`SendClick` pattern, then rows: cast as round or
   square portrait cards, seasons as posters for a show, the set's movies for a
   set. Q: Resume as its own pill via `PlayMedia(…,resume)` when
   `ListItem.IsResumable`, or leave it to Kodi's prompt? Q: Media details
   (22 only) shown on 21 from our own stream labels?
8. **Music.** Artists and albums as square cards, songs as the compact list
   with track number and duration. DialogMusicInfo: cover on the square card
   (as the music player's now-playing card), album meta tokens, tracks as a
   compact list (list 50) beside it, description below. Q: artist info as the
   same layout with albums as a square row?

## Open design questions

- Q1 Default backdrop: accent-tinted glow or fixed neutral?
- Q2 New view ids in a fresh range (5100+) so Phase 5 windows keep Estuary's?
- Q3 Header: compacts on Down like Home's, or fixed?
- Q4 Toolbar: labelled pills or icon pills? Rare actions behind a three-dot menu?
- Q5 Toggle memory: per window, per content type, or Kodi's per folder?
- Q6 Focused item's text: band above the grid, or a left column?
- Q7 Poster wall: its own view, or the grid at a smaller size?
- Q8 Episodes default to the landscape list?
- Q9 Keep an Estuary view as a fallback for unstyled plugin content?
- Q10 Video info: a Resume pill of our own? Media details on 21?
- Q11 Seasons row in video info from `videodb://tvshows/titles/<id>/`?
- Q12 Artist info: albums as a square row in the album layout?
- Q13 The helper following library and info-dialog items: step 1 or step 4?
