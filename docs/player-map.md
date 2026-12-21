# Phase 3 (player): map

The survey we split Phase 3 from (PLAN §7). Line references are to the tree
at the start of Phase 3 and will drift as the player windows are rebuilt.

Sources: prototype/player.html (H), prototype/src/player.css (C), prototype/src/player.js (J);
skin.next/xml (X, imported verbatim from Estuary Omega = stock 21, recoloured only);
stock 21 Estuary at /mnt/c/Kodi21/addons/skin.estuary, stock 22 at
`/mnt/c/Program Files/WindowsApps/XBMCFoundation.Kodi_21.90.952.0_x64__4n2hpmxwrvr6p/addons/skin.estuary`.

## 0. Key structural fact

In Kodi, DialogSeekBar is visible whenever VideoOSD is (X/DialogSeekBar.xml:5 lists
`Window.IsActive(videoosd)`), and also on pause, seek, FF/RW, ShowInfo. So the prototype splits as
its own comments say (H:22, H:30, H:44): **DialogSeekBar draws gradient, clock, item, plot, bar,
times, step-seek label; VideoOSD draws only the buttons and the focusable slider.** The stage
classes map to conditions (C:51-57): is-osd = `Window.IsActive(videoosd)`, is-paused =
`Player.Paused`, is-seeking = `Player.Seeking | Player.HasPerformedSeek(2)`, is-pending =
`Player.Seeking`, which step 3 found true during the seek delay, on Kodi 22.

## 1. Prototype part -> Kodi

