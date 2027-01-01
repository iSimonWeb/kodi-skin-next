# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/). Versions live in
`skin.next/addon.xml`.

## [0.91.17] - 2027-01-01

### Fixed

- **The libraries move more smoothly on a TV.** The pools of room that keep its text readable were
  three layers over the whole screen. They are now part of the glow and of the fanart's
  mask, drawn for each shape of screen, light and dark. On our TV, with Kodi 21.2, a frame
  of Movies takes its graphics chip 13.3 ms in place of 15.7 while moving between titles, and
  the slower quarter 14.6 in place of 17.4, where 60 a second leave 16.7. At rest the page is
  about one level of 255 from what it was.
- **The colours behind a page no longer dim for a moment as they change**, on Home too: one
  glow comes in over the last, where the dark room showed through halfway.
- The accent's glow, which shows for what has no art, is one picture as well, so leaving a
  folder for a title no longer switches from one way of drawing to the other.

## [0.91.16] - 2027-01-01

### Fixed

- **A title's logo fades in with its plot.** Moving between titles looked like a short dimming
  of the backdrop on our TV. Kodi was rewinding the last logo's fade, so the next one,
  ready at once, came in almost fully lit: on film it was whole by 100 ms, where the plot
  takes 250. Its fade starts from nothing now. No film shows the backdrop itself changing.

## [0.91.15] - 2027-01-01

### Changed

- **The picture behind a page fades out before the next one fades in**: 200 ms, then 250,
  with the glow alone between them, where the two blended for 400 ms. A TV no
  longer draws two full-screen pictures at once: on ours, with Kodi 21.2, a frame of the
  change takes its graphics chip 19 ms in place of 22. At rest nothing looks different.
- A title whose fanart was still downloading had its backdrop sent twice, and the second
  time, for its colours, moved the same picture to the other slot. The blend hid it. Now
  the glow alone changes and the fanart stays.

## [0.91.14] - 2027-01-01

### Fixed

- **On a 4K TV, Kodi 21 has less to load for the wide cards.** Where it draws at 1080p, their
  small copies are 432 by 243 in place of 864 by 486. The helper asked how tall the screen was, not what Kodi
  draws at. The copies are for Kodi 21 alone, so its episodes, music videos and our own
  rows load a quarter of the pixels. Those already made are made again.
- We take back two figures from 0.91.12 and 0.91.13: opening a film's info doesn't stop the
  picture for 230 to 340 ms, nor do some titles in Movies for 120 to 420. We had counted
  the time Kodi draws nothing because nothing changes. Counted by what Kodi computes,
  on the same TV, the info page takes 117 to 133 ms to start moving, 83 to 133 when we empty
  it, and often drops two frames as it opens. In Movies 5 moves of 20 stuttered, for 50 to
  217 ms. How to tell the two apart is in docs/development.md, "Test builds on a TV".

## [0.91.13] - 2027-01-01

### Fixed

- **Long plots are quicker to draw everywhere else too.** Their lines come ready, as the
  libraries' do since 0.91.12: Home's hero, the info pages of films, programmes and add-ons, the paused
  player, the TV and radio lists and favourites. Each of them had Kodi lay out the whole
  text 19 times. They look the same: no pixel differed on a film's info on Kodi 21.
- Home's slides bring their lines with them, and an info page's are ready from when its
  title is focused, so neither waits for them. An add-on's first line is bold, which the
  helper measures as Kodi widens it.
- On a TV with Kodi 21.2, Home's slides had no freeze to lose, as their plots are two
  lines. Opening a film's info still stops the picture for 230 to 340 ms, where it was 230
  to 540: most of that is not the plot, and is still to be found.
- A plot's lines are told apart by the plot itself rather than the item's path, so one
  that changes under the same path is never shown with the old text.
- **The plot under the TV guide and the text on a music info page fade out too** where they
  are cut. They stopped dead.
- **The TV and radio lists no longer cut the last line of a programme's plot in half.** A title on
  two lines over six lines of plot needed 53 px more than the panel had. It reaches lower
  now, and what comes next shows under a long plot too.
- A programme's info page leaves as much room over its buttons as a film's, 32 px for 12.

## [0.91.12] - 2027-01-01

### Fixed

- **A long plot in the libraries no longer freezes a TV.** Its end melts away in 17 thin
  slices, and each one had Kodi wrap the whole plot again to draw 3 px of it. On
  our TV that froze the picture for a third of a second as focus reached a title. The
  helper now finds the lines once, with the widths in the skin's own font, and the slices
  draw the last two as they are. The melt looks the same: on Kodi 21 we compared the two
  on one title and no pixel differed.
- Measured on a TV with Kodi 21.2, moving between two titles eight times: reaching the one
  with the longer plot froze the picture for 339 to 347 ms, and the other for 230 to 243.
  Now one gap of 45 ms is the only one over 40.
- The text fades in with its melt, typically 182 ms after the key on that TV and 89 on our
  PC. With the helper off, or for a text with styles or letters the font lacks, the
  plot shows as it is and is cut off flat.
- Home, the info pages and the player still draw their plots the old way. A few titles
  still hold the TV up for 120 to 420 ms on a first visit, with short plots too, so that
  has another cause.

## [0.91.11] - 2027-01-01

### Changed

- **The colours behind every page take a TV less work.** They are one picture now. The room's colour
  and the two glows in the artwork's colours were three full-screen layers, blended again on
  every frame. The helper paints them into one small picture as a title settles, and the skin
  stretches that. Without the helper, or for art with no colour of its own, the layers are
  drawn as before.
- Measured on a TV with Kodi 21.2: in Movies a frame took the graphics chip 20 ms while the
  cards move and takes 15 now, and 22 in place of 30 while the backdrop changes. A film's
  info went from 21 to 16. The picture is within 2 levels of 255 of the layers it replaces.
- The glows' colours go in steps of 15 degrees of hue, so titles can share a picture. Painting
  one takes that TV about 110 ms, in the helper, and the new backdrop waits for it. Over the
  237 titles with a colour in our test library, seen once each, 66 % find theirs already
  painted, against 12 % before the steps. We keep the latest 200 in Kodi's temp folder, 14 MB
  at most, and Kodi makes no copies of them.

## [0.91.10] - 2026-12-31

### Changed

- **Info pages and libraries ask less of a slow graphics chip.** With a film's info open,
  the page under it still painted its whole backdrop, hidden by the info's own. It now
  steps out until the info closes, unless something plays behind. The libraries painted
  the room colour twice, one on top of the other, and paint it once now. With the helper
  off, they show that colour in full rather than darkened.
- Measured on a TV with Kodi 21.2: moving along a film's info, a frame took the graphics
  chip 38 to 40 ms and takes 20 to 24 now, and the gap between two frames went from about
  30 ms to 18. In Movies a frame went from 20 ms to 19.
- What is left there is the backdrop: without it, a frame in Movies takes 4 ms. The two
  glows in the artwork's colours cost the most, about 10 ms while a card changes.
- Looked at and left alone: the backdrop's second set of pictures, kept ready for the next
  title, costs nothing while it waits, and a title too long for its card stops scrolling by
  itself after three rounds (about 16 seconds for "A Quiet Place Part II").

## [0.91.9] - 2026-12-31

### Fixed

- **Moving around is much smoother on Android TV.** Our helper asked Kodi some 80 small
  questions ten times a second, and each one waited for the lock Kodi draws under. On a
  slow box that froze the picture in the middle of an animation, in Lite mode as well. The
  helper now asks them all in one go.
- Measured on a TV with Kodi 21.2, a 32-bit system with four cores: in the Movies library,
  the typical gap between two frames after a key went from 95 ms to 22, against 20 with
  the helper off. Gaps over 60 ms went from about half of them to 2 in 249. Home is as
  smooth (21 ms). On our PC the calls went from about 900 a second to 52 on Home, and from
  610 to 57 in Movies.
- When nothing goes on, the helper asks once a second and otherwise only whether a key
  came. At rest in Movies, Kodi took 28 % of one core on that TV, against 24 % with the
  helper off.
- A title too long for its card scrolls without a stutter now. It keeps Kodi drawing, 83 %
  of a core there with the helper off, which the old helper hid by holding it up.

## [0.91.8] - 2026-12-31

### Changed

- **The helper stays quiet while Kodi switches to Next.** A Shield with Kodi 21.2 crashed
  now and then right after Yes on "Keep this skin?", as Home loads. Our helper started to
  read from Home in that very moment, which is known to crash Kodi 22 with another skin.
  It now waits until two seconds after Home is in, so the light behind the pages arrives
  a little later on the first visit.
- We haven't reproduced the crash, and Kodi has one of its own there, so this may not be
  all of it. On our PC, 20 switches on Kodi 21 and two on Kodi 22 went through without a
  crash, as switches did there before.

## [0.91.7] - 2026-12-31

### Fixed

- **Home's bar and the rail can be changed by touch.** The panel knew only a remote's
  buttons: a tap did nothing, on a row or beside the panel. Now a tap turns an entry on or
  off, each row has a handle that picks it up, and the next tap says where it goes. A tap
  beside the panel puts a picked-up entry back, or closes it. The mouse works the same way.
- **Accent colours can be tried one after another by touch.** The second tap found
  nothing: a finger takes focus away as it lands, and the colours showed only while one of
  them had it. The page's panels and help now stay with the last row used.
- Tried by injected touch, mouse and remote on Kodi 21 and 22 on our PC, every row of the
  page included; not on a phone yet.

## [0.91.6] - 2026-12-30

### Fixed

- **Cast members without a photo show their icon in light mode.** It was white on a white
  disc, so the disc looked empty. It now takes the dimmed colour the square cards already
  give theirs.

## [0.91.5] - 2026-12-30

### Fixed

- **Home does far less work while something plays behind it.** Under its own backdrop,
  which covers the whole screen, Home still drew the playing film or the music
  visualisation, and two background pictures from Estuary. With nothing playing it drew
  a second copy of each hero picture there, with a crossfade of its own. None of it could
  be seen, and it is gone. Home now stands on one room colour.
- Measured on Kodi 21 on our PC, old and new in turn, with the same film playing behind
  Home's hero: from about 117 to 197 frames a second. With nothing playing we saw no
  difference there (about 210 both ways); not measured on a TV yet.
- Estuary's background pictures leave the package, 1.2 MB of them, with the settings and
  properties that only they read.

## [0.91.4] - 2026-12-30

### Fixed

- **Opening a library from Home no longer goes through an empty screen.** Home faded out
  before Kodi began to build the library, so its loading showed as nothing at all: 0.45 s
  on our PC, 0.8 s in a user's video of their TV. Home now stays until the library takes
  its place, as Lite has done since 0.91.3.
- The same goes for every full page: Settings and its categories, the weather, Search,
  the add-on launcher, the file manager. A page still opens with its fade; only dialogs
  close with one. `check_animations.py` finds a page that would.
- Home drops a second fanart from Estuary, which could never show there.

## [0.91.3] - 2026-12-30

### Fixed

- **Lite mode is instant: pages, cards and menus no longer fade, slide or grow.** It used to drop
  only some of the motion. Cards still zoomed, rows and pages still slid, and windows,
  menus and info pages still faded, all of which a slow TV shows as a few jerky
  steps. Lite now drops what Reduce motion drops, and the fades too.
- With no fade to wait for, Home stays on screen until a library is ready to take its
  place. It used to fade out first and leave the screen empty while Kodi built the
  library: about 0.45 s on our PC, 0.8 s in a user's video.
- The settings, the add-on launcher, the login screen and the weather no longer draw
  their two full-screen glows in Lite, as Home and the libraries already didn't.
- Reduce motion now also drops the small zoom of dialogs and menus. It never had: Kodi
  ignores the condition of an animation that sits on a window itself. Conditional
  includes choose now, and `check_animations.py` looks for the mistake.
- A context menu no longer dims its own card for a moment before lighting it.
- Kept on purpose: the busy spinner, which would look like a hang if it stood still; its
  fades and the buffering ring's, which spare a flash when things are quick; the short
  crossfade of pictures that swap in place, as Kodi holds the old one with it; and the
  short scroll of the lists in dialogs.

## [0.91.2] - 2026-12-30

### Fixed

- **Lite mode no longer flashes as the backdrop changes.** Three places cut to
  something wrong or empty, all seen in a user's video of their TV and filmed again
  on Kodi 21:
  - A library opened over the picture Home had left, for about half a second here.
    It now stands on the plain room until its own is there.
  - From one title to the next, the backdrop went blank for about 100 ms while the new
    picture loaded. The old one now stays until the new one is ready. Only a picture
    Kodi still has to download shows the plain room meanwhile, as before.
  - Home's hero did the same between two slides.
- Lite draws its backdrop as one picture that Kodi swaps by itself, in place of the two
  slots that crossfade in the normal mode: one full-screen layer less to keep. The
  helper (0.41.1) also says which window the backdrop belongs to, by the window's
  file, as Kodi's name for the current window turns into a dialog's when one opens.

## [0.91.1] - 2026-12-29

### Changed

- **"Open skin settings" is a button like any other.** With a remote, Right goes to
  it and OK opens the page, as in every other category, where Right used to open
  the page at once. The hint beside it, "Right or OK", has nothing left to
  explain and is gone.
- Skin is now a category like its neighbours: OK or a tap on it only shows its
  card. The special case that 0.90.4 corrected is gone with it.
- Tried on Kodi 21 and 22 with the remote, an injected finger and the mouse, in
  light and dark.

## [0.91.0] - 2026-12-29

### Added

- **The power menu can restart Kodi on Linux, and on CoreELEC reboot from
  eMMC/NAND.** The reboot shows where CoreELEC's own Estuary shows it, by the same
  conditions, and runs the same command.
- Restart Kodi stays off Windows, Android and webOS, where nothing starts Kodi
  again: we tried it on Windows, and it only quits.
- Past eight actions the menu grows a third row. Its grids and the count behind
  them now share one list, which used to be written out three times.
- Tried on Kodi 21 and 22 with five and eleven actions, by forcing the conditions
  on a PC, in light and dark. The two actions haven't run on a CoreELEC box yet.

## [0.90.4] - 2026-12-29

### Fixed

- **On a touch screen, the Skin card in Settings opens Next's own settings.** Under
  Interface, Skin, "Open skin settings" was only a picture of a button, for a
  remote that stays on the category: a tap on it did nothing. The whole card takes
  taps and clicks now.
- With Skin on show, a tap on any other category opened Next's settings too. A
  tap focuses and clicks at once, before the page learns which category it is on,
  so the click now asks for the category itself.
- Tried on Kodi 21 and 22 with an injected finger, the mouse and the remote.

## [0.90.3] - 2026-12-29

### Fixed

- **In the List, long names take all the room the row has.** They were cut at the
  middle, where the columns for a size, an artist or a year begin, even when those
  were empty. A title now ends where the text on its right really starts, with a
  clear gap between the two, in every kind of row: files and folders, songs,
  albums, films and episodes. The list keeps its width.
- Kodi does the measuring, on 21 and 22: in a list it cuts a label where a
  right-aligned one beside it begins. The row drawn behind an open menu is a list
  of one item now, for the same.
- Beside a title too long for the row, a year, a runtime or a size still shows
  whole, and an artist keeps the 300 px it had.
- Tried on Kodi 21 and 22, in light and dark, with files, folders, songs, films
  and episodes, one playing, and with the menu open.

## [0.90.2] - 2026-12-28

### Fixed

- **The rail's More and Actions lists always show when they open.** Once closed
  with the remote, either took focus from then on without being drawn, until the
  window loaded again. It dates from 0.89.1, which gave them a second way to fade
  out, for the mouse.
- **With Reduce motion on, the rail no longer vanishes after its first use**: from
  the second opening only its glyphs were left. Home's compact bar and the
  player's controls were built the same way.
- When a control shows again Kodi undoes only the first of its hide animations,
  whichever one ran, on 21 and 22. No control has two now, and
  `tools/dev/check_animations.py` keeps it so.

## [0.90.1] - 2026-12-28

### Fixed

- **A tap beside the open rail or jump bar only closes it.** It went through the
  dimmed library and opened the film or show under the finger. A mouse still
  closes them by moving away, as hovering opens the rail. Tried on Kodi 21 and
  22 with an injected finger, a mouse and the keys.

## [0.90.0] - 2026-12-28

### Added

- **Libraries have a jump bar: "#" to Z, or the years.** Right on the Grid's
  last column, or anywhere in the List, opens a panel at the right edge, like the
  rail across from it, over the dimmed library. It opens on the entry of the item
  in focus. Select goes to the first item under an entry, Left and Back return to
  where the list was, and Up from the first entry reaches the last. Carets show
  when there are more entries than fit.
- **A tab peeks from the right edge wherever the bar can open**, for a mouse or a
  finger, which can't press Right. The same glyph closes the bar.
- It follows the sort. By title, name, artist or album it has the letters the
  list really holds, with "#" for digits and signs and É under E. Where folders
  come before files, a letter goes to its folders. By year it has the years, or
  the decades when there are more than 27. Any other sort opens nothing, and
  neither does a list that fits its page.
- The helper (0.41.0) reads the list on show, so the watched filter, sort titles,
  ignored articles and the ".." item are already accounted for. It takes 6 µs an
  item on our laptop: 30 ms for 5,000.
- Tried on Kodi 21, and on 22 on every screen shape we declare, in light and
  dark, with the keys, a mouse and an injected finger, not yet on a phone.

## [0.89.10] - 2026-12-28

### Fixed

- **On a touch screen, a second long press opens the menu beside its card**, on
  Home, in Search and in the libraries, where it opened in the middle of the
  list. In the info pages it still does. The helper (0.40.6) notes the focused
  card, but only on a device that has been touched: a flick tells it, which no
  remote can send, so a TV pays nothing.
  Any flick counts but those that turn a page of rows, which go straight to it.
- Settings keep one row lit under a finger. A focused row dragged out of view
  stayed lit, and came back beside the row touched next.
- A flick turns the pages of a changelog or any other long text, where only the
  thin scrollbar moved it.
- Tried on Kodi 21 for Windows, which sends neither flicks nor long presses: we
  set the touched state by hand, and the two lit rows came from the wheel. The
  flicks themselves wait for a phone.

## [0.89.9] - 2026-12-28

### Fixed

- **The rows of a film's, show's, album's or add-on's page scroll under a
  finger.** The invisible row that places their More menu, 1680 px wide and
  916 px tall, lay over them and claimed the drags, and so did the hidden
  menu's own list. With an injected finger on Kodi 21 for Windows a film's cast
  didn't move before, and now scrolls. We went through every window for other
  lists covered this way and found none.

## [0.89.8] - 2026-12-27

### Fixed

- **Libraries scroll under a finger, wherever the drag starts.** On a phone a
  drag moved the list only from the very bottom edge, where Android's own
  gestures are. The rail's row list, transparent but 1500 px wide and 1014 px
  tall, claimed every drag that started inside it. It now claims only the
  closed rail's 120 px, and a drag on the open rail still leaves the list
  behind it alone. Tried on Kodi 21 for Windows with an injected finger: a drag
  in the middle of the Grid moved nothing before, and now scrolls the Grid and
  the List.

## [0.89.7] - 2026-12-27

### Fixed

- A long press or a two-finger tap no longer opens the menu of another item.
  On Android a finger landing on a list selects nothing, so our menu opened
  for whatever had focus before. Both gestures are Kodi's own again (helper
  0.40.5): the first press lights the item, and a second one opens its menu,
  in Kodi's place. Read in Kodi's source and not yet tried on a phone; one
  press can't do both there (docs/decisions.md, "Touch").
  Holding a row's chevron now goes back, as holding anything without a menu does.

## [0.89.6] - 2026-12-24

### Changed

- **The add-on's screenshots are new, and in full HD.** The nine pictures show
  the same pages as before, on Kodi 21 at 1920x1080 instead of 1280x720: the
  install page's slideshow showed the old ones larger than they were. Each
  stays well under the 750 KB that Kodi's add-on checker allows; the largest is
  about 400 KB.

### Added

- The install page shows the skin's nine screenshots as a grid of its own
  wide cards, with the ring, the zoom and the glow of a focused one. A click
  opens them as a slideshow over the dimmed page: the card grows into the
  picture, its neighbours show at the sides, and arrows, swipes and Esc
  work. On a phone the grid is a row that scrolls sideways. Without scripts
  each card is a link to its picture.
- The install page lists the ten latest changes. They come from this file:
  an entry that opens with a bold sentence is on the page, in that sentence.
  The site's build stops when the skin's newest What's new has no such
  entry, or a screenshot of the add-on has no card.
- The install page's footer is signed with madebysimon's mark and wordmark.
  The mark is only its outer shape, light on dark and dark on light, and the
  wordmark, live text on madebysimon.dev, is outlined from Red Hat Mono Bold
  at that site's size and spacing, so the page loads no font for it.
- The TV on the install page plays the skin: a silent loop of 22 s, in dark
  and in light, from Home's hero to a film's context menu and page, the film
  library and the weather. The wall behind it takes its colours as it plays.
  It has a pause button, stops when it is out of view, and leaves the still to
  anyone who asked for less motion or less data. `tools/release/film.py` films
  it, so a change of the skin's look takes one command. It records Kodi in a
  window on the main display: on our second one Kodi has drawn only 25 frames
  a second, and 120 to 240 on the laptop's own.

## [0.89.5] - 2026-12-24

### Fixed

- **A card whose picture is missing no longer looks as if it were still
  loading.** The loading sweep ran under every card of the focused row while
  any of them waited for its art, and an icon lets it show through: one radio
  station's dead logo set its neighbours sweeping, though they had nothing to
  wait for. A card now sweeps only for its own art.
- Helper 0.40.4: art that never lands was waited for a minute, and again from
  the start each time its row came back. Once it has had 5 s on screen, over
  all its visits, leaving the row ends the wait until Kodi restarts.
- The helper names up to 18 cards that are loading, where it named 12: since
  0.89.4 a 21:9 grid shows that many, and the rest wouldn't have faded in.

## [0.89.4] - 2026-12-24

### Fixed

- **Next fills every screen shape, from 4:3 to 21:9.** On anything wider than
  16:9 the rows of Home, Search and the info pages stopped at 1920 px with a
  card cut in mid-air, and the library, the TV guide, the weather and their
  clocks stayed in the left part of the screen. Rows now run to the edge, the
  library shows up to six posters a row beside a wider info panel, the guide
  and the weather show more, and what is centred is centred on the screen.
- On a tall screen (4:3, 3:2, 16:10) the player's controls sit at the bottom,
  over their shade, not two thirds of the way down, and the TV guide shows up
  to ten channels in place of six.
- The context menu stands beside its card on every shape. In the library it
  knew only 1080 and 1200 px of height, so at 4:3, 3:2, on wide screens and at
  1366x768 the lit card was drawn at the top edge, away from its own place.
- The player's menus, the volume bar and the page's chevrons keep to the right
  edge of a wide screen, and the subtitle search, the stream details and a
  picture's information to its middle.
- Helper 0.40.3: it knows how many cards a wide or tall screen shows, so all of
  them fade their art in as it lands.

### Changed

- The sizes that depend on the screen's shape are generated from `addon.xml`
  (`tools/dev/build_canvas_sizes.py`), and the context menu's tables are now
  written in place. The 16:9 numbers came out the same as before.

## [0.89.3] - 2026-12-24

### Fixed

- **Home rests while you browse its rows.** The hero's slow push-in and the
  running dot of its slides went on under the rows, faded out but not hidden,
  and any animation makes Kodi draw the whole page again on every frame. Both
  now hide once the handoff ends. Resting on a row took 18 % of a laptop core
  before and 7 % after, at the same frame rate.
- Home's page is one tall grouplist, and Kodi works through all of its rows on
  every frame, on screen or not. A filled row far from the page's own now
  steps out: past the third visible row below it, or beyond the row above.
  Rows still load as they did, as an empty one stays in.

## [0.89.2] - 2026-12-24

### Fixed

- **The Updates tab on the Add-ons page grows to fit its count, and the entries
  that install updates have an update icon.** "Updates  ·  4" took 157 of the
  pill's 180 px, so its text ran into the round ends; the pill is 232 px wide
  while it counts. Kodi gives "Install auto updates only" and "Install all
  updates" no art, so they showed a film strip there and a plain file in the
  add-on browser; both have Phosphor's arrows-clockwise now.

## [0.89.1] - 2026-12-24

### Changed

- The library rail's More and Actions stay up for 400 ms after the pointer
  slips to another row, so a menu's lower entries can be reached by cutting
  the corner. Leaving the rail still closes them at once.

## [0.89.0] - 2026-12-24

### Added

- **Settings, Weather, Add-ons and Search have a button in their top bar that
  goes Home.** The pages with no rail have a way out in their bar, which
  comes in at its head while the bar has focus, as the title or the first
  button makes room. Settings, Weather, Add-ons and Search have Kodi's mark,
  which goes Home; the pages under another one (the settings pages, the file
  manager and the playlist editor) have an arrow back to it. Where the bar has
  buttons, Left from the first one reaches it with a remote too.
- The film, music, add-on and programme dialogs have an arrow back in their
  left margin, for the pointer and touch, in place of Estuary's touch button.

### Changed

- Search's query pill gives up the mark's width, 88 px, so the two fit with
  the longest query.

## [0.88.2] - 2026-12-24

### Changed

- One trackpad scroll turns Home, Search and the info dialog by one row, its
  glide included. It ran on by a row every 200 ms. A scroll straight back
  counts at once, and a wheel still turns a row per notch.

## [0.88.1] - 2026-12-24

### Fixed

- The library's closed rail takes the pointer only on its icons. Its rows
  reached 300 px over the cards, and the closed More list lay over more.
- Leaving More for the content with the pointer closes it. It stayed open,
  over a More row with no text.
- The first card the pointer finds in a library has its ring, and a rail icon
  goes back to rest once the pointer has left.
- The open rail stays open under the pointer: between its rows, beside its
  menus and under its last row, the pointer fell through to the cards. More
  and Actions open as soon as the pointer is on them.

## [0.88.0] - 2026-12-24

### Added

- **Next works with a mouse and a trackpad: point at a card to light it, and
  scroll to move from row to row.** Home, Search and the info dialog take both,
  and touch. The pointer lights the card it is on and never moves the page.
  Before, Kodi's hover focus slid the rows, which put another card under the
  pointer, which slid them again: moving 20 px at a time over one spot of Home
  took focus through rows 1, 2, 1, 3 and 5, and resting on a row's title
  dropped the page back to the hero.
