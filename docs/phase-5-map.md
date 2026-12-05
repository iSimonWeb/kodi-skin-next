# Phase 5 (everything else): map

The survey we split Phase 5 from (PLAN §7). Only Settings has a prototype page
(`prototype/settings.html`, and that covers our own skin settings, already
built); the rest pairs Estuary's windows with the Home, library and player
includes we already have. Line references are to the tree at the start of
Phase 5 and will drift.

Sources: X = skin.next/xml; E21 = `/mnt/c/Kodi21/addons/skin.estuary/xml`;
E22 = `/mnt/c/Program Files/WindowsApps/XBMCFoundation.Kodi_21.90.952.0_x64__4n2hpmxwrvr6p/addons/skin.estuary/xml`;
H = script.next.helper. "Stock" means X differs from E21 only by the accent
repoint (`button_focus` to `$VAR[NextAccent]`) and our busy spinner; the
counts are changed lines from a CR-stripped diff. Builds on
docs/research/estuary-map.md (inventory, §1) and kodi-skinning-capabilities.md;
facts from Kodi's C++ that no skin file shows are marked **(Kodi source,
verify)**, and so are all window ids quoted here.

## 0. Key structural facts

- **Almost every Phase 5 window is still Estuary's.** Of the files in scope,
  only SkinSettings (ours, 830 lines changed) and DialogBusy (our
  `NextBusySpinner`, X/Includes_Next.xml:1626) have moved. Everything else is
  byte-identical to E21 or carries 2-27 recoloured lines.
- **Two Estuary includes frame most system dialogs.** `DialogBackgroundCommons`
  (X/Includes.xml:901: dim, panel, header label with id `header_id`) is used by
  20 dialogs, among them DialogConfirm, DialogButtonMenu, the search dialog
  1107, DialogSettings, DialogAddonSettings, DialogNumeric, FileBrowser,
  DialogMediaSource, the PVR managers and every DialogSelect layout.
  `DefaultDialogButton` (X/Includes_Buttons.xml:102) is the button in 13 of
  them. Restyling these two first re-skins the long tail at once; a dialog then
  gets its own layout only where the frame is not enough.
- **Settings controls share one include set.** `DefaultSettingButton`
  (X/Includes_Buttons.xml:48) styles the templates Kodi clones (button 7,
  radio 8, spin 9, image 11, edit 12, slider 13, label 14, colour 15) in
  SettingsCategory, DialogSettings, DialogAddonSettings, SettingsProfile,
  SettingsSystemInfo and DialogPVRGuideSearch. `DialogSettingButton` (:62)
  serves Custom_1101 (the OSD list, Phase 3 territory).
- **The media windows still wear Estuary's frame.** `DefaultBackground`
  (X/Includes.xml:1225), `TopBar` (:988, which already carries our miniplayer)
  and `BottomBar` (:1276) appear in 20-odd windows; `MediaMenuCommon` (the side
  menu) in AddonBrowser and every MyPVR* window. Phase 4 replaced all of this in
  Videos and Music with `NextLibraryBackground` (X/Includes_Next.xml:42),
  `NextLibraryFrame`/`NextLibraryHeader`/`NextRail`
  (X/Includes_NextLibrary.xml:8, :28, :138) and the views 5100/5200
  (X/Includes_NextLibraryViews.xml:15, :234). Those includes test
  `Window.IsActive(videos|music)` in places (X/Includes_NextLibrary.xml:108-126,
  :449-451, :728-866), so reusing them elsewhere means a window param, not a copy.
- **Kodi-owned ids are templates, not just targets.** Kodi clones button 1000
  into grouplist 996 for the context menu, and the settings templates above into
  grouplist 5 **(Kodi source, verify)**. Each template must survive with its id
  even when hidden, and its style is what every row gets.
- **Home already routes to most Phase 5 windows.** Logo 9101 opens
  `shutdownmenu` (X/Home.xml:389); Live TV `TVChannels` (:433); Add-ons
  `ActivateWindow(1100)`, the add-on launcher, not AddonBrowser (:495); search
  `1107` (:551); settings `Settings` (:557); the More list opens
  `RadioChannels` and `Weather` (or service settings when no weather add-on,
  X/Includes_Next.xml:938-972).
- **Kodi 22 drift is concentrated in PVR, select and add-on settings.** The
  rest of the in-scope files differ by 0-6 lines between E21 and E22.

## 1. Windows in scope

Size: XS under 60 lines of new XML, S under 200, M under 500, L above.
Risk: what is likely to break, or what we cannot see from XML.

### 1.1 Settings

