# Next

A Kodi skin (`skin.next/`) and its helper add-on (`script.next.helper/`).
The dev loop is in docs/development.md; `tools/dev/k.sh help` lists the helper below.

## Visual style

The full rules are PLAN.md §4 ("Bias light"); read §4.1-4.5 before
designing a window. What gets missed most:

- Colours only through the token variables (`$VAR[NextRoom]`, `NextSeat`,
  `NextScreen`, `NextDim`, `NextLine`, `NextAccent`, `NextAccentGlow`), never
  hex: they follow light and dark. The `*Dialog` variants are for anything
  that can sit over the always-dark player.
- Fonts by role and size: `next_display_*` (Bricolage) for headings and
  titles, `next_body*` (Atkinson) for everything else, on PLAN §4.2's scale.
- Reuse before drawing: the room and glows (`xml/Settings.xml` top), the
  settings frame (`xml/SettingsCategory.xml`), the library frame
  (`xml/Includes_NextLibrary.xml`), and in `xml/Includes_Next.xml`
  `NextHeroPill`, `NextPosterCard`/`NextLandscapeCard`/`NextSquareCard`,
  `NextBarIcon`, `NextBusySpinner`.
- 120 px side margins, whatever the canvas; no drop shadows outside dialogs;
  sentence case; empty states centred at Home's heights (`xml/Home.xml` 3210).
- Full-screen layers (backdrops, dims, scrims, washes) size with
  `FullScreenDimensions` or 100% and a `<bottom>` anchor, never a fixed
  1920 or 1080: addon.xml declares canvases from 4:3 to 21:9. Pictures
  take `scale`, which fills and crops.
- Place by both edges (`<left>` with `<right>`, `<bottom>`), never with a width
  or a left that assumes 1920: canvases run to 2560 wide and 1440 tall. The
  player's parts take `NextPlayerFoot`. What needs a number per canvas comes
  from `tools/dev/build_canvas_sizes.py`. See a shape with
  `tools/dev/ratio.sh 21:9`.
- Check light and dark both (skin bool `Next.Light`, from our SkinSettings).

## Design principles

How things behave, settled while building it; new windows follow them.

- Menus (More panels, context menus) open beside
  what opened them and take the other side when they don't fit inside the
  safe margins (PLAN §4.4).
- What opened a menu keeps its focused look while the menu is open, so it
  marks where the menu came from.
- The pointer lights what it is on and never moves a page; the wheel, swipes
  and chevrons do. What fades out steps off the screen too, or it still
  catches clicks.
- A focused look is one layer over the resting look and fades as a whole:
  text never sits on a half-faded fill.
- Room follows content, from the canvas down to the parts of a row: what is empty
  gives its place to its neighbour, a short text takes only its own width, and a
  clear gap always stays between two.
- Back and Esc close the topmost thing first: a menu that must close on Back
  while something plays is a dialog, since Home hands Back to the player.
- Areas (the rail, More, the launcher) replace the open window, so Back at
  an area's root goes Home; tools and dialogs open on top.

Lasting decisions, with what we measured, are in
[docs/decisions.md](docs/decisions.md); the open work, in order, is in
[docs/backlog.md](docs/backlog.md).

## Couplings

Things that must change together but aren't linked in code:

- Change a row's height or lift on Home, Search or the video info, then
  update `PAGES` in `script.next.helper/resources/lib/menu_anchor.py` and
  regenerate the tables with `tools/dev/build_menu_placement.py`, because
  Kodi centres a context menu on the whole container, as if the grouplist
  rows above took no room (`.scratch/context-menu-placement.md`).
- Add a row to Home, Search or the video info, or change how focus moves
  between rows, then set the page's place with it (`Next.Home.Row`,
  `Next.Search.Row`, `Next.Info.InRows`) and check with
  `tools/dev/mouse.sh`, because the page follows that property, not focus
  (decisions.md, "The pointer lights cards, and never moves the page").
- Change the ids of the pages' steps (2990, 4990, 5990 and the ones after
  them), then change `PAGES` in `script.next.helper/resources/lib/keymap.py`.