- The wheel turns the page a row at a time, and stops with the last two rows
  on it. A trackpad's flick, dozens of small wheel events that ran straight
  to the last row, now moves a row per 200 ms. On touch screens a vertical
  swipe does the same, where Kodi reports swipes (Android, iOS and Linux; we
  read that path in Kodi's source and have not tried it on a device).
- Chevrons turn a row or the page with a click, for a pointer without a
  wheel and for touch on Windows. They show only while the pointer does. A
  row's right one also covers the card the screen's edge cuts: Kodi gave a
  click on that card to the one before it, so the seventh poster opened the
  sixth.
- **Right-click a card for its menu.** A long press and a two-finger tap open it
  too, beside its card, as the keys do. Away from any card they still go back.
- Home's compact bar opens up while the pointer is on it, without leaving
  the rows, and so does Search's header.

### Fixed

- Rows and buttons that have faded out no longer catch the pointer: a click
  over the page could open a card nobody could see.
- The skin settings' list no longer jumps back and forth with the pointer on
  its last row.

### Changed

- Next has a new claim, "A content-driven Kodi skin that puts your library
  center stage", on the README, the install page and GitHub; "content-driven"
  comes from the add-on's summary inside Kodi. The old claim spoke only of
  colours. A second line, "Ready out of the box, lit by your artwork", keeps
  that idea and says there is nothing to set up. The claim and the README are
  in American English.
- The repository add-on (1.0.2) has a logo of its own, so it no longer
  looks like the skin in Kodi's lists. `tools/brand/build_icon.py` builds
  both icons from their masters.
- The README shows what Next does, with screenshots and badges; the layout,
  the dev loop and the release steps moved to `docs/development.md`.
- The install page's footer spans the page, under a line of its own, where
  it stopped at the left column.
- We dropped the plan to open stepped settings as a list beside the row:
  Kodi draws every stepped setting, number or named option, from one spin
  template that the skin can't tell apart or give a click action, and a
  settings row's place on screen isn't exposed. We dropped the library
  rail's Sort by list beside its entry too: Kodi builds the list of sort
  methods and shows it in its own dialog, and drawing it in the row as
  More does would need our own copy of Kodi's methods per content type,
  with add-on listings still left to Kodi's dialog.

## [0.87.2] - 2026-12-22

### Fixed

- **Home shows its last row whole when it comes straight under the movies.**
  Albums or radio ran about 12 px past the foot of a 16:9 screen, and
  episodes or TV shows stopped right at it; the page lifts a little, by the
  slides Search has since 0.85.6.

## [0.87.1] - 2026-12-22

### Fixed

- Home's blank screens, the empty library's and the one for a helper that is
  off, light the room with the accent's default glow. They were flat, as
  the glows waited for a hero or a focused row.

## [0.87.0] - 2026-12-22

### Added

- **Home marks the TV or radio channel now playing.** Its rows show the
  animated bars, as every other row has since 0.83.0. Their items are the
  helper's plugin paths, which Kodi never reports as playing, so the helper
  (0.39.0) names the playing channel by its id. Names wouldn't do: 94 of the
  names in our radio list repeat.

## [0.86.0] - 2026-12-22

### Added

- **Continue watching offers the next episode of each series you are
  watching.** It is (helper 0.38.0) the first unwatched one after the last
  played, or, with none after it, one skipped before. It sits where that series
  was last watched. An old episode left halfway doesn't hold it back, and one
  stopped halfway that is itself next isn't listed twice. Asking only for the
  series recent enough to make the row, the feed takes about 0.1 s longer
  against our NAS (0.37 s, from 0.25). `tools/dev/check_next_episode.py` checks
  the choice.

## [0.85.8] - 2026-12-22

### Fixed

- **The weather page follows a switch between light and dark while it is open.**
  The focused hour or day kept the old mode's plate under the new mode's
  text, unreadable until focus moved, and the curves kept the old accent.

## [0.85.7] - 2026-12-22

### Changed

- The disc behind a notification's plain icon is as large as the art other
  notifications show, so both line up the same, and the icon is back at its
  own size, with the room 0.85.4 gave it by shrinking it.

## [0.85.6] - 2026-12-22

### Fixed

- **Search shows its last row of results whole.** Under a row of posters it ran
  29 to 128 px past the foot of a 16:9 screen; focused, it now lifts the page
  by what was cut, with the row above still in view and the context menu beside
  its card. Taller screens fit it, but for posters under posters at 16:10,
  which lift less (worked out from the heights, not seen on such a screen).

## [0.85.5] - 2026-12-22

### Fixed

- **A long plot on Home fades out where it is cut.** It does so as in the
  library and the info screens, in place of stopping mid-sentence. One that
  fits its two lines shows in full.

## [0.85.4] - 2026-12-22

### Fixed

- **The picture in a notification has rounded corners.** It has no disc behind
  it in light mode, where it showed through transparent art. Kodi's plain icons
  keep the disc and sit smaller on it, with a clear rim around them.

## [0.85.3] - 2026-12-22

### Fixed

- **The miniplayer's cover is rounded, whatever the art's shape.** On Home and
  in the library rail the mask stretched over the whole picture, so on a film's
  or an episode's poster, which the square crops, its corners fell outside.
  Music covers, square already, were right.

## [0.85.2] - 2026-12-22

### Fixed

- **An update keeps your accent color.** With the skin and the helper updated
  together, the new
  helper (0.37.5) started while the skin was still being replaced, read an
  empty accent, and wrote the default blue's shades over the picked one's
  until the next start of Kodi. It now waits for the skin to be loaded
  before it reads any of its settings.

## [0.85.1] - 2026-12-22

### Fixed

- **Updates install on Windows.** The helper's Updating picture
  (0.37.4) was named by its file path, which Kodi first looks for in the
  skin's `Textures.xbt`: that opened the old skin's pack again, and Windows
  won't move a folder with an open file, so the update failed and left the
  picture up until a restart. It came with 0.84.3's packing and showed only
  with a packed skin, which the dev loop never has.
- The install page sends those who come from a zip to More, Versions.
  Install removes the old copy first, and with it the skin on screen: Kodi
  21 then waits on a question it can't draw, until it is restarted.

## [0.85.0] - 2026-12-22

### Added

- **Next updates itself.** A small add-on, `repository.next`, points Kodi at
  https://kodi.madebysimon.dev, which GitHub Pages serves from this
  repository's `gh-pages` branch, with a page that explains the install.
  `tools/release/publish.sh` builds and publishes it all. A copy installed
  from a zip has to be installed once more from the repository, because
  Kodi only updates an add-on from the repository it came from.

### Changed

- The What's new text on the add-on's page speaks about this release; it
  had stopped at 0.24.0. The helper's (0.37.3) is as short.

## [0.84.7] - 2026-12-22

### Changed

- The skin and the helper (0.37.2) name where they come from: the
  madebysimon.dev website and address, and the source on GitHub.

## [0.84.6] - 2026-12-21

### Added

- The add-on's page shows nine screenshots: Home, a film's info, the
  movies, the player and the TV guide, then Home and the TV shows in light
  mode, music and the weather. Taken on Kodi 21 in the default accent, at
  1280x720 as Estuary's are.

## [0.84.5] - 2026-12-21

### Fixed

- The weather's Next location is the same pill as Search's and the hero's,
  so it reads as a button at rest too: it was a smaller one of its own with
  an accent label. It is centred on the city's name, where it sat 16 px
  above the middle of the heading's capitals.

## [0.84.4] - 2026-12-21

### Fixed

- Continue watching no longer logs an error on Kodi 21 for Windows after it
  makes the small copies of its art (helper 0.37.1). Its Python is 3.8, and
  the call that dropped the copies still waiting needs 3.9.

## [0.84.3] - 2026-12-21

### Changed

- The release zip carries the skin's images packed into one `Textures.xbt`,
  in the format Kodi 21 and 22 both read, and is 3.9 MB instead of 5.1 MB
  with 0.84.2's cleanup. Kodi's packer skips animated `.apng` files without
  a word, which would have cost the loading skeletons their sweep: they
  ship loose beside the pack, and `package.sh` now compares the pack with
  the media folder and stops when anything is missing.

## [0.84.2] - 2026-12-21

### Removed

- What Estuary left behind and nothing reaches any more: 101 includes,
  variables, expressions and constants, 303 images (its media flags, side
  menu, guide genres and small weather icons among them) and its two
  themes, flat and curial, drawn for its look and never offered. A new
  check, `tools/dev/check_dead.py`, follows the skin from its windows and
  lists what they don't lead to. Our older list matched names literally:
  31 of its 126 are in use, their names built from a parameter as the skin
  loads.

## [0.84.1] - 2026-12-21

### Fixed

- Every full-screen layer covers the screen on any of the skin's screen
  shapes, from 4:3 to 21:9, not only on 16:9. The music visualisation's
  base and pause dim, the seek bar's pause dim and gradients, the info
  dialogs' bottom washes, Home's wash under the bar, and the slider's and
  tempo's top bands were fixed at 1920 by 1080, which left a band at the
  foot of a 16:10 screen as the music player closed. Pictures still fill
  the screen and crop the rest.
- Estuary's old games bar in the seek bar is gone: hidden while anything
  played, it showed a dark bar with the time for a moment as the player
  closed.

## [0.84.0] - 2026-12-21

### Added

- The helper (0.37.0) follows Kodi's interface language with the skin's
  fontset: a language our faces can't draw takes the Arial fontset, Kodi's
  own arial.ttf, and a Latin one goes back to Default. It switches only
  when the language changes, so a fontset picked by hand holds until the
  next change. 30 of Kodi's 80 languages take Arial: those where at least
  5 % of the translated strings, ours and Kodi's own, hold a character our
  faces lack (Azerbaijani for its ə, Vietnamese for its horned letters,
  and every non-Latin script). `tools/dev/check_fallback_languages.py`
  recomputes the list. Kodi never switches a fontset by itself, so before
  this Chinese, Russian or Greek showed boxes unless one knew to change it.
  On its first run the helper counts the current language as a change, so
  a Latin setup that had picked Arial by hand goes back to Default once.
- arial.ttf lacks Devanagari, Tamil, Kannada, Malayalam, Telugu, Sinhala,
  Thai, Myanmar and Ethiopic, so those languages still show boxes. We
  chose not to ship Noto: Chinese, Japanese and Korean alone need about
  4.5 to 8.5 MB per region and weight, and Kodi's arial.ttf covers them.

## [0.83.2] - 2026-12-21

### Fixed

- Our faces draw the characters real titles and translations use that they
  lacked, where Kodi showed boxes: the vulgar fractions (Naked Gun 33⅓,
  Bricolage lacked eleven and Atkinson all seventeen), Atkinson's
  superiors ⁰ and ⁴ to ⁹, Latin letters with one accent (Esperanto's ĉ ĝ,
  Silesian's ō ŏ, Vietnamese ĩ, Yoruba's ẹ ṣ and their kind, placed by
  each face's own anchors), arrows for Atkinson, µ μ Ω Δ, Unicode spaces,
  and invisible soft hyphens and zero-width characters. We audited both
  test libraries (titles, plots, cast, albums, add-ons, channels) and every
  language file against each face. `tools/brand/patch_fonts.py` rebuilds
  the five faces from upstream at pinned commits, and `check_fonts.py`
  checks the coverage.
- Fraction figures match each face's own, which both designers draw lighter
  than the full-size stem: Atkinson's ¹ has 67, 78 and 94 units against
  stems of 84, 106 and 140 (Regular, Medium, Bold), and Bricolage's
  denominators run at about 85 %. Bricolage builds them from its own drawn
  figures. Atkinson takes the rest from its upstream variable font at a
  heavier weight (587, 701 and 800, fitted to its drawn ¹), scaled to
  0.563, and lands within a few units of its drawn figures. The faces grow
  by 5 to 8 KB each.
- Still boxes in our faces: □ △ ○, which neither face has anything to
  build from, Vietnamese's horned and hooked letters in Atkinson, and
  other scripts, which Kodi's Arial fontset covers.

## [0.83.1] - 2026-12-21

### Fixed

- The music visualisation's backdrop fills the screen on any shape of
  screen. It was fixed at 1920 by 1080, which left a band uncovered at the
  foot of a 16:10 screen, whose canvas is taller.

## [0.83.0] - 2026-12-21

### Added

- The item now playing shows Live TV's animated bars before its title, on
  Home's rows and in every library view, cards and list rows alike, and on
  the card's copy beside its context menu. The bars stand where the title
  does, never on the art, so a card shows them wherever its title shows:
  on the focused card, and on every card of a labelled grid. They now live
  in one shared include, which the channel rows use too. The playing song's
  play glyph in the music playlist gives way to them, and track numbers stay.

### Changed

- The playing item's text keeps its own colours, idle or focused. Kodi
  selects the playing item in the library's lists and grids, not only in
  the playlists, which lit its title in the accent while nothing had focus.
  The file manager's marked rows keep the accent.
- The helper (0.36.7) notes any playing item behind a context menu, not
  only a playlist's, so the card's copy shows the bars too.

## [0.82.10] - 2026-12-18

### Fixed

- The context menu of a season, or of a cast member under a season, in the
  video info opens beside its card, which stays lit over the dimmed page,
  as on Home. Inside a dialog `ListItem` is the dialog's own item, so the
  card's copy reads its values from its own list, and the copy's scrim now
  draws over the dialog the menu came from and under the menu (z-order 1
  between Kodi's dialogs and the menu's 2). The helper (0.36.6) notes a
  menu opened from the video info, and the room the rows above it take. A
  cast member's copy keeps its name to the zoomed disc's width and
  scrolls it, so a long name stays clear of the menu. Kodi 21 gives the
  cast of a film or show, and a set's films, no menu, so those rows need
  no place.

## [0.82.9] - 2026-12-17

### Fixed

- The context menu of an item in a dialog, such as a season or a similar
  title in the video info, opens with its options again. It dimmed the
  screen and showed nothing: with no note of the card, our check whether
  the menu sits beside a card said no as Kodi built the rows and yes once
  the menu was open, as no control had focus to tell it apart from the
  empty note, and Kodi reloads a window whose include conditions change,
  dropping the rows it had just added.

## [0.82.8] - 2026-12-17

### Fixed

- The context menu opens beside its card on every row of Home and Search.
  Kodi centres it on the focused row as if the rows above took no room, as
  a grouplist places its rows only while drawing them: on a last row,
  which stays under its predecessor, the menu opened a row or more too
  high, or was pushed against the top of the screen. The helper (0.36.5)
  notes that room when the menu opens, and the skin adds it back. Rows that
  lift to the top were right only because Kodi clamped them there.

## [0.82.7] - 2026-12-17

### Fixed

- A card with no art of its own draws its row's icon on the context menu's
  copy too, where it came out blank: the helper (0.36.4) notes the row's
  icon with the card, and every copy falls back on it.
- In light mode the white icon a square card shows for missing art is
  dimmed, on Home's Music and Radio rows and on the menu's copy, as the
  channel logos and type icons already were.
- A radio or TV channel whose playlist gives a bare name for its logo, such
  as `Virgin%20Radio%20Classic%20Rock`, no longer counts as having one: its
  card shows the row's icon. The helper set it as a logo, which Kodi failed
  to load and replaced with an icon the skin couldn't dim.

## [0.82.6] - 2026-12-17

### Fixed

- On Search's last row of hits the context menu's copy of its card sits on
  the card again, not a row higher. The placement table took every focused
  row as lifted to the top, as it was while the add-on pills formed a row
  of their own; since they moved up beside the query, the last row stays
  under the one before it. The table now follows Search's own lift rule,
  as it does Home's. The menu itself still opens about a row too high
  there, and on Home's last row: it is placed from Kodi's reading of the
  row's position, which is next.

## [0.82.5] - 2026-12-17

### Fixed

- The context menu's copy of its card no longer fades in and out over the
  card itself: only the scrim fades. The copy shows at once, exactly over
  the card, and stays until the scrim has gone, so the two never blend.

## [0.82.4] - 2026-12-17

### Fixed

- On Kodi 21 the wide cards at rest change over to their small copies as
  soon as these are ready, as the focused card did. Kodi reads a card's art
  again only when its list changes, so a season's first visit kept its
  jagged cards until focus reached them or they scrolled. The layouts that
  show copies (the episode and music videos grid, Home's episode and TV
  show rows, Search's episodes and music videos) now have Kodi read their
  art again every half second (`infoupdate`, Kodi's own), which does what
  the helper's `redraw()` did without its crash. On our PC a season's idle
  cards changed over about six seconds after its first visit opened, with
  focus left where it was.

## [0.82.3] - 2026-12-17

### Removed

- The skin settings' Zoom row. Kodi's zoom scales the whole interface, its
  backdrop included: below 0 it left bars around the backdrop with cards
  showing past it, and above 0 it cut the edges off. A TV that cuts edges is
  what Kodi's own screen calibration is for (System, Display, at the Expert
  level), which moves the video along with the interface. With no row left to
  undo it, the helper (0.36.3) sets the zoom to 0 each time Next comes into
  use. Kodi keeps one zoom for every skin, so another skin loses its own too.

## [0.82.2] - 2026-12-17

### Fixed

- On Kodi 21 the wide cards left over no longer look jagged: Home's recently
  added episodes and TV shows, Search's episodes and music videos, and the
  music videos grid. The helper (0.36.2) now looks after every wide list on
  screen at once, the focused one first. Items that share one picture, as an
  artist's music videos do, can't show each other's older copy: a copy bears
  the name the skin looks for only while its item is listed. Cards on screen
  when their copies become ready change over once their list gains or loses
  focus, or they scroll in. We tried having the helper make them change at
  once, and left it out after a crash we couldn't explain. Music videos are
  checked only outside Kodi, as our test library has none.
- The small copies fit the interface. At 1080p they are 432x243, a focused
  card's own pixels, in place of 864x486: Kodi 21 skipped pixels on the cards
  at rest, which looked slightly crisp. In a simulation over 25 backdrops the
  error at rest goes from 2.8 to 2.2, and from 1.6 to none on the focused
  card. Taller interfaces keep 864x486. Copies made before are made again.

## [0.82.1] - 2026-12-17

### Fixed

- On Kodi 21 the episode grid's cards no longer look jagged. The list comes
  straight from Kodi, so we can't name Kodi's own resized copy on its items,
  as Continue watching does; the helper (0.36.1) saves copies of at most
  864x486 in a folder under Kodi's thumbnails instead, named by the episode's
  id, and a card shows its copy only while the still it has now is one whose
  copy we checked. A season's first visit starts on the full pictures and
  changes over about a second after its list shows, on our PC; later visits
  open clean. The folder holds 200 MB at most, and the copies used longest ago
  go first. In a long list only the episodes around the focused one get
  copies. Episodes without a still of their own, and the show fanart standing
  in for a hidden spoiler, keep the full picture. Kodi 22 needs none of this.

## [0.82.0] - 2026-12-17

### Added

- A picture of ours fills the screen while Kodi installs an update of the
  skin, which used to leave it black. Kodi drops the skin before it unpacks
  the new one, so the helper (0.36.0) watches for that and draws the picture
  itself; no fonts are loaded then, so "Updating..." is part of it. On Kodi 21
  on Windows up to a quarter second of black is left at the start, and the
  picture holds until the new skin is on screen, also through the second
  reload that brings back our own bar order. Keys don't close it, and it goes
  after three minutes, or as soon as Kodi falls back to another skin. It shows
  from the next update on, since the helper has to be running first. Android
  and Kodi 22 aren't tested yet.
  Our first version froze Kodi 21 for good when the helper was stopped while
  the picture was up, as a repository updating both add-ons could do: a
  Python dialog waits for Kodi's main thread when it opens and closes, and
  that thread waits for a script being stopped. The picture now runs as a
  script of its own, which Kodi doesn't stop with the helper, and closes
  without waiting. Disabling or restarting the helper at several points of a
  17 second update no longer hangs it.

## [0.81.7] - 2026-12-17

### Fixed

- On Kodi 21 the wide cards in Continue watching no longer look jagged. 21
  shrinks the full 1920 px picture by skipping pixels; the helper (0.35.6)
  now has Kodi make an 864x486 copy of each and names it for the card. Home's
  Live TV row does the same for streams with wide art, once their copies are
  made. Each copy is one more cached file, about 68 KB, and one more download
  of the original. Kodi 22 decodes art at the card's size and makes none.
  Wide cards whose lists come straight from Kodi (Home's and Search's
  episodes, the wide grids) are unchanged.

## [0.81.6] - 2026-12-17

### Fixed

- The weather page's temperature curves draw on Kodi 21, whose older Pillow
  lacks the call we shrank them with; the page had none there (helper
  0.35.5).

## [0.81.5] - 2026-12-17

### Fixed

- Music and Music videos, on Home's bar, the rail and in More, open their
  sources while the library has none, where Kodi offers to add one, as
  Movies and TV shows do (helper 0.35.4).

## [0.81.4] - 2026-12-17

### Fixed

- Home's bar and the rail keep our selection through a skin update. The
  update brings the default order's file back, and the helper only looked at
  its own start; as its zip goes in first, the skin's always came after. The
  helper (0.35.3) now looks whenever that file changes, and reloads the skin
  once, waiting while Kodi still has the skin out of its add-ons, the
  screensaver is on or a video plays.

## [0.81.3] - 2026-12-17

### Fixed

- Select on the rail's section rows opens them again; it only clicked. Since
  0.72.2 their actions sat a level deeper than Kodi fills in
  an include's `<nested />`, on 21 and 22 alike, and it drops them without a
  word in the log. The helper (0.35.2) now writes the rows with their button
  as an include of its own, and `tools/dev/check_includes.py` finds such
  misplaced tags.
- Left reaches the rail again after opening a page from its More list. The
  rail notes the row focus was on, and asked Kodi which control that was;
  Kodi answered once the new page had focus, so the rail stored the page's
  own list and handed focus straight back to it. Each row now stores its own
  id.

## [0.81.2] - 2026-12-17

### Changed

- The add-on's fanart is Next's own, the logo's glyphs over its dark
  gradient at 1920x1080, in place of Estuary's 1280x720 one. Its master is
  `brand/next-fanart.png`.

## [0.81.1] - 2026-12-15

### Fixed

- The menu Kodi opens on a partly watched item (Resume, Play from
  beginning) sits beside its card or row, with the dimmed backdrop and the
  card kept lit, as the other context menus do; it used to open centred on
  the row. Kodi opens it by itself on Select, so no script of ours runs
  first, and a script on that key would have slowed every press. The helper
  (0.35.1) keeps the focused item's place ready instead, and the menu uses
  it only if focus is still there: OK pressed within about a tenth of a
  second of a move mostly gets Kodi's centred menu, never the place of the
  card before.
- Closing a context menu and opening it again at once made Back reopen it,
  as if it had been a submenu.

## [0.81.0] - 2026-12-15

### Added

- The weather page draws the temperatures as curves: one line under the
  hours, and a high and a low line under the days. Kodi can't draw a line,
  so the helper (0.35.0) draws each curve as one image per column when the
  forecast changes, and the skin colours them and scrolls them with their
  list.
- While an hour or a day has focus, the top of the page and the room's glow
  show that hour's or day's weather; "Now" shows the current one.

### Changed

- The hours and days are strips of narrow columns with Phosphor glyphs in
  place of two rows of square cards with photographic icons, and the page
  fits one screen; only a provider's maps lift it. The facts beside Next
  location, which looked like buttons, are plain text. Home's weather chip
  takes the same glyphs.

### Known issues

- Switching between light and dark while the page is open leaves the
  focused column in the old mode's colours until focus moves.

## [0.80.0] - 2026-12-15

### Changed

- The dialogs that hold a title and some text (a plot, a biography, a
  review, an add-on's changes) have a design of their own, shared with
  Kodi's text viewer, which shows changelogs and logs. The title names the
  item, with what the text is in small under it, where the heading used to
  say just "Plot". The text is set larger, in a column of about 70
  characters, and the panel is as tall as the text needs, from 2 to 17
  lines; longer texts scroll, and only then is there a scrollbar. Kodi
  can't size a panel to its text, so a hidden copy of the text, one line to
  a page, counts the lines. The page count under the text went: the
  scrollbar says as much.

## [0.79.7] - 2026-12-15

### Fixed

- The art of a card in focus is sharp at its full zoom on Kodi 22, which
  decodes an image at the size of the control that shows it: the 108% zoom
  stretched a decode made for 100%. A zooming card now asks for its art at 108% and
  shrinks it back, which leaves the card's geometry as it was. On one poster
  on Home, edge detail (RMS of the Laplacian) went from 24.4 to 31.7. Kodi
  21 decodes at the screen's size, so nothing changes there: the pixelated
  zoomed cards we saw on an 85" TV running 21.2 have another cause, still
  open.

## [0.79.6] - 2026-12-15

### Changed

- A card without art shows its media type's icon, drawn as the skeletons
  draw it, instead of its title written on the seat; the title still shows
  under the card in focus. The item's type picks the icon, since Kodi gives
  a TV show without a poster its plain folder icon. The card repainted
  under an open context menu follows (helper 0.34.6).

## [0.79.5] - 2026-12-15

### Changed

- Live TV's entry on Home's bar and in the rail, and the channels window's
  heading, say TV, Kodi's own name for the section, one version after we
  had spelled it out as Live TV. With TV shows beside it, both names now
  come from Kodi and arrive translated. Home's row of channels keeps its
  Live TV title, which says what the row holds. Helper 0.34.5.

## [0.79.4] - 2026-12-15

### Changed

- Next has its own logo: the add-on icon, Estuary's until now, is drawn
  from `brand/next-logo.png` by `tools/brand/build_icon.py` at the 512 px
  Kodi asks for. The shrink is dithered, since the dark gradients span few
  8-bit steps and would band on a large TV.

## [0.79.3] - 2026-12-15

### Changed

- Home's bar, the library rail and the headers say TV shows and Live TV
  again, in place of Series and TV. We had shortened them by hand to make
  room for the miniplayer; since the bar moves pills that don't fit into
  More by itself, the full names cost nothing. TV shows is Kodi's own
  string, so it comes translated. Helper 0.34.4, which writes the bar.

## [0.79.2] - 2026-12-13

### Removed

- Estuary's view types, which no window reached since Next kept only its
  own List and Grid (5100 and 5200): View_50 to 55 and View_500 to 503,
  with the includes, animations, constants, variables and media only they
  used, Estuary's home images among them; about 2,500 lines. The six
  windows that still list view 50 keep it, since each has its own
  container 50 (the Live TV lists, the guide's grid, the playlist editor's
  pane). Estuary code that was already dead before this, about 125
  definitions, waits for a cleanup of its own.

## [0.79.1] - 2026-12-13

### Fixed

- An add-on whose icon fails to load showed a white glyph on its info card
  in light mode, invisible on the light seat: the card shows
  `DefaultNoPreview.png` as a plain fallback, which the skin can't tint.
  That image alone is now drawn in the channel stand-ins' dim grey, which
  reads on either seat; `default_icons.txt` takes an optional ink column
  for it. The player's `DefaultVideo.png` fallbacks stay white, since the
  player is always dark.

## [0.79.0] - 2026-12-13

### Changed

- Kodi's `Default*` images, the 124 icons it picks by name for folders,
  sources, genres, add-on types, discs and the like, are Phosphor Bold
  glyphs instead of Estuary's, so lists and cards draw them in the same
  hand as the rest of the skin. Where the skin already shows a glyph for an
  idea, the image takes that glyph (film strip for movies, television for
  TV shows, broadcast for Live TV); images that mean the same thing share
  one (every disc type, the recently added sets, the three Top 100s, the
  back folders). Phosphor has no theatre masks, so Genre takes `mask-happy`.
  They are white on a clear canvas and keep each image's canvas size, so
  `NextCardLogoTint` dims them on a light seat as it did Estuary's. Each
  glyph's em is 0.65 of the canvas's shorter side, about the extent of
  Estuary's glyphs. The poster, banner and no-preview stand-ins, opaque
  tiles in Estuary, are clear now like the rest.
- `tools/brand/build_default_icons.sh` draws them from
  `tools/brand/default_icons.txt`, fetching the pinned Phosphor 2.1.2
  release as `build_icons.sh` does and looking each glyph up by name, so a
  name missing upstream fails the build. Its output is byte-identical from
  run to run: ImageMagick 6.9 writes the date as text chunks whatever
  `exclude-chunks=date` says, as `tEXt` and, with that excluded, as `zTXt`,
  so the script excludes every text chunk and `tIME`.

## [0.78.6] - 2026-12-13

### Fixed

- A card whose art downloads after its window has settled fades it in,
  instead of popping in beside cards whose art was already cached, on Home,
  in the library grid and in Search. Settling still keeps cached art from
  fading as cards scroll in or take focus; now the helper (0.34.3) also
  puts the path of each card on screen whose art is pending, then for
  0.6 s after it lands, in one of twelve slots, Next.Art.Landing.1 to 12,
  and such a card keeps the fading copy of its art (NextCardLanding). One
  path a slot, matched whole: a library movie's path,
  videodb://movies/titles/6, begins another's, …/67, and a channel's
  &id=51 begins &id=513's, so a single list matched by substring would
  have faded the wrong cards. The helper now follows Search's rows for
  pending art too, so Search waits for its art before settling, as Home
  and the grid do. check_art_pending covers the slots and Search's rows,
  and fails when either drifts from the skin.

## [0.78.5] - 2026-12-13

### Changed

- Search's header pills read just "Add-ons" (Kodi's own string) and
  "YouTube": the query beside them already says what they search for. The
  skin's "Search add-ons" and "Search YouTube" strings are gone from every
  language.
- The query pill takes the room the header line actually leaves it,
  instead of a fixed 840 px cap. Kodi fixes an auto-width button's cap as it
  loads the window, and Python's setWidth doesn't move it, so the helper
  (0.34.2) measures the add-on pills, the spacer and the clock as their
  grouplist lays them out, keeps the room as Skin.String(Next.SearchCap) in
  20 px steps, and the skin picks the cap from that ladder as the window
  loads, which Kodi does again when the string changes. On Kodi 22 in
  English with YouTube and a 24-hour clock the cap is 1020 px. The room
  adapts to the language, YouTube and the time format from the next visit;
  until the first measurement the cap is 960 px.

## [0.78.4] - 2026-12-13

### Changed

- Search's "Search add-ons" and "Search YouTube" pills now sit in the
  header, right-aligned before the clock on the query pill's line, instead
  of under the results or beside the empty state's pill. They show whenever
  there is a query, hits or none, so they are one Right away from the query
  and Clear, and Down from them goes back to the rows or to Search again.
  The query pill is capped so a long query ends in an ellipsis before
  both pills and a 12-hour clock. With the pills no longer a row of their
  own, the last two rows never lift out of view.

## [0.78.3] - 2026-12-13

### Changed

- A skeleton strip waits 50 ms before it shows, so a row that fills at once
  (cached Home rows, Search's library rows, the info dialog's) no longer
  flashes its strip and fades it out. Kodi reverses a Visible animation
  still in its delay rather than running the Hidden one, so a strip hidden
  within the wait never shows. Home's helper rows that take longer (we saw
  about 0.2 to 0.75 s for Continue watching, up to 1.7 s for the hero) still
  show theirs almost at once.

## [0.78.2] - 2026-12-13

### Fixed

- Search's cards fade their art in as it lands, as Home and the library
  already did. The helper (0.34.1) named the settled window by
  System.CurrentWindow, which Kodi leaves empty in custom windows such as
  Search: an empty name matched from the first frame, so the art never
  faded, and since Kodi stores an empty property as none, the helper took
  it for a skin reload and named it again on every tick. We now name the
  window by its xml file, which every window has, dialogs included, and
  never name a window without one. Art Search downloads still pops in
  without a fade: the helper doesn't follow Search's rows for pending art,
  so it names the window before a slow download lands.

## [0.78.1] - 2026-12-13

### Changed

- A card's progress bar shows from the card's first frame again, over its
  seat while the art loads, since the progress comes with the item and not
  with the art. In 0.78.0 every bar on screen waited while any art in the
  focused row was pending, so scrolling onto a card still downloading its
  art blinked off the bars of the cards that had theirs. The art still fades
  in only while its window settles.

## [0.78.0] - 2026-12-13

### Added

- A card's progress bar fades in with its art instead of sitting over an
  empty seat. Art loads in the background and fades in, and Kodi has no
  signal for it landing, so the helper (0.34.0) names the window and folder
  on screen once what they show has loaded, no art on screen is pending, and
  a quarter second more has passed for cached art to decode. Until then
  every bar waits; a pending card's bar waits again for its own art. Cards
  drawn after that, as they scroll in or take focus, show their bars at once,
  and Lite shows them straight away.
- The art fades in only while the window settles. Kodi makes a card's
  focused and resting looks apart, each the first time it shows, so once
  settled a twin image that doesn't fade takes over, or every card would
  fade on its first focus.

The helper now follows the first row on screen when focus sits on Home's
hero or bar, so art pending under the hero counts too. A library fills its
cards' art just after its window shows, so a card that reads no art is
looked at again for up to a second before the helper believes it.

## [0.77.0] - 2026-12-13

### Added

- Search's rows and the video info dialog's seasons and show cast show a
  strip of skeleton cards in their row's shape while they load with nothing
  in them yet, as Home's rows do, and the cards fade in over them as they
  arrive. Search's rows have no stored count, so their skeletons fill the
  row, each with the icon of what the row holds. The info dialog's strips
  take the Dialog colours, so they hold up over the player. Kodi's own cast
  list is filled before it shows and gets none.
- The skeleton shapes take a `tone`, so a caller picks the Dialog colours
  with one parameter, as the buttons do.

In light mode the sweep reads clearly over the white seat; an earlier blank
still had caught the hold between passes. We dropped the label bars we had
planned under skeleton cards: labels arrive almost with the cards.

## [0.76.1] - 2026-12-13

### Changed

- Search's results label every card under it, as the library does, rather
  than only the focused one: a hit is found by its name, and a row of
  posters alone made that a hunt. The resting labels sit in the dim colour
  and the focused card's drop below its zoom, in the space the rows already
  kept for the focused label, so the page's spacing is unchanged.

## [0.76.0] - 2026-12-13

### Added

- A card whose art is still downloading shows its shape's sweep under the
  art, which covers it once the art lands. It runs on Home's rows and in the
  library grid, not on logo or glyph cards, and Lite and Reduce motion keep
  the seat still. No icon sits under the art, as it would show through
  transparent art.
- The helper (0.33.0) sets `Next.Art.Pending` while a card on screen in the
  focused container has art Kodi hasn't cached. It works out the art each
  card shows as the skin's variables pick it, counts only the cards the
  container draws, since Kodi fetches art for nothing else, and looks again
  each second until it is all cached. Art that hasn't landed within a minute
  stops being waited for. Nothing is looked at while the container scrolls,
  nor while nothing could be pending and nothing on screen changed, and the
  flag clears when focus leaves Home's rows or the grid, outside the windows
  the helper follows, and for another skin. Over a slow test server the flag
  stayed up until both posters landed (8 s and 12 s) and cleared within the
  next look; rows of cached art never set it.

## [0.75.1] - 2026-12-13

### Fixed

- While a new fanart downloads, its backdrop slot no longer shows the
  picture it held before: Kodi keeps a slot's last texture until the new
  one loads, so the slot's fanart fades out while the pending flag is set
  and fades in once the fanart lands, leaving only the drifting glows in
  between. The fade works by alpha, which still lets Kodi load the image.
  The helper (0.32.1) raises the flag before it flips the slot.
- A fanart that lands after the helper's short retries is measured once it
  is cached, so the glows take its colours instead of keeping the poster's.
  One that takes longer than the pending flag's minute keeps the colours it
  had.

## [0.75.0] - 2026-12-12

### Added

- While a fanart is still downloading, the room's glows drift: each zooms
  slowly from its own corner and back, on Home, in the hero and in the
  library, and eases back to rest from wherever it is once the fanart
  lands. Lite and Reduce motion keep them still.
- The helper (0.32.0) flags a fanart it publishes before Kodi has cached
  it, looks again each second, and clears the flag when the fanart is
  cached, replaced, or after a minute, so a fanart that never arrives
  doesn't drift forever, nor again until another fanart has been shown.
  Nothing runs while no fanart is pending, and the flag clears when Kodi
  switches to another skin.
- Each glow swells from a corner of its own box. Kodi reads an animation's
  centre in the parent's space, with `r` measured against the control's
  own size, so `0r` pivots hold on every canvas the skin declares, not only
  1920 x 1080.

## [0.74.2] - 2026-12-12

### Changed

- A loading Home row shows as many skeleton cards as it held last time,
  and a row that was empty last time stays hidden while it loads, instead
  of flashing its title. The helper (0.31.2) records each row's count once
  its lists settle, keeps them in its `rows.json` and publishes them at
  start, ahead of the slow imports, so the rows find them on the first
  load. Rows with no stored count still fill the row.
- We found that a list hidden while it loads keeps reporting that it's
  updating, so a row's list counts as loading only while its row shows.
- A row's loader reads 0 items before it has run, so the helper trusts a
  0 only from a loader it saw update; a row stored empty that now has items
  fills with skeletons while its list loads.

## [0.74.1] - 2026-12-12

### Changed

- A Home row's cards fade in over 300 ms when they arrive, as its skeleton
  fades out, instead of appearing at once. A row already filled when Home
  opens, or one reloading after a library change, doesn't fade; Lite skips
  the fade. Watching rows load on a laptop, no fast row flashed its
  skeleton, so skeletons keep showing from the first frame.

## [0.74.0] - 2026-12-12

### Added

- Skeleton loading, its first part: while one of Home's rows loads and has
  nothing yet, it shows skeleton cards in its own shape, enough to run off
  the screen's edge, each with the row's kind of icon at its centre and a
  light sweep passing over it. A row that reloads keeps its cards and shows
  no skeleton. With Lite or Reduce motion the skeletons stay still.
- The sweep is a looping APNG per card shape (poster, landscape, square,
  cast), white on alpha and tinted with our line colour, written by
  `tools/brand/build_skeletons.py`. Each decodes to between 1.3 and 4.7 MB
  of frames, shared by every card of its shape. Animated WebP draws nothing
  in Kodi and GIF has no soft edges, so we chose APNG; we wrote its chunks
  ourselves because ffmpeg's muxer rounds frame delays to 1/25 s.
- Skeletons show from the first frame. The delay lives in one place
  (`NextSkeletonDelay`) in case a fast row's flash says otherwise.

## [0.73.2] - 2026-12-12

### Changed

- The 12-hour clock's AM or PM is a label of its own beside the time, at
  half the time's size: AM in the top half of the digits' height, PM in
  the bottom half. Every window that shows the clock takes it, the player's
  info included, from one include; the 24-hour clock looks as before.
- The helper (0.31.1) publishes the time and the meridiem apart, beside the
  whole clock it already wrote. Without the helper the clock falls back to
  Kodi's own time, meridiem inline.
- Home's bar measures the new shape for its collapse: the ghost clock is the
  widest time in the big size and, on the 12-hour clock, the meridiem in
  the small one.

## [0.73.1] - 2026-12-12

### Changed

- Home's bar wraps focus: Right from its last item on the right goes to
  Kodi's logo, and Left from the logo comes back. With two or more
  profiles that item is the profile avatar, which now takes focus, rings
  itself in accent and opens the profiles page of Kodi's settings.
- We found why Right from the settings icon had stopped there: a grouplist
  overwrites its items' Left and Right with their neighbours' ids, so an
  item without an id ends the chain. The avatar's group, the spacer and
  the clock now carry ids, and the move passes through them when the
  avatar is hidden.

## [0.73.0] - 2026-12-12

### Added

- Home's bar and the rail can be chosen and ordered: a new row in our skin
  settings, "Home's bar and the rail", opens a dialog beside it with every
  entry in one list. Select shows or hides an entry, Right picks it up so
  up and down move it, Select puts it down and Back undoes the move. At
  most six entries are selected besides More, which stays last; at the cap
  the other toggles grey out, and the last selected entry can't be
  cleared. The row reads how many are selected.
- One order drives both places: the bar shows the selected entries and
  collapses from the bottom of the list, More lists the rest in list
  order, and the rail shows the selected entries as rows, with a guest row
  for a page opened from More.
- The helper (0.31.0) saves the order in a skin string, renders
  `Includes_NextBar.xml` into the installed skin and reloads it once when
  the dialog closes with a change. At every start it checks the installed
  file against the saved order, so a skin update that brings back the
  default costs one reload. Where the skin's folder can't be written, the
  row turns itself off.

### Changed

- The bar's first pill is the first selected entry that always shows, so
  Games leading with games turned off leaves a pill to land on.
- The rail's More list opens upward when it would pass the safe bottom.
- Weather has its own cloud-sun glyph; the icon font was rebuilt for it.

## [0.72.2] - 2026-12-12

### Changed

- Home's bar, its collapse probes, More's list and the rail's section rows
  now come from one generated include, `Includes_NextBar.xml`, rendered
  from an order by the helper's `bar.py`; the repo tracks it for the
  default order, and `tools/dev/gen-bar.sh` checks it hasn't drifted. This
  is the groundwork for choosing and ordering the entries; the default
  renders Home exactly as before.
- The rail follows the bar's entries, so Add-ons is a row of its own after
  Radio. A page opened from More shows in a guest row after the section
  rows, rather than taking the fifth row's place, and the rail's More
  panel sizes to its list.

## [0.72.1] - 2026-12-12

### Changed

- The pill around Kodi's logo stands taller than the bar's, 72 px against
  60, on Home and in the rail, with fully round ends and centred on the same
  line. On Home it also widens to 36 px either side of the logo, from 24;
  in the rail it keeps the rows' width and the rows below don't move.

## [0.72.0] - 2026-12-12

### Changed

- Home's bar collapses pills into More by itself when they would run into
  the right side, from the end: Add-ons, Radio, TV, Music, then Series.
  Movies and More always stay. Add-ons is a pill again, the one before
  More, whenever it fits, and collapsed pills head More's list in bar
  order.
- Hidden copies of the bar measure each pill set against the real right
  side (miniplayer, weather, profile avatar, the clock at its widest
  form), so translated labels and canvases wider than 1920 measure
  themselves. The right side is now anchored to the right margin.
- The gap kept between the pills and the right side is 67 px, today's
  tightest. While the miniplayer shows it is 54 px, so Radio still fits
  beside it with the 24 h clock; with the 12 h clock, which is about 50 px
  wider, Radio goes into More.
- Home's More panel grows with its list and stops at the safe bottom, where
  the list scrolls.

## [0.71.0] - 2026-12-12

### Changed

- Radio is the fifth item of Home's bar and of the library rail, and
  Add-ons moves to the top of More. When Home's bar collapses, Radio is
  the pill that goes into More, as Add-ons did before.
- In the rail, the fifth slot shows the page opened from More while it is
  open (Add-ons, Music videos, Games, Pictures, Videos or Favourites), and
  Radio moves into the rail's More list meanwhile. The slot is worked out
  from the open window and folder path, so it can't go stale.
- The rail opens on the open view's entry, or on the row focus last left
  it on in that same view; this replaces the Search or Filter default from
  0.67.7, which only the event log keeps. We first leaned on Kodi's own
  focus memory, but it lasts until the skin reloads, and Movies, TV and
  Music videos share one window, so Movies could reopen the rail on a row
  left in TV. The rail now keeps its
  row in a Home property keyed on the window and folder path, and Home
  clears it.
- Pictures has its own image glyph; the icon font was rebuilt for it.

## [0.70.14] - 2026-12-12

### Fixed

- The library rail's focused entry no longer slides in again the first
  time focus leaves it. Its resting labels revealed with the rail from
  inside a group that hides while the entry has focus, and Kodi doesn't
  process a hidden group's children: on the entry that held focus as the
  rail opened, the reveal waited and played once focus moved away. The
  reveal now sits on the whole entry, and only the labels hide while it
  has focus.

## [0.70.13] - 2026-12-12

### Fixed

- A card's label now runs exactly the card's width. Home's rows, Search's
  rows, the info screen's poster rows and the spotlight's copy of a card
  beside an open context menu passed no width and took a page-wide default,
  so the focused title ran out over the neighbouring cards and scrolled only
  when it was longer than that. The library grid, the music and add-on
  cards and the launcher set the card's width plus the zoom's margin, all
  of it on the right, so a label sat flush with the card's left edge but
  overshot its right. Every card shape now takes its own width as the
  default, and a longer title clips at both edges and scrolls when focused.

## [0.70.12] - 2026-12-12

### Fixed

- A context menu anchored beside a card no longer leaves a sliver of
  another card showing at its edge. On landscape rows the menu reached a
  few px past the next card's edge, so a thin strip of it showed between
  the menu and the spotlight; the menu now stops at that edge. On poster,
  square and launcher rows the near side was clean but the menu's far end
  stopped just short of the card after next; there the menu moves a few px
  outward to that card's edge. The placement script now takes each
  container's slot and card widths, and past the menu's far end it shows
  either a usable part of a card or none of it. Both sides, light and
  dark.

## [0.70.11] - 2026-12-12

### Added

- `k.sh mode light|dark|auto` switches the skin's mode through the helper
  and prints the mode and `Next.Light`, in place of walking to the Mode
  row in the skin settings.

### Fixed

- Switching to dark through the helper (auto mode, and the helper's mode
  command) left the skin light on Kodi 22 when a skin string named
  `Next.Light` sat beside the bool: `Skin.Reset` clears a skin string of
  that name first, matching case-insensitively, and leaves the bool alone.
  Reading `Skin.String(Next.Light)` once is enough to create that string,
  which is how ours got there. Helper 0.30.5 sets the bool with
  `Skin.SetBool(Next.Light,false)` instead, so a stray string no longer
  matters.

## [0.70.10] - 2026-12-11

### Fixed

- When Kodi's context menu opens beside a card or row, the card itself now
  hides under the menu's spotlight while the spotlight draws it again above
  the dim, so its title no longer scrolls under its own copy. The card goes
  only once the spotlight has faded in, stays hidden through the hop to a
  submenu, and is back as the menu starts to close.
- Home's backdrop no longer blinks to the default glow as a context menu
  closes. For about a third of a second Kodi shows no dialog and the
  focused card reads blank, and helper 0.30.3 took that as a move to a card
  without art. Helper 0.30.4 waits a second before believing a blank card,
  unless it turns out to be a different item, on Home and in the library,
  the hop to Manage… and back included.

## [0.70.9] - 2026-12-11

### Fixed

- Menus that Kodi places itself, opened from a dialog, a remote app or
  anywhere our helper doesn't anchor them, now land centred on what opened
  them. Before, they sat 120 px right of and 72 px below that point. We
  measured the cause in Kodi's own placement: it centres and clamps the
  menu by its background's size, but for a bordered background it takes
  the size inside the border while positioning the outer corner, so the
  panel drifted by our safe margins. Every menu now uses the clear,
  margin-wide background the anchored menus already had, with the panel
  filled per row count, so Kodi's centring lands on the panel and its clamp
  keeps the safe margins. Menus beside their card are unchanged.

## [0.70.8] - 2026-12-11

### Fixed

- With Manage… open from a movie in the library, the info panel's
  clearlogo no longer disappears until the menus close. When Kodi moves
  from a context menu to its submenu and back, no dialog covers the library
  for a moment, and the focused item reads empty, or without its art, for a
  tick. Helper 0.30.2 took that as a new item and withdrew the logo, and
  kept it withdrawn while the menus were open. Helper 0.30.3 ignores an item
  with no label, and keeps a logo until its item has read without art for
  half a second.

## [0.70.7] - 2026-12-11

### Fixed

- The miniplayer on a TV or radio channel with no programme name now shows
  the channel's name as its title, with "Channel" and its number below it,
  or the name alone and centred when the channel has none. Channels whose
  logo is a bare name rather than a path, which Kodi can never load, get the
  radio or broadcast tile in place of an empty slot: on our test lists that
  was about half the radio channels and 25 TV channels. A game playing
  behind a window shows its title over its platform or game client, with a
  game-controller tile when it has no art. On Kodi 22 a game started from a
  file carries no game metadata, so its file name stands in as the title,
  and a standalone game client shows "Game".

## [0.70.6] - 2026-12-10

### Fixed

- The game strip's previews had square corners inside their rounded
  frames. Every tile now rounds like a landscape card, 18 px inside a
  24 px frame. A live preview can't take a mask, so we draw the frame
  over it and cap the corners in the band's colour, which works for the
  player's dark band and the save picker's light and dark room alike.
- Save pictures filled the whole 16:9 tile, cropping a Game Boy screen.
  They now keep the game's aspect, centred on black as the live preview
  pillarboxes it. We also found that the save tiles' live game window,
  meant to draw each save's own frame, drew the running game over every
  save in the in-game strip, hiding their pictures and the new save's
  icon; we dropped it, since each save's screenshot already holds its
  picture.

## [0.70.5] - 2026-12-10

### Fixed

- The games library's save picker, the one that asks which save to
  continue from before a game starts, was still Estuary's. It now takes
  the game menu's strip: a band along the bottom with the saves' framed
  previews and names, Kodi's description of the focused save under the
  row, and a heading with a New game pill above it. Over the library it
  follows light and dark, while the in-game strip keeps the player's dark
  tones, unchanged to the pixel. When the last save is deleted from the
  picker, Kodi moves focus to New game, and the row says there are no
  saves left. We dropped Estuary's Cancel button and the emulator's name
  and icon: Back and the space above the band cancel, and Kodi only
  labels those controls, so nothing waits on them.
- We found that this Kodi build can't make savestates for a game add-on
  that plays without a file, such as 2048: RetroPlayer starts no save
  worker without a game path, so Save in the game menu ends in "An
  unknown error has occurred", and the library picker never opens for
  such a game. Saves need a game played from a file.

## [0.70.4] - 2026-12-10

### Fixed

- The guide's backdrop follows the focused programme. Like the details
  panel before 0.70.2, helper 0.30.1 read the grid's container item, the
  channel, so the backdrop showed the picture of what the channel airs now
  and changed only between channels. Helper 0.30.2 reads the selected
  programme, and keeps the backdrop it shows while a modal dialog is open
  over the guide, since a dialog's own list can take over that read.

## [0.70.3] - 2026-12-10

### Fixed

- Going right from the guide's group list back into the grid keeps the
  programme it left, instead of jumping to the first block of the whole
  guide, a day back. Kodi's guide window sends the grid to its first block
  whenever the group list's move names the grid as its target. The list
  now moves the focus with SetFocus, which Kodi doesn't treat as a
  navigation target.
  Estuary never hits this, as its group strip sits above the grid and is
  left with Up and Down.

## [0.70.2] - 2026-12-10

### Fixed

- The guide's details panel follows the focused programme. It read the
  grid's container item, which in Kodi's epggrid is the channel, so it
  kept showing what the channel airs now while the focus moved along the
  row. It now reads the grid's selected programme, which holds while the
  focus is on the group list or the rail too.
  A gap in the guide shows "No information available", as its block does.

## [0.70.1] - 2026-12-10

### Fixed

- The picture info dialog is no longer Estuary's, whose white filename
  header couldn't be read in light mode. Opened from the pictures window,
  it is a panel with the picture on the left in a well and a column on the
  right: the filename, the date under it in dim, then the facts, each a dim
  name over its value. Over the slideshow only the column shows, so the
  picture stays in view behind it. Without a date (none of the Windows
  wallpapers we test with has one) the facts move up under the name.
- The slideshow now counts as the pictures' player, so dialogs over it
  take the player's dark tone in light mode too, as over video, music
  visualisations and games: the picture info, the toasts, the context menu
  and the rest.

## [0.70.0] - 2026-12-10

### Changed

- The game menu is no longer Estuary's. It takes the power menu's grid of
  six tiles in the dialog tone, headed by the game's title ("Menu" when
  there is none). Its play and pause glyph follows the player, and each
  tile's controller shortcut sits dim under its label. The first-run help
  panel takes our frame and fonts.
- The dialogs it opens follow the player's OSD. The settings list is drawn
  like the player's three-dot menu, centred over the game. Video filter,
  stretch mode, rotation and the in-game saves share a dark strip along
  the bottom with framed previews, lit by the accent on focus. The
  controllers, ports and players dialogs are rebuilt in the dark dialog
  look: lit rows with the accent bar, side buttons, dim column headings.
  The 3D switches became rows that show On or Off, and Save / Load uses
  the bookmark glyph, since our Phosphor subset has no floppy disk.
- The player's Advanced and 3D lists share the settings list's window, so
  they take the same drawing; they keep their place above the three-dot
  button. Up and Down still wrap past the rows that are hidden.
- We checked it on Kodi 22 with game.libretro.2048, which needs no game
  file. The games library's save picker doesn't open from the menu and is
  still Estuary's.

## [0.69.2] - 2026-12-10

### Fixed

- A focused tile in the power menu keeps its label's weight. It used to
  switch to bold, which is wider in the same 192 px box, so a label that
  sat on one line at rest, such as the game menu's "Pause / Resume",
  wrapped onto two once focused. The accent fill and the filled glyph
  still mark focus. We had put the wrap down to Home's old search menu
  and dropped it from the backlog when that menu went; it was this tile.

## [0.69.1] - 2026-12-10

### Fixed

- A list row repainted under its context menu shows its watched tick and
  playing mark, which 0.69.0 dropped. Helper 0.30.0 tested them with the skin's named
  expressions, which Kodi's Python condition check doesn't expand: both
  read empty, and Kodi logged a parse error on every menu key. Helper
  0.30.1 spells the conditions out. The Kodi 21 pass over 0.67.10 to
  0.69.0 found nothing else; it covered everything but the PVR info's
  More, since 21's test guide has no programmes.

## [0.69.0] - 2026-12-10

### Added

- `tools/dev/package.sh` zips the committed skin and helper into `dist/`,
  named by version, for Install from zip file on another device (the
  helper first, since the skin requires it and no repository carries it
  yet).
- `tools/dev/k.sh` drives Kodi for visual checks in one short command:
  `rpc`, `lbl` and `bool` read state as text, `nav right 3 down select`
  moves focus and prints the window and the focused control, `shot` grabs
  the screen, `reload` syncs and reloads, and `sheet` walks several states
  and joins their grabs into one contact sheet. Between Nov 29 and Dec 4
  engineers made about 6,400 tool calls. About 3,700 of them drove Kodi:
  2,670 RPC and navigation commands and 1,007 screenshot reads. Every turn
  re-read an average context of about 114k tokens, so this loop was about
  half of engineer spend, while the image tokens were only about 6%. The
  cost was the number of turns, and each engineer had also rebuilt the same
  rpc and screenshot helpers in its scratchpad. A new `CLAUDE.md` sets the
  rules for checks: use the helper, check state as text first, batch shots
  into a sheet, and aim for about six image reads per piece.
- `k.sh nav key:NAME` presses a keyboard key through Kodi's keymaps, as a
  real key does; `Input.ContextMenu` skips them, so it can't open our
  context menu.

### Changed

- A menu hung from its pill is one shared pair of includes, `NextMenuRow`
  and `NextMenuAnchor`, placed beside the pill (flipping to its left when
  it won't fit) or below it. The info screens' More and Home's More use
  it, and the settings rows' option lists will; nothing changes on screen.
- Kodi's context menu opens beside the card or list row that opened it,
  32 px clear of the card's focus ring, and takes the card's left when it
  won't fit inside the right margin. On a list row it sits beside the row's
  right edge, whatever the row shows. While it is open, the menu dims the
  window (`NextScrimMenu`, 60 %) with its backdrop and fanart still showing
  through. The focused card or row is drawn again above the dim in its lit
  look, with a long title scrolling, so it reads as the menu's anchor.
  Closing leaves the card as it was. This covers Home, the library views,
  search and the add-on launcher.
- Kodi can't place the menu this way by itself: it centres the menu on the
  whole container, and once the menu is open the skin can no longer read
  the card. So helper 0.30.0 maps the context-menu keys (C, Menu, the
  remote's Menu and Title, long-press Enter; on Kodi 22 also its
  context-menu, option, OK and select keys) to a script. The script notes
  the window, the container, the item's position and what its card shows,
  then opens the menu. On a PC that costs about 20 ms over a plain key. A
  new window, `Custom_1111_MenuSpot.xml`, draws the dim and the repainted
  card from those notes with the window's own card and row includes, whose
  item values became parameters for it. The helper's backdrop keeps its art
  while a dialog other than info or busy is up over a library list, where
  the focused item reads empty. `tools/dev/build_menu_placement.py`
  writes the placement tables from the views' geometry. The skin now
  requires helper 0.30.0. Menus the keys don't open (remote apps over
  JSON-RPC, dialogs, the player, Kodi's own calls) keep Kodi's centred
  placement, and a user keymap for the same keys wins over ours when its
  file name sorts after `script.next.helper.xml`.
- Back in a submenu such as Manage… returns to its menu with Manage…
  focused, and Esc closes both. Kodi never goes back to a parent menu, so
  the helper opens it again, and the dim stays up across both hops, so
  nothing flickers. A second Back pressed at once still lands in the menu;
  one pressed a moment later goes to the window, and the helper doesn't
  reopen a menu over a list that has changed under it.

## [0.68.5] - 2026-12-10

### Fixed

- The PVR info screen's More menu opens beside its pill, as the other info
  screens' do since 0.68.4, flipping to More's left when the row runs long,
  with More lit while it is open. The pill row's ghost copies read each
  Kodi button's live label, since Kodi renames Record by what it will do,
  so the menu stays on its pill. We couldn't try a renamed Record or a flip
  here: the test guide holds only past programmes.

## [0.68.4] - 2026-12-10

### Fixed

- The More menu on the video, music and add-on info screens opens beside
  its pill, centred on the pill row, instead of pinned to the top right far
  from it. Its left edge follows More whatever pills show before it, through
  ghost copies of the row as Home's More list does. When the row is long
  enough that the panel would run past the right margin, it opens on More's
  left instead, over the other pills. More keeps its accent fill while the
  menu is open, as Home's More does, so the menu's origin stays marked.

## [0.68.3] - 2026-12-10

### Fixed

- The Settings window's tiles crossfade as they take and lose focus. Only
  the accent fill used to fade, while the glyph and label switched between
  their lit and resting looks at once, so for a quarter second the text sat
  on a half-faded accent. The lit look (accent, filled glyph, bold label) is
  now one layer over the resting tile and fades as a whole, also when focus
  moves between the shortcuts and the sections.

## [0.68.2] - 2026-12-10

### Fixed

- Toast notifications follow light and dark. They kept the player's dark
  tokens everywhere, so in light mode a dark box sat over a light Home; they
  now take the dialog tokens, light over the library and dark over the
  player, with a dialog's soft shadow under them. Kodi's info and warning
  icons are a white ring and glyph, which vanished on the light seat, so a
  disc of ink fills the ring in light mode; an add-on's own icon covers it.

## [0.68.1] - 2026-12-10

### Fixed

- Back and Esc close Home's More list while something plays. Home hands
  Back to the player before any of its controls sees it, so with a song
  playing Back opened the visualisation instead of closing the list, and
  Esc left it open too. The list now opens as a dialog of its own over
  Home, which gets Back and Esc first; Up closes it as before, and focus
  is back on More. Its frame and rows sit where they did: the dialog lays
  out invisible copies of the bar's pills so the list still hangs from
  More's right edge.

## [0.68.0] - 2026-12-10

### Added

- Space plays the focused item in the music and radio windows. Kodi maps
  Space to Pause everywhere, which does nothing when idle, so on a song or a
  channel it felt dead. The helper now writes a keymap that sends PlayPause
  from Space in Music, the music playlist and the radio channels, guide,
  recordings and search, so Space starts the focused item (queuing the rest
  of a song list) and pauses it once it plays. Video, picture and Home
  windows keep Kodi's default. The helper writes the file only while Next is
  the active skin and removes it when another skin is active or the helper
  stops. Helper 0.29.0.

## [0.67.10] - 2026-12-10

### Fixed

- Esc in a library window goes Home. Kodi maps Esc to its previous-window
  action, and the rail's rows, the More list and the add-on launcher opened
  each area on top of the one before, so after Movies, Music and TV, Esc
  walked back through all three. They now replace the open window instead,
  so Kodi's history holds only Home, and Back at an area's top level goes
  Home as well. Tools opened from a library, such as the node editor and
  the event log, still return to it.

## [0.67.9] - 2026-12-10

### Fixed

- A PVR channel that neither timeshifts nor has a guide, such as our Kodi 21
  setup's radio stations, shows its name and Live in the player like an
  add-on's stream. Kodi gives such a channel a window from now to now, so
  the bar drew an empty track with the clock at both ends. Once Kodi starts
  timeshifting it (after a pause), the track and Back to live return.

## [0.67.8] - 2026-12-10

### Fixed

- The game menu's focused row shows its button hint ("Select + X") in the
  row's own colour. It was grey on the accent fill, unreadable in dark mode.

## [0.67.7] - 2026-12-10

### Fixed

- The rail's Search row shows only where it searches: Kodi's video and music
  windows, the PVR windows and the add-on browser. In Pictures, Programs,
  Games, Favourites and the playlists it did nothing, so it is hidden there
  as in the event log, and the rail opens on Filter instead.

## [0.67.6] - 2026-12-10

### Fixed

- Guide info on an hour without programmes is headed "No information
  available", as the guide grid already labels it, instead of an empty title
  over the channel's details.

## [0.67.5] - 2026-12-10

### Fixed

- Skin settings' hidden preview lists and the PVR add-on check no longer log
  "Cannot add 'More...' item". Their one-item content now says
  `browse="never"`, so Kodi stops trying to append a browse row it has no
  window for.

## [0.67.4] - 2026-12-10

### Fixed

- The helper (0.28.4) counts the music playlist editor and the file manager
  as library windows, so their backdrop follows the focused item in either
  pane. Before, both kept the last window's fanart: opened straight from the
  video playlist, the editor sat over the queued film's backdrop.

## [0.67.3] - 2026-12-10

### Fixed

- An empty playlist's hint is back to "Choose Queue item from any item's
  context menu." (0.66.1 reworded it). Favourites' empty state already
  names Kodi's context menu entry as it is, so the two now speak alike.

## [0.67.2] - 2026-12-09

### Fixed

- Home's rows no longer replay their focus zoom while the remote sits idle.
  When a watched flag changes, the helper moves Home's feed stamp two
  seconds later, Kodi reloads the rows with new items, and the focused card
  zoomed in again from 100 with its title fading back. Home's cards now take
  the add-on cards' rule: focus animates only after input
  (`System.IdleTime(1)` false), and otherwise they land in their focused
  look. The library grid's cards take the same rule as a precaution: a
  finished scan rebinds the grid, though we could not catch a replay there.
  We captured the screen in bursts during each trigger, and moving focus
  still animates. One glitch remains on Home: the library event first draws
  the focused card back at 100, ring still on, for about two seconds, until
  the stamp reload brings it back to 108. We think Kodi drops the rows'
  layouts while keeping their items, so no Focus animation fires that could
  hold the zoom.

## [0.67.1] - 2026-12-09

### Fixed

- An empty field's hint in our dialogs, such as "Enter text here..." in the
  smart playlist rule, draws in the dim text colour instead of the full one,
  so it no longer reads as typed text. We found that Kodi draws an edit's
  hint with the field's own text colour and ignores its disabled and
  invalid colours for it, so the field's text colour turns dim while the
  field is empty, which is the only time the hint shows. Kodi hides the
  hint while the field has focus, so the focused colour is unchanged.

## [0.67.0] - 2026-12-09

### Changed

- The smart playlist editor sits on our dialog frame. Its options run down
  the left as the dialogs' rows, each label on the left and Kodi's value
  on the right: type, name, match, limit, order by, order, group by and
  mixed groups, whose row now reads "Group by: mixed" where Estuary had
  "Type: mixed". Under a dim "Rules" prompt the rules are rows of their
  own, ending in Kodi's "New rule..." row, which adds one, so we draw no
  add button. Remove stands beside the rules: Right from a rule reaches it
  with that rule still selected, and the rule it would take keeps a plate
  while focus is away. OK and Cancel stand in the side column. We dropped
  Estuary's icon and its explanatory text, and the two strings that
  carried it.
- The rule dialog sits on the same frame: the field and the operator as
  rows under Kodi's "Match items where", the value as a field with Browse
  beside it, and OK and Cancel at the top of the side column, as in the
  editor and the select. Left from them goes to Browse.
- We found that a grouplist links its rows by id and Kodi follows a
  disabled row's links to pass a move on, so a label without an id in the
  middle of the column stopped Down at the disabled group rows; the rules
  prompt now carries an id.

## [0.66.1] - 2026-12-09

### Fixed

- An empty playlist's hint reads "Queue any item from your library using
  its context menu." It no longer quotes Kodi's "Queue item" label, which
  a translation of ours could not follow and a later Kodi could rename.

## [0.66.0] - 2026-12-09

### Changed

- The event log moves onto our library frame, under the header "Event
  log" with its count of events. Each event is a row of the List: its
  icon, its title over a line of its description, and its time on the
  right, with a warning glyph in the accent before the time for warnings
  and errors. The panel beside it shows the focused event whole: a larger
  icon, the title in Bricolage, the level of a warning or error with the
  time, and the full description. We dropped Estuary's fixed list, side
  menu, scrollbar and icon panel.
- Kodi's event log buttons are rows in the rail's three-dot menu: Sort
  order with Newest first or Oldest first on the right, Level with Kodi's
  level on the right, Show higher levels, Clear, and Logging settings.
  Kodi writes "Level: Basic" into its button, so we keep its label clear
  and read the level from it, as we do for the playlists' Repeat. Sort
  order clicks Kodi's order button, so the rail's own Order row and the
  Search row, which has nothing to search here, stay out of the rail, and
  the rail opens on Filter instead. The library rows stay out of the menu.
- With no events at the level shown, as after Clear, the event log says
  "No events" and what shows up there, centred at Home's empty-state
  heights. Clear hands focus back to the list, so the rail closes and the
  empty state shows.
- The helper (0.28.3) counts the event log as a library window, so the
  backdrop follows the focused event as on the other library pages: an
  event's icon gives the colours, and nothing stale is left behind from
  the window before.

## [0.65.0] - 2026-12-09

### Changed

- The music and video playlists move onto our library frame, under the
  headers "Music playlist" and "Video playlist", with the queue's count and
  running time beside them. The rail lights Music for the music playlist,
  and for the video playlist TV shows when its first item is an episode,
  else Movies: Kodi calls the video queue's content files whatever it
  holds, so the first item is the only steady sign we found. The queue is
  the List alone, beside the library's panel: songs in the song rows,
  videos in the mixed episode rows, a show over its episode or a film over
  its year. Kodi marks the item playing as selected, so its row takes the
  accent, and a song's number gives way to a play glyph. We dropped
  Estuary's wide list, now-playing view and side menu.
- Kodi's playlist buttons are rows in the rail's three-dot menu, on their
  own ids: Shuffle and Repeat with their state on the right, Save and
  Clear. Kodi writes "Repeat: Off" into its button, so we keep its label
  clear and read the mode from it. The update library and go to playlist
  rows stay out of it. The playlists' rows and Pictures' name only the
  rows that show as their neighbours, so up and down never pass through a
  hidden row.
- Cleared in place, the playlist says "Nothing queued" and how to queue
  something, centred at Home's empty-state heights. Kodi then focuses a
  view button the window no longer has, so a hidden one hands focus back
  to the list and the remote keeps working.
- The helper (0.28.2) counts the playlists as library windows, so the
  backdrop and the panel's logo follow the focused item.

## [0.64.0] - 2026-12-06

### Changed

- Games moves onto our library frame, under the header "Games", with the
  rail's More row lit. Game add-ons open in the Grid as the add-on
  browser's cards, and game files in square cards whose art fills them, as
  in Favourites, with Kodi's glyphs whole. The List is the toggle under one
  key, and the root stays in the List. The panel is the library's own: for
  a standalone game such as 2048 it shows the add-on's description. The
  three-dot menu carries Get more, which opens the game add-ons, and
  add-on settings inside a plugin. We couldn't see game files or add-on
  settings, as the test install has no ROM source and no game plugin.
- The helper (0.28.1) counts Games as a library window, so the backdrop
  follows the focused game.
- Estuary's BreadcrumbsGameVar, unused now, is removed.

## [0.63.1] - 2026-12-06

### Fixed

- The rail's three-dot menu could leave focus nowhere. Kodi doesn't update
  the rows of a hidden list, so the menu kept the rows of the folder the
  window opened on: opening Programs at its root, entering the add-ons and
  choosing Actions found no row to focus. The menu is now present, fully
  clear, while its Actions row has focus, so its rows follow the folder, and
  it fades in on opening. With a mouse, hovering where its rows sit while
  Actions has focus opens it; we accept that over the lost focus.

## [0.63.0] - 2026-12-06

### Added

- The Favourites panel shows details by what the favourite opens. Kodi's
  favourite items are bare (a label, art and an action such as
  `PlayMedia("smb://...mkv")`), so the helper (0.28.0) decodes the focused
  favourite's action and looks its target up in the library. A movie shows
  year, runtime, genre, rating and plot. A TV show shows its years, seasons,
  episodes, genre and plot. An episode shows its show, season and episode,
  and plot. An album or song shows artist, year and genre. An add-on shows
  its summary and description. A window shows what it opens ("Opens
  Weather"). Anything else keeps its title and art. Only the first genre
  shows, as the meta row is too narrow for a list.
- Lookups run on a worker thread, one at a time, and read only the library
  database, never the file on a share, so a slow or unreachable source
  can't stall the helper's loop. Results are cached per favourite while the
  window stays open. The skin shows details only while their path matches
  the focused favourite, so a previous favourite's details never flash, and
  they stay put under the context menu. A season favourite keeps title and
  art rather than borrowing the whole show's details.
- The panel's art box has a fixed height, so the panel doesn't jump when
  details arrive.

## [0.62.0] - 2026-12-06

### Changed

- Favourites moves onto our library frame, under the header "Favourites",
  with the rail's More row lit. Favourites open in a grid of square cards,
  with the List as the toggle. We first showed each art whole inside its
  square. Favourites mix posters, wide fanart, logos and Kodi's glyphs, and
  showing them whole left ragged gaps, so the art now fills its square,
  cropped in proportion. Kodi's own glyphs stay whole on the seat. We also
  weighed rows grouped by type, each with its natural card, but those rows
  would be the helper's items and lose Kodi's move, rename and thumbnail
  actions, so one grid stays.
- A panel beside the grid shows the favourite's title above its art, as
  the library's info panel finds nothing in a favourite to show.
- With no favourites, the window shows "No favourites yet" and how to add
  one, centred at Home's heights, without Kodi's lone ".." item. The
  three-dot menu is hidden here, as Kodi offers no actions for it.
- The helper (0.27.4) counts Favourites as a library window, so the
  backdrop follows the focused favourite.

## [0.61.2] - 2026-12-06

### Fixed

- In light mode, add-on cards whose add-on has only Kodi's default icon
  (Programs, the add-on browser) were blank white: the icon is a white
  glyph on a white seat. Cards now ink Kodi's `Default*` icons in the dim
  text colour on a light seat, as they already did for the white logos the
  helper marks. The planned Phosphor icon sweep draws its glyphs white and
  relies on the same tint.

## [0.61.1] - 2026-12-06

### Fixed

- Inside a plugin the header's title is the add-on's name ("YouTube"), not
  its id ("plugin.video.youtube"), and the crumb beside it hides when it
  only repeats that name, as at the add-on's root.

## [0.61.0] - 2026-12-06

### Changed

- Programs moves onto our library frame, under the header "Programs", with
  the rail's More row lit, as in Pictures. Program add-ons open in the Grid
  as the add-on browser's cards, with the List as the toggle under one key.
  The root and plugin listings stay in the List. Inside a plugin's listing
  the rail lights Add-ons instead. The three-dot menu keeps only Add-on
  settings, inside a plugin's listing, and Get more, which opens the
  program add-ons in the add-on browser. Like Pictures, Programs leaves out
  Update library and the playlist row.
- The helper (0.27.3) counts Programs as a library window, so the
  backdrop's glows follow focus there too.

## [0.60.0] - 2026-12-06

### Changed

- Pictures moves onto our library frame, under the header "Pictures", with
  the rail's More row lit. Photos and their folders open in a grid of
  landscape cards, with the List as the toggle under one key. The sources
  root stays in the List, because Kodi's default icons for sources, Picture
  add-ons and Add pictures read badly as landscape cards. Photos fill their
  cards. A folder's thumb is Kodi's 2x2 mosaic, which leaves a blank band
  through the middle when cropped, so we show it whole on the seat.
- The panel beside a photo shows the photo in its own shape, with only four
  lines under it: date taken, resolution, camera, and exposure (aperture,
  time, ISO, focal length), each hidden when the file has no value. This
  replaces Estuary's panel of 35 EXIF fields. Kodi's own formats come
  through unchanged.
- The three-dot menu carries Kodi's Pictures buttons: View slideshow and
  Recursive slideshow, shown only where Kodi enables them, and Randomise as
  a toggle. Add-on settings and Get more reuse the existing rows. Update
  library and the playlist row don't show here.
- The helper (0.27.2) counts Pictures as a library window, so the backdrop's
  glows follow the focused photo rather than keeping the last film's fanart.

## [0.59.0] - 2026-12-05

### Changed

- The music playlist editor takes the file manager's two panes under our
  library header: the library on the left, headed by its folder, and the
  playlist on the right. The copy arrow rides beside a focused song and
  points at the playlist, which reads "To" and fades back meanwhile; the
  playlist pane has no arrow, since songs there are moved or removed.
  Songs reach the playlist through Queue or the context menu's Add, as in
  Kodi. Open, Save and Clear are pills on the header line before the clock,
  Up from either pane reaches them and Down returns to the pane left. Songs
  drop the date column, so their names get the room, and show their
  duration where files show their size. The playlist's count hides while
  the playlist is empty, since Kodi leaves it stale after Clear.
- Estuary's two-pane panel and its footer are gone, as the playlist editor
  was their last user.

### Fixed

- In both two-pane windows, only the focused pane scrolls its row's name;
  the other pane's remembered row used to keep scrolling.

## [0.58.2] - 2026-12-05

### Fixed

- The file manager's copy arrow no longer shows beside "..", which can't be
  copied or moved.

## [0.58.1] - 2026-12-05

### Changed

- The file manager shows which way a copy or move goes. An accent arrow
  rides in the gutter beside the focused row and points at the other pane,
  flipping with a short slide when focus crosses (a fade only with reduced
  motion or Lite). The other pane fades back while it is the destination,
  and its heading reads "To" before the path, cut shorter so a long path
  stays clear of the count. Each list reaches over the gutter so its focused
  row can draw the arrow there. The pane's defaults still draw a single pane
  with no arrow, for the playlist editor.

## [0.58.0] - 2026-12-05

### Changed

- Add source wears the file browser's layout: the paths prompt over the
  path rows on the left, each with a folder icon, and the empty row with
  the add-source icon in dim text; under them the name prompt and the name
  as a field. Browse, Add and Remove head the side column, OK and Cancel
  sit at its foot level with the field. The field is a new shared include,
  `NextDialogField`, lifted from the guide search's field, which now uses
  it as well; the side buttons can take an accent label at rest, as OK
  does here.

## [0.57.0] - 2026-12-05

### Changed

- The file browser (Install from zip file, and the folder and file pickers
  in settings) is laid out as our select dialog: the heading with the
  current path as a dim line under it, the list on the left in the dialogs'
  rows with a folder, drive or network icon, and OK, Cancel and New folder
  as the side column's buttons, with the item count at its foot. Thumbnails
  of picked files show under the buttons; folders and drives leave that
  space empty. Both of Kodi's views use the same rows. All colours follow
  the dialog tokens, since the browser can open over the player.

## [0.56.0] - 2026-12-05

### Changed

- The file manager wears our library header and room instead of Estuary's
  panels: two panes side by side on the library's axis, each headed by its
  path, bright while the pane has focus, with Kodi's own count on the right,
  which also gives the marked items' number and size. Rows follow the List
  view, with date and size in dim columns; the focus pill shows only in the
  focused pane, and a marked row trades its icon for an accent check. There
  is no rail, since the window opens from Settings and the panes need the
  width. The pane is an include of our own so the playlist editor can take
  it next; Estuary's panel stays until then.

## [0.55.1] - 2026-12-05

### Changed

- Recent searches live only above the search keyboard now. The results
  window no longer ends in a row of them, so its last row is the add-on
  pills again, and the lift counts those pills as its eighth row as before.
  The helper (0.27.1) drops the per-query properties and the recent pill's
  action that only that row read.
- The skin settings page gains Clear recent searches as its last row. It
  reads the helper's list as the page opens, and shows None and can't take
  focus while there is nothing to clear; the helper marks the list cleared
  until the next search, so the row disables as soon as it runs, and focus
  moves up to Change skin. A twelfth row no longer fit with the help under
  the list, so the focused row's help moved to the right column, under the
  preview, which moved up to the list's top; the swatches and the sun panel
  sit under the help. On 16:9 and the other 1080-high canvases the list
  shows eleven rows and scrolls a row at a time past them, the rows it
  lifts past the top fading out, so it can keep growing; the taller 4:3,
  3:2 and 16:10 canvases fit all twelve and don't scroll. The skin now
  requires helper 0.27.1.

## [0.55.0] - 2026-12-05

### Added

- Search remembers (Phase 5 step 9b). The helper (0.27.0) keeps the last six
  queries in its addon_data, newest first, with a repeat in another case
  folded into the newer one; they are never logged. The results window ends
  in a row of recent searches on Home's hero pills: selecting one runs it
  again and moves focus to the first row, and a last pill, Clear, forgets
  them. The row also sits under the empty states, the cleared query
  included. Opened from search, the keyboard's suggestion row offers the same
  queries before anything is typed, and picking one types it in, as a title
  suggestion does.
- Above the recents, with a query, pills search elsewhere: Kodi's add-on
  search, and YouTube's when it is installed. We checked that
  `addons://search/<query>` takes the query directly, but raw: an escape
  stays literal and the term is the path's last segment, so the helper drops
  slashes, question marks and hashes from it and opens the window through
  JSON-RPC, as the builtin would split the query on its commas. YouTube's
  search path takes the query encoded. With no hits, the add-on pills join
  "Search again" in the empty state.
- The pills count as one more row in the window's lift, so focus on them
  slides the rows above out as Home's rows do, and focus on the last row of
  hits now shows it over the pills rather than under its predecessor.
- Title suggestions drop square brackets from what they show, as the query
  pill does: Kodi reads them as markup.

## [0.54.0] - 2026-12-05

### Changed

- Search is now a results window in Home's idiom (Phase 5 step 9a) instead
  of a menu that sent "Search in library" to Global Search, an add-on we
  don't ship. Home's search button runs the helper (0.26.0), which opens
  Kodi's keyboard, builds an xsp-filtered library path with a "contains"
  rule for each kind and opens the window; cancel opens nothing. Skin XML
  can't URL-encode typed text, which is why the helper builds the paths,
  and the typed text is never logged. The window shows the query as one
  chip with Home's search glyph (OK asks again, prefilled), then a row of
  Home's cards per kind with hits: films and shows as posters, episodes and
  music videos as landscape cards, artists, albums and songs as squares.
  The items are Kodi's own, so info, the context menu and play work as on
  Home. A row with more than fifteen hits ends in Kodi's own capped-row
  item, read as "See all", which opens the library view on the same path.
  Rows lift as Home's do, the backdrop follows the focused card as in the
  library rooms, and no hits at all is an empty state at Home's heights
  with a pill to search again. A clear chip beside the query, shown while
  either chip has focus, empties the query and the rows. The keyboard's
  suggestion row offers every kind over Home and over the results; we
  checked on screen that it mixes films, shows, artists and albums.
- Kodi keeps a list's place when its path changes, so after each new query
  the helper waits for the rows to hold the new items, moves each back to
  its first card, and hands focus to the first row (or the empty state's
  pill) when it was left on a row that hid.

## [0.53.1] - 2026-12-05

### Fixed

- Home's full bar no longer runs the miniplayer over the More pill when the
  profile avatar is in the bar as well: while both show, Add-ons leaves the
  top row and heads the More list instead, and comes back when playback
  stops. An Add-ons pill that has focus when playback starts keeps its place
  until focus moves on, so focus never drops to the hero. The library
  rail's More list is unchanged, since the rail has its own Add-ons row.

## [0.53.0] - 2026-12-05

### Added

- Home's bar shows the weather while nothing plays: a chip with the current
  condition's icon and the temperature, in the miniplayer's seat, which
  opens the weather window. The miniplayer takes the seat back while media
  plays, and the chip stays in the compact bar as the miniplayer does. It
  only appears with a weather add-on set, and reads dashes while Kodi
  fetches. A new "Weather on Home" row in our skin settings turns it off;
  it is on by default, so we store it inverted as `Next.WeatherChipOff`.

## [0.52.2] - 2026-12-05

### Fixed

- The weather window's empty state is centred on the screen at the heights
  of Home's, instead of sitting under the heading on the left.

## [0.52.1] - 2026-12-05

### Fixed

- The weather window no longer flashes the busy spinner over its empty state:
  Kodi briefly reads "Busy" on open even with no weather service set, so the
  spinner now waits for a service.

## [0.52.0] - 2026-12-05

### Changed

- The weather window is now one of Home's rooms (Phase 5 step 8c): the
  place as the heading beside the clock, then a hero of the condition's icon
  and the temperature in large numerals, the condition, a line with feels
  like, precipitation, the last update on Kodi 22 and the provider, and the
  wind, humidity, sunrise and sunset as pills. Under it sit a row of square
  day cards and a row of hours, with each card's day or time and its
  temperatures beneath, and a row of landscape map cards when the provider
  fetches maps. Moving to the hours lifts the page as Home does and fades
  the hero. The room's glows take the colour of the current condition's
  family (clear, cloud, rain, storm, snow, fog or night), one hue per family
  for each mode, and keep the accent when Kodi has no code. We dropped
  Estuary's fanart backdrop, its weather widgets and `Includes_Home.xml`,
  which only this window used.
- "Next location" is one pill, shown only when the weather add-on has more
  than one place, and it keeps focus while Kodi fetches the next one: Kodi
  clears the location count during the fetch, which used to leave the
  window with nothing focused.

### Fixed

- Opening Weather lands focus on a visible control: the next location pill,
  or the day row with a single place. It used to open on the hidden daily
  list, so nothing had focus.
- With no weather add-on set, the window explains that and offers a pill to
  choose a weather service, instead of a bare unit and empty rows.

## [0.51.2] - 2026-12-05

### Fixed

- Home's bar avatar keeps the same gap from the settings cog as the cog
  keeps from search: it now has the air a bar icon's glyph has on its left.

## [0.51.1] - 2026-12-05

### Fixed

- On the profiles page, the active profile's name and last login no longer
  turn accent: Kodi marks that profile as selected, and labels take the
  accent as their selected colour by default. Its lines keep their colour
  there, as on the login screen; cards elsewhere still show selection.

### Changed

- Home's bar avatar now sits between the settings cog and the clock, on the
  same slot as the bar's icons, instead of after the clock.

## [0.51.0] - 2026-12-05

### Changed

- The login screen is now one of Home's rooms without the bar (Phase 5 step
  8b), since nothing should open before a login: the room and its accent
  glows, the logo pair and the clock where Home has them, and "Choose your
  profile" over a centred row of square avatar cards. The focused card shows
  its name and last login beneath, centred under it, and a profile without a
  picture takes Kodi's user icon on the seat, dimmed in light mode. Power
  Options is a pill under the row that opens the power menu. Fewer cards
  than fit slide to the middle of the row. We dropped Estuary's background,
  vendor logo, accent focus card and top bar from the page.

### Added

- With more than one profile, Home's bar shows the active profile's round
  avatar beside the clock, in the full bar and the compact one, with Kodi's
  user icon when the profile has no picture. It takes no focus and has no
  setting.

## [0.50.0] - 2026-12-05

### Changed

- The profiles page, which Settings' Profiles tile opens, now sits on our
  settings frame (Phase 5 step 8a): the heading and clock over the room and
  its accent glows, with General and Profiles as the column on the left.
  General holds the login rows, "Show login screen" as a switch and
  "Automatic login" with its choice at the row's end. Profiles shows a square
  card per profile, named beneath with its last login, the active profile in
  the accent, and a profile without a picture takes Kodi's user icon inset on
  the seat, dimmed in light mode. Kodi's own "Add profile..." item is a card
  with a plus. We dropped Estuary's fanart, side panel, bars and profile card
  from the page.

## [0.49.2] - 2026-12-05

### Fixed

- While an add-on installed, its card in the add-on browser bounced on and
  off its focused look. Kodi's browser rebinds its whole list on every add-on
  event during an install, and the container replays Focus on whichever card
  it lands on, so the card zoomed in again from 100 and its ring faded back
  in. We found this in Kodi's source rather than by eye: install progress
  only rewrites the card's second line, which leaves focus alone. Add-on
  cards now animate focus only after input (`System.IdleTime(1)` false);
  otherwise they skip the zoom and fade and jump to their focused look.
  The jump sits on a group round the zooming one, so the next Unfocus
  still shrinks the card from 108. Other cards keep their motion for now.

## [0.49.1] - 2026-12-05

### Fixed

- When playback stopped while the miniplayer had focus on the add-on launcher,
  Kodi left focus on the hidden button. The helper (0.25.0) now hands it to
  the My add-ons shortcut beside it, as it already hands Home's to search and
  a library's to its view. The launcher stays out of the windows the backdrop
  follows, since it is meant to have none.

## [0.49.0] - 2026-12-05

### Changed

- The add-on launcher, which Home's Add-ons and the rail's Add-ons row open, is
  now our own page (Phase 5 step 7c), built as the Settings page is: the heading
  and clock over the room and its accent glows, without the hero's fanart.
  Install and My add-ons sit beside the heading and open the add-on browser on
  the repositories and the installed add-ons, and while something plays the
  miniplayer sits before the clock, Right from them, as on Home. Below, the tabs
  run as pills: Videos, Music, Programs and Pictures, Games only when the helper
  finds a game add-on to play, Android apps only on Android, and Updates, with
  Kodi's count while it has one. The selected tab's add-ons fill a grid of the
  browser's add-on cards, the last used first. A category's card opens or runs
  its add-on in its media window as Estuary's panels did, an update's card opens
  add-on info so Update is one press away, and Info opens add-on info anywhere.
  A category with no add-ons says so, with a pill into that kind on the
  repositories, and Updates says when none are available. Coming back from an
  add-on lands on the card it was opened from. We dropped Estuary's launcher
  includes and variables, and the three strings only they used.

## [0.48.0] - 2026-12-05

### Changed

- Add-on info now sits on our info layout (Phase 5 step 7b), as music info
  does: the add-on's fanart full-bleed when it has one, its icon as a square
  card beside the name, "version by creator", a line with its type, origin,
  size and status, then the summary and description. A deprecated or broken
  add-on says so under that line, and the disclaimer closes the stack. The
  pills carry the main action (Install while the add-on isn't installed,
  Update when Kodi offers one, and Kodi's Run or Open), Enable or Disable,
  and Configure when the add-on has settings. More holds the rest: the
  auto-update switch, dependencies, versions, the changelog and uninstall,
  each shown only when Kodi enables it. Screenshots become a row of
  landscape cards under the pills, only when there are any, and a click
  still opens Kodi's slideshow. Kodi's buttons stay in the window, hidden,
  and our pills and rows click them; Kodi focuses one of them as the dialog
  opens, which hands focus to the first pill, so a repository add-on opens
  on Install as before. The auto-update row is Kodi's own radio button
  dressed as a menu row, because a click sent from another control reaches
  the window without toggling it.
- Helper 0.24.0: the colour backdrop follows the add-on browser and add-on
  info. The browser had kept the last fanart from Home behind it. Now the
  focused add-on's fanart drives it, or failing that the colours of its
  icon, and add-on info takes the same from its add-on, so an add-on with no
  fanart sits in a colour field drawn from its icon. Folder levels, whose
  art is only Kodi's default glyphs, keep the accent's default glow, as the
  helper already passed over those glyphs.

## [0.47.0] - 2026-12-05

### Changed

- The add-on browser now sits on the library frame (Phase 5 step 7a), with
  the rail, the header and our two views in place of Estuary's side menu
  and wide list. Lists of add-ons (a type of add-on, recently updated,
  search results and the list of repositories) open in the Grid as square
  icon cards, and the rail's View row turns them into the List, one choice
  for the whole browser. The folder levels (the root, My add-ons' types and
  a repository's types) are always the List's icon rows, with Kodi's folder
  icons. The rail's Add-ons row is lit here, and its Search row opens the
  browser's own search, which asks for the words and lists what matches.
- Kodi's own buttons became rows in the rail's three-dot menu: Check for
  updates, Add-on settings (Kodi's settings for add-ons) and the two
  repository filters, Hide foreign and Hide incompatible, which show only
  where Kodi enables them, in repository listings. The library's actions
  (update library, playlist, more add-ons) stay out of the menu here.
  We dropped Estuary's last-updated footer and the deprecated or broken
  banner over the info panel; the date was too long for a menu row.

## [0.46.0] - 2026-12-04

### Changed

- System info and video calibration now wear our settings frame (Phase 5
  step 6c), the last of Kodi's settings windows still in Estuary's dress.
  System info is laid out like a settings section: its title and the clock
  on top, the pages (summary, storage, network and the rest) as rows in a
  column on the left, and the focused page on the right in our type, its
  lines level with the rows. Memory and CPU sit under the page, where the
  sections keep their help, each as its usage line over a slim accent bar,
  with the build, git version and build date beside them. The privacy
  policy scrolls with our scrollbar, and the thank-you page shows its QR
  code with the donate link in the accent.
- Video calibration sits on flat room, without the glows, so the corners
  and edges read clearly. The corner, subtitle, pixel ratio and reset marks
  are dim at rest and take the accent when focused, and the title, the
  resolution, the help and the current value are set in our type above the
  ratio square, which Kodi centres on the screen. We checked on Kodi 22 that
  the marks still move and that their values are kept after leaving.

## [0.45.0] - 2026-12-04

### Changed

- Kodi's settings now sit on our own frame (Phase 5 step 6b). Each section
  (Interface, Player and the rest) is a page like our skin settings: the
  section's name and the clock on top, its categories in a column on the left
  with the settings level under them, and the settings in rows on the right
  with the focused one's help beneath. The rows are our dialog rows: screen
  text, a faint accent plate with the accent bar when focused, our switch for
  on and off, carets that point the way Left and Right step a value, a slim
  slider whose nib takes the accent while it moves, a colour dot after Kodi's
  hex, dim text for settings that can't be changed, and a line between groups
  with room under it, so each group's title reads with its rows. The
  categories fade to half while focus is in the rows, as Kodi keeps the
  category on show drawn as focused. The level button is a pill with a gear.
- Kodi's settings dialog (the player's audio and video settings and the
  like) and every add-on's settings take the select dialog's
  arrangement: rows on the left with the help under them, Kodi's buttons in a
  column on the right, following the mode and going dark over the player.
  Add-on settings keep their categories in front. Kodi 22's game add-on
  settings get the carets that page long category lists and the playing
  emulator's name and icon, and Kodi 22's controller settings their
  controller picture.
- Interface's Skin category is now a door to our skin settings: in place of
  Kodi's skin rows a card says what our page holds and shows the mode, accent
  and zoom, and Right or OK opens it. Back returns to Interface. Font, theme,
  colours, stereoscopic strength and RSS leave view: theme and colours were
  Estuary leftovers, and the rest wasn't worth a row.
- System information, profile settings and the music playlist editor, still
  Estuary's until later steps, share the settings rows' include, so their
  buttons take the new focus plate and type now too, in the dark tones; we
  checked each on Kodi 22 and all read fine.
- The skin settings rows are 72 px rather than 80, so the two new rows and
  the help still fit the screen.

### Added

- Zoom and Change skin on our skin settings page, through the helper (0.23.0),
  as no builtin reaches either. Zoom steps Kodi's skin zoom with Left and
  Right; Kodi 22 applies each step in place, without reloading the skin, so
  focus stays on the row. Change skin lists the installed skins and sets the
  one picked. We checked first whether Kodi still asks to keep a skin set
  from outside its own settings: on Kodi 22 it does, both over JSON-RPC and
  from the helper, with its timed "Keep skin?" that goes back to the old
  skin if nobody answers, so the helper doesn't ask again.

## [0.44.0] - 2026-12-04

### Changed

- Kodi's Settings window is now our own page (Phase 5 step 6a), on the room and
  accent glows of our skin settings, with the heading and clock in the same
  place. Estuary's set stays: the four shortcuts (file manager, add-ons, system
  information, event log) are a row of pills, and under them each settings
  section is a tile with its glyph over its name, four to a row so the two
  groups share their columns. The focused pill or tile fills with the accent.
  Focus now starts on the first section rather than the file manager. Up and
  Down keep the column and wrap from one group's edge to the other's, as
  Estuary does only on Kodi 22: we wrote the links ourselves, so both versions
  get them. Where the last row of sections stops short of a column, Up from
  that shortcut lands on the row above. We added the glyphs the new tiles need
  to our icon font.
- The Games tile shows only when an enabled game add-on is installed. Kodi
  turns games on by default, so Estuary showed the tile to everyone, and no skin
  condition can see game add-ons.

### Added

- The helper (0.22.0) asks Kodi whether any enabled game add-on is installed,
  at start, every half minute and as soon as the Settings window opens, and
  tells the skin through a property on Home.

## [0.43.0] - 2026-12-04

### Added

- A search or filter keyboard suggests titles from the library as you type
  (Phase 5 step 5b, second half). The row is contextual: in the videos window it
  offers movies and TV shows, in music album artists and albums, and over Home
  all four. Other windows, the add-on browser among them, get no row, and the
  helper isn't asked. Neither do keyboards that aren't a search or a filter,
  such as renames, IP addresses, colours, setting values and passwords. We tell
  them apart by comparing the heading with Kodi's own search and filter strings.
  From the second character, a row of pills above the keys offers up to six
  matching titles, each with a glyph for its kind. We match without regard to
  case or accents, so "ame" finds Amélie, and fold letters that have no accent
  to strip, such as ø, ł and đ. Titles that start with the text come first, then
  titles with a word that starts with it, then the rest, shorter titles first.
  Up from the number row reaches the row, and picking a title types it into the
  field with the dialog left open and focus on OK, so one more press searches
  for it.
- The helper (0.21.0) keeps every title in a small file it rebuilds at start and
  once library changes settle, when they can have changed a title (a scan, a
  clean, an edit, an item added or removed, but not a watched flag), so a
  keystroke reads that file instead of querying a library that may sit on a
  remote MySQL server: on our test library of 153 titles the rebuild took
  350 ms, and each keystroke's lookup about 0.3 s, almost all of it Kodi
  starting the plugin. A rebuild that fails for any library keeps the previous
  file and retries later, backing off. The typed text reaches the helper only on
  the row's plugin path, and our code never logs or stores it, but with debug
  logging on Kodi itself writes every plugin path to kodi.log, typed text
  included, as it does for Estuary's autocompletion.
- The autocompletion add-on still feeds the row when the helper is missing, as
  it does in Estuary, now for searches and filters only.
- Lite now makes the keyboard's step down, which makes room for the row,
  instant, as Reduce motion already did.

## [0.42.0] - 2026-12-04

### Changed

- The keyboard is a staggered QWERTY for a remote (Phase 5 step 5b, first
  half). Kodi still decides which character each key carries, but we place
  the keys: each row is centred on the keys its layout uses, so English,
  Russian, Greek and every symbols layer stagger like a real keyboard
  instead of sitting on a left-aligned grid. Under the letters runs one row
  of control keys, with symbols, caps and shift on the left, a wide space
  bar between the two cursor arrows, and backspace at the end.
- Moving around takes fewer presses. Up and down land on the key above or
  below, worked out from the lengths of both rows, so a column holds even
  when one row is longer than the next. Down goes down-left and up goes
  up-right across a half-key stagger, so a move down and back up mostly
  returns to the same key. Right from the end of any row goes to the OK
  button, left from a row's first key wraps to its last, and up from the
  top row wraps to the control keys, so backspace and the cursor arrows
  are one press from the numbers.
  A symbols layer with an empty last row drops straight onto the control
  keys.
- Kodi can't compute where a key lands, so every key lists its targets
  under conditions on which keys the layout hides, and a small script
  writes those lists. We lean on two of Kodi's rules: a move onto a hidden
  control follows that control's own link, so a target past the end of a
  shorter row slides back to its last key, and the first matching link
  wins.

## [0.41.0] - 2026-12-04

### Changed

- The keyboard is ours (Phase 5 step 5a). It stands on the dialog frame
  with Kodi's heading on the 40 px axis, the text in a pill under it and
  OK at the end of that line, then cancel, voice, layout and IP address as
  a column of pills down the side. Kodi's grid of keys stays as it is, so
  every layout and all of its ids keep working, and we restyled the keys
  rather than move them: a letter sits bare on the panel and takes a
  rounded accent square under focus, while the control keys (symbols,
  caps, shift, space, the cursor arrows and backspace) are squares on the
  line colour with Phosphor glyphs, so they read as controls. Shift and
  caps fill their glyph while they are on, and the symbols key shows the
  letters glyph while symbols are up. A layout narrower than the widest
  one is centred over the field.
- The number pad matches it: Kodi's heading over the number as a pill,
  the digits on the same keys, previous and next as control keys, and
  backspace and done as pills beneath. It is wide enough for a heading
  like "Enter the IP address" to fit without scrolling. Opened bare,
  without a heading from Kodi, it shows "Numeric pad".
- Keys, the text field and the layout name use Noto Sans, as Kodi's
  layouts reach past Atkinson's Latin: Russian and Greek, and the µ on
  the English symbols row, drew as empty boxes in Atkinson.
- The icon fonts gain five Phosphor glyphs: backspace, shift and caps
  lock (arrow-fat-up and arrow-fat-line-up), hash and text-aa, for the
  symbols key and its way back to letters.
- `tools/brand/build_key_glyphs.sh` draws the control keys' glyphs as
  white images the skin tints, in Bold and, for a toggle that is on, in
  Fill. `build_masks.sh` adds the key's mask, a rounded square inset in
  its cell so keys set edge to edge keep their gap.

## [0.40.3] - 2026-12-03

### Fixed

- Up, Down and Left now move between the side buttons of the channel
  manager, the group manager and the guide search, where focus used to
  stay on the first button. Each button sits in a wrapper group for its
  gap, and a grouplist writes its links onto its direct children, so the
  wrappers held them and the buttons had none. The side button now takes
  its own links when a dialog asks for them, and writes none otherwise:
  even a link whose condition is false stops a grouplist from setting that
  direction, which would have cut the select dialog's buttons off from its
  list.

## [0.40.2] - 2026-12-03

### Fixed

- A long group name in the Live TV and radio windows' groups column, such
  as the one Kodi gives each IPTV Simple instance, now scrolls under focus
  instead of ending in an ellipsis. The row passed a condition to
  `<scroll>`, which takes only true or false, so it never scrolled.

## [0.40.1] - 2026-12-03

### Changed

- The playing channel no longer carries a play glyph in its logo tile's
  corner. Three small accent bars stand before its name instead, on the
  name's baseline and no taller than its capitals, and the name steps
  aside for them on that row only. Each bar is a looping zoom about its
  foot at its own pace, so the three never move in step; when playback
  pauses, or with reduced motion or Lite on, the loops ease back and the
  bars stand still at uneven heights.
  It works the same in the channels window and in the dark channels panel
  over playback, and the record mark keeps the other corner.

### Fixed

- A channel without a logo showed an empty dark tile: Kodi hands a radio
  channel from an M3U without logos a non-empty icon path that never
  loads, so a fallback on an empty icon never fired. The logo's image now
  falls back to a dim television or radio glyph whenever it fails to load,
  in the channels window and panel, the guide, the PVR lists and info, and
  both managers. We chose a fallback image over a glyph drawn under the
  logo because many channel logos have clear backgrounds and the glyph
  would show through them. tools/brand/build_channel_glyphs.sh renders the
  two glyphs from our Phosphor subset. The managers also showed the wrong
  kind's glyph in their rows when opened over the other kind's window:
  a list row reads the window beneath, so the test now names the manager.
  Seen on Kodi 22; Kodi 21 is not yet run.

## [0.40.0] - 2026-12-03

### Changed

- The channel manager is ours (Phase 5 step 4, the managers). The
  channels stand at the left in the dialogs' rows, each on the logo tile
  the channels window draws, with the name over its PVR client, a lock
  when it is parentally locked and the number at the right; a hidden
  channel fades, and an accent dot marks one with changes not yet applied.
  The focused channel's card heads the middle column, its logo large on
  the tile beside its name and client, over Kodi's options for it as the
  guide search's rows: switches for active, guide and lock, the name as an
  edit, the logo as a button with the logo at its end, and the guide
  source as a spin. The buttons stand at the right, OK, apply and cancel
  over the list's own (refresh logos, new channel, the group manager and
  the other kind's channels), and the position in the list sits at the
  header's end.
- The group manager is ours too: three lists in the same rows, the groups
  (their client on Kodi 21; their origin and client on Kodi 22, which adds
  `ListItem.PVRGroupOrigin`), the channels beside the focused group and
  the channels in it, each under its head and count, with a plus or a
  cross on the focused channel for what a click does. Kodi disables both
  channel lists for a group that takes no changes, such as a client's
  own; they fade, and Left and Right skip them. Hide group is a switch on
  a side button.
- Both managers open on OK, as Estuary's do: Kodi fills their lists only
  after the window has taken its default focus, so a list as the default
  control is left without focus. Both were checked on Kodi 22 for TV and
  radio; Kodi 21 is not yet run.
- Radio RDS info stands on our dialog frame: the song and the studio's
  contacts at the left, the programme and the hotline at the right, the
  news and the last four lines of radio text across the foot, each fact a
  dim label and its value, shown only when the station sends it. With
  nothing sent, a short panel names the station and says so. Over the
  visualisation it takes the player's dark tokens. The stations we can
  test send no RDS, so we have seen only that short panel live; the full
  layout we checked with sample text in place of Kodi's RDS labels.
- For radio test data, Kodi 22 has a second IPTV Simple instance with an
  Italian list of 79 radio stations (kept out of the repository). It has
  no logos, so their tiles are blank, in the channels window as in the
  managers. We dropped Estuary's `ChannelManagerList` and `RDSInfoLine`
  includes, which nothing uses any more.

## [0.39.0] - 2026-12-03

### Changed

- PVR info is ours (Phase 5 step 4, last piece), for a programme and a
  recording alike, on the video info's stage: the programme's own picture
  full-bleed through the hero fade (never the channel's logo, which Kodi
  puts in its place when the guide has none), the channel's logo on its dark
  tile with its name and number, the title in Bricolage, the episode, a row
  of tokens (a timer's or recording's state, the times, day, length, rating,
  year and genre), a bar while it airs, and the plot fading after four
  lines. Kodi's own buttons are the pills, as Kodi hides and names them, so
  one file is meant to serve Kodi 21 and 22, which share their ids, though
  we have run it only on Kodi 22 so far; More holds the plot in full, the
  fanart and, on Kodi 22, the same director. Cast, director, writer, first
  aired, size, expiry and backend sit as facts under the pills, up to seven
  rows, with names on one line on Kodi 22 too. To leave room for a title
  on two lines over the episode, the pills sit lower than on the video
  info, as the facts are few.
- The channels OSD and the channel guide over playback are a panel at the
  left on the player's dark seat, as its menus are: the group's name over
  its channels, drawn as the channels window draws them, with Left and
  Right still stepping through the groups; or the playing channel's name
  over its programmes, each with its times, the episode or genre, a bar
  while it airs and a timer's mark. Both hold the selection near the top,
  the OSD on the fourth row and the guide on the third, so what comes next
  shows below it. Kodi selects the playing channel, which the skin's
  selected colour used to paint in the accent; its row now keeps its
  colours and takes a play mark in the logo tile's corner, in the channels
  window too, and the record mark in the other corner grows to 32 px to
  match it. The OSD now opens on the playing channel, not on the one last
  selected in the channels window: the helper (0.20.0) moves the selection
  there as it opens. Channel number input over playback takes the dark
  seat.
- The channels window's programme column no longer leaves a gap for an
  empty plot: the Next line sat up to six lines low. The plot there, and in
  the recordings, timers and search windows, fades where it is cut, as the
  library panel's does. The add-on channels' group reads in the medium
  weight while it is on show, as a PVR group on show does, so it no longer
  looks dim once focus moves to its channels.
- The channel and group managers already stand on the dialog frame from
  step 2 and keep their Estuary rows for now; the radio RDS info stays
  Estuary's until we have a radio channel to test it with.

## [0.38.0] - 2026-12-03

### Changed

- The TV and radio recordings, timers and search windows are ours (Phase 5
  step 4, third piece), on the library's frame as the channels and guide
  are. Each is Kodi's own list on the library List's axis, in the channels
  column's rows widened: the channel's logo on its dark tile with a state
  mark in the corner, the title over the channel, and when at the right. A
  recording shows its date and length, a check once watched and a bar of
  how much has been; a timer and a found programme show their times and
  day, with a bar while they air. A timer's mark tells recording now, a
  reminder, a repeating timer or one in trouble, and a disabled timer reads
  dim. Folders and Kodi's Add timer row take a glyph on a line tile. The
  focused item's details stand in the programme column, through the
  channels window's panel, which now takes its picture, tokens and bar
  from the window. There the channel and the genre or the timer's kind sit
  on a second row of tokens, each capped so both fit, and the panel leaves
  out what comes next, which is the channel's and not the item's.
- PVR search draws Kodi's New search and Edit search row as a search bar,
  with the query in it once a search has run; the header names the query.
  The guide search dialog is ours too: the field as a pill with the search
  glyph, Kodi's options as rows in three columns by what they narrow (the
  programme, its time, the channels), with a new switch for the toggles
  (`tools/brand/build_switch.sh`) and Phosphor's caret for the spins
  (`tools/brand/build_carets.sh`), and the buttons at the right. Kodi 22's
  start and end any time toggles show there; Kodi 21 has none, so it hides
  them.
- Each window has an empty state on the list's axis: the area's glyph on a
  seat disc, what is missing, and how to fill it. IPTV Simple, our test
  backend, can't record, so recordings and timers show only these; a
  search that finds nothing says so and points at Edit search. Kodi keeps
  only the parent folder in an empty recordings list, and it draws blank
  under the message; an empty saved searches folder keeps it as a row.
- The rail's PVR areas run Channels, Guide, Recordings, Timers and Search,
  each marked when on show, so the rail moves between all five both ways;
  in the search window the Search row opens a new search. Kodi's timers
  windows click 8 to hide disabled timers, the id of the rail's search, so
  the library frame now takes the search row's id, and the timers windows
  give it another. Kodi's PVR toggles (group by folder and deleted
  recordings, hide disabled timers) and the recordings' watched filter are
  rows in the rail's three-dot menu, where Kodi writes their state; the
  deleted recordings row shows only when Kodi shows its toggle. The
  lists leave the keyboard filter off the rail, so the rail fits with that
  menu. The recordings header adds the backend's disk use where it reports
  one. We added four Phosphor glyphs: folder, plus, warning and bell.
- Next Helper 0.19.0: the backdrop follows the focused item in the
  recordings, timers and search windows.

## [0.37.0] - 2026-12-03

### Changed

- The TV and radio guide windows are ours (Phase 5 step 4, second piece),
  on the library's frame as the channels windows are. The header names the
  TV or radio guide, the group on show and how many channels it holds.
  Kodi's group list runs down the left as in the channels windows, and the
  helper switches the guide as focus settles on a group there; the guide
  has no grid folder path, so the helper reads the group from the focused
  channel's path. The add-on channels have no programmes, so the guide
  leaves their group out. Left from the grid moves back through the
  programmes, as in Kodi's guide, so the groups column is reached with
  Back.
- The grid is Kodi's epggrid, which we had not styled before: channels as
  rows, each a logo on the dark tile with its name and number, a day line
  and a ruler marked every half hour over two hours, and programmes as
  rounded seat blocks with their title and times. The focused block takes
  the accent with room's ink while the grid has focus, a quieter line fill
  when it doesn't. The now line is the accent over a faint wash on what has
  aired, a new texture built by `tools/brand/build_guide_now.sh`. Kodi
  stretches a block's controls with ids 1 to 14 and hides only a label 1
  too narrow to read, so every label in a block is a 1 and short blocks
  show none. Hours without programmes, which Kodi fills with untitled gaps,
  read "No information available". A timer or a recording puts the record
  glyph before the times.
- The focused programme's details sit below the grid rather than over it:
  its picture over the channel's logo, title, times, channel and genre, a
  bar of how far through it is while it airs, and the plot. Kodi 22 gives
  a programme the channel's logo as its icon, so the picture shows only
  when it differs from the logo.
- The guide controls dialog is ours: a dialog panel at the foot of the
  screen, without a veil, so the grid stays in view as it moves, with the
  programme, channel and group jumps as round glyph buttons and the focused
  one's action named below. Kodi binds it only to a keyboard key, so the
  rail has a Go to row in the guide that opens it.
- The rail's PVR rows start with Channels, and the area on show takes the
  filled glyph, so the rail moves between the channels and the guide both
  ways. We added eight Phosphor glyphs for the controls. In the guide the
  rail leaves out Sort and Order, as the grid has nothing to sort, so the
  rail fits the screen.
- Next Helper 0.18.0: the group follower and the backdrop in the guide
  windows.

## [0.36.0] - 2026-12-03

### Changed

- The TV and radio channels windows are ours (Phase 5 step 4, first
  piece): three columns on the library's frame, with its rail and header.
  The header names Live TV or Radio, the group on show and how many
  channels it holds. Groups run down the left, the one on show in the
  screen's colour; channels fill the List's place, each a logo on a dark
  tile, its name and number, what is on and a thin bar of how far through
  it is; the programme takes the info panel's place, with its picture,
  title, times and genre, a bar between start and end, the plot and what
  comes next. The tiles stay dark in both modes, so white and coloured
  logos both hold without measuring them. Most programme pictures in our
  test guide fail to load, so the channel's logo sits under each picture
  and shows whenever there is none.
- The groups column is Kodi's own group list (id 11), not one the helper
  builds from `PVR.GetChannelGroups` as planned. We found that Kodi fills
  that list itself in every PVR window and switches the channels on Right
  or a click, while a group path sent from outside (`ActivateWindow` with
  `pvr://channels/tv/<group>@<client>/`) closes and reopens the window,
  and JSON-RPC doesn't say which client a group comes from. Moving along
  the list switches the channels too: once a selection holds for a moment
  the helper sends Right with a window property set, which the list reads
  as switch and stay. The helper looks at focus again just before sending
  it, and sends it only when the selected group differs from the one on
  show, compared without the encoding, trailing slash or client id; Kodi
  runs the Right a moment later, so a key pressed in that moment could
  still catch it. Kodi's channel list keeps its context menu, timers and
  number input, which now shows in a seat pill at the centre. A group with
  no channels, where Kodi lists only its parent folder, shows a quiet line
  saying so, and Right stays on the groups there.
- The add-on channels picked in the skin settings are one more group,
  pinned under a hairline at the foot of the groups column with the
  add-ons' names, shown when the helper has cached any. Picking it swaps
  Kodi's channel list for ours of every cached add-on channel, which plays
  as Home's rows play them. Right and Back from the rail return to it while
  it is on show, and coming back from the player while an add-on channel
  still plays opens the window on it again.
- The backdrop follows the focused channel, taking the programme's picture
  as its fanart and its colours from the picture or the logo.
- The library frame takes the window it serves: where Right and Back from
  the rail go, and whether it is a PVR window. There the rail swaps the
  library's actions for the guide, recordings and timers, its search
  opens PVR search, and TV is marked as the section. The library windows
  look as before. The header's count waits for the list on show to load,
  not for whichever list has focus.
- Next Helper 0.17.0: the group follower, the add-on group's feed
  (`source=addons`) and the channel backdrop.

## [0.35.0] - 2026-12-03

### Changed

- The menus are Next's now (Phase 5 step 3). The power menu is a panel of
  tiles, each a glyph over its label, sunk into the panel in the room
  colour and lit with the accent on focus, its glyph turning from outline
  to filled and its label bold. It shows only the actions the system
  offers, up to five in one centred row with the panel sized to them; six
  make a grid of three columns, and seven or eight one of four, the last
  row left-aligned under the first. Search draws its three choices the
  same way, with a YouTube glyph for the last. Both panels keep their
  tiles 32 px in from the sides and 40 px off the foot, and their
  headings scroll rather than cut off in long languages.
- The context menu takes the rows of Home's More list and the player's
  menus, in the dialog tone: 80 px rows in Atkinson 32, a line plate and
  the accent bar on the focused one. The panel follows the mode, casts the
  dialogs' shadow and fits its rows; past twelve rows it scrolls, and the
  bar steps aside, as the menu then can't tell where the focused row is.
  Kodi still centres it on the focused control, but it keeps the safe
  margins, 120 px from the sides and 72 from the top and bottom.
- The select dialog is ours: the list in the dialogs' rows (a check and the
  accent mark what a multiple select has chosen; the detailed list keeps a
  square of art and two lines under the label), Kodi's buttons as a column
  beside it, and the item count at its foot. The heading sits on the 40 px
  axis with the list 24 px under it. Kodi 21's video versions and extras
  take the same layout behind their poster. Kodi 22's stream selects open
  in it too and show their streams' language, codec and channels, as
  their own layouts depend on a feature Kodi 21 lacks.