| File (window) | X state | Kodi-owned ids | E21 vs E22 |
| --- | --- | --- | --- |
| Settings.xml (`settings`, 10004) | stock (0) | none: panels 9000/9001 are skin content, so the tile layout is free | 22 wraps Up/Down between the two panels (6 lines) |
| SettingsCategory.xml (`*settings`, one per section) | stock (10) | 3 category list, 5 settings grouplist, templates 7/8/9/10/11/13/14/15/20, 2 heading, 6 description, 60 scrollbar (X/SettingsCategory.xml:20-185) | 2 (case) |
| SettingsSystemInfo.xml (`systeminfo`) | stock (10) | labels 2-13, textbox 30, page buttons 94-101 in 9000, default 95 (:27-217) | 0 |
| SettingsScreenCalibration.xml | stock (10) | movers 8/9/10/12, resize 11, labels 2-4 | 2 |
| DialogSettings.xml (generic settings dialog, also profile settings **(Kodi source, verify)**) | stock (0) | 5, templates 7/8/9/11/12/13/14, 9000 buttons, 60 | 22 adds `gamecontroller` 100 |
| DialogAddonSettings.xml (`addonsettings`) | stock (2) | 3 categories, 10 template, 5 grouplist, 6 text, templates 7-15, 9000, 20, 60 | 138 lines: game-client paging and a 3588 arrow button |
| SkinSettings.xml | **ours** | none | n/a |

- **Shares**: `NextSettingsRow`/`NextSettingsValue`/`NextSettingsToggle`
  (X/Includes_Next.xml:1467-1552) and SkinSettings' backdrop (room plus two
  accent glows, X/SkinSettings.xml:11-28) are the obvious base for
  SettingsCategory: list left, help and preview right, as our own page. Tiles
  can reuse `NextSquareCard`/`NextLandscapeCard` (X/Includes_Next.xml:167,
  :221) with a glyph (`NextCardGlyph`, see library-map §6.3) in place of art.
- **Size/risk**: Settings tiles S, low (no Kodi ids). SettingsCategory M,
  medium: the level selector (basic/expert, Kodi-drawn button 20?) and the
  category list scrolling need checking on both versions. SystemInfo and
  calibration XS each once the frame exists.

### 1.2 Live TV and radio