- Add a full-screen window without the rail, then put its bar in a group with
  `NextBarReach`, `NextBarPush` and `NextWayHome`, or `NextWayUp` when it opens
  from another page, because a pointer has no Back button.
- Change the room `NextBarPush` makes, then change `MARK_ROOM` in
  `script.next.helper/resources/lib/search_fit.py`, because Search's pill is
  capped to leave it free.
- Move or resize a rail row, or put a control where another takes focus, then
  check with `tools/dev/mouse.sh sweep` that the two never overlap, because
  Kodi then loses track of focus (decisions.md, same entry).
- Change a card's width in a row, the Grid's, the guide's or the jump bar's
  sizes, or a `<res>` in addon.xml, then rerun `tools/dev/build_canvas_sizes.py`,
  `tools/brand/build_room_masks.py`,
  `tools/brand/build_seek_offset.py` and
  `tools/dev/build_menu_placement.py` (all take `--check`) and update `SIZES`
  in `script.next.helper/resources/lib/canvas.py`, because the right pager
  covers exactly the card the edge cuts, and the menus stand beside cards by
  number.
- Add a window with the Grid or the List (`NextGridView`, `NextListView`), then
  give it `NextJumpTab` before `NextLibraryFrame` and `NextJumpBar` after it,
  because Right in those views asks the helper for the bar, which focuses it by
  id, and each scrim dims what comes before it (`jump.py`; decisions.md, "The
  jump bar reads the list on show"). The playlists go without, as Kodi
  never sorts them.
- Change the library's pools of room (`Includes_NextLibraryGlows.xml`, its textures,
  `NextRoomWash`), then rerun `tools/brand/build_room_masks.py`, because they are
  drawn into the fanart's masks and the helper's glows, and the include itself
  shows only when a glow couldn't be baked (decisions.md, "What Home costs at rest").
- Put a grouplist over something that scrolls, or widen one, then give it a
  `<hitrect>` that leaves the rest free, because it claims every drag that
  starts in its box (decisions.md, "Touch"; `.scratch/touch/drag.ps1` drags a
  finger over Kodi on Windows).
- Change the text viewer's scrollbar id (3000) or its windows, then change
  `TEXTS` in `script.next.helper/resources/lib/keymap.py`, because flicks turn
  its pages by that id.
- Add an info dialog that draws `NextLibraryBackground`, then pass it `covered`
  false and add its window to `NextUnderInfoDialog` (`xml/Includes_Next.xml`),
  because the page under it stops drawing its own backdrop on that condition: a
  dialog that isn't opaque must stay off the list.
- Add an animation that never ends (`pulse`, `loop`, a long `time`), then put it
  in a group that hides when it can't be seen, because Kodi draws the whole
  screen again on every frame while one runs, faded out or not.
- Add a place whose plot fades, or change one's width, lines or ids, then do it in
  `PLACES` in `script.next.helper/resources/lib/plots.py` and in the slots at the end of
  `xml/Includes_NextPlot.xml` too, because the helper breaks the lines for a width and
  a count it can't read. `tools/dev/check_plots.py` compares widths and lines, not ids
  or windows. Add a source to `$VAR[NextInfoPlot]`, then to `OTHERS` there.
- Add or move a Home row, then its `far` param, because it names the rows
  between it and the page's own.
- Change a card include's params (`NextPosterCard`, `NextLandscapeCard`,
  `NextSquareCard`, `NextMenuCard*`), then grep every caller, because Kodi
  drops a misspelt or missing param without a word in the log.