- The focused row of a list on a panel is one shared piece now, used by
  the select, the subtitle search and the player's audio and subtitles
  menu, and the player's menu rows take a tone so the context menu can
  share them.

- Dialog shadows are softer, at 23% like the logo shadow, in both modes
  and over the player.

## [0.34.1] - 2026-12-03

### Changed

- Dialogs cast a soft drop shadow, lit from above, in place of the accent
  glow behind them, which read as odd: the accent marks focus, and a ring
  of it around a whole panel fought the focused pill inside it. The shadow
  falls 24 px below the panel and fades out 64 px past it; it is black in
  dark mode and over the player, so it still reads over video, and a
  softer cool dark in light mode. The search and power menus and Lite mode
  still draw none. This is the one exception to our no-shadows rule, and
  PLAN §4 and the decisions note say so.

### Fixed

- The space around dialog headings matches the rest of Next now. Headings
  take the info panel's line, Bricolage 40 in a 48 px line 40 px in from
  the side, and in our own dialogs (yes/no, OK, progress, the text viewer)
  they sit 40 px from the top with the body 24 px under them, on the same
  40 px axis as the body and the pills, which now sit 40 px off the foot.
  Most of Estuary's dialogs that share the frame centre the heading in the
  80 px band their layouts leave above the content, instead of pressing it
  into the top of a 70 px band, and the close button sits on the heading's
  line.
  Over centred content, as in the power and search menus and the keypad,
  the heading is centred too.