| File (window) | X state | Kodi-owned ids | E21 vs E22 |
| --- | --- | --- | --- |
| MyPVRChannels.xml (`tvchannels`/`radiochannels`) | stock (3) | views `50,51` (fixedlists :13, :34), 28 hidden group chooser, 29/30 labels, 73 scrollbar | 0 |
| MyPVRGuide.xml (`tvguide`/`radioguide`) | stock (9) | views `50,51,52,53`, each an `epggrid` via `EpgGrid` (X/Includes_PVR.xml:530, params at X/MyPVRGuide.xml:114-157), 11 channel list | 56: `ListItem.ChannelLogo` over `Icon`, row labels |
| MyPVRRecordings.xml, MyPVRTimers.xml, MyPVRSearch.xml | stock (0) | view 50, 73, 29/30 | Recordings 44: `PVRInfoPanel`, `PVRBackendDiskspace`, `MediaFlags` |
| MyPVRProviders.xml | **absent** from X and E21 | view 50 | E22 only |
| DialogPVRInfo.xml (`pvrguideinfo`, `pvrrecordinginfo`) | stock (3) | 9000 buttons, 400 text, 61 | 366: rebuilt as DialogVideoInfo 22 (list 5000, plot 138/139, grouplist 4000, `MediaFlags`) |
| DialogPVRChannelsOSD.xml | stock (0) | 11 list, 60, 2 | 0 |
| DialogPVRChannelGuide.xml, DialogPVRGuideControls.xml, DialogPVRGuideSearch.xml, DialogPVRRadioRDSInfo.xml, DialogPVRChannelManager.xml, DialogPVRGroupManager.xml | stock (0-14) | many (GuideControls 600-605, 70040-70045; GuideSearch's edits and radios) | GuideSearch 36, GroupManager 20 (`ListItem.PVRGroupOrigin`), others 0-2 |

- **Side menu** `PVRSideBar` (X/Includes_MediaMenu.xml:42) holds the area
  switcher (grouplist 6056), view (6051), group (6054 `SendClick(28)`), sort 3,
  direction, and the Kodi radios 5-8 and 31 that a three-column layout must
  keep, hidden, as the library rail kept 3/4/10/11/16.
- **The three columns**: groups, channels, now-playing. Channels are Kodi's
  container 50. Groups are Kodi's list 11, which every PVR window
  fills and which switches container 50 natively (found in step 4a; the
  survey first assumed there was none). Now-playing reuses `PVRInfoPanel` data (X/Includes_PVR.xml:373),
  `PVRProgress` (:265), and our `NextBiasSlot` (X/Includes_Next.xml:72), which
  H already feeds from a channel's logo (H/service.py:94).
- **Add-on channel sources** (Phase 2 step 8): Home's rows come from
  `plugin://script.next.helper/?info=channels&kind=tv|radio` (H/plugin.py:19-22,
  203-262), PVR channels plus the picked add-ons' items from H's cache. Kodi's
  PVR windows never see add-on items, so "alongside PVR" means either an extra
  group in the groups column whose channel column is a plain list on that plugin
  path (focus then leaves Kodi's container 50), or the whole channel column on
  the plugin path (losing PVR's own context menu and number input). Decision
  needed before the step starts.
- **Size/risk**: L, high. Most Kodi ids of any area, the epggrid is a control
  we have not styled, real data needs a PVR backend on the dev box (PLAN §1
  notes the live v21 database must stay untouched), and 22 drifts in four files.

### 1.3 Add-on browser

| File (window) | X state | Kodi-owned ids | E21 vs E22 |
| --- | --- | --- | --- |
| Custom_1100_AddonLauncher.xml (1100, Home's Add-ons) | stock (12) | none (skin window) | 0 |
| AddonBrowser.xml (`addonbrowser`, 10040) | stock (0) | views `50,52,55`, side menu 9000 with 7/8 radios, 9 and 5 buttons, 201 label (:57-85) | 0 |
| DialogAddonInfo.xml (`addoninformation`) | stock (7) | grouplist 9000 (6-14), 13, panel 50, 5000 (:15-308); `onload` focus 6 | 5 |
| DialogAddonSettings.xml | see §1.1 | | |

**How you get there.** Home's Add-ons opens 1100 (X/Home.xml:495), and so
does the rail's Add-ons row 9007 (X/Includes_NextLibrary.xml:336). The rail's
three-dot "more add-ons" opens `addons://more/<video|audio>/`
(:1014, :1109); MyPrograms :50, MyPics :238, MyGames :102 open
`addons://more/<type>/`; search 1107 :64 `addons://search/`; Settings
`addonbrowser` bare (X/Settings.xml:122), which reopens the last path.

**1100, the launcher** (Estuary's): fixedlist 9000 (:154-221) of video,
music, games, programs, Android, pictures (each opens its media window on
`addons://sources/<type>/`), My add-ons and Install (`addonbrowser` on
`addons://user/`, `addons://all/`); one `AddonLauncherPanel` per category
beside it (X/Includes.xml:676, :23-75); grouplist 700 (:224-310): 801 browser
root, 802 `addons://outdated/`, 803 add-on system settings, 804 count.

**10040, the levels** (Kodi 22, read live):

| Path | Content | Items |
| --- | --- | --- |
| `addons://` (root) | empty | My add-ons, Recently updated, Install from repository, Install from zip, Search (5, no `..`) |
| `addons://user/` | empty | `..`, All, then 14 type folders `addons://user/<type>` |
| `addons://repos/` | addons | All repositories `addons://all/`, one row per repository |
| `addons://all/`, a repository | empty | type folders, as user |
| `addons://user/<type>`, `recently_updated/`, `outdated/`, `search/` | addons | add-ons; item path `addons://user/<id>`, Label2 the status ("Enabled") or creator - version |

- WideList (55) everywhere, sort Name, `CanFilter` true, `CanFilterAdvanced`
  false; 55 adds `ListThumbInfoPanel` and a deprecated/broken banner (:19-47);
  footer `Window(AddonBrowser).Property(Updated)`, the last repo check (:95).
- **Kodi ids**: 7 hide foreign, 8 hide incompatible (both radios Kodi enables
  only in repository listings: live, true at `repos/` and `all/`, false
  elsewhere, so `Control.IsEnabled` is their visibility, :68, :74); 9 check for
  updates; 5 add-on settings (opens `systemsettings` addons? **(Kodi source,
  verify)**); 201 the menu label 31021. No 2/3/4: sort and view live only in
  the context menu. All four ids must survive, hidden, under a rail.
- **Clash**: the rail's search defaults to id 8 (X/Includes_NextLibrary.xml:19),
  which is Kodi's hide-incompatible radio here; pass `search` as timers do.

**NextLibraryFrame's params** (X/Includes_NextLibrary.xml:15-22, header
comment :1-11): `library` (video|music) feeds `UpdateLibrary` :982, playlist
:991-998, node editor :1030; `view` is the focus target for Right/Back;
`pvr` swaps search :432-433, adds the area rows :379-412 and gates the
three-dot row :566; `search/group/deleted/hide_disabled` rename rows onto
Kodi's ids. Callers: MyVideoNav.xml:13 (`library=video`), MyPVRRecordings.xml:25
(`view=50`, `pvr`, `group=5`, `deleted=7`), MyPVRChannels.xml:39 and
MyPVRGuide.xml:23 (`view=11`, `pvr`). AddonBrowser would need: no `library`
(its rows must hide when empty), `search` off 8, the "Add-ons" row lit
(`NextRailAddons` :621 already matches `addons://`), and rows for 9, 5 and
the 7/8 radios in the three-dot menu, whose items now test
`Window.IsActive(videos|music)` (:919-1041).
- **Views**: 5100/5200 carry addons cards/rows, but `NextViewGrid` and
  `NextViewToggles` (X/Includes_NextLibraryViews.xml:215-218) only match in
  videos/music, so in 10040 neither view's layout is chosen (5100 grid shows
  on `NextViewGrid`, 5200 list on its negation) and the view key has no
  `addonbrowser` branch. Root and type levels have empty content: the icon
  row (:554) covers them with Kodi's folder icons. `NextLibraryHeader`'s title
  (`$VAR` :138-150) has no addonbrowser value.

**DialogAddonInfo** (read on Next Helper and a dev add-on, Kodi 22): ids in
9000 (:233-308), labels set by Kodi: 12 Run, 9 Configure (disabled
without settings), 13 Auto-update radio, 10 Dependencies (disabled when none),
7 Enable/Disable toggle, 8 Update (hidden when none), 14 Versions, 6
Install/Uninstall toggle. 5000 is the description's panel as a button:
it opens the changelog in 1102 (:15-27). Panel 50 is screenshots
(:68-127, a no-preview trio when empty, :37-66); a static list shows type,
origin, size, binary, status (:150-228). Default 9000, onload focus 6 when
not installed and opened from the browser (:3-4); `infobackground` from
fanart (:5) drives Estuary's background vars (X/Variables.xml:405-417).
Disclaimer :352; name/version/creator in `InfoDialogTopBarInfo` :356.
E21→E22 drift: the 5 lines are the panel's focus frame (texture
`colors/white.png` border 4, no infill, :120), and radio 13's width 262→264
plus a `hitrect` (:255, :265). No id changes.

**Library pieces for add-on info**: DialogVideoInfo's layout (fanart, header
stack, pills, More: X/DialogVideoInfo.xml:43-233, :411); `NextVideoInfoPill`
(Kodi's buttons behind Home's pills, X/Includes_NextVideoInfo.xml:98) and
`NextVideoInfoMenuRow`/`MenuBack` (:117, :265); `NextMusicInfoPool`
(X/Includes_NextMusicInfo.xml:211) for absent fanart; `NextInfoPlotBox` and
`NextAddonCard` (X/Includes_NextLibraryViews.xml:824, :100);
`NextVideoInfoBlock` (X/Includes_NextVideoInfo.xml:337) for type/origin/status.

**Helper-required button** (X/Home.xml:414-420): 3301 runs
`EnableAddon(script.next.helper)` (or `InstallAddon`), not the add-on page
PLAN asks for. `addonbrowser` on `addons://user/script.next.helper` lists
nothing (tried, both path forms); the nearest is
`addons://user/xbmc.python.script/` with the helper as a row.

- **Size/risk**: M, low-medium.

**Questions for step 7**
1. Does 1100 survive as our tile page (like Settings), or does Home's Add-ons
   go straight to 10040 on the library frame?
2. Rail rows for 9 and 5, and the 7/8 radios: rail rows, three-dot menu, or
   pills shown only in repository listings?
3. Grid or list for add-ons in 10040 (and for the empty-content levels), and
   one view key for addonbrowser or per level?
4. `library` empty: guard the video/music rows by `$PARAM[library]`, or a new
   `addons` param as `pvr` was?
5. Add-on info as a modal on the video info layout (fanart often empty), and
   which of 6-14 are pills vs More rows?
6. Screenshots panel 50: keep a row, or drop when empty?
7. Helper button: keep `EnableAddon` (does it confirm? **(Kodi source,
   verify)**), or open the script folder and let the helper row be picked?

### 1.4 Search

| File (window) | X state | Kodi-owned ids | E21 vs E22 |
| --- | --- | --- | --- |
| Custom_1107_SearchDialog.xml (1107) | stock (0) | none: a `ButtonMenuList` panel 9000 of three items (script.globalsearch, add-on search, YouTube search) | 0 |
| MyPVRSearch.xml | see §1.2 | | |

- **Shares**: `ButtonMenuList` (X/Includes_Buttons.xml:324) with the shutdown
  menu. Rich search (results in rows) would be new work through H or
  script.globalsearch; out of the brief unless decided.
- **Size/risk**: XS if it stays a menu; it comes free with the shutdown menu.

### 1.5 System dialogs

| File (window) | X state | Kodi-owned ids | E21 vs E22 |
| --- | --- | --- | --- |
| DialogSelect.xml + Includes_DialogSelect.xml (`selectdialog`, 12000) | stock (0/19) | 1 heading, 3 list, 6 detailed list, 61, buttons 5/7/8 in 9001 (X/Includes_DialogSelect.xml:3-197); per-window layouts for games and video versions/extras | 22: new `dialogselectvideo/audio/subtitle` layouts using `$MAP` (22-only), video versions gone from this file |
| DialogContextMenu.xml (`contextmenu`) | stock (3) | 996 grouplist, 1000 template, 999 background | 0 |
| DialogButtonMenu.xml (`shutdownmenu`) | stock (0) | 9000 panel, items are skin content (:17-66) | 0 |
| DialogKeyboard.xml (`virtualkeyboard`) | recoloured (27) | 311/312 heading and edit, keys 100-172, shift/caps/symbols/IME 8, 32, 302-306, 9010 panel, 313/314 | 0 |
| DialogNumeric.xml (`numericinput`) | stock (10) | 1, 4, 10-23, 4000 | 0 |
| DialogBusy.xml (`busydialog`, and the no-cancel one **(Kodi source, verify)**) | **ours** (25) | none; progress label 10 | 0 |
| DialogNotification.xml (`notification`/kaitoast) | stock (0) | 400 icon, 401/402 lines | 0 |
| DialogConfirm.xml (yes/no, ok and progress **(Kodi source, verify)**) | stock (0) | 1 heading, 9 text, 20 progress, 10/11/12 buttons in 9000 | 0 |
| DialogExtendedProgressBar.xml | stock (0) | 30/31 labels, 32 progress | 0 |
| DialogTextViewer.xml, FileBrowser.xml, DialogMediaSource.xml | stock (2-10) | 5/1000; 450/451/9000/412; 10/12/9000/9001 | 0-2 |

- **Shares**: the library rail's menu and the player's three-dot menu
  (`NextRailMenu`, X/Includes_NextLibrary.xml:679; `NextPlayerMenuButton`,
  X/Includes_NextPlayer.xml:545; `NextVideoInfoMenuRow`,
  X/Includes_NextVideoInfo.xml:117) are already our "menu" idiom (seat pill
  rows, accent focus), the right model for context menu, select and the
  shutdown menu. `NextWindowOpenClose` (X/Includes_Next.xml:589) replaces
  `Animation_DialogPopupOpenClose`. Busy is done; the player's dark variant
  lives in `NextBusyAccent`.
- **Size/risk**: frame plus select plus context menu M, medium (select has
  three layouts and 22's stream layouts overlap our Custom_1108 streams panel:
  decide whether 22's `dialogselect*` windows can ever open with our player
  menu in place **(Kodi source, verify)**). Keyboard M, medium: 70 Kodi ids
  in a fixed grid; we can restyle `KeyboardButton` rather than relayout.
  Notification, confirm, progress XS-S each, low.

### 1.6 Profiles

| File (window) | X state | Kodi-owned ids | E21 vs E22 |
| --- | --- | --- | --- |
| LoginScreen.xml (`loginscreen`) | stock (5) | fixedlist 52 profiles (:36-99), button 20 power (:111) | 0 |
| SettingsProfile.xml (`profiles`, 10034) | stock (10) | panel 2 profiles (:34), radio 4 login screen, button 5 auto login (:166-175); 9000 is skin content | 0 |
| Profile settings (`Profile settings`, 10130) and lock settings | no file of their own: **DialogSettings.xml**, already ours (step 6b; seen live for profile settings, lock settings **(Kodi source, verify)**) | DialogSettings' templates; Master's rows: Profile name, Profile picture, Lock preferences, heading "Edit profile" | see §1.1 |

**How you get there.** Settings tile Profiles opens `Profiles`
(X/Settings.xml:222); nothing on Home does. LoginScreen opens at start-up
when radio 4 is on, and after Log off: the power menu's tile 9017
(X/DialogButtonMenu.xml:346-365, shown on `System.HasLoginScreen |
ProfileCount>1`, sublabel `System.ProfileName`); Master mode is 9018 (:366,
on `System.HasLocks`), and the rail's menu has it too
(X/Includes_NextLibrary.xml:965). Estuary's TopBar shows avatar/name when
ProfileCount>1 (X/Includes.xml:1011-1032, skin bools `show_profileavatar`/
`show_profilename`); our Home bar (X/Home.xml:424-620) shows neither.

**SettingsProfile** (live, Kodi 22): list 9000 (:184-233) holds two static
items, General (id 1) and Profiles (id 2); `Container(9000).HasFocus(n)`
swaps grouplist 9001 (4 "Show login screen", 5 "Automatic login",
label2 `System.ProfileAutoLogin` = "Last used profile", disabled while the
login screen is on) for panel 2. Panel 2 lists one card per profile plus
"Add profile..." (Label 20058, which the layout tests by string to hide the
"Last login" lines 31029/Label2, :80-91). Select on a profile opens its
settings, on Add a new one **(Kodi source, verify)**. Still Estuary:
`DefaultBackground`, HomeFanart multiimage (:7-18), ContentPanel side
column (X/Includes.xml:1409), separators, the 320x380 card with shadow
(:45-155), TopBar and BottomBar (:235-238). 6b's work reaches only rows
4/5 through `DefaultSettingButton` (X/Includes_Buttons.xml:54, `tone`
Dark on Estuary's dark panel).

**LoginScreen** (130 lines): DefaultBackground, vendor logo plus string
31098 (:8-32), fixedlist 52 of 384x300 items with 200 px avatars through
`profile-diffuse.png` (:48-98), Label2 under it (:100-110, last login),
button 20 opening `ShutdownMenu` (:111-126), TopBar. `defaultcontrol
always` 52. Selecting a locked profile asks for its code through
DialogNumeric/DialogKeyboard (lock type) or the gamepad dialog
**(Kodi source, verify)**; all on step 1-3's frames already.

**Our pieces.** Settings frame (heading + clock, category column on the
left, rows on the right): X/SettingsCategory.xml:14-124 and its copy in
X/SettingsSystemInfo.xml:1-66, whose skin-content column 9000 of buttons
(:55) is the exact shape of SettingsProfile's General/Profiles list.
`NextSquareCard` (X/Includes_Next.xml:221) for avatars in panel 2 and 52;
Home's room and glows (X/Settings.xml:11-27), the logo pair (X/Home.xml:557-572),
clock `$VAR[NextClock]`; the power menu tiles for button 20.
Home's bar is inline in Home.xml, not an include, so a bar on LoginScreen
means extracting one or a bar-less page.

**Live with two profiles** (`GUI.ActivateWindow(loginscreen)` opens it
without logging off; `ActivateWindow(home)` leaves it): 52 lists Master
user and Test, both icon `DefaultUser.png` and Label2 "Never logged on";
Estuary's look as described, with the accent focus card, a plain grey
"Power Options" button and TopBar's clock only.

**Test data** (Kodi 22, ours to remove after step 8): profile "Test" (no
lock, library shared read-only from Master, Master's settings copied);
login screen off. Still missing: a profile with a thumbnail, and one with a
lock (for the code dialogs).

- **Size/risk**: S-M, low, bar the data we lack.

**Questions for step 8**
1. SettingsProfile on the settings frame with General/Profiles as the left
   column and rows/cards on the right, or the cards as a grid page like 1100?
2. Profile cards: `NextSquareCard` with avatar fallback (DefaultUser.png),
   and how "Add profile..." looks (a card, or a pill)?
3. LoginScreen: a Home-like page (room, logo pair, clock, centred row of
   square cards, power as a pill), and does it need Home's bar extracted?
4. Show the active profile anywhere on Home (bar avatar), given Estuary's
   two skin bools are gone with its TopBar?
5. (Answered 2026-12-05: we created "Test" on Kodi 22 by hand, and remove
   it when step 8 is done.)

### 1.7 Weather

| File (window) | X state | Kodi-owned ids | E21 vs E22 |
| --- | --- | --- | --- |
| MyWeather.xml (`weather`, 12600) | recoloured (21) | 20 refresh/next location (`Weather.LocationNext`, :94), `menucontrol` 10000 (opens `servicesettings,weather` on focus, :21); 20000/20001 hidden bounce buttons (:7-20) and grouplist 2000/group 567 are skin | 37 (below) |
| Includes_Home.xml (all 421 lines) | Estuary's, pruned | none | MyWeather is its only caller: WeatherWidget, Daily/HourlyItems, WeatherMapItem (:19-421) |

**How you get there.** Home's More list item Weather (X/Includes_Next.xml:1545-1550,
`NextMoreList` used at X/Home.xml:550 and X/Includes_NextLibrary.xml:880):
`ActivateWindow(Weather)` when `Weather.Plugin` is set, else
`ReplaceWindow(servicesettings,weather)`. Inside, the menu key opens the
same service settings; the add-on's own settings come from there
(DialogAddonSettings, §1.1). Location search and choice live in the add-on.

**What it shows** (X/MyWeather.xml): video/visualisation behind,
`ColoredBackgroundImages` (X/Includes.xml:1166) and `WeatherFanartVar`
(X/Variables.xml:415-418, needs skin string `WeatherFanart.path`, else
HomeFanart); grouplist 2000 of the current-conditions band 567 (temp in
font WeatherTemp, feels-like, conditions, five `WeatherIconMyWeather`
icons, X/Includes.xml:564), daily list 15100 and hourly 15200 (WidgetListCommon),
five map items 70010-70050; TopBar with location and provider; a dim and
`NextBusySpinner` while busy (:207-223).

**E21→E22 drift** (every data line): 21 reads `Window(weather).Property(X)`
plus `Weather.Temperature/Conditions/Location`, 22 reads
`Weather.Data(X)` (Current.Temperature, Current.FeelsLike, Current.Condition,
Current.Location, WeatherProvider, Daily/Hourly.IsFetched, Today.Sunrise/
Sunset); 22's `Current.Temperature` and `FeelsLike` carry the unit, so it
drops `System.TemperatureUnits`; 22 adds `Weather.LastUpdated` (12014) and
`Weather.IsUpdating`; 22 also routes outlook icons through
`WeatherOutlookIconPrefix/PostfixVar` (E22 Variables.xml:902-940). Same
drift in Includes_Home (31 property reads in E21, 0 in E22) and TopBar's
weather (X/Includes.xml:1074-1084). 22 still fills
`Window(weather).Property` (live, below), so X's 21 file works on 22.

**No add-on, live** (Kodi 22): opening `weather` directly (a favourite or
keymap; Home's route avoids it) shows band 567 with a bare "°C" and
"Feels like: °C", no lists, and no focus at all (default 15100 is hidden).
The spinner does not stick: `Weather.Temperature` read "Busy°C" before the
window first opened and "°C" after. X keeps 21's busy test
`String.StartsWith(Weather.Temperature,$LOCALIZE[503])` (:71, :208); 22
uses `Weather.IsUpdating`.

**Helper (H).** No forecast code. resources/lib/location.py (181 lines)
picks Auto mode's place: the weather add-on's place, None, or an Open-Meteo
geocoding search, stored as `location_name/latitude/longitude`
(SkinSettings row 105, X/SkinSettings.xml:147-158). auto_mode.py:33-80
reads coordinates from three add-ons' private settings (`weather.openmeteo`,
`weather.multi`, `weather.noaa`) via `weather.addon`/`weather.currentlocation`;
sun_panel.py publishes `Window(Home).Property(Next.Sun.*)` and `Next.Clock`
(SkinSettings.xml:57, :458-492). solar.py computes sunrise/sunset locally.

**Our pieces.** Home's hero type and pills (`NextHeroMeta`/`NextHeroPill`,
X/Includes_Next.xml:1780, :1795) for the current band; Home rows of
`NextSquareCard`/`NextLandscapeCard` (X/Includes_Next.xml:221, :167) for
daily/hourly; the tile-page shell (room, glows, heading + clock,
X/Settings.xml:11-50, X/Custom_1100_AddonLauncher.xml) for the window;
Settings' sun panel (X/SkinSettings.xml:440-495) as a sunrise/sunset block.

**Filled, live** (Kodi 22, weather.multi 1.2.0, one location, provider
"Yahoo"): band 567 (temp, feels-like, condition, wind, humidity,
precipitation, sunrise, sunset), daily 15100 (9 items) and hourly 15200
(22 items) all fill, with icons from `resource.images.weathericons.default`
(`Weather.ConditionsIcon`, items' `<n>.png`). Maps: `Map.IsFetched` empty, so
none show. Focus is lost on entry here too: no control has it, since
15100 is hidden when the window opens and `defaultcontrol` never retries.
**Both schemes are filled on 22**: every `Window(weather).Property(X)` we
read matched `Weather.Data(X)`, except `Current.Temperature` and
`Current.FeelsLike` ("1" against "1°C"). `Location` (both) is the
add-on's "Rome, LZ, IT"; `Current.Location` and `Weather.Location` "Rome,
Italy"; `Locations` 1; `Weather.LastUpdated` a date and time. So 21's names
work on 22 today; only the unit and the 22-only labels (`LastUpdated`,
`IsUpdating`) need a branch.

**Test data** (ours to remove after step 8): weather.multi installed and set
as Master's provider with one location. Missing: a second location (for
button 20's next location) and a provider with maps.

- **Size/risk**: M, low-medium: 21's labels work on both; maps unseen.

**Questions for step 8**
1. 21's `Window(weather).Property` names everywhere (they fill on 22) plus
   `$VAR`s for the two temperatures' unit and 22's LastUpdated, or 22's
   names with a 21 fallback per field? (Will a later Kodi drop the old
   properties? **(Kodi source, verify)**)
2. Layout: a Home-like hero band (temperature, condition, place, last
   updated) over daily and hourly card rows, or a tile page like 1100?
3. Maps (70010-70050): Multi Weather sends none here; keep, a row of
   landscape cards, or drop? And where does focus land when 15100 is hidden?
4. Icons: Kodi's weathericons resource, our Phosphor glyphs (phase 6), or
   22's `WeatherOutlookIcon.path` skin string?
5. Location: keep 20 as "next location", pills per location
   (`Weather.Data` location names), and does H's Location row stay separate
   from the weather add-on's locations?
6. Backdrop: our room and glows, or fanart codes (needs a pack and
   `WeatherFanart.path`)?
7. No add-on: keep Home's fallback to service settings, or a weather page
   empty state with a pill to pick one (today: a focusless empty band)?
8. Weather on Home (beside the clock, or a row): step 8 or never?

### 1.8 Screensaver

- **No skin file.** Kodi's screensavers are add-ons (Dim, Black, picture
  slideshow); the `screensaver` window (12900) has no skin XML in Estuary
  **(Kodi source, verify)**. A Next screensaver (fanart and bias light, clock)
  means an `xbmc.ui.screensaver` extension, most naturally in H, opening a
  WindowXML from our skin.
- **Size/risk**: M, medium, and a scope decision: it adds an extension point
  to H (an add-on manifest change).

### 1.9 Shutdown menu

- DialogButtonMenu.xml (above): Quit, Power off, shutdown timer, Suspend,
  Hibernate, Reboot, Log off, Master mode (X/DialogButtonMenu.xml:21-66), each
  gated by a `System.Can*`. Content is ours to restyle; no Kodi ids beyond the
  container.
- **Size/risk**: S, low. Opened from Home's logo; a small panel under the logo
  in the rail-menu style reads as one system with the top bar.

### 1.10 Out of the brief but in the same frame

Library-map §2 assumed MyPics, MyPrograms, MyFavourites, MyGames, MyPlaylist,
FileManager, EventLog and the playlist editors were Phase 5; PLAN §7 does not
list them. They share `DefaultBackground`/`TopBar`/`BottomBar`/side menu with
AddonBrowser and the PVR windows, and Estuary's views 50-55/500-503 must stay
for them (library-map Q2). Decision needed: fold them into the add-on browser
step (cheap once the frame takes a window param) or leave them for Phase 6.

## 2. What the side tasks touch

- **Media flags** (PLAN ~658): our token includes `NextHeroMeta`
  (X/Includes_Next.xml:1190), `NextInfoMeta` (X/Includes_NextLibraryViews.xml:958),
  `NextVideoInfoVideoTokens`/`AudioTokens` (X/Includes_NextVideoInfo.xml:362-373),
  `NextPlayerMeta` (X/Includes_NextPlayer.xml:146), and Estuary's `MediaFlags`
  (X/Includes.xml:359, still in DialogSeekBar and, on 22, in MyPVRRecordings and
  DialogPVRInfo). Overlap with Phase 5: the PVR info dialog and recordings
  list. Doing flags first lets the Live TV step use the new flag include rather
  than Estuary's.
- **Helper required** (PLAN ~666): skin.next/addon.xml `<requires>` (only
  `xbmc.gui` today, :3-5), Home.xml's rows area for the error screen, and the
  free-fallback pass across Includes_Next*. Only one XML guard on H exists
  today (X/Includes_NextLibraryViews.xml). Its re-enable button opens
  DialogAddonInfo for H (`ActivateWindow(addonbrowser,addons://user/...)` or
  similar, **verify**), so it overlaps the add-on browser step. The error
  screen can reuse Phase 5's dialog frame if it comes after step 1.

## 3. Proposed step order

The order we agreed differs from this proposal: see PLAN §7 Phase 5. Live TV
moved up after the menus, the helper-required task became step 1, search
became a results window, media flags wait until after Phase 5, and the
screensaver stays Kodi's.

1. **Dialog frame**: `DialogBackgroundCommons`, `DefaultDialogButton`,
   `NextWindowOpenClose` on dialogs; then DialogConfirm (yes/no, ok, progress),
   DialogNotification, DialogExtendedProgressBar, DialogTextViewer. Restyles
   the long tail for free.
2. **Menus**: DialogContextMenu, DialogSelect (default layout; 22's stream
   layouts checked), DialogButtonMenu (shutdown) and 1107 search, all in the
   rail-menu idiom (`ButtonMenuList` serves the last two).
3. **Keyboard and numeric**: `KeyboardButton` and the two dialogs' panels.
4. **Settings**: `DefaultSettingButton` and the settings frame, then
   Settings tiles, SettingsCategory, DialogSettings, DialogAddonSettings,
   SystemInfo, calibration.
5. **Add-on browser**: `NextLibraryFrame` with a window param, AddonBrowser on
   5100/5200, the launcher 1100, DialogAddonInfo. (Helper-required side task
   fits right after: addon.xml, Home error screen, its button to this dialog.)
6. **Profiles and weather**: LoginScreen, SettingsProfile, MyWeather (21/22
   label variables).
7. **Media flags side task** (if taken here): before Live TV, so PVR info uses it.
8. **Live TV and radio**: three columns on MyPVRChannels (groups decision,
   add-on sources), PVRSideBar's ids kept hidden, then MyPVRGuide (epggrid
   style), Recordings/Timers/Search on the frame, DialogPVRInfo (22's
   list-of-`SendClick` pattern, as DialogVideoInfo), ChannelsOSD; the PVR
   managers stay on the step 1 frame.
9. **Screensaver** (if kept in scope): H extension plus a skin WindowXML.
10. **A pass on Kodi 22 and 21.**

## Open questions

- Q1 Add-on channels in Live TV: an extra group backed by the H plugin path,
  or the whole channel column on it?
- Q2 Groups column: `pvr://channels/tv/` list, H via JSON-RPC, or the hidden
  28 select?
- Q3 Screensaver: H extension (manifest change) or leave Kodi's Dim/Black?
- Q4 MyPics, MyPrograms, MyFavourites, MyGames, playlists, FileManager, EventLog:
  Phase 5 or Phase 6?
- Q5 Settings tiles: which sections, and our skin settings as one of them?
- Q6 Search: keep 1107 as a menu, or a results window?
- Q7 22's stream select layouts: reachable alongside our player streams panel?
