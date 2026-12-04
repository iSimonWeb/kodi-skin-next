# Next

A Kodi skin (`skin.next/`) and its helper add-on (`script.next.helper/`).
The dev loop is in README.md; `tools/dev/k.sh help` lists the helper below.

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