## [0.34.0] - 2026-12-03

### Changed

- The small system dialogs are Next's now (Phase 5 step 2). The shared
  dialog frame lost Estuary's accent header band: a seat panel with the
  panels' 28 px corners and a Bricolage heading, lit from behind by a glow
  in the accent, the colour its focused pill wears, which is our depth
  instead of a shadow, and is dropped in Lite mode. Dialog buttons
  are Home's pills, on line at rest and the accent when focused. Yes/no,
  OK and progress put the heading, message, a slim bar and the pills on
  one left axis. The text viewer is a column of body text with a slim
  scrollbar and the page count under it, and its arrow buttons are gone,
  as the pointer can drag the bar. The close button shows only for the
  pointer and touch, as a remote has Back.
- Dialogs we restyle follow the mode, and go dark over the player, which
  stays dark. Estuary's dialogs that share the frame (select, settings,
  the search and power menus, add-on settings and others) keep the dark
  tokens until their own step restyles them, since their text stays
  light, and Estuary's dark panel colour now matches our seat.
- Notifications and background progress are dark notices in the top right
  corner, under the clock: the toast's icon beside its title and line,
  and the progress's heading and percentage over its line and an accent
  bar. They keep the dark tokens in both modes, so one notice reads over
  Home, the libraries and video alike, and the progress steps below a
  notification while one shows.

