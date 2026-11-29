# Estuary 4.1.0 (Kodi 22 RC2): structural map

Snapshot of 2026-11-29, read from the Store install:
`/mnt/c/Program Files/WindowsApps/XBMCFoundation.Kodi_21.90.952.0_x64__4n2hpmxwrvr6p/addons/skin.estuary`.
Paths below are relative to that folder.

## 0. Top level

- `addon.xml`: imports `xbmc.gui` 5.18.0 (line 4). Eight `<res>` entries, all
  1080 px tall at different aspect ratios, all using folder `xml`. The default
  is 1920×1080 16:9.
- `colors/`: `defaults.xml` plus 13 themes (brown, charcoal, chartreuse,
  concrete, gold, green, maroon, midnight, orange, pink, rose, teal, violet).
- `media/`: `Textures.xbt`, `curial.xbt` and `flat.xbt` (a stub). `themes/curial`
  and `themes/flat` are texture themes, picked with the core Skin → Theme
  setting.
- `fonts/`: NotoSans-Regular, NotoMono-Regular, Roboto-Thin.
- `extras/backgrounds/pattern1-7.png`, `extras/home-images/`.
- `playlists/`: 13 `.xsp` files feeding the widgets (in-progress movies, recent
  unwatched movies and episodes, random, most-played and unplayed albums, …).

## 1. `xml/` inventory (115 files)

- **Media windows**: Home, MyVideoNav, MyMusicNav, MyPics, MyPrograms, MyGames,
  MyFavourites, MyPlaylist, MyMusicPlaylistEditor, MyWeather, AddonBrowser,
  FileManager, FileBrowser, EventLog, LoginScreen, Startup (only
  `ReplaceWindow($INFO[System.StartupWindow])`), Pointer, SlideShow,
  SmartPlaylistEditor, SmartPlaylistRule.
- **Playback**: VideoFullScreen (captions and the buffering group only),
  DialogFullScreenInfo (an invisible input button, id 999), VideoOSD,
  VideoOSDBookmarks, DialogSeekBar, MusicOSD, MusicVisualisation,
  PlayerControls, GameOSD, DialogPlayerProcessInfo, DialogVolumeBar,
  DialogSlider.
- **Settings**: Settings, SettingsCategory, SettingsProfile,
  SettingsSystemInfo, SettingsScreenCalibration, SkinSettings, DialogSettings,
  DialogAddonSettings.
- **PVR**: MyPVRChannels, MyPVRGuide, MyPVRProviders, MyPVRRecordings,
  MyPVRSearch, MyPVRTimers, and Dialogs PVRChannelGuide, PVRChannelManager,
  PVRChannelsOSD, PVRGroupManager, PVRGuideControls, PVRGuideSearch, PVRInfo,
  PVRRadioRDSInfo.
- **Dialogs**: AddonInfo, Busy, ButtonMenu, ColorPicker, Confirm, ContextMenu,
  ExtendedProgressBar, GameControllers (hosts all game sub-dialogs), Keyboard,
  MediaSource, MusicInfo, Notification, Numeric, PictureInfo, Select,
  Subtitles, TextViewer, VideoInfo, VideoManager.
- **Custom windows**: 1100 AddonLauncher, 1101 SettingsDialog (generic, content
  chosen by a Home window property), 1102 TextViewer, 1103 VolumeSlider,
  1104 Fanart, 1107 SearchDialog, 1109 TopBarOverlay, 1110 TempoControl.
- **Includes**: `Includes.xml` is the root. It pulls in Defaults, every
  Includes_* file (Animations, Buttons, DialogSelect, Games, Home, InfoViewer,
  Maps, MediaMenu, MusicInfo, PVR, SettingsDialog), every View_* file,
  Variables (979 lines of `$VAR`s) and Constants. `Constants_720` or
  `Constants_1080` is chosen by `System.ScreenHeight` (`Includes.xml:3-28`).
  Also Timers.xml and Font.xml.
- **Views**: 50 List (also defines `ListContainer`, `RightListPanel`,
  `ListThumbInfoPanel`), 51 Poster, 52 IconWall, 53 Shift, 54 InfoWall,
  55 WideList, 500 Wall, 501 Banner, 502 FanArt and 503 NowPlaying (both reuse
  `ListContainer`), 504 MediaList.
- **Views per window**: MyVideoNav `504,50,51,52,53,54,55,500,501,502`
  (`MyVideoNav.xml:5`); MyMusicNav `50,52,53,54,55,500`; MyPics
  `50,52,53,54,55,500`; MyGames `55,51,52,53,54,500,50`; MyPrograms
  `50,52,55,500`; MyFavourites `50,52,53,55,500`; AddonBrowser `50,52,55`;
  MyPlaylist `55,503`; MyPVRGuide `50,51,52,53`; MyPVRChannels `50,51`; other
  PVR windows and EventLog `50`.

## 2. Home.xml (1184 lines)

- **Main menu**: `fixedlist id=9000` (line 902) with a static `<content>` block
  (lines 979-1090): Movies, TV shows, Music, Disc, Music videos, TV,
  Radio, Games, Add-ons (`ActivateWindow(1100)`), Pictures, Videos,
  Favourites, Weather. Each has `<visible>!Skin.HasSetting(HomeMenuNo*Button)`
  and conditional `<onclick>`s (Movies goes to `videodb://movies/titles/`, or
  to `sources://video/` while the library is empty, lines 982-985).
- **Icon bar**: `grouplist id=700` (lines 1093-1135), `IconButton` include:
  power 804, settings 802, search 801 (→ window 1107), fullscreen 803, 805.
