# Next

A Kodi skin (`skin.next/`) and its helper add-on (`script.next.helper/`).
The dev loop is in README.md; `tools/dev/k.sh help` lists the helper below.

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
- 120 px side margins on the 1920 canvas; no drop shadows outside dialogs;
  sentence case; empty states centred at Home's heights (`xml/Home.xml` 3210).
- Check light and dark both (skin bool `Next.Light`, from our SkinSettings).

## Design principles

How things behave, settled while building it; new windows follow them.

- Menus (More panels, context menus, dropdowns) open beside what opened
  them, centred on it, and take the other side when they don't fit inside
  the safe margins (PLAN §4.4).
- What opened a menu keeps its focused look while the menu is open, so it
  marks where the menu came from.
- A focused look is one layer over the resting look and fades as a whole:
  text never sits on a half-faded fill.
- Back and Esc close the topmost thing first: a menu that must close on Back
  while something plays is a dialog, since Home hands Back to the player.
- Areas (the rail, More, the launcher) replace the open window, so Back at
  an area's root goes Home; tools and dialogs open on top.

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
- Batch screenshots: `k.sh sheet OUT "home:" "row 2: down" "info: info"`
  walks the states in order and joins them into one contact sheet. Read the
  sheet once instead of several shots.
- About 6 image reads per piece, a sheet counting as one, unless the brief
  says otherwise.
- These limits are for workers. The main session still takes its own final
  screenshot of a worker's result.