## [0.33.1] - 2026-12-03

### Fixed

- With the helper off and a video playing, Home showed the video through
  its message, as the helper's opaque backdrop had gone with it. Home's own
  room colour now covers the video while the helper is off.

## [0.33.0] - 2026-12-03

### Added

- Next requires Next Helper: we declare it in the skin's requirements, so
  Kodi installs the helper with the skin and won't remove it alone. Kodi's
  add-on page already refuses to disable an add-on that an enabled one
  requires, but we found JSON-RPC and other add-ons still can. So when the
  helper is disabled or missing, Home shows a short message in place of the
  hero and its rows, with one button: Turn it on, which asks Kodi to enable
  it in place, or Install it when it isn't installed. Once the helper runs
  again it reloads Home's feeds, which failed or went stale while it was
  off, and hands focus back to the hero.

### Fixed

- Home no longer passes a disabled helper off as an empty library: it
  showed the hint to add a video source where it now shows the helper's
  message.

## [0.32.6] - 2026-12-02

### Fixed

- A season's episode cards name the episode over its number ("S2 E5")
  rather than repeating the show's name, which the season already gives.
  Mixed episode lists, such as recently added, still name the show.

## [0.32.5] - 2026-12-02

### Fixed

- An album in an artist's discography without a cover shows our music
  note, where it showed Kodi's disc icon: Kodi gives an album outside the
  library its default cover rather than no art, which we now treat alike,
  on Home and in the library too.