| Part | Prototype | Kodi window / control | Infolabels, builtins |
| --- | --- | --- | --- |
| Bottom gradient | H:19, C:102-124 | DialogSeekBar image, `media/next/osd_fade.png` (exists), colordiffuse CC000000, h 440, Visible/Hidden fade 220 on osd/paused/seeking | - |
| Top gradient | H:20, C:118-121 | same texture `flipy="true"`, h 220, 80000000, on osd/paused | - |
| Clock | H:23, C:154-168, J:337-341 | DialogSeekBar label, right 120 top 48 h 96, fade only, on osd/paused | `$VAR[NextClock]` (Includes_Next.xml:867, helper property) |
| Item: clearlogo / title fallback | H:24-26, C:170-200, J:305-313 | DialogSeekBar image 560x150 aspect keep, align left/bottom; fallback label next_display (Bricolage 56, 2 lines) when no logo | `Player.Art(clearlogo)`, `Player.Art(tvshow.clearlogo)`, `VideoPlayer.TVShowTitle`, `Player.Title` |
| Episode / movie line | C:201-203, J:315-323 | grouplist of labels, gap 28 | ep: `VideoPlayer.Season`, `.Episode`, `.Title`; movie: `VideoPlayer.Year`, `.VideoResolution`, `.HdrType`, `.AudioChannels` (as Home's meta tokens) |
| Plot when paused | H:27, C:204-212 | textbox 760 wide, 3 lines, `next_body26`, `Player.Paused`; C:171-173: a second, higher set of item controls for pause (grouplist can't grow up) | `VideoPlayer.Plot` |
| Pause dim | H:15, C:91-100 | black image, fade to 25% (diffuse 40000000) on `Player.Paused`, lowest layer of DialogSeekBar (or VideoFullScreen) | - |
| Seek track + fill | H:31-34, C:214-242 | progress control `Player.Progress`, 6 px, rounded bg/mid textures (new, border-sliced), bg `$VAR[NextLine]`-dark, mid accent; optional cache bar `Player.ProgressCache` | - |
| Chapter marks | H:35, C:243-251, J:328-334 | `ranges` on `Player.Chapters` (as X/DialogSeekBar.xml:281-289), 4 px black right/left textures | also `Player.SceneMarkers`, `Player.Editlist`, `Player.Cuts` (Estuary draws all four) |
| Live TV item and meta (step 7) | - | DialogSeekBar, same item: channel logo in the clearlogo's place (`Player.Icon`; a channel without one has `image://pvrchannel_tv@name`, which draws nothing, so the logo needs an encoded slash), channel name as text without; line: accent dot + Live, or `PVR.TimeshiftOffset` behind live, then number and name (dim) and the programme | `PVR.IsTimeShift`, `VideoPlayer.ChannelNumberLabel`, `VideoPlayer.ChannelName`, `Player.Title` (programme; `VideoPlayer.Title` gives the channel on 22), `VideoPlayer.Plot` |
| Live TV track (step 7) | - | `NextPlayerTrack` with PVR infos: buffer span `info2`/`info`, fill and nub on the play position, pending marks and offset slides on `PVR.TimeshiftSeekbar`; times at the window's ends | `PVR.TimeshiftProgressBufferStart/End`, `.PlayPos`, `PVR.TimeshiftSeekbar`, `PVR.TimeshiftProgressStartTime/EndTime` (programme's span, or the buffer's with no guide); `Player.Progress`/`Player.SeekBar` are meaningless on PVR |
| Back to live (step 7 follow-up) | - | VideoOSD and MusicOSD (radio): pill 711 beside Details in grouplist 709 while `PVR.IsTimeShift`; `PlayerControl(SeekPercentage(100))`, the end of the timeshift window (Kodi has no seek to live; re-playing the playing channel is a no-op) | `PVR.IsTimeShift`; on 21 with IPTV Simple + inputstream.adaptive, `PVR.TimeshiftOffset` freezes at its value on resume and IsTimeShift stays true after the seek |
| Add-on live or endless stream (step 7) | - | item + Live, no track, times, slider or button 87; in the music player, accent dot + Live under the song | `[Player.IsLive \| [Player.IsInternetStream + !Player.HasDuration]] + !LiveTV` (an add-on's radio such as SomaFM isn't `Player.IsLive`; measured on 21: internet stream true, no duration) |
| Music bar (step 8) | - | DialogSeekBar's group shows over `visualisation` too (`NextPlayerMusic`): clock, top gradient, `NextPlayerTrack` and times as on video; the pause dim, bottom gradient and item move under it into MusicVisualisation, as the dialog would cover them there | `Player.Progress`, `Player.Time`, `Player.TimeRemaining`; `Window.IsVisible(seekbar)` for the gradient |
| Music now-playing card (step 8) | - | MusicVisualisation: 250 px cover on the square card (seat, `square_mask.png` diffuse, music-notes glyph without art) where the clearlogo goes, song title (Bricolage 56, 2 lines; one scrolling line when longer, probe textbox 3901), artist then album and year in the dim with dots; on `NextPlayerInfo`, rises 92 over Details or Back to live and 40 on a pending seek; hidden under `musicinformation`/`songinformation` | `MusicPlayer.Cover` (`DefaultAlbumCover.png` when none), `Player.Title`, `MusicPlayer.Artist`, `.Album`, `.Year` |
| MusicOSD (step 8) | - | VideoOSD's layout: play/pause, stop, previous, next; repeat (repeat/repeat-once glyph, accent and a dot when on), shuffle, three-dot menu (Custom_1105); Details 710 runs `details,song.<dbid>` (helper looks up the album); auto-close timer `autoclosemusicosd` | `Playlist.IsRepeat`, `Playlist.IsRepeatOne`, `Playlist.IsRandom`, `PlayerControl(Repeat/Random)`, `MusicPlayer.DBID` (the song; no album id label on 22) |
| Music menu (step 8) | - | Custom_1105 in 1106's style: radio's record, channels, guide, RDS; visualisation settings and presets (`Visualisation.Enabled`); playlist; lyrics (`script.cu.lrclyrics`); Advanced opens `osdaudiosettings` | `Addon.Default.OpenSettings(xbmc.player.musicviz)`, `visualisationpresetlist` |
| Radio (step 8) | - | over the visualisation: channel logo inset on the card's seat (broadcast glyph without), channel name, Live or the offset and the programme; PVR track and slider; Details through the guide as live TV | `NextPlayerPvr` now also `MusicPlayer.Content(LiveTV)`; `MusicPlayer.ChannelName`; unverified, no radio channels on the test install |
| Live TV Details (step 7) | - | VideoOSD 710 sets `Next.ProgrammeInfo`=1 and opens `pvrosdguide` (selects the playing programme, after its onload); Timers.xml `nextprogrammeinfo` sends Info once the list is in; DialogPVRInfo's unload closes the hidden guide | no builtin opens the playing programme's info; Info in the OSD only toggles `Player.ShowInfo` |
| Nub, focus grows | H:39, C:252-267 | VideoOSD `slider` `<info>Player.Progress</info>` `<action>seek</action>` (as X/VideoOSD.xml:252-307), nib button-fo.png 20 px screen / 32 px accent focused; DialogSeekBar draws a 20 px nub (non-focusable slider) when VideoOSD isn't up | nib sizing: Kodi slider nib takes texture size/`nibwidth`? verify on 21 |
| Pending span | H:33, C:269-278 | second progress on `Player.SeekBar` at accent 45% (73 alpha); backward seek swaps the layering on `String.StartsWith(Player.SeekStepSize,-)` | `Player.SeekBar`, `Player.SeekStepSize` (both in 21 binary) |
| Target dot | H:37, C:279-290 | non-focusable slider on `Player.SeekBar`, nib 16 px button-fo.png | - |
| Offset label over target | H:38, C:291-299, J:82-93 | label `Player.SeekStepSize` (step 3: `Player.SeekOffset` doesn't show a pending step), `next_body_medium32`. **No native way to place a label at a percentage.** Options: conditional slide per percent (generated include, 101 Integer.IsEqual(Player.SeekBar,N) animations), or a fixed spot (centre/over nub) | - |
| Pending lift 40 px | C:149-152, J:63-67 | Conditional slide 0,-40 on item + times groups while `Player.Seeking`; reduce motion: no slide (C:356-357) but they still need to rise: use two positions with fade | - |
| Elapsed / remaining | H:41-42, C:301-312, J:48-54, 95-100 | two labels at bar ends, 26 px above centre line (900), `next_body_medium32`; remaining in dim with minus | `Player.Time`, `Player.TimeRemaining` (hh: only when long, as J:48). Atkinson digits may not be tabular: times may jitter |
| Transport buttons | H:45, C:314-347, J:199-205 | VideoOSD grouplist left, bottom safe 72: play/pause 88 (`disc88.png`), stop, prev, next 72 (`disc72.png`); glass 24FFFFFF nofocus, accent button-fo focus, two labels `next_icon32`/`next_icon_fill32` swapped on `Control.HasFocus(id)`, zoom 108 | `PlayerControl(Play)`, `PlayerControl(Stop)`, `PlayerControl(Previous/Next)` (chapter skip when chapters, J:153-157); glyph by `Player.Paused` |
| Side buttons | H:46, J:206-211 | VideoOSD grouplist right: Subtitles, Bookmarks, Settings | subs: 21 `ActivateWindow(osdsubtitlesettings)`, 22 `DialogSelectSubtitle`; `ActivateWindow(videobookmarks)`; settings: `ActivateWindow(1101)` with `settingslist_content=osd` |
| OSD in/out | C:59-61, 126-147 | per group Visible/Hidden: slide 0,24 + fade 220 cubic out; gradient/clock fade only; reduce-motion keeps fades (C:349-357). Window-level `Animation_BottomSlide` now = NextWindowOpenClose (Includes_Animations.xml:50): must not stack with it | `Skin.HasSetting(Next.ReduceMotion)` |
| Keys | J:1-4, 257-273 | DialogFullScreenInfo id 999 already maps Enter=OSD, L/R=StepBack/Forward, U/D=ChapterOrBigStep (21 names; keep) | Space = global Pause keymap |
| OSD timeout 5 s, stays when paused | J:20, 214-217 | Timers.xml `autoclosevideoosd`, always on since step 4: resets on input, pause or a dialog over the OSD | `Window.IsModalDialogTopmost(videoosd)`, `System.IdleTime` |
| Default focus play/pause | J:242-243 | X/VideoOSD.xml:3-4 already (602, 603 if no pause) | - |
| Slider up/down | J:224-241 | buttons up -> slider; slider L/R step-seek (VideoOSD hidden button 87 does StepBack/StepForward) | - |

## 2. Estuary player windows now (X = skin.next/xml)

- **VideoOSD.xml** (311): close area, help label, grouplist 201 transport (prev, rewind, play 602,
  stop, forward, next, record), 202 extras (disc menu, PVR channels/guide, playlist, info,
  bookmarks, teletext, subtitles, 3D, settings), group 6000 with hidden button 87 + 4 sliders
  (video/PVR, focused/unfocused). Keep: ids 602/603/87, slider logic, contextual PVR/menu buttons
  (open question). Replace: all layout, OSDButton look, help label, 6000 placement.
- **DialogSeekBar.xml** (433): visibility logic (lines 3-5, keep), PVR channel number input,
  osdfade, media flags (Kodi 22 removed these), centred SeekTimeLabelVar/SeekLabel, PVR progress
  include, progress + cache + slider 401/403, ranges (edit list, cuts, scene markers, chapters),
  bottom info panels for LiveTV and video (poster, plot, next-up). Replace almost all layout with
  the prototype; keep visibility, ranges, PVR progress branch (restyle later), channel input.
  Since 0.84.1 the osdfade, the centred seek labels and the PVR progress include are gone with
  Estuary's games bar, which held the last of them.
- **Custom_1109_TopBarOverlay.xml** (276): Estuary's top bar during seek/pause (seek label, time,
  chapter x/y, timeshift, mini progress, clock), on timer `1109_topbaroverlay`. Conflicts with the
  prototype (no top bar): drop or empty; Includes.xml:988 and Timers.xml:12 reference it.
- **VideoFullScreen.xml** (77): codec debug labels 10-12 (info key) and buffering ring (group 1,
  `Player.CacheLevel`). Keep; restyle the ring with the accent disc textures.
- **DialogFullScreenInfo.xml** (19): invisible input button 999. Keep as is (21 action names).
- **PlayerControls.xml** (180): popup transport dialog over library windows (1115x380 panel,
  `$VAR[PlayerLabel1/2]`, prev/play/stop/next/repeat/shuffle, thumb). Out of the prototype; keep
  Estuary panel (Phase 5) or restyle buttons only.
- **MusicOSD.xml** (348): same structure as VideoOSD: transport, extras (PVR, RDS, playlist,
  rating, repeat, shuffle, lyrics, settings -> 1105), seek sliders. Rebuilt in step 8 (§1).
- **MusicVisualisation.xml** (149): visualisation control, fanart/ArtistSlideshow background,
  `ColoredBackgroundImages` fallback, now-playing card (cover, title, artist, year, genre, album,
  next) on `Player.ShowInfo | musicosd`. Rebuilt in step 8 (§1).
- **Custom_1105_MusicOSDSettings.xml** (79): music OSD settings list (vis settings, presets...).
  Became MusicOSD's three-dot menu in step 8; the fanart toggles and the lyrics picker went.
- **VideoOSDBookmarks.xml** (136): bottom panel of bookmark thumbnails (panel 11) + buttons.
- **DialogPlayerProcessInfo.xml** (345): "o" key tech overlay, multi-page on
  `PlayerInfoDialogFocus`. Restyle only (dark panel).
- **DialogSubtitles.xml** (271): subtitle *search/download* dialog (service add-ons list 120,
  results), 1720 wide panel. Not stream selection.
- **Custom_1101_SettingsList.xml** (191): OSD settings list: audio/subtitle/video/CMS settings
  windows, AudioNextLanguage, NextSubtitle, program/resolution select, tempo (1110), plus 3D and
  games lists.
- **DialogSettings.xml** (101): renders osdaudiosettings / osdsubtitlesettings / osdvideosettings
  (1520 panel); stream pickers inside them open DialogSelect (Includes_DialogSelect.xml).
- **DialogVolumeBar.xml** (50), **DialogSlider.xml** (103), **Custom_1110_TempoControl.xml** (64),
  **Custom_1103_VolumeSlider.xml** (77, from Includes.xml:1540, a media-window button): small
  overlays; volume bar shows over fullscreen video, so it should match. **DialogBusy.xml** (50):
  Phase 5, but busy over video (`!Player.Caching`) is visible during playback.
- Shared: OSDButton (Includes_Buttons.xml:3), Animation_BottomSlide (Includes_Animations.xml:50),
  HiddenObject (Includes.xml:99), Variables.xml:304-318 SeekLabel/SeekTimeLabelVar, :333
  OSDHelpTextVar (removed in step 8, only Estuary's MusicOSD read it), :557
  PlayerControlsPlayImageVar, :413 OSDNextLabelVar.

## 3. Phase 3 items the prototype doesn't cover

- **Music OSD**: done in step 8 (§1 rows): the video bar, times and buttons, with the cover,
  song and artist/album/year in the clearlogo's place.
- **Visualisation overlay**: done in step 8: the now-playing card is the item above, drawn by
  MusicVisualisation under the seek bar; without a visualisation, the artist's fanart at 30% on
  room. Kodi 21 and an active visualisation, lyrics add-on and radio channel are unverified.
- **Audio/subtitle selection**: Kodi 21 has no dedicated stream dialog: streams are chosen in
  osdaudiosettings/osdsubtitlesettings (DialogSettings) whose list settings open DialogSelect, or
  cycled with AudioNextLanguage/NextSubtitle. Kodi 22 adds builtins `DialogSelectAudio/
  Subtitle/Video` opening windows `dialogselectaudio/subtitle/video` (stock 22 DialogSelect.xml:8-10,
  Includes_DialogSelect.xml:218/406/592, Includes_SettingsDialog.xml:56-74); absent from the 21
  binary (strings checked). DialogSubtitles = download search, a separate dialog.

## 4. Kodi 21 vs 22, risks, open questions

- Stock 21 -> 22 diffs in player windows: VideoOSD subtitle button becomes a "streams" button
  opening 1101 with `settingsdialog_content=streamselection` (1101 renamed
  Custom_1101_SettingsDialog.xml, property names `settingsdialog_*` vs our `settingslist_*`);
  DialogSeekBar loses media flags (433->341); 1109 gains `Player.Bookmarks` ranges and
  `Player.IsLive`; DialogFullScreenInfo uses 22-only `ChapterOrSceneOrBigStep*`; MusicOSD settings
  go to 1101; DialogPlayerProcessInfo grows (345->440); DialogSettings adds a gamecontroller.
  Player infolabels the prototype needs (SeekBar, SeekOffset, TimeRemaining, Chapters,
  HasPerformedSeek, SeekStepSize) are all in the 21 binary. Window ids: no change seen.
- `Player.IsLive`, `Player.Bookmarks` (1109 in 22): check presence on 21 before use.
- **Always dark vs light mode**: done in step 1: `NextRoomDark`, `NextScreenDark`,
  `NextDimDark`, `NextLineDark` and `NextAccentDark` hold the dark values whatever the mode.
- Offset label position at target: needs the 101-step conditional trick or a simpler spec.
- Pending span layering and the seek-delay condition: settled in step 3 on Kodi 22; Kodi 21 unchecked.
- Slider nib size control and rounded progress ends: need new textures; verify on 21.
- Which Estuary contextual buttons survive (rewind/forward, record, disc menu, PVR channels/guide,
  playlist, info, teletext, 3D)? Prototype shows 7 fixed buttons.
- Subtitles button: one dialog on both versions (our own DialogSelect-based picker via 1101/settings)
  or version-split (22 builtins)? `$MAP` and the 22 actions are off-limits for a 21+22 skin.
- Tabular digits: Atkinson Next times/offset may shift width each second.
- LiveTV/PVR timeshift branch of DialogSeekBar: done in step 7 (§1 rows). Since step 8 radio
  takes the same bar over the visualisation, and Estuary's bar shows only for games. Seeking
  (step and slider) unverified: the test channels are add-on-resolved streams with IPTV
  Simple's timeshift off, where Kodi reports seek enabled but every seek is a no-op and the
  buffer infos are out of range.
- OSD auto-close: settled in step 4, on at 5 s with no setting.