- **Widget panel**: `group id=2000` (line 35). One group per menu item, shown
  when `String.IsEqual(Container(9000).ListItem.Property(id),<id>)`: movies
  5000 (line 46), tvshows 6000, music 7000, addons 8000, video 11000, livetv
  12000, radio 13000, favourites 14000, weather 15000, musicvideos 16000,
  pictures 4000, games 17000, disc 21000.
- **Widget rows**: `<include content="WidgetList*" condition="Library.HasContent(x) + !Skin.HasSetting(home_no_..._widget)">`
  with params `content_path`, `widget_header`, `widget_target`, `list_id`,
  `sortby`, `sortorder`, `browse_mode`, `item_limit`, `info_update`, `icon`
  (example at lines 54-100). Wrapped by `WidgetGroupListCommon`; `ImageWidget`
  is the empty-library fallback.
- **Widget includes** (`Includes_Home.xml`), each a `panel id=$PARAM[list_id]`:
  `WidgetListPoster` (28), `WidgetListEpisodes` (150), `WidgetListSquare`
  (213), `WidgetListCategories` (277), `WidgetListPVR` (413), `WeatherWidget`
  (628), `WidgetListCommon` (1026), `BusyListSpinner` (1038), plus static
  `MovieSubmenuItems` / `TVShowSubmenuItems` (387, 403).
- **Content paths**: `library://video/movies/`, `videodb://movies/genres/`,
  `videodb://movies/sets/`, `special://skin/playlists/*.xsp`, `addons://…`,
  `pvr://tv/`, `pvr://channels/tv/*?view=lastplayed`,
  `pvr://recordings/tv/active?view=flat`, `favourites://`.
- **Helper add-ons**: none required. Optional ones, behind `System.HasAddon`
  checks: script.image.resource.select, plugin.library.node.editor,
  script.embuary.info, script.globalsearch, script.artistslideshow,
  script.cinemavision, plugin.program.autocompletion, and resource.images.*
  packs (genre icons, studios, weather).

## 3. Colours and themes

- `colors/defaults.xml` defines 19 names. The accent is **`button_focus`**
  (`FF12A0C7`), with `button_alt_focus` (`8012A0C7`), `selected` (`FFFFB70F`),
  `dialog_tint`, `dialog_header_tint`, primary and secondary background, and
  others.
- Each theme file overrides 7 of them. **Kodi itself** loads `defaults.xml` and
  layers the theme picked in the core setting `lookandfeel.skincolors` on top.
  No skin XML references the theme files, and SkinSettings has no colour
  controls.
- Colour is applied with `colordiffuse="button_focus"` on white textures
  (`Defaults.xml:30`, `Includes.xml:1465,1695`, `DialogSeekBar.xml:137`).

## 4. Video OSD

- **DialogSeekBar.xml** (341 lines): auto-visible. `Player.ProgressCache` and
  `Player.Progress` bars (lines 122-139), PVR progress, seek sliders 401/403,
  `ranges` controls for edit list, cuts, scene markers, chapters and bookmarks
  (151-198), a bottom info panel, `MediaFlags`.
- **Custom_1109_TopBarOverlay.xml**: seek label, clearlogo
  (`$VAR[PlayerClearLogoVar]`), clock and end time, on a skin timer.
- **VideoOSD.xml** (309 lines): grouplists 201 (transport) and 202 (extras)
  with 15 `OSDButton`s. Settings buttons set `settingsdialog_content`
  (`streamselection`, `3d`, `videosettings`) and open 1101.
- **Timers.xml**: `autoclosevideoosd` (driven by `Skin.HasSetting(OSDAutoClose)`
  and `Skin.Numeric(OSDAutoCloseTime)`) and `1109_topbaroverlay`.

## 5. Skin settings

- `SkinSettings.xml`: four categories (General, Main menu items, Artwork,
  On-screen display), about 100 `Skin.HasSetting` bools (mostly
  `home_no_*_widget` and `HomeMenuNo*Button`), `Skin.SelectBool` groups for
  rating style, profile display and original-title format, and a few
  `Skin.String`s (background_overlay, HomeFanart.*, WeatherFanart.*,
  OSDAutoCloseTime).

## 6. Fonts

- Fontset `Default`: NotoSans-Regular for almost everything (font10–font60,
  `_narrow` variants, `*_title`), Roboto-Thin 70 for the clock, NotoMono.
- Fontset `Arial`: the same names on Kodi's `arial.ttf`, for CJK and other
  scripts.

## 7. Porting to Kodi 21 (5.17.0): constructs to check

Inferred from source, then checked against the Kodi 21 binary and Estuary
(see [decisions.md](../decisions.md#the-research-notes-unverified-facts)):

- **`<map>` / `$MAP[]`** lookup tables (`Includes_Maps.xml`, used in
  `Variables.xml:777-786` and `Includes_DialogSelect.xml`). Confirmed new in 22.
  Replace with `<variable>` value lists.
- **RetroAchievements**, leaderboards, cheats and indicators dialogs
  (`DialogGameControllers.xml:13-22`, `Includes_Games.xml`). Drop for 21.
- **Video extras and assets** (`Container.Content(videoassets|videoextras)`,
  `managevideoextras`). Corrected: extras management and
  `ListItem.HasVideoExtras` are in 21; only the `videoextras`/`videoassets`
  container contents are new in 22.
- `Skin.Numeric()` / `Skin.SetNumeric` are in 21 (Estuary 21 uses both). The
  `ChapterOrSceneOrBigStepForward/Back` actions are new in 22: map them to
  `ChapterOrBigStepForward/Back` for 21.
- Already present in 20–21: Timers.xml, `Skin.SelectBool`, `ranges`, the
  `lighten` font style, MyPVRProviders.

All of this is another reason to fork from the Omega-branch Estuary (see the
plan) rather than the 22 copy.