## [0.32.4] - 2026-12-02

### Fixed

- A movie source's folders open in the List, as files do. Kodi gives a
  scraped source's folders its scraper's content type, so they took the
  Grid of movies or shows and showed blank text cards; any folder outside
  the library, smart playlists, add-ons and UPnP now counts as a file
  listing, whatever its content type, and has no List and Grid toggle.

## [0.32.3] - 2026-12-02

### Changed

- The plot in video info and the plot the player shows when paused fade out
  where they are cut, with the library panel's gradient, rather than
  stopping mid-line. The fade's include takes its place, lines and colour
  from each caller, which sets its own offsets, as Kodi does no arithmetic
  in coordinates: four lines in video info, three over the paused player.
  Each box now holds exactly its lines, as the panel's does.

## [0.32.2] - 2026-12-02

### Fixed

- A TV show opened with Details from a Home slide shows its cast and its
  seasons. The helper (0.16.1) handed the dialog the show's folder on disk,
  from which Kodi loads neither; it now hands the library's node for the
  show, as Kodi's own lists do. Found in the Phase 4 pass on Kodi 22 and 21,
  which otherwise found the library views and both info dialogs sound in
  light and dark mode on both.

## [0.32.1] - 2026-12-02

### Changed

- A cut plot fades out as a gradient rather than in two grey steps, which
  read as a lighter last line. The text stays full down to the middle of
  its second-to-last line, then fades evenly to nothing at the foot of the
  last, built from 3 px clip slices, each a copy of the plot at its own
  opacity, so every pixel is still drawn once.

## [0.32.0] - 2026-12-02

### Changed

- Clearlogos in the library's info panel are sized by their shape, so a
  squarer logo no longer looks small beside a wide one. The helper (0.16.0)
  now measures each logo's proportions, in dark mode too, and the panel picks
  one of four box heights: 104 for logos 3.15:1 or wider, 128 down to 2.3:1,
  144 down to 1.85:1 and 160 for anything squarer, about where the heights
  even out the logos' areas. While a new logo waits for its verdict the panel
  keeps the last one's box, so the text below it moves at most once.
- A logo changes with a clean cut when focus moves. The crossfade we had
  kept the old logo on screen until the new one had loaded.
- The panel now sits as far from the bottom of the screen as from the top,
  where it kept the height of its old box, and its content starts level
  with the first row of posters. The progress bar and watched count follow
  the plot with a 48 px gap, twice the gap above the plot, rather than
  standing at the panel's foot; an item without a plot keeps the same gap
  under its meta. The plot shows up to ten lines, and a song up to three
  under its cover, which is what fits a 160 logo and the foot on a 16:9
  screen with 728 px to fill.
- A plot that runs past its lines fades out over its last two, at 65% and
  35%, instead of stopping mid-sentence. Kodi can't mask text, so each faded
  line is a copy of the plot seen through a one-line window that clips it,
  and every line is drawn exactly once: overlaid copies made the lines
  beneath look heavier. The windows assume the default fontset's line,
  which we measured at 33.8 px and which renders as 34 at 1080p, 1200p and
  4K; under Arial, whose lines are shorter, the plot shows plain.

## [0.31.0] - 2026-12-02

### Added

- Music joins our language. Artists and albums open as a grid of square
  covers and songs as a list, each switchable from the rail; the info panel
  shows a song's cover and an album's or artist's description. An artist,
  album or song without art shows a music note, on Home too.
- Music info opens full screen like video info, on Kodi 21 and 22: the cover
  as a square card beside the title, artist, meta tokens and description
  over a soft pool of the room, then Play, a jump between album and artist
  information, and a More menu (rating, description or biography, a song's
  comment, fanart, choosing art, refreshing). An album lists its tracks in a
  column, a song its credits, and an artist their discography as square
  cards that rise into a grid with focus. Play falls back to the album or
  the song itself where Kodi hides its own button, as in an album opened
  from artist info.
- A song's comment shows only behind More, since tags often fill it with
  encoder data rather than words.

### Removed

- Estuary's music info includes and the variables only they used.

## [0.30.1] - 2026-12-02

### Changed

- The library's straight washes, which boxed the screen, give way to three
  soft round glows of the room over the backdrop: a large one behind the
  title and rail, a fainter one behind the clock, and a large one behind the
  info panel that runs into it. They are kept light enough for the fanart to
  breathe, hide in the info dialogs and in Lite mode, and fade out before
  any edge on every screen ratio we offer, so one set serves them all.
  `tools/brand/build_glows.sh` builds them, dithered against banding and
  seeded so a rebuild is byte-identical.
- The soft shadow behind a mixed white-and-colour logo is lighter, at 23%.

## [0.30.0] - 2026-12-02

### Changed

- The library's info panel, in the List and the Grid, drops its box and sits
  on the backdrop over a soft wash of the room that thickens toward the
  screen's edge.

### Added

- Clearlogos get a third verdict from the helper (0.15.0). Light ones are
  inked as before; mixed ones, white beside colour such as A Quiet Place
  Part II, judged mostly by how pale their outline is, get a soft shadow in
  light mode, in the panel and the video info dialog; coloured ones show as
  they are. Home's channel logos keep their ink unchanged. We measured about
  8 ms to judge a logo and about 11 ms to draw its shadow, each once and
  cached; each cache write clears out the shadows it no longer names.

## [0.29.0] - 2026-12-02

### Added

- A season's info shows its show's cast. The helper (0.14.0) looks the show
  up by title and year and hands the skin a ready query, so titles with &,
  + or % work too. It is the show's main cast, without roles.

### Fixed

- Video info keeps a show's seasons in view when focus moves down to the
  cast: as on Home, the last row stops under the one before it, in place of
  the handoff that slid the seasons away.
- Cast photos are cropped to fill their disc instead of being squashed.
- Down from the pills does nothing when there is no row below, instead of
  reaching for a hidden one.

## [0.28.1] - 2026-12-02

### Fixed

- In light mode a clearlogo's ink is decided before the logo shows, from
  verdicts the helper (0.13.1) caches, so a coloured logo no longer flashes
  as a dark stain and moving through the grid no longer shows the last logo
  over the new one. A logo we can't measure in time shows as it is.
- The video info dialog's logo is measured too, whether the dialog opened
  from a library or from Home, and a context menu over the library no longer
  changes the panel's logo.
- Without the helper running, light mode shows clearlogos as they are
  instead of holding them back; after a skin reload the helper picks its
  state back up.

## [0.28.0] - 2026-12-02

### Added

- Video info is rebuilt as a full screen in Home's language, one dialog for
  Kodi 21 and 22. The item's fanart fills the room through the hero's fade
  over the backdrop's glows, with its clearlogo (or its title in Bricolage),
  an episode's number and title, meta tokens (year, runtime, rating,
  certificate, resolution, HDR, Atmos or 5.1/7.1, how much is watched), up
  to four lines of plot and the genres on the left.
- Hero pills under them. With a resume point, "Resume from" and the time
  come first and "Play from beginning" second, both closing the dialog as
  Kodi's Play does; otherwise Play, or Browse for a show, season or set.
  Trailer, Versions and Extras (when the film has them) follow, and More
  opens the rarer actions on a seat panel in the rail menu's style: your
  rating, the director's other titles, the film's set, adding versions or
  extras, the full plot, the fanart, CinemaVision and Extended info where
  installed, choosing art and refreshing. Kodi's own buttons stay hidden and
  our pills click them, Estuary's Kodi 22 pattern, on both versions.
- Media details, our own panel on both versions in place of Kodi 22's
  viewer: the video's codec, resolution, aspect and HDR, the audio's codec
  (Dolby, DTS and their Atmos and DTS:X variants by name), channels and
  language, and the subtitles' language.
- Rows of Home's cards beneath: the cast as round portraits, named with
  their role when focused; a show's seasons as posters from the library
  node Kodi would browse, each opening its season; a set's films as posters.
  A cast row sits whole under the pills; a poster row lifts the header away
  with Home's handoff, leaving the item's name on top, and Down from the
  seasons to the cast brings the header back.
- The helper (0.13.0) publishes the dialog's resume point as a clock, which
  no infolabel gives, for the Resume pill.

## [0.27.2] - 2026-12-02

### Changed

- An item with nothing to tell but its name (a source, a genre, a folder)
  now shows no panel at all, where 0.27.1 set its name large in the panel's
  place: the list says it already. The List still keeps its width.

## [0.27.1] - 2026-12-02

### Changed

- An item with nothing to tell but its name (a source, a genre, a year, a
  plain folder, a library node) no longer gets an info panel with a lone
  title: its name stands alone where the panel would be, larger, in
  Bricolage. Any logo, heading, meta, plot or watched state brings the
  panel back. The List keeps its width.
- In the Grid, unfocused cards' labels sit 14 px closer to their cards
  (posters 338 px from the card's top instead of 352, stills 239 instead
  of 253, add-on icons 230 instead of 244), while the focused card's label
  keeps its old place, clear of the zoom. A zoomed card now sits further
  from the row above's labels than from its own: on a poster row the
  ring's gap to the labels above grows from about 12 px to 26 px, against
  11 px to its own label. Rows keep their 444 px and 345 px pitch. The
  label travels between the two places with the zoom, on focus and
  unfocus alike, with the same 240 ms cubic tween, and doesn't move under
  reduced motion.
- Up and Down wrap at the ends of both views: Up on the Grid's first row
  reaches the last and Down on the last row the first, as the List
  already did.

## [0.27.0] - 2026-12-02

### Added

- The List, the library's second view: one-line rows on the left beside
  the same info panel as the Grid, in the same place, so switching views
  changes only the left side. Rows start on the header's axis and carry
  their meta in right-aligned columns that line up down the list: year,
  runtime, rating and a watched check, a resume point in the accent or a
  show's watched count for films, shows, seasons and episodes; a season's
  episodes lead with their number in Bricolage, and mixed episode lists
  take a taller row with the show over the episode's number and title.
  Songs show the track number, artist and length; albums a small cover,
  artist and year; files, sources, genres and add-ons their icon and
  Kodi's second label. The focused row takes the panel's seat, with the
  accent bar while the list has focus, and the room thickens behind the
  rows so they read over bright fanart. It covers every kind of content in
  Videos and Music, Kodi 22's versions and extras lists included.
- The column ratio we chose: a 1058 px list (x 148 to 1206), a 40 px gap,
  and the 596 px panel at x 1246, as in the Grid. Rows are 72 px, 88 px for
  mixed episodes, and the meta columns take the right 440 px, which leaves
  a film's title 522 px: the list never runs wider than the Grid's four
  posters.
- The rail's View row switches between Grid and List and remembers the
  choice per window and kind of content, in skin strings. Each view shows
  only where it is the choice, so Kodi's own per-folder view memory can't
  bring the other back. Until toggled, films, sets, shows, seasons, a
  single season's episodes, music videos, plugin videos and add-ons open
  in the Grid; mixed episode lists (all seasons, a flattened show,
  recently added, custom nodes) and every other list open in the List. The
  row is hidden where only the List applies, which is all of Music except its
  add-ons until Music's grid lands.
- The Grid shows add-ons as square icon cards on the posters' columns, in
  Videos and Music.

### Changed

- Every card in the Grid is labelled, not only the focused one: the rest
  show their two lines in dim, so the gaps between rows carry the titles.
  Labelled cards swap colour on focus without fading, which had made the
  last focused card's label flash. Home's rows are unchanged.
- Estuary's views leave Videos and Music; MyPics, MyPrograms and the other
  windows keep them until Phase 5. With them go Estuary's side panels,
  scrollbars and media flags in both windows.
- The header names the section as the rail does (Series rather than Kodi's
  TV shows), and drops a crumb that only repeats Kodi's name for it.
- The info panel names a song by its title over its artist, an album over
  its artist, and shows an add-on's description.

### Fixed

- Focus sent to the view from the rail, the filters or the helper's rescue
  of a hidden miniplayer lands on whichever view is active (helper 0.12.2).

## [0.26.0] - 2026-12-02

### Added

- The Grid, the first of the library's two views: Home's cards in a panel,
  with Home's focus zoom, ring and resume bar, and only the focused card
  labelled beneath it. Posters for films, sets, shows and seasons, four to a
  row; landscape stills for episodes, plugin videos and music videos (unless
  the music video posters setting is on), two to a row. Its cards start on
  the header's axis, each row keeps the room the focused card's label needs
  as Home's rows do, and the rows run to the screen's bottom edge at 16:9
  and 16:10 alike. Kodi offers it for those kinds of content in Videos as
  Grid; Estuary's views stay offered until the List lands. Left from the
  first column opens the rail, and Right at a row's end stays put rather
  than wrapping round. Under the Grid, Estuary's media flags at the foot of
  the screen give way to the panel's tokens.
- The info panel beside it, which the List will share: a floating seat with
  the panels' corners, just translucent enough for the bias light to tint
  it, level with the grid's first row. It shows the focused item's
  clearlogo (a show's for its seasons and episodes) or its title in
  Bricolage, an episode's number and title or a season's name, the hero's
  meta tokens (year, runtime, rating, resolution, HDR, surround), a plot of
  up to seven lines (a season without one tells its show's on Kodi 22), and
  at its foot a resume bar, a show's or season's watched count (3/10
  watched) over a bar, a set's count, or a check for something watched.
- In light mode the panel's clearlogo keeps its colours when the helper has
  measured it as coloured, as the hero's does; a white or unmeasured one
  takes the text colour. The helper (0.12.1) measures the focused library
  item's logo once Kodi has cached it.
- The column ratio we chose: four posters a row (1008 px of cards, 1080 px
  with the zoom's margin) beside a 596 px panel. Five posters, the other end
  of the range, would match three landscape cards at Home's size but leave
  the panel about 320 px, too narrow for a plot line; four leave it about
  40 characters a line at body size, and the grid still shows two full rows
  of posters. The panel sits centred in the free space between the focused
  last poster's ring (x=1169) and the screen's edge, at x=1246 to 1842.
  Landscape cards fit two to the grid's width, so an episode grid leaves a
  wider gap before the panel.
- A library's parent folder item draws an arrow up on its card's seat.

## [0.25.0] - 2026-12-02

### Added

- The library frame: Videos and Music trade Estuary's side menu and top bar
  for a slim rail on the left. Collapsed it is a column of glyphs: the Kodi
  mark (Home), Home's sections under the bar's names (Series, TV) with the
  current one in Phosphor's fill weight, and More, which opens the same list
  as Home's More pill; then search, sort, order, filter, the list/grid toggle
  and a three-dot Actions menu, and the miniplayer at its foot while
  something plays. With
  focus it widens into a seat panel with labels and each action's value (the
  sort method, the order, the view), the logotype unfurls beside the mark,
  and the view dims behind it. Left from the first item or column of any
  view, and Kodi's Menu key, open it; Right and Back return to the view, and
  Back in the view still goes up a folder. Estuary's Poster and Shift views
  used to wrap round on Left; they now go to the rail, or to Estuary's side
  menu in the windows that keep it. Reduce motion keeps the fades, and
  Lite swaps at once.
- The three-dot Actions menu rises beside the rail with the rare actions in the
  player menu's style: the watched filter, party mode, unlock, update
  library, the playlist, get more, the node editor, studio icons and add-on
  settings, each where Estuary showed it.
- Over the content, a header in Bricolage: the section, the folder in the
  dim, the item count, the watched filter's state and a filtered mark in the
  accent, and the clock at the right margin.

### Changed

- Estuary's views stay until steps 3 to 5 rebuild them, drawn at the width
  right of the collapsed rail and scaled about the bottom-right corner so
  they keep their layout under the header. The toggle runs Kodi's next view
  for now. MyPics, MyPrograms and the other windows keep Estuary's side menu.
- Home's More list (its rows and entries) is one include, shared by Home's
  bar and the rail.
- The icon fonts gain the sort, order, filter, grid, three-dot and nine-dot
  glyphs.

## [0.24.0] - 2026-12-02

### Added

- The bias backdrop leaves Home: Videos and Music draw it in place of
  Estuary's background, and the helper follows the focused item there and in
  the video and music info dialogs at Home's poll rate, so a movie's fanart
  tints its library row and stays behind its information. Estuary's views
  stay for now. While a video or visualisation plays behind a library, the
  library keeps Estuary's video under a room scrim instead. The miniplayer's
  stranded-focus rescue now hands focus to a library's view too.
- An item without fanart takes its colours from the next art Kodi has
  cached: the poster, landscape art, cover or thumb, then a channel's icon or
  logo, whose transparent pixels no longer count (they used to read as
  whatever colour sat under them). A Live TV row now tints from each
  channel's logo, and albums from their cover.
- Art with no hue at all (only white, grey or black, such as a white channel
  logo) passes to the item's next art, so a grey fanart lets a coloured
  poster tint the room. An item with no art, or none with a hue, lights the
  room with a default glow in the accent, at low strength and in the light
  accent in light mode, where Home and the libraries used to drop to flat
  room or a fixed blue-grey pair. Art with a single hue among greys builds
  both glows from that hue; greys never count. Hueless results are cached
  like any other, so grey art is measured once.

### Changed

- An uncached fanart no longer hides our backdrop behind Estuary's: the
  backdrop shows the fanart at once over the next best pair, which makes
  Kodi cache it, and crossfades to the fanart's own colours once it can read
  them. Estuary's fallback image on Home is gone with it. The helper's
  colour cache starts over, as hueless art used to be stored with the old
  neutral pair. Helper 0.12.0.

## [0.23.0] - 2026-12-01

### Added

- Back to live comes to the music player's OSD too, beside Details while PVR
  radio plays behind live, seeking to the end of the timeshift window as on
  video, and the now-playing card makes room for it. It mirrors the video
  pill line for line; our Kodi 21 setup has no radio station with timeshift,
  so we have not seen it on one yet.

## [0.22.0] - 2026-12-01

### Added

- Back to live, a pill beside Details in the player's OSD, shows while live
  TV plays behind live and seeks it back. Kodi has no seek to live, and
  re-playing the channel does nothing while it plays, so the pill seeks to
  the end of the timeshift window with PlayerControl(SeekPercentage(100)).
  On Kodi 21 with an IPTV Simple channel through inputstream.adaptive, it
  lands on the stream's last segment, as close to live as the stream plays.
  That client keeps reporting the offset it had when playback resumed
  after a pause, so there the "behind live" line and the pill stay up after
  the seek; a client that reports its times clears both. Without a guide
  the pill shows alone, and the item makes room for it as it does for
  Details.

## [0.21.17] - 2026-12-01

### Changed

- The volume bar leaves its band across the top for a capsule that floats
  off the right edge, centred down it: the level above a track that fills
  upward in the accent, and the speaker below. It slides in from the right,
  keeps the seat colour of the mode or, over the player, the dark one, and
  mutes as before, dimming and fading a second after. Kodi's progress
  control only runs across, so the track is one stood up on a quarter turn.
  The tempo band stays along the top.

## [0.21.16] - 2026-12-01

### Fixed

- An endless stream, such as SomaFM's radio, shows an accent dot and Live
  under its song in the music player, as PVR radio does, where it showed a
  clock counting up over an empty progress line. Kodi doesn't report these
  streams as live, so the player now also treats an internet stream with no
  duration as one, and the card's Live line, which only PVR radio showed,
  follows that. We checked on Kodi 21 that a library song still reports a
  duration, and that the miniplayer, which has no progress line, needs
  nothing.

## [0.21.15] - 2026-12-01

### Fixed

- A Home row that was empty, such as recently added albums before any music,
  now shows up as soon as a library update fills it, where it waited for Kodi
  to restart. A row hides while empty, and Kodi never reloads a hidden list,
  so the row could never learn it had items. Each row now has an unseen
  one-item loader list outside the rows, always processed, that decides when
  the row shows, and our helper (0.11.8) waits for the loaders too before it
  moves focus off an empty Home. The library rows also carry
  the helper's library stamp in their paths, as the hero and Continue
  watching already did, because Kodi's own reload on a library update proved
  unreliable on Kodi 21: a row we kept visible emptied on one update and did
  not refill on the next. Recently added movies and episodes now use
  `videodb://` paths with the smart playlist inline, since a stamp can't be
  added to an `.xsp` file's path, and their two playlist files are gone; they
  drop the playlists' rule hiding items added before 2012, which only served
  libraries with bad dates. We
  tested this on Kodi 21 by switching the music row to songs rated 7 and
  rating a song in and out of it twice: the row appeared and went each time.

## [0.21.14] - 2026-12-01

### Fixed

- Mute shows the volume bar, muted, for a second before it fades. The fade
  waited on Player.Muted, and Kodi starts a conditional animation already
  finished when its condition holds as the window opens, so a mute that
  opened the bar opened it invisible; only a mute while the bar was already
  up showed it. A skin timer now counts from the mute, and the bar fades once
  it reaches a second. We found this on Kodi 21.

## [0.21.13] - 2026-12-01

### Fixed

- A yellow "(Hash)" no longer drifts over the subtitle search's results as
  focus moves. The unseen textbox that measures the focused name, added in
  0.21.11, hid its text with a clear colour, and OpenSubtitles wraps "(Hash)"
  in its own colour tag, which overrides it. Both of our measuring textboxes,
  this one and the music player's title probe from 0.21.4, are now faded out
  instead, which hides colour tags too and still lets them measure: we checked
  that the faded probe reports an overflow and the row switches to its
  scrolling line.

## [0.21.12] - 2026-12-01

### Changed

- The subtitle search keeps everything but its results in one column on the
  left: the services, three rows that scroll past that, then the status, the
  manual search button and the local subtitle notice. The results take the room the right column held, and a
  name's column grows from 440 to 744 pixels, so on OpenSubtitles every
  result for the episode we checked fits its two lines, where 14 of 25 ran
  past them at the old width. Down from the last service reaches manual
  search, and Right from either goes to the results.

## [0.21.11] - 2026-12-01

### Fixed

- A subtitle search result whose name runs past its two lines scrolls on one
  line once focused, as the player's titles do, where the textbox cut it with
  no sign of more. Release names rarely break at spaces, so on OpenSubtitles
  most results for an episode overflowed (14 of the 25 we checked). The
  name's textbox now holds two lines exactly, so the unfocused rows no longer
  show a third line cut in half at the row's edge.

## [0.21.10] - 2026-12-01

### Changed

- In light mode the hero's clearlogo keeps its own colours once our helper
  has measured it as coloured, by the rule channel logos follow; white and
  grey logos, and any not measured yet, are still drawn in the text colour
  as before, so a new white logo never vanishes on its first showing.

## [0.21.9] - 2026-12-01

### Fixed

- An empty Home hands focus to the hint's button to add a source, where our
  helper moved it to Movies before the hint even showed: the hero's feed
  proves empty before the rows', so the helper now waits for every row.
  With slides or rows present it still lands on Movies, and should content
  arrive while the hint's button holds focus, focus moves on to Movies.

## [0.21.8] - 2026-12-01

### Fixed

- The subtitle search's active service is named in the player's dark
  accent, where light mode drew it in the light theme's accent on the dark
  panel.

## [0.21.7] - 2026-12-01

### Fixed

- After Kodi starts, the first Up from Home's hero lands on Movies, where
  it landed on the logo. Kodi's grouplist ignores its default control and
  focuses its first child the first time, so the logo now sits beside the
  sections' grouplist inside a plain group, which honours it. Later Ups
  return to the control last used, as before.

## [0.21.6] - 2026-12-01

### Changed

- Home's own pill leaves the top bar: every other pill opens a library
  window, and the bar already lives on Home. Add-ons comes back out of the
  More list into the freed seat, between TV and More. Up from the hero
  lands on Movies, and our helper's fallback for an empty Home moves focus
  there too.
- Phase 3 gains step 10b: Home's own pill leaves the top bar and Add-ons
  comes back out of More. Phase 4 opens with a default glow backdrop shared
  by the library views and Home, and its library lists gain a grid of
  Home's cards with a list/grid toggle by the filter and sort toolbar.

## [0.21.5] - 2026-12-01

### Fixed

- In light mode, a channel logo that is white or grey with no colour of its
  own is drawn in the text colour, so it reads on the white card seat where
  it vanished (Iris, Tv8 and 20 Mediaset on our install). Our helper
  measures each logo once from Kodi's texture cache and remembers the
  verdict. A logo counts as light when more than half of its visible pixels
  fall under 2:1 contrast against white, and as colourless when no more
  than 5% are saturated; La7's yellow stroke measured 53% and keeps its
  colours, as does any logo without a transparent background. We tried a
  dark seat for those cards first, and dropped it as a dark tile breaks the
  row. `tools/dev/check_logos.py` pins the rule on synthetic logos.

## [0.21.4] - 2026-12-01

### Fixed

- A song title too long for the music player's two lines runs on a single
  line that scrolls, where it was cut at the end of the second line with no
  sign of more. Kodi can't end a text box with an ellipsis, and the
  justified two lines we tried first spread the words apart.

## [0.21.3] - 2026-12-01

### Fixed

- Dark mode gets light mode's wash behind Home's top bar, in the room
  colour at 70%, so the idle pills, search and settings stay legible over
  bright fanart, where they faded into it.

## [0.21.2] - 2026-12-01

### Fixed

- Details on the music player opens the song's own information when the
  song belongs to no album, such as a single, where it did nothing.

## [0.21.1] - 2026-12-01

### Fixed

- The All channels card at the end of Home's Live TV and Radio rows shows a
  glyph on its seat, broadcast or radio, as the More card shows its
  chevron. It drew a white icon that vanished on light mode's white seat.

## [0.21.0] - 2026-12-01

### Added

- A miniplayer in the top bar. While something plays and the player is
  hidden, a pill leads the bar's right-hand group, before search: a
  play/pause glyph that follows the player, the cover or channel icon, and
  the title over the artist, show or channel, each line scrolling when too
  long. With no artwork the cover's seat shows a glyph for the kind of
  media: a film, an episode, a song, live TV, radio, or any other video.
  Selecting the pill reopens the player, the fullscreen video or the
  visualisation. In the compact bar it slides into the seat search and
  settings leave. The other windows' headers show the same pill in place
  of Estuary's now-playing line, except music's Now Playing view; they
  reach it by keys once Phase 4 rebuilds them.
- Phase 3 gained the miniplayer as its step 10 in the plan, before the pass
  on both Kodi versions.

### Changed

- Add-ons moved from the top bar into the More list, as its first entry,
  and two pills took shorter names: TV shows is now Series and Live TV is
  TV.

### Fixed

- Our helper moves focus to search when playback stops while the
  miniplayer holds it, where Kodi left focus on the hidden pill.

## [0.20.3] - 2026-12-01

### Fixed

- The watched part of a Continue watching card's progress bar sits on its
  track, where it was drawn a little low. Kodi sizes a progress bar's fill
  from its background texture, and the card's had none; it now has a
  transparent one, as the seek bar does.

## [0.20.2] - 2026-12-01

### Changed

- The busy spinner is our own: Phosphor's circle-notch in bold, turning
  clockwise in the accent, the player's dark one over video and the
  visualisation. It replaces Estuary's pair of counter-turning rings, on
  the busy dialog and on the weather window while it loads, and turns from
  the start instead of after a short delay. The icon font gains the glyph.

## [0.20.1] - 2026-12-01

### Fixed

- Home holds still behind the busy dialog while the player opens. The busy
  dim gave way whenever Kodi reported caching, which it does for a moment
  as playback starts, so Home brightened behind it for a few frames
  (measured at about half to nine tenths of full brightness, from a tenth
  under the dim); it now gives way only over the fullscreen video, where
  the buffering ring takes over. The hero's slides no longer advance under
  a dialog: the busy one, the resume menu or an item's information.

## [0.20.0] - 2026-12-01

### Changed

- The overlays around the player share its dark style. The volume bar is a
  band along the top like the offset slider's: a speaker glyph that shows
  mute and the level, the level's track in the accent, and the percentage.
  It takes the player's dark tokens over video and the visualisation, and
  the mode's own everywhere else. The buffering ring is the accent's arc on
  a dark disc with the cached percentage. The process info overlay (the "o"
  key) is a dark panel along the bottom with its pages as pills. Play speed
  is a band along the top with its value between two arrows, and the
  subtitle search is a dark panel: services on the left, results in the
  middle, the manual search and status on the right.
- The icon font gains Phosphor's low, silent and muted speakers.

## [0.19.0] - 2026-12-01

### Added

- Music has the video player's seek bar, times and OSD over the
  visualisation. The album's cover sits on a square card where a film's
  clearlogo goes, with the song's title under it and a line of artist,
  album and year. The OSD keeps play/pause, stop, previous and next on the
  left; on the right, repeat shows off, all or one in its glyph and shuffle
  its state, both in the accent with a dot under the glyph while on, and a
  three-dot menu holds the visualisation's settings and presets while one
  plays, the playlist, lyrics when a lyrics add-on is installed, and Kodi's
  audio settings under Advanced. Details opens the album's information for
  a library song. The OSD closes after five seconds as on video, except
  while paused or under a dialog. Without a visualisation the screen is
  room with the artist's fanart dimmed, or Artist Slideshow's when it runs.
- Radio over PVR takes the same layout: the channel's logo on the card, its
  name, Live or how far behind live it plays with the programme, live TV's
  track over the timeshift window, and channels, guide, RadioText and
  recording in the menu. We had no radio channels to try it on, so these
  rows are untested, as are the visualisation's rows and lyrics.

### Changed

- The now-playing card lives in the visualisation window rather than the
  seek bar's dialog: that dialog draws over the window, so the card, the
  pause dim and the bottom gradient sit in the window under the track, and
  the dialog draws only the clock, the track and the times there. Kodi
  shows its info for a few seconds when the visualisation opens, so the
  card greets each fullscreen visit, and Info toggles it.
- Kodi gives the playing song's id but not its album's, so the music OSD's
  Details asks our helper, which looks the album up from the song.
- Estuary's music OSD extras go: rewind and forward (the arrows step along
  the bar), the rating button, the help text over the buttons, and the old
  settings dialog's fanart toggles and lyrics add-on picker. Estuary's bar
  now shows only for games.
- Phosphor's repeat, repeat-once and shuffle glyphs join the icon subset,
  which holds 26 glyphs.

## [0.18.2] - 2026-12-01

### Fixed

- The card Kodi adds at the end of Home's recently added albums, its "More..."
  item, showed an empty seat: it carries only the white folder icon, drawn
  as album art across the card, which vanished on the light theme's seat.
  We recognise it by the node type Kodi marks it with rather than by its
  label, so it holds in any language, and draw a chevron on the seat in the
  dim token, in both themes. Any card row Kodi caps the same way gets the
  same card. Selecting it already opened the full list of recently added
  albums.

## [0.18.1] - 2026-12-01

### Fixed

- Live TV's times over the seek bar's ends follow the skin's clock setting,
  as the clock does. Kodi formats PVR times only in the region's 12 or 24
  hours, whatever format a skin asks for, so in a 12-hour region a 24-hour
  clock sat over "11:55 AM" and "1:30 PM". Our helper now reads Kodi's two
  labels while live TV plays and writes them again in the clock's format,
  which keeps them on the track's own ends; without the helper the skin
  falls back to Kodi's labels.

## [0.18.0] - 2026-12-01

### Added

- Live TV has the video player's seek bar. The channel's logo stands where
  a film's clearlogo does, or its name when it has none, over a line that
  says Live with an accent dot at the live edge, or how far behind live it
  plays, then the channel's number and name and the programme. Paused, the
  programme's plot shows under it, as a film's does. The track spans Kodi's
  timeshift window, the programme's span or, on a channel with no guide,
  the buffer's, with the buffered part a shade lighter, the accent fill to
  the play position and the clock times at its ends. Left and right on the
  bar step through the window with the same pending span, dot and offset
  as video, placed on Kodi's timeshift seek bar, and the slider seeks with
  `pvr.seek`, where Estuary's sliders sat over the bar. On live TV,
  previous and next step down and up the channels; an add-on's live stream
  shows them only in a playlist. The times at the bar's ends are in the
  region's format: Kodi gives PVR times in the region's 12 or 24 hours
  whatever format a skin asks for, so (HH:mm) in a 12-hour region reads
  1:00 for 13:00. We couldn't watch the
  buffer or a seek on our install: its channels are add-on streams that
  IPTV Simple hands to Kodi with its own timeshift off. Kodi still pauses
  them on its cache and reports how far behind live they play, but every
  seek, from the arrows or JSON-RPC, leaves the position where it was, and
  the buffer's start and end come out about three hours past the window's
  end, so the lighter span draws nothing. `Player.Progress` and
  `Player.SeekBar` read the same stream clock, which is why live TV's bar
  reads only the PVR values.
- Details on live TV opens the playing programme's information. Kodi has no
  builtin for it, and Info in the OSD only toggles the player's info, so
  the pill opens Kodi's channel guide hidden, which selects the playing
  programme, and a skin timer asks it for the info once the programme on air
  is selected: asking from the guide's onload opened the previous day's
  programme, before the guide had moved to the current one. The guide
  closes with the info, and focus comes back to Details; if the programme
  isn't selected within two seconds the guide simply shows.
- A live stream from an add-on, which Home's Live TV row can play, shows its
  title and Live, with no track or times: it has no window to seek in.

## [0.17.1] - 2026-12-01

### Fixed

- Right on the video OSD's seek bar steps forward while paused, as left
  steps back. It advanced a single frame, a rule we had kept from Estuary.

## [0.17.0] - 2026-12-01

### Added

- The video OSD's audio and subtitles button opens its own menu, the same on
  Kodi 21 and 22: two columns on the player's dark seat, over the button and
  ending where the three-dot menu does. Audio on the left holds its offset
  and the audio tracks; subtitles on the right hold on/off, offset, download
  and browse, then the subtitle tracks. The actions come first, so a long
  list never pushes them out of reach; past four tracks a list scrolls, with
  a thin bar to say so. Each column grows upward from its foot by the rows
  that apply: no subtitle streams hides on/off and offset, live TV hides
  download and browse. Focus starts on subtitles on/off, left and right
  cross between columns, and Down from the bottom closes the menu, as the
  three-dot menu does. We found a list that is a grouplist's own child
  loses its up and down to the grouplist and wraps, so each list sits in a
  group.
- Each track reads as its language's full name, with what tells it apart
  under it: codec and channels for audio, forced and SDH for subtitles, and
  whatever the track's name adds beyond that, so "Sub Ita Forced" shows as
  Italian, Forced, and a file picked from disk as External. The playing
  track carries a check, dimmed while subtitles are off. Our helper reads
  the tracks over JSON-RPC and sets the one picked; it stamps a property the
  lists' paths carry, so they load again and the check moves, while each
  track's own path keeps focus on the row picked. Picking a subtitle turns
  subtitles on.
- On/off is Kodi's toggle, which keeps the chosen track. Download opens
  Kodi's subtitle search, and browse opens Kodi's file browser on subtitle
  files, starting in the video's folder when it sits on a disk or a share
  (a plugin, stream or stack, or a path carrying a login, starts at the
  sources); the file picked becomes the subtitle. The OSD's buttons step aside under both, as under the other
  dialogs opened from it.
- Kodi's offset slider is a dark band along the top of the screen, with the
  heading and value over the seek bar's track and disc, so the picture stays
  clear for judging sync. The menu steps aside while it is up and comes
  back with the new value. Kodi's player takes the offset and toggle
  actions once the menu lets them pass; sent to the fullscreen video
  window, as the three-dot menu's view mode is, they are lost.

### Changed

- We dropped a preview frame over the seek target. Kodi's own frame
  extraction takes no time, only a chapter or a point a third of the way
  in, and keeps every frame in its texture cache until a slow sweep;
  frames at any point would need ffmpeg or a media server, which Android
  and most boxes lack.

## [0.16.1] - 2026-12-01

### Fixed

- The focused cursor on the video seek bar sits on the track's centre line,
  where it sat 6 px low. Kodi draws a slider's nib from the slider's top at
  the nib texture's height, so the 32 px focused disc on a 20 px slider hung
  below it; the slider, its bar and its nib now share one disc size, with the
  top set from it. Measured on Kodi 22, the nib's centre and the track's
  agree to the pixel.

## [0.16.0] - 2026-12-01

### Added

- The video OSD has its own buttons: play/pause, stop, previous and next on
  the left, and on the right audio and subtitles, bookmarks and a three-dot
  menu, round glass discs with Phosphor glyphs that fill and zoom on the
  accent when focused. Rewind and forward are gone, as the arrows step
  along the bar. Each side slides 24 px up and fades in on its own, and
  only fades under reduce motion; the window no longer animates as a
  whole. Audio and subtitles opens Kodi's subtitle settings until its own
  menu arrives. The icon fonts gain Phosphor's vertical three dots. We found a
  grouplist gives no navigation to a button inside a group, which each
  disc needs for its glyphs, so each button names its neighbours and Kodi
  passes over a hidden one, as in the menu below.
- Details, the hero's pill on Home, sits under the title of a library film
  or episode, one step up from the bar. The title rises to make room for it
  while the OSD is up, and both rise with the times on a pending seek. We
  found Estuary's Info button only toggles the player's info overlay, and
  Kodi opens its info dialog only for a list's item, so Details goes
  through our helper, as Home's does; the bar and buttons step aside while
  the dialog is up. VideoPlayer.DBTYPE stays empty on Kodi 22, so the
  playing content tells a film from an episode.
- The three-dot menu opens over its button, one column on the dark seat in
  the style of Home's More list, and shows only what applies: record,
  channels, guide and teletext during live TV, the disc menu on DVD and
  Blu-ray, then view mode, play speed, the video stream when there is a
  choice, 3D mode on 3D files, the playlist, and Advanced with Kodi's full
  audio, subtitle and video settings. Kodi 21 has no count of video
  streams, so that row shows on Kodi 22 only. Focus starts at the bottom,
  next to the button, and Down from there closes it. The OSD stays up
  under it, as the menu is a modal dialog. View mode cycles in place: a
  modal menu swallows the action, so we send it to fullscreen video, where
  the first press names the mode and the next ones change it.

## [0.15.0] - 2026-12-01

### Added

- Pausing a video now dims it a quarter and shows the plot under the title
  and the episode or film line, three lines at most in the dim colour,
  fading in. The item moves up at once to make room for it, and stays where
  it was when there is no plot. The prototype placed a second, higher set of item
  controls for the pause; we found the item's bottom-aligned grouplist
  already grows upward, so the plot joins it instead.

### Changed

- The video OSD closes by itself after five seconds without input while
  playing, with no setting to turn it on: Estuary's timer waited for a skin
  setting our settings page no longer offers. A pause holds the count, so
  the OSD stays until play resumes, and so does a dialog opened over it:
  the timer runs only while the OSD is the topmost modal dialog. We
  measured this with bookmarks; the subtitle and settings dialogs are modal
  too and should hold it the same way. On Kodi 22 we found
  Window.IsDialogTopmost never holds for the OSD, while
  Window.IsModalDialogTopmost does.

## [0.14.0] - 2026-12-01

### Added

- A step seek on the video bar now shows where it will land while Kodi
  gathers the presses: the accent runs fainter from the playing position to
  the target, a small dot marks the target, and the offset reads above it.
  Seeking back, the fill stops at the target and the fainter span runs on to
  the position. The times and the title rise to make room for the offset;
  reduce motion cuts them to each place and fades them in there, and Lite
  only cuts. Kodi can't place a label at a percentage, so a script in
  `tools/brand/` generates a slide per percent for the offset, clamped so it
  stays inside the safe margins near either end. We found that
  Player.Seeking holds through the seek delay, and that Player.SeekOffset
  keeps the last absolute seek rather than the pending step, so the offset
  reads Player.SeekStepSize, which Kodi sets only while the step is pending
  and already clamps at the start and end of the video. It reads as Kodi
  formats it, with a two-digit minute.

## [0.13.0] - 2026-12-01

### Added

- Video playback has a new seek bar, rebuilt from the prototype's player.
  A thin rounded track runs between the safe margins with the accent fill,
  the cache a shade lighter, and chapter starts cut into it; a small nub
  marks the playing position and grows into an accent dot when the bar has
  focus in the OSD. The elapsed and remaining times sit over the track's
  ends. With the OSD up, on pause or on show info, the clearlogo (or the
  title in Bricolage when there is none) stands above an episode's number
  and title or a film's year and stream tokens, worded as Home's hero, and
  the clock shows where Home's does, over gradients at the bottom and the
  top. The bar slides up and fades in with the OSD and leaves the same way,
  and the logo and its line do the same as pause or show info bring them;
  reduce motion keeps the fades and Lite shows them at once. The track
  marks chapters only, as the prototype does: Estuary's marks for cuts,
  scene markers and the edit list are gone from video. The bar keeps
  the dark tokens in light mode. Step seeking, the paused plot and the OSD's
  buttons follow in the next steps of Phase 3, so the buttons are still
  Estuary's for now.

### Removed

- Estuary's top bar during playback (its seek label, time, chapter count,
  second progress bar and clock). The prototype has no top bar, and the new
  seek bar carries what it showed for video. Music and Live TV lose the top
  bar and its clock too, and keep Estuary's bottom bar with its seek label
  until their own steps restyle them.