- Add a value to a column of a List row (`NextListColumn` beside a
  `NextListTitle`), then start it with the three no-break spaces the others have,
  in the row and in `xml/Custom_1111_MenuSpot.xml`, because they are the gap that
  keeps a title from touching it. Give its widest text to
  `tools/dev/check_rows.py` (decisions.md, "A row's title takes the room its
  columns leave").
- Read Kodi's windows from a new thread or loop of the helper's service, then ask
  `skin_switch.ours()` first, never `xbmc.getSkinDir()`, because a read while Kodi
  switches skins can crash it (decisions.md, "The service sits out a skin
  switch").
- Read a condition, label or Home property in the service's tick or
  `small_copies.Follower`'s, then go through `reads.py`, never `xbmc` or
  `getProperty` directly, unless the answer must be newer than the tick (a second
  look before moving focus: `reads.still`), because each direct read waits for
  the lock Kodi draws under (decisions.md, "The service reads Kodi once a tick").
- Change anything that leans on Kodi's own controls, ids or info labels,
  then check it on Kodi 21 as well as 22, because the TV runs 21.2 and the
  two differ in places (Kodi 21 gives a film's cast no context menu, and
  needs small copies of wide art); see decisions.md "The skin and helper on
  Kodi 21".
- Change a pin or the glyph list in `tools/brand/patch_fonts.py`, then
  rerun it and `tools/dev/check_fonts.py`, because the shipped faces in
  `skin.next/fonts` are its output: never edit them by hand. Then also
  rerun `tools/dev/check_fallback_languages.py`, as which languages take
  the Arial fontset follows what the faces lack.
- Change the tokens (PLAN §4.1), the names of the shipped Bricolage and
  Atkinson faces, or how Home looks, then check `tools/release/index.html`,
  `FONTS` in `tools/release/build_site.py`, and film the page's TV again with
  `tools/release/film.py`, because the site copies them by hand.
- Change the hero's autoscroll time in `xml/Home.xml` (list 3001), then
  `SLIDE_TIME` in `tools/release/film.py`, because the film is cut around the
  slide's turn.
- Change the .webm's size, frame rate or depth in `ENCODERS` there, then its
  `codecs` string in the page's `roll()`, because browsers trust it to pick
  the file.
- Retake the add-on's screenshots, then check the captions and descriptions of
  the cards in `tools/release/index.html` and the ones in `README.md`, because
  they say what each picture shows; the site's build only checks that every
  screenshot has a card.
- Change madebysimon's mark or wordmark in its own project, then change the
  outlined copy in the footer of `tools/release/index.html`, because the page
  has no link to it.
- Change the claim ("puts your library center stage") or its second line
  ("Ready out of the box"), then change it in `README.md`,
  `tools/release/index.html` (under the title and in both descriptions) and
  the GitHub repo's description, because each holds its own copy.
- Add or change an action of the power menu, then do it in both `NextPowerItems`
  (`xml/Includes_Next.xml`, for the grids and the count) and the row's tiles in
  `xml/DialogButtonMenu.xml`, because the row can't take list items.
- Change a file of an add-on that is already published, then bump that
  add-on's version, because Kodi never fetches a version twice;
  `tools/release/publish.sh` refuses to publish otherwise.
- Add a menu to a rail or More row, then build it inside that row's group,
  as `NextRailMenu` is, because a menu inside its row moves with it, and one
  outside would need its own placement (decisions.md, "The rail's Sort by").

## Visual checks

Every turn re-reads the whole context, so a check costs turns, not pixels.
Briefs and workers follow these rules:

- Drive Kodi with `tools/dev/k.sh`: don't rebuild rpc or screenshot helpers
  in a scratchpad. `k.sh reload` syncs and reloads,
  `k.sh nav right 3 down select` moves focus and prints the window and the
  focused control.
- Check state as text first: `k.sh lbl Container.ListItem.Label` and
  `k.sh bool 'Control.HasFocus(50)'`. Take a screenshot only when the answer
  needs your eyes: layout, colour, spacing, motion end states.
- Before writing or trusting a timing script, read docs/development.md, "Test
  builds on a TV": a gap between frames is a freeze only if Kodi's render
  thread was busy in it, as Kodi draws nothing while nothing changes.
- Batch screenshots: `k.sh sheet OUT "home:" "row 2: down" "info: info"`
  walks the states in order and joins them into one contact sheet. Read the
  sheet once instead of several shots.
- About 6 image reads per piece, a sheet counting as one, unless the brief
  says otherwise.
- These limits are for workers. The main session still takes its own final
  screenshot of a worker's result.