## [0.12.4] - 2026-11-30

### Fixed

- In light mode the player took the accent's light-mode shade, darkened to
  hold contrast on a pale room, so its focus and progress sat dim over
  video. The dark values are now tokens of their own (`NextRoomDark`,
  `NextScreenDark`, `NextDimDark`, `NextLineDark`, `NextAccentDark`), the
  mode tokens fall back to them, and the player windows and the OSD button
  they share read the dark accent whatever the mode. The other dark tokens
  are in place for the player's rebuild. This is Phase 3's first step.

### Changed

- The plan gains a side spike for mouse support. On Home, moving the mouse
  scrolls the rows by pointer position, and Estuary's library lists show a
  related fault, so we park it rather than patch Home alone.
- Phase 3 (player) splits into ten steps, from dark tokens for the player
  to a pass on both Kodi versions, with a map of the prototype's player
  against Kodi's windows. The flashes we saw on play, resume and stop come
  from Kodi switching the refresh rate and toggling Windows HDR: stock
  Estuary flashes the same way, so they are not the skin's.

## [0.12.3] - 2026-11-30

### Fixed

- The compact top bar named Live TV while the Radio row had focus. Both rows
  stored the `livetv` section, since Kodi's radio comes from PVR. That went
  unseen while focusing Radio scrolled Live TV's row away, and stood out
  once 0.12.1 kept Live TV's row in view above Radio. Radio now stores its
  own section, and the bar names it Radio.

## [0.12.2] - 2026-11-30

### Fixed

- On Kodi 21, light mode's wash behind Home's top bar faded out over the
  right-hand sixteenth of the screen. The wash stretches `osd_fade.png`
  across the width, and that texture was a strip only eight pixels wide.
  Kodi 21 samples half a texel past its right edge into transparency, and
  stretched across the screen that half texel became a visible falloff.
  Kodi 22 clamps at the edge and drew it fine. The gradient script now
  builds the strip wide enough that the falloff is a few screen pixels.

## [0.12.1] - 2026-11-30

### Changed

- Focusing Home's last row no longer scrolls it up under the bar with an
  empty screen below. The row before it stays in place and in view, and the
  last row rests under it, low on the screen. Any row can be hidden when
  empty, so the rule follows visibility: a row scrolls away only when at
  least two visible rows follow it. New expressions count the visible rows
  after each one, and both the rows' slides and their fades read them.

## [0.12.0] - 2026-11-30

### Added

- Home's Live TV and Radio rows end with an All channels or All stations
  card that opens Kodi's own TV or radio channels window, with its guide and
  groups. The card shows only when PVR has channels of that kind, since an
  add-on's channels never reach those windows. The helper (0.9.0) adds it as
  the row's last item and keeps its channels to one fewer, so the card always
  fits the row's limit.

### Fixed

- Opening a window from a feed item could be refused. Kodi runs a clicked
  item that isn't a folder as media behind a busy dialog, and won't open a
  window over a modal one. We found it on the new card, whose first click
  only logged the refusal. The helper now ends Kodi's wait first, lets the
  dialog close, then opens the window. An album from the feeds now opens its
  view the same way. It takes the same path, so it would have met the same
  refusal; our test library has no albums, so that part is untested.

## [0.11.2] - 2026-11-30

### Changed

- Home's Live TV row has landscape cards, the TV shows row's shape, where it
  had squares. Each channel's logo sits whole in a centred box about 60% of
  the card, so a wide logo and a round one read at a similar weight on the
  seat. Radio keeps its square cards, whose station art fills them.
- The helper (0.8.1) marks a live TV add-on item as a logo when its art has
  no landscape or fanart, since a lone thumb from such an add-on is almost
  always a square logo that a 16:9 card would otherwise stretch.

## [0.11.1] - 2026-11-30

### Fixed

- Poster and landscape cards drew their art twice from 0.11.0: once at card
  size and once smaller, centred in the card's inset. The logo variant's
  visibility joined the card's art test with `+`, and that test is a list of
  alternatives joined with `|`. Kodi binds `+` tighter, so only the last
  alternative was ANDed with the logo flag and any earlier one showed the
  logo copy too. Both parameters are now bracketed before they are combined.

## [0.11.0] - 2026-11-30

### Added

- Home has a Live TV row, above Radio, and both rows draw on add-ons as well
  as PVR. Kodi's channel windows read PVR alone, so a video add-on of live
  streams or a music add-on of stations never reached them. Two new rows on
  our skin settings page, Live TV sources and Radio sources, each open a
  multi-select of the installed video or music add-ons; PVR always counts.
  We chose picking over having the helper guess which add-ons are live. Each
  picked add-on adds the playable items at its root, after PVR's channels,
  and when several sources share a row's fifteen places they take turns, so
  each one shows. A PVR channel's logo shows whole, inset on the card's seat,
  where art would be cropped to the square; an add-on's art fills the card as
  album art does, with the add-on's name under the title. Select plays the
  channel or station. A row with nothing to show stays
  hidden, and the empty-Home hint counts both rows.
- The helper (0.8.0) serves the rows from a new channel feed. Listing another
  add-on runs it, which takes time and can wait on a dialog of its own, so
  the feed never does it: the helper's service lists one picked add-on at a
  time on a thread of its own, never while something plays or a dialog is
  open, keeps the first fifteen playable items for an hour in its add-on
  data, and reloads the rows when a listing or the picks change, or when PVR
  starts. The feed reads that file and asks PVR, which runs no add-on, so
  Home never waits on a source. A source that hangs holds only that thread,
  and nothing else is listed until it returns. On our test install SomaFM's
  root listed its 51 stations in under a second. World Live TV's root holds
  only folders and actions such as its settings and log upload, so it adds
  nothing yet: reaching its channels needs a path inside the add-on, which
  we left for later.

### Changed

- The Radio row no longer needs a PVR add-on, and a PVR channel now plays
  through the helper, as PVR hands out no path for one.
- The 107 labels step 1 left in a named `white` now say what they are. Every
  window outside Home and the skin settings keeps Estuary's dark panels in
  light mode, so their text rightly stays light; it now uses `panel_text`, a
  named colour of the same value, because Kodi resolves only named colours
  inside `$INFO` prefixes. When Phases 3 to 5 restyle those windows, that name
  finds every label to move. Six labels outside a prefix take their control's
  own colour instead. Nothing changes on screen.

### Removed

- Estuary's Home widget includes, which nothing used after Home's rebuild:
  the poster, episode, square, category and PVR widget lists, their grouplist,
  scrollbar and busy spinner, and the film and TV submenu items.

## [0.10.0] - 2026-11-30

### Changed

- Continue watching on Home mixes the films and episodes we left part-way,
  most recently played first, where it used to list films only. A new helper
  feed asks both libraries in parallel and merges them by last played, so one
  library failing still leaves the other's items. Episodes show their own
  still or the show's art, read as the show's title over "S2 E4  Title", and
  keep their progress bar and resume point. The row reloads with the others
  when the library changes.

## [0.9.0] - 2026-11-30

### Added

- The hero-to-rows handoff of PLAN §4.5. Down from the hero slides the hero
  and its fanart up by the prototype's 420 px and fades them, while the rows
  rise so the first row's title sits under the bar and the bar compacts, all
  over 450 ms, cubic in-out. Up from the first row or Back from any row runs
  it in reverse. Reduce motion keeps a 200 ms fade and the rows jump, as the
  bar already did; Lite mode swaps at once.
- While the hero holds the screen, the colour backdrop now sits under it in
  the slide's colours: the helper (0.6.0) reads the hero's slide when no row
  has focus, so its glows show through `hero_fade.png` and change with each
  slide. The backdrop's own fanart stays out of the way until a row takes
  focus, then fades in over 450 ms, linear, and follows the focused card.

### Changed

- Light mode has its own backdrop, as the prototype draws it: a `room` base
  in place of Estuary's black, the glows at 55% and the fanart at 15%, where
  dark mode keeps them at full strength and 30%. Before, rows in light mode
  drew dark labels on a black backdrop.
- Light mode lays a wash of `room` over the top of Home, solid behind the bar
  and gone by the hero's text, so the bar's dim labels hold over bright
  fanart the way the hero's text does over its fade. The prototype has no
  such wash: we added it after testing light mode on Kodi, where More, search
  and settings vanished into bright fanart. It is the player's bottom
  gradient, `osd_fade.png`, drawn upside down.
- The hero's fade when a row takes focus was 300 ms linear and is now the
  handoff's 450 ms, cubic in-out.

## [0.8.0] - 2026-11-30

### Added

- Home with nothing to show, no hero slides and every row empty, now says so:
  "Your library is empty" over Estuary's line about adding video sources, and
  Estuary's "Enter files section" button, which opens the video sources where
  a new one is added. It sits centred under the bar, takes Down from the bar
  and gives Up back to it. It shows only once the hero's feed has finished
  loading and no row is still loading, and fades in after half a second, so
  it doesn't flash while Home fills. It reads only the containers on Home, so
  it works with the helper disabled too. A PVR add-on with radio channels is
  enough for Home to have something to show, so the hint stays away.

## [0.7.1] - 2026-11-30

### Fixed

- Details on a TV show slide of the hero now opens that show. The helper
  handed Kodi a show item that wasn't marked as a folder, and Kodi's info
  lookup reads a non-folder item in a TV source as an episode: it looked the
  show's id up as an episode id and opened whichever show owned that episode,
  so The Handmaid's Tale's slide opened Breaking Bad, the owner of the
  episode sharing its number. The show item is now a folder, as in Kodi's own
  lists, and the dialog loads the show by its id. Episode Details already
  opened the right episode on Kodi 22, and Kodi's album dialog already keys on
  the album id we pass.

## [0.7.0] - 2026-11-30

### Added

- Home opens on the prototype's hero: up to five slides from the helper's new
  hero feed, `plugin://script.next.helper/?info=hero`, which is the mixed
  recent feed cut to the items that have fanart, or to the first five when
  none has any. Each slide's fanart fills the screen through `hero_fade.png`,
  crossfades over 900 ms to the next, and pushes in from 100 to 106 and back
  over 14 s each way. Over it, at the safe margin, sit the clearlogo (tinted
  with `screen` in light mode, so a white logo reads as dark lettering) or,
  without one, the title in Bricolage on at most two lines; the meta tokens
  (year, runtime, rating, resolution, HDR and audio channels, which the
  helper reads from the stream details); two lines of plot; Play, or "Resume
  from" with the time where there is a resume point; Details; and the
  slideshow dots.
- The slides turn every 9 s while the rows don't have focus, and the current
  dot is a longer track that fills with the accent over that time. On each
  change the clearlogo slides 40 px in from the left and fades in, and the
  text fades with it, 450 ms after 150 ms. Reduce motion drops the push-in and
  the slide and keeps the fades; Lite mode drops the push-in and swaps the
  fanart at once.
- Details opens Kodi's own info dialog for the slide, through a new helper
  action, since Kodi opens that dialog only for a focused list item and the
  hero's list never takes focus. Play plays a film or episode from its resume
  point; for a run of new episodes of one show, it plays only the earliest
  unwatched episode of the run; and it plays an album as a whole.

### Changed

- The rows now rest under the hero, the first row's title at y=760, and rise
  to sit under the compact bar when a row takes focus, while the hero fades
  out. Down from the hero reaches the first row, Up from the first row and
  Back from any row return to the hero, and Up from the hero reaches the bar,
  on Home the first time. With no slides the hero stays hidden and Home rests
  on the rows as before. The handoff's own motion comes with the next step.
- The helper (0.5.0) counts the hero's buttons as Home, as it does the bar,
  so the backdrop clears when focus moves up from the rows. Home opens on the
  hero before its feed has loaded, and Kodi keeps focus on the hidden buttons
  when the feed comes back empty, so the helper moves it to the bar's Home
  pill after a second with no slides and no load under way.

## [0.6.0] - 2026-11-30

### Added

- Home is a window of our own, built around the prototype's top bar in place
  of Estuary's side menu. From the left: the Kodi logo, its icon in the
  accent and its type in `screen`, which takes focus and opens Kodi's
  shutdown menu, so it is the power menu; Home, Movies, TV shows, Music, Live
  TV and Add-ons, opening what Estuary's menu opened; a More pill; and,
  pushed right, search, a gear for Kodi's Settings and the clock. Pills have
  no fill at rest and the accent with `room` text when focused, and the
  current section's label is `screen` where the rest are dim.
- More opens a short list under itself, hung from the pill's right edge
  whatever the labels' widths: Music videos, Radio, Games (while games are
  enabled), Pictures, Videos, Favourites and Weather, each opening what
  Estuary's menu did. It sits on a `seat` panel of radius 28, with a `line`
  highlight and the accent bar, and Up, Back or a choice closes it.
- With a row focused the bar compacts: the logotype, the sections and the
  icons fade out, and the focused row's section fades in beside the mark,
  while the clock stays. The fade is the prototype's 450 ms, cubic in-out;
  we shortened it to 200 ms under Reduce motion, and Lite mode swaps at once.
- Below the bar, until the hero arrives, the prototype's rows stack on
  Estuary's widget paths: Continue watching (in-progress films), Recently
  added movies and episodes, TV shows by date added, Recently added albums,
  and Radio when a PVR add-on is present. Each is a list of the 0.5.0 cards,
  and the stack slides so the focused row's title sits under the bar at
  y=176, rows above it fading; rows without items close up and navigation
  passes over them. Up from the first row returns to the bar.
- A card's `has_focus` parameter: a list draws its selected card in the
  focused layout even while another control has focus, so the ring and label
  now wait for the list's own focus.

### Changed

- Home's fanart variable no longer reads Estuary's side menu or its power,
  settings, favourites and search buttons, which are gone.
- Movies and TV shows open their titles whenever the library has some: the
  categories-widget setting that switched them to the category view had no
  way left to be set.
- The context menu no longer drops 175 px on Home, an offset that cleared
  Estuary's side menu.
- The helper (0.4.1) counts Home's top bar as Home, in place of Estuary's
  side menu, so the backdrop clears when focus moves up from the rows.

### Removed

- Estuary's Home layout: the side menu and its per-section widget panels, the
  bottom bar with the RSS ticker and media flags, and the empty-library
  prompts. The widget includes stay, unused by Home for now.
- The Disc entry, which played or ripped an inserted disc. Kodi's own
  handling of a disc on insertion remains.
- The `HomeMenuNo*` toggles that hid sections from the menu. Our skin
  settings page has no way to set them, and the bar shows every section.

## [0.5.0] - 2026-11-30

### Added

- Cards in the prototype's three shapes, as includes for the Home rows to
  come: posters at 216×324, landscape at 400×225 and square at 250×250. The
  art is drawn through its shape's mask from `build_masks.sh`, with a seat
  fill under it and the title on the seat when there is no art. A resume bar
  sits inside the card, 24 px in from its sides and bottom, as a track and a
  progress control of their own, since a progress control can't take the
  mask. The focused card zooms to 1.08 over 240 ms, cubic out, with its 4 px
  ring in the accent, and its title and subtitle fade in beneath it over the
  zoom's time and curve, so the ring doesn't land before the card has grown. No other card is labelled.
  The subtitle follows the prototype: an episode's number and title under
  its show, music's artist, otherwise the year. So does the art: a poster
  card falls back to the thumb (an episode takes its season's or show's
  poster), and an episode's landscape card to its show's landscape, then its
  fanart.
- Until Home's own layout lands, Estuary's poster, episode and square widget
  rows draw these cards, and the skin settings preview is one too.
- The motion of PLAN §4.5 as includes: the card zoom, a 300 ms cubic-out
  scroll for the rows and between them, and a window open and close of a
  fade plus a zoom from 98 over 200 ms. Estuary's shared window animations
  (the side panels, dialogs, top and bottom bars and the keyboard) now point
  at it, as does the skin settings page, so every window that used them
  opens the same way, zooming about the screen's centre.

### Changed

- PLAN §4.5 now describes the bias colour change as the prototype draws it:
  the two slots, glows and fanart together, crossfade over 400 ms, so the
  fanart never dips. The skin already did this; Lite mode now swaps the
  slots at once.
- Reduce motion now drops the card zoom, the preview card's zoom and the
  windows' zoom at once, and the rows' scroll the next time a window opens,
  keeping the fades. Kodi runs only the first animation of a type whose
  condition holds, so each reduced variant follows its full one.
- Lite mode now drops the backdrop's glows and its crossfade, and the seat
  under a card's loaded art.
- Scrolling Home's poster row, eight alternating runs of 48 moves had median
  `System.FPS` values of 224, 205, 184, 194, 175, 204, 181 and 168 before and
  217, 157, 224, 223, 205, 218, 225 and 221 after: the cards cost nothing we
  can measure against the spread between runs.

### Removed

- The 250×375 rounded poster spike, its masks and the status strip mask.
  The cards carry no Estuary status icons or rating circle, as in the
  prototype.

## [0.4.1] - 2026-11-30

### Fixed

- The Arial fontset now defines every `next_display`, `next_display_xb`,
  `next_body`, `next_body_medium` and `next_body_bold` size the Default fontset
  does, mapped to Kodi's bundled Arial (bold for display and bold body), so
  choosing it no longer leaves our labels without a font.
  `tools/dev/check_fonts.py` checks that every fontset defines the same names
  and that every font the skin's XML uses is defined. Its first run found one
  more gap, inherited from Estuary: the select dialog's "Saved with" label asked
  for a `font16` that no fontset has, and now uses `font10`.

## [0.4.0] - 2026-11-30

### Added

- A Location row under Mode sets where Auto sees the sun rise and set, by city
  name. Its value is the place in use, and Select offers "Same as weather", when
  the weather add-on is one whose coordinates we can read, "None (06:00 to
  18:00)" for the default times, and "Search for a city…", with the current
  choice preselected. A hidden `location_choice` setting records it: `auto` (our
  city, else the weather add-on, else the default times), `city` or `none`. A
  pick sets `city`; "Same as weather" and None set theirs and clear the city.
- The search, in the helper's new `location` action, is Kodi's keyboard, then
  Open-Meteo's geocoding API in Kodi's language, with the matches listed as
  name, region and country, and the district too where two would read the same.
  The pick stores the city's bare name and its coordinates in the helper's
  settings, and the sun panel, shown for this row too, names it within a second.
  No match reopens the keyboard with that as its heading, a network or HTTP
  failure is a notification, and cancel changes nothing. The request carries a
  generic User-Agent and only the name typed.
- With None chosen, or with no location at all, Auto keeps to default times,
  06:00 to 18:00 local, so it still switches and the sun bar still shows. The
  Location row then reads None, and the panel says these are default times and
  to choose a Location.
- `tools/dev/check_location.py` checks on the host, through a stubbed `urlopen`,
  how a geocoding reply is parsed and labelled, which location wins for each
  `location_choice`, and the order a choice is stored in. `check_sun_panel.py`
  adds the default times either side of 06:00 and 18:00.

### Changed

- Unless None is chosen, our picked city comes first, then the weather add-on,
  then the default times. The helper's Location source setting and its
  coordinates are gone, so its own settings screen has nothing to show, and the
  panel no longer says "your coordinates". Coordinates typed into an older
  version, which have no name, are ignored, and "Same as weather" or None clears
  them.
- The lower right of the skin settings follows the focused row: the sun panel
  for Mode and Location, the swatches and variant chips for Accent and its
  swatches, and nothing for Reduce motion, Lite mode and Clock. The preview card
  and its pills stay for every row.

## [0.3.0] - 2026-11-30

### Added

- Settings → Skin settings opens our own page, built from the prototype's
  `settings.html`: a settings list for Mode, Accent, Reduce motion, Lite mode
  and Clock under one highlight that slides between rows, the focused row's
  help below it, and on the right a preview card with Play and Details pills
  in the accent, over a backdrop of accent glows. We dropped Estuary's old
  skin options; Home's toggles go with Estuary's Home later in Phase 2.
- Mode steps Dark, Light and Auto with Left, Right or Select and recolours
  the page as it goes. Reduce motion and Lite mode are toggles
  (`Next.ReduceMotion`, `Next.Lite`). Reduce motion also sets Estuary's own
  `no_slide_animations`, so the windows we haven't replaced yet follow it.
  Clock picks 24-hour or 12-hour (`Next.Clock12`).
- The accent swatches: the thirteen presets and Custom, in two rows. Focus
  previews a swatch on the card, the pills and both modes' variant chips;
  only Select stores it, and Back returns to the Accent row. The presets'
  variants are fixed, so `tools/brand/build_swatches.py` writes them from the
  helper's `accent.py`, with the swatches and the variables that follow the
  focused one, into `Includes_NextSwatches.xml`; its `--check` fails when
  that file is stale. `accent.py` now carries the presets' names too, and the
  prototype's accent test checks them against `accent.js`.
- Custom opens Kodi's keyboard through a new helper action, `accent_input`,
  prefilled with the stored hex. A bad entry reopens it with the reason as
  its heading, and cancel, an empty entry or a bare `#` change nothing. The
  helper also stores the custom hex's own variants (`Next.AccentCustomDark`
  and `Light`), so the custom swatch shows exactly what it would pick.
- With the Mode row focused, a sun panel shows the span the clock is in,
  sunrise to sunset or the night around it, as a bar with both ends' times,
  what Auto does next, and whose times they are. The helper's service works
  it out and publishes it as `Window(Home)` properties each minute, and at
  once after a change of mode. It looks at the clock format, the light and a
  skin reload at most once a second. The sentences come from the skin's
  strings, so they stay translatable. Without a location the panel says so
  and shows no bar. `tools/dev/check_sun_panel.py` checks the span on the
  host: past midnight, a southern summer, a sunset after UTC midnight, polar
  day and night, and either side of 180°.
- The sun bar is a real progress control. We found that on Kodi 22 RC2 a
  progress control reads only integer infolabels: on
  `Window(Home).Property(Next.Sun.Progress)` it stayed empty, while the same
  control on `ListItem.PercentPlayed` filled. So the helper's plugin entry
  serves `?info=percent&value=N`, one item that far played, to a hidden list
  whose path carries the property, and the bar reads that item's
  `PercentPlayed`. The list reloads only when the value moves.
- The page's clock follows Clock. We found that `System.Time` keeps to the
  region's 12 or 24 hours whatever format it is given: `System.Time(HH:mm)`
  and `System.Time(hh:mm)` both read `3:33` at 15:33 on a 12-hour region. The
  helper publishes the clock as `Window(Home).Property(Next.Clock)` in the
  format Clock picks, and `$VAR[NextClock]` falls back to `System.Time` until
  it has.

## [0.2.1] - 2026-11-30

### Fixed

- A colour change now reaches a window that is already open, inside
  containers too. On Kodi 22 a texture's own `colordiffuse` attribute inside an
  itemlayout or focusedlayout is read again only when its item is invalidated,
  so each list item kept the accent it had when it was first drawn focused. We
  moved all 69 of those `$VAR[Next*]` colours, in 32 files, to the image
  control's `<colordiffuse>`, which Kodi reads every frame. Home's menu, its
  Categories tiles and the poster ring now take a new accent in place, with no
  reload. Scrolling Home's poster row, four alternating runs of 48 samples had
  median `System.FPS` values of 128 and 165 before and 179 and 139 after: the
  spread between runs is larger than any cost. One case is still stale:
  `[COLOR $VAR[..]]` in a list item's label. A layout `infoupdate` refreshes
  the label's other info every second but not its colour, so the info
  dialogs, the Shift view and `InfoList` keep their old accent prefix until
  the window reopens.

## [0.2.0] - 2026-11-30

### Added

- The dev loop: `tools/dev/reload.sh` syncs and then has Kodi reload the skin
  over JSON-RPC, in about 0.2 s from the command to the reloaded skin.
  JSON-RPC can't call the `ReloadSkin()` builtin, so a first, minimal
  `script.next.helper` add-on runs it from a script entry. The web server
  credentials live in a gitignored `tools/dev/.env`. Under WSL's NAT
  networking Kodi sees WSL as another machine, so it needs both HTTP control
  and control from other systems switched on.
- `tools/dev/snapshot.py` snapshots the Kodi library over JSON-RPC into the
  gitignored `prototype/data/`: the rows the home screen needs, without file
  paths, and the artwork they use, cached by a hash of its URL so reruns only
  fetch what is new and drop what the snapshot no longer references.
- The web prototype in `prototype/` starts with a test page, `tokens.html`,
  that puts our colour tokens, accent presets, type scale and focus system on
  the library snapshot, under the Kodi-honest rules: a scaled 1920×1080 stage,
  keyboard only, Kodi-style navigation where each group remembers its place,
  art drawn through the skin's own PNG masks, and the bias backdrop from a JS
  port of the helper's colour code. `tools/brand/build_masks.sh` now also
  makes mask and ring pairs for landscape and square cards.
- The prototype's Home page, `home.html`, mocks PLAN §4.3–4.5 in dark and
  light mode. A hero slideshow sits over full-bleed fanart with a slow push-in,
  its clearlogo sliding in on each slide, with the first row peeking in below.
  Down hands off to the rows in one 450 ms move: the hero slides up and fades,
  the rows slide up, and the top bar compacts to the mark, the section and the
  clock. The rows then sit on the bias backdrop of the focused card. In light
  mode we tint clearlogos with the text colour, since a white logo would vanish
  into the room colour. The hero fanart is drawn through a new diffuse mask,
  `hero_fade.png` from `tools/brand/build_gradients.sh`, which fades it under
  the top bar, under the text column and towards the rows, so the bias glow
  shows through there. The D key flips dark and light.
- The prototype's video player, `player.html`, mocks the OSD, the pause
  layout and the seek bar alone from PLAN §4.3 and §4.5, always in dark mode
  with the shared accent. No video plays: a fanart still with a slow drift
  stands in for the frame, and a clock advances playback from the item's
  resume point. Keys follow Kodi's FullscreenVideo keymap. Enter opens the OSD
  on play/pause, and Up moves onto the seek slider. Space
  pauses, which adds the plot and dims the video. Left and Right gather
  presses into one seek after Kodi's seek delay, showing the bar alone with
  the target and the offset. The OSD closes itself after a few idle seconds
  while playing, and Back closes it, then returns home. The icons are
  Estuary's own OSD textures, and the bottom gradient is a new
  `osd_fade.png` from `build_gradients.sh`: a smoothstep that reaches full
  alpha at 70% of its height, tinted black at 80%. Its chapter marks are
  stand-ins, since the snapshot carries no chapters. Play or
  Resume on Home's hero now opens the player on that item; a show plays its
  episode in progress, or its newest.
- The prototype's skin settings, `settings.html`, open from the gear on
  Home's top bar and mock the accent picker and the mode switch from PLAN
  §4.1, with reduce motion, lite mode and the clock as Phase 2 lists them.
  A settings list with the sliding accent bar sits beside a live preview, a
  focused card and a pair of buttons. Focusing a swatch previews its colour
  and Select stores it; the focused swatch also shows both modes' variants,
  each on its own room colour. The last swatch opens a mock of Kodi's
  keyboard dialog for a hex code, which rejects anything that isn't three or
  six hex digits, and `accentFor` derives the custom colour's light and dark
  variants. Mode now offers Auto, which goes light between sunrise and
  sunset: a port of the sunrise equation, as the helper will run it,
  computes the times, shown with a progress bar through the current day or
  night. We use the Royal Observatory at Greenwich as a stand-in location
  until the skin reads the weather location. In Kodi a live mode switch will
  rely on the helper's `ReloadSkin()`, since the skin loads its colours once.
  The shared settings moved into `prefs.js`, which falls back to the defaults
  for anything stored that it doesn't recognise, so Home, the player and the
  tokens page all honour a custom accent and Auto. `accentFor` now also
  reaches 4.5:1 from pure black in dark mode and pure white in light mode.
- Posters are now 216×324, as the plan specifies, drawn 1:1 through new
  `poster216` mask and ring textures from `build_masks.sh`. The 250×375 pair
  stays for the skin's current poster rows.
- `tools/dev/tail-log.sh` follows `kodi.log` filtered to errors, warnings and
  skin loading. It polls, because inotify never fires on the Windows mount.
- `tools/dev/clone-db.sh` copies the live Kodi 21 databases on the NAS
  (`KodiVideos131`, `KodiMusic83`) into `Kodi21TestVideos131` and
  `Kodi21TestMusic83` for the Kodi 21 test install, so that install never
  opens the databases the Android devices use. The live databases are only
  read, one consistent snapshot each (every table is InnoDB). View, trigger
  and routine bodies are repointed at the copy and checked afterwards. It can
  only drop databases named `Kodi21Test*`, and a failed run removes its
  half-built copy. The copies matched the originals row for row (92 films,
  2,135 episodes, 15,327 artwork rows), and a full copy took about a minute.
- A portable Kodi 21.3 test install, documented in the README. On first start
  it opened `Kodi21TestVideos131` and `Kodi21TestMusic83`, and the only
  connection to the live databases came from another device.
- The TMDb Helper spike: home rows tell TMDb Helper which row has focus, and
  a throwaway overlay (`Includes_Spike.xml`) shows the blurred fanart, a
  colour wash and the raw values. The answer is in `docs/decisions.md`: the
  timing and cost hold up (blur in 15–90 ms on a seen item, +0.3–0.8 s of
  Kodi CPU over a 24-key fast scroll on this laptop), but `.Main` is a mean
  colour. Raw, it is muddy. With luminance and saturation pinned, six of eight
  films came out the same yellow-green. The spike lives on the `phase-0`
  branch only. Home writes four TMDb Helper skin settings on load, and they
  outlive the spike: they need a `Skin.Reset` when it goes.
- Our own colour service replaces the TMDb Helper spike. `script.next.helper`
  now runs a service that waits for focus to settle on a Home item, reads the
  fanart Kodi has already cached (it never downloads), and extracts a dominant
  hue and a second hue at least 40° away, ignoring grey, very dark and very
  bright pixels. Results are cached per image. Each new pair goes to the
  inactive of two slots, and the skin crossfades the slots, so the backdrop is
  two tinted glows under the fanart at about 45% opacity. Extraction took
  3–5 ms per film here, and the hues varied sensibly across a row (blue, amber,
  orange, rose, green). The TMDb Helper skin settings from the first spike were
  reset. A `rescan` dev action makes Kodi re-read changed add-on manifests.
- The backdrop's fanart now travels with its colours. The service writes the
  fanart path into the same slot as the glow pair, so both fade in together.
  Before, the skin showed the fanart as soon as focus moved, and the glows
  followed a beat later. The service publishes only when Kodi's texture cache
  still holds the image, and it never swaps slots while a fade is running.
  On items without fanart (genres, categories) the spike steps aside, and
  Estuary's default backdrop returns, the same one the main menu shows. We
  tuned the look live: an opaque black base, glows from the top-right and
  bottom-left corners (out from under the side menu), and fanart at 30%.
- The rounded poster spike on Home's movie rows: posters drawn through a
  rounded `diffuse` mask (radius 14), a 4 px ring in the focus colour hugging
  the focused one, and a 100→108 zoom over 240 ms, cubic out.
  `tools/brand/build_masks.sh` builds the masks with signed-distance edges, so
  the poster's edge and the ring's inner edge meet without a seam. We found that
  a `diffuse` mask on an image with `aspectratio` scale shrinks the corners to
  about a quarter, so the spike stretches posters instead. Scrolling held
  120 fps.
- The type spike: static Bricolage Grotesque (SemiBold, ExtraBold) and
  Atkinson Hyperlegible Next (Regular, Medium, Bold) ship in `skin.next/fonts`
  with their OFL licences, registered as `next_display*` and `next_body*` in
  the Default fontset, with a two-page specimen window
  (`RunScript(script.next.helper,spike_fonts)`). Both faces stay sharp at
  22 and 26 px and centre in labels and buttons within a few pixels. Kodi
  falls back to no other font: missing glyphs draw as boxes, and neither face
  has ★, Cyrillic or CJK, so ratings need an icon and the Arial fontset stays.
- The light and dark spike: `colors/dark.xml` and `light.xml` with our tokens
  against the same tokens as `$VAR`s on `Skin.HasSetting(Next.Light)`, in a
  comparison window (`RunScript(script.next.helper,spike_modes)`). A colour
  theme switch reloads the whole skin, and Home blanks and refills its rows
  over about 0.6 s; the `$VAR` recolours in place. Colour entries take only
  literal hex, so the accent becomes `$VAR[NextAccent]` on
  `Skin.String(Next.Accent)`: rewriting Estuary's 450 `button_focus` uses to it
  worked everywhere we looked and held 120 fps on Home. The helper gains
  `toggle_light`, an `accent` action that accepts only six hex digits, and
  `spike_stress`, which sets the cost grid on Home (tinted with `$VAR`s,
  plain names, or off) and reloads the skin, since Home builds the grid only
  when it is on. When the spike ends, `colors/dark.xml` and `light.xml` go
  with it (they show up as pickable themes in Kodi's Colours setting), and
  its skin strings (`Next.Accent`, `Next.SpikeStress`) need a `Skin.Reset`.
- Phase 0 mixed-feed spike: `plugin://script.next.helper/?info=recent`
  merges the newest movies, episodes and albums by date added, with episodes
  of one show collapsed into one item, and Home shows it as a poster row in
  the movies group that the colour service colours like any other. The row
  reloads after library changes through a stamp the service bumps. It loads
  in about 0.8 s against 0.13–0.34 s for the native rows on our shared MySQL
  library; details in `docs/decisions.md`.
- Phase 0 solar spike: auto light/dark. `solar.py` computes sunrise and sunset
  offline after NOAA, within a minute of public references across DST
  changes, polar day and night (`tools/dev/check_solar.py` runs it on the
  host). With `Skin.String(Next.Mode)` at `auto` (the new `mode` action) the
  service flips `Next.Light` at each event, about 1.3 s after it, with windows
  and dialogs left open. The location is a latitude and longitude in the
  helper's first settings, or the coordinates Open-Meteo, Multi Weather or
  NOAA keep in their own settings: Kodi's weather API carries only names. A
  mode gone stale while Kodi was off showed on Home for 1.08 s at start-up,
  0.50 s once the first check ran ahead of the service's heavy imports.
- The research note's unverified facts are checked against both installs and
  the running Kodi 22, in `docs/decisions.md`. Most held. Three were wrong:
  `Skin.SetNumeric` and video extras management are already in Kodi 21,
  `Addons.ExecuteAddon` can't reach a script once an add-on has a plugin
  entry, and Arctic Fuse 2 doesn't need skinshortcuts. Neither version loads
  SVG textures, and Kodi's `/image/` endpoint sends no `Content-Type`.
- Skin.next and the helper run unchanged on Kodi 21.3: the skin loads clean,
  the mixed feed fills its row, colour extraction works on Kodi 21's Pillow
  6.2.1, and the fonts and the `$VAR` modes behave as on 22. Kodi 21's own
  screenshots kept showing Home after a custom window opened, so we capture
  the screen from Windows instead. The README now gives Kodi 21's web port.
- `tools/dev/grab.sh` captures the Windows screen through PowerShell, at the
  display's native resolution or scaled down, as PNG or JPEG. Unlike Kodi's
  own screenshots, it shows what is really on screen, and isn't dim.
- Phosphor's Bold and Fill icon fonts (MIT, release 2.1.2) join the skin,
  subset to the 22 glyphs the plan needs, from playback and the OSD to the
  top-bar sections; `tools/brand/build_icons.sh` rebuilds them byte for byte
  from the pinned, hash-checked release and the checked-in glyph list. Every
  fontset names them `next_icon` and `next_icon_fill` at 26, 32, 40, 56 and
  88. In Kodi 21 a label draws a glyph from its literal codepoint, such as
  `&#xe3d0;` for play. With `aligny` center the glyph centres to the pixel,
  since Phosphor's line box is exactly one em, and `align` center centres the
  advance, so asymmetric glyphs such as play keep Phosphor's optical offset.
  A codepoint in a text font draws a box: Kodi doesn't fall back per glyph.
- The colour core. Our tokens (`room`, `seat`, `screen`, `dim`, `line`) and
  the accent are `$VAR`s defined once in `Includes_Next.xml` and switched on
  `Skin.HasSetting(Next.Light)`, with no skin reload. On Kodi 22 a change
  shows in the next window that opens, while a window already open keeps its
  colours, even through a change of focus, until it reopens. The mode and
  the accent are skin strings the helper sets:
  `mode,<dark|light|auto>` as before, and `accent,<preset|custom|hex>`, which
  stores the pick and writes its variant for each mode to `Next.AccentDark`
  and `Next.AccentLight`. The helper's new `accent.py` copies the prototype's
  contrast rule, so every accent holds 4.5:1 on `room` in both modes; a new
  prototype test runs both on the 13 presets and eight edge picks and finds
  them identical. Kodi blue stays #30AEE0 in dark mode and becomes #177498 in
  light mode (4.57:1), where the Phase 0 spike had chosen #16729C by hand.
  The service rewrites the variants at start-up, so a pick stored by an
  older version comes back right. A `Next.Accent` still holding the spike's
  AARRGGBB value isn't migrated: it reads as no pick, so the accent falls
  back to Kodi blue.

### Changed

- Rows in the prototype keep focus and its label inside the 120 px safe
  margins. Focus walks only over cards that sit wholly inside them, the next
  card peeks past the right margin, and each row has one fixed label width
  that fits beside its last focusable card, as a Kodi focusedlayout would.
  `tokens.html` shares this, and its posters move to 216×324 with Home's.
- The prototype draws its icons from the Phosphor fonts instead of
  Estuary's PNGs, as Kodi will: each icon is one label holding a literal
  codepoint, centred, at one of the five sizes Font.xml defines. An `icon()`
  helper reads the codepoints from a map that a test keeps in step with
  `tools/brand/icons.txt`, and picks the allowed size nearest half the
  container's diameter, so a 72 px OSD button and a 60 px top-bar pill both
  carry a 32 px glyph, where the PNGs filled the whole button. The player's
  buttons get lighter: unfocused, a white disc at 14% (colordiffuse
  `24FFFFFF`) under a Bold glyph in `screen`; focused, the accent with a Fill
  glyph in `room` and the 108% focus zoom cards already use. Home's search
  and settings take the magnifying glass and the gear. The keyboard dialog
  keeps Estuary's backspace and spacebar, which Phosphor's subset lacks.
- After the phase 1 review the player's OSD reads from the left: play/pause,
  now 88 px against the others' 72 with a 40 px glyph, then a new stop
  button, previous and next, while subtitles, bookmarks and settings move to
  the right margin. The elapsed and remaining times leave the button row for
  the ends of the seek bar, just above it, and the item's title and plot rise
  to clear them. While a step seek is pending, the times and the item slide
  up 40 px to make room for the offset label beside the bar, which stays
  over the bar near its ends, and the target is a dot instead of a tick.
  The seek bar alone now takes the OSD's full gradient: the shorter one no
  longer reached the times. Phosphor's stop glyph joins the icon subset.
- `sync.sh` copies only files changed since the last sync, which takes a
  no-change run from 4.3 s to 0.14 s; `--full` still compares everything and
  removes deleted files. It now syncs the helper add-on too.
- `reload.sh` reaches the helper through `JSONRPC.NotifyAll`, which the
  service turns into the script entry's actions: with the plugin entry beside
  it, `Addons.ExecuteAddon` silently runs nothing.
- Estuary's focus colours follow the accent: the 452 uses of `button_focus`
  and 5 of `selected` now read `$VAR[NextAccent]`, and the one
  `button_alt_focus` its half-alpha twin, `NextAccentAlt`, so Estuary's yellow
  selected text goes too. 114 of the 166 `[COLOR]` tags sit inside the prefix
  or postfix of an `$INFO[]` or `$VAR[]` call, which Kodi keeps as literal
  text: a `$VAR` there would name no colour and draw the label invisible.
  Those now wrap the whole call in the accent and give the uncoloured part
  Estuary's default text colour, `white`, by name, in 107 places that stay
  white in light mode for now. A `$[COLOR …]LOCALIZE` typo in the RDS info labels came
  out with them. The keyboard's spacebar takes `dim` when unfocused.

### Removed

- The Phase 0 spike scaffolding, now that every spike has its answer in
  `docs/decisions.md`: the font specimen and modes windows, the `$VAR` stress
  grid, the debug panel of swatches and timings, the `colors/dark.xml` and
  `light.xml` themes (they showed up as pickable colour themes), the synthetic
  bold fonts, and the dev actions only those used. What Phase 2 builds on
  stays, renamed off "spike": the colour backdrop, the rounded poster card and
  its zoom, the mixed "Recently added" row, the `$VAR` modes and accent, and
  the helper's service and plugin (`Includes_Spike.xml` is now
  `Includes_Next.xml`). The pieces we took out are kept locally under the
  gitignored `.scratch/phase-0/`, and in this branch's history.
- Estuary's 13 colour themes, and the token entries in `defaults.xml`.
  `lookandfeel.skincolors` stays at the skin default, so the core setting
  can't fight our own mode and accent; the accent presets take the themes'
  place. `button_focus`, `button_alt_focus` and `selected` stay as colour
  entries at Kodi blue for add-on windows that name them: those keep Kodi
  blue and don't follow the accent.

### Fixed

- `reload.sh` wakes Kodi's screensaver before reloading. We found that a
  `ReloadSkin()` during the built-in Dim screensaver clears Kodi's screensaver
  flag but leaves the dim layer drawn: input no longer lifts it, each such
  reload stacks another layer, and only a restart clears them. We reproduced
  it on Kodi 22 with a one-minute screensaver and confirmed the wake-up
  prevents it.
- The colour cache is sturdier. A save writes a temporary file first and
  replaces the old cache only once that write succeeded; if the service dies
  between the two steps, the next start reads the temporary file. Kodi on
  Windows refuses to rename over an existing file, which we confirmed live, so
  the old file is deleted just before the rename. The cache is also saved a
  few seconds after the service goes idle, not only on its five-minute timer.
  The file now carries a format version, and entries that aren't a pair of
  colours are dropped on load.
- The Home backdrop fades once between items with and without fanart. It used
  to dip through dark in both directions: hiding it faded the group, both
  slots and Estuary's backdrop beneath on three timers at once, and Estuary's
  backdrop also started its own fade the moment focus moved, before the
  service had decided anything. We captured the transition one frame per
  trial at fixed delays: before the fix the backdrop region fell about a
  quarter below both end states mid-fade, after it moves straight from one
  to the other. Now clearing only hides the group and leaves the slots as
  they are, a publish over a hidden backdrop refills the active slot instead
  of crossfading, and Estuary's backdrop stays up and still underneath. On
  Home's widgets it shows only fanart the service hands back in
  `Next.Fallback` (images it can't colour, set on the first cache miss so
  Kodi fetches them for a retry). Leaving the widgets for the main menu now
  clears the backdrop too, so coming back fades in once instead of showing
  the last item's colours first.
- Colour extraction is back to 3–7 ms per new image. The 90–113 ms we saw was
  the first extraction after each service start: Pillow imports its format
  plugins on the first `Image.open`, which cost 80–98 ms of CPU here, and we
  restarted the service after every change. The service now pays that once
  at startup. The pixel loop itself was never the cost: `tobytes()` and
  `getdata()` both take about 0.1 ms on a 64 px thumbnail.

## [0.1.0] - 2026-11-29

### Added

- `skin.next`: Estuary forked from Kodi's Omega branch (xbmc/xbmc f8815ee4),
  first imported verbatim and then renamed, so every later change reads as a
  diff against upstream. It still imports `xbmc.gui` 5.17.0 and loads cleanly
  on Kodi 22 RC2. The add-on metadata is ours: the translated Estuary blurbs,
  its "default skin" disclaimer (also dropped from every language file),
  screenshots and old changelog are gone, and the description credits phil65
  and Ichabod Fletchman.
- `tools/dev/sync.sh` mirrors `skin.next/` into Kodi's addons folder. It
  finds the Microsoft Store build's virtualised profile on its own, and
  stops with an error if rsync fails. Over the WSL mount the first copy took
  21 s and a no-change sync 4.2 s. Kodi registers a hand-copied add-on as
  disabled, so it has to be enabled once under Add-ons → My add-ons before it
  shows up as a skin.
- Licence files: GPL-2.0 for code and CC BY-SA 4.0 for artwork, as Estuary
  has them. `LICENSE.md` says which covers what, and notes that fonts keep
  their own licences and that the Kodi mark is a trademark outside both.
- Kodi brand assets built from the original horizontal and vertical logos:
  negative versions with the logotype and ™ in white, an all-white mono set,
  and the mark on its own, cropped square. Kodi can't load SVG, so the skin
  gets PNG renders. Each logo also comes as a pair of white layers on a shared
  canvas, so `colordiffuse` can tint the mark with the user's accent and the
  logotype with the current text colour. `tools/brand/build_logos.py`
  rebuilds everything with Python and ImageMagick.
- The plan (`docs/PLAN.md`): target Kodi 21 and 22, with one `addon.xml`
  importing `xbmc.gui` 5.17.0, which Kodi 22 still accepts. We fork Estuary
  from its Omega branch and replace it screen by screen. The design direction
  is "Bias light": artwork colour from TMDb Helper tints the UI. A web
  prototype runs on real library data before the XML work starts.
- Research notes on what the Kodi 21/22 skinning engine can and can't do,
  and a structural map of the stock Estuary shipped with Kodi 22 RC2.
- We found that Kodi 22 migrates a shared MySQL library by copying it to new
  version-suffixed databases (`KodiVideos131` → `KodiVideos150`), so the
  Kodi 21 databases other devices use stay live and must be kept out of any
  test install.
