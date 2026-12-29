#!/usr/bin/env python3
"""Writes skin.next/xml/Includes_NextSwatches.xml, the skin settings page's
accent swatches, from the helper's accent.py: each preset's dark and light
variants are fixed, so the skin carries them as literals instead of asking the
helper. Run it after changing the presets; --check fails when the file is stale.

    python3 -I tools/brand/build_swatches.py [--check]
"""
import sys
from pathlib import Path
from xml.sax.saxutils import escape

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "script.next.helper"))
from resources.lib import accent  # noqa: E402

OUT = REPO / "skin.next/xml/Includes_NextSwatches.xml"

COLUMNS = 7          # two rows of seven: the presets, then Custom
FIRST_ID = 401       # the swatches' button ids, in order
ACCENT_ROW = 101     # the settings list's Accent row, left of each row's first swatch
PICK = 88            # swatch diameter
ROW_W = 840          # the right column's width; the swatches spread across it
ROW_GAP = 32
RING_INSET = 11      # the focus ring sits this far outside the swatch
SEL = 16             # the room-coloured dot on the stored pick
CUSTOM_NAME = "$LOCALIZE[31816]"
LIGHT = "Skin.HasSetting(Next.Light)"
STORED = "Skin.String(Next.Accent)"


def swatches():
    """(id, name, {mode: RRGGBB} or None for Custom) in on-screen order."""
    items = [(pid, accent.NAMES[pid], {m: accent.variant(hex6, m) for m in accent.ROOM})
             for pid, hex6 in accent.PRESETS.items()]
    return items + [(accent.CUSTOM, CUSTOM_NAME, None)]


def var_name(pid):
    return "NextSwatch" + pid.capitalize()


def value(text, condition=None):
    cond = f' condition="{escape(condition, {chr(34): "&quot;"})}"' if condition else ""
    return f"\t\t<value{cond}>{text}</value>"


def variable(name, values, comment=None):
    head = [f"\t<!-- {comment} -->"] if comment else []
    return "\n".join([*head, f'\t<variable name="{name}">', *values, "\t</variable>"])


def picked(pid):
    cond = f"String.IsEqual({STORED},{pid})"
    if pid == accent.DEFAULT:   # an empty pick reads as the default
        cond = f"[{cond} | String.IsEmpty({STORED})]"
    return cond


def build():
    items = swatches()
    default = {m: accent.variant(accent.PRESETS[accent.DEFAULT], m) for m in accent.ROOM}
    ids = {pid: FIRST_ID + i for i, (pid, _, _) in enumerate(items)}
    rows = [items[i:i + COLUMNS] for i in range(0, len(items), COLUMNS)]
    step = (ROW_W - PICK) / (COLUMNS - 1)
    out = []

    # Each swatch's colour in the mode on screen.
    for pid, _, hexes in items:
        if hexes:
            values = [value(f"FF{hexes['light']}", LIGHT), value(f"FF{hexes['dark']}")]
        else:
            values = [
                value("$INFO[Skin.String(Next.AccentCustomLight),FF]",
                      f"{LIGHT} + !String.IsEmpty(Skin.String(Next.AccentCustomLight))"),
                value(f"FF{default['light']}", LIGHT),
                value("$INFO[Skin.String(Next.AccentCustomDark),FF]",
                      "!String.IsEmpty(Skin.String(Next.AccentCustomDark))"),
                value(f"FF{default['dark']}"),
            ]
        out.append(variable(var_name(pid), values))

    focused = [(pid, name, hexes, f"Control.HasFocus({ids[pid]})") for pid, name, hexes in items]
    out.append(variable("NextPreviewAccent", [
        *(value(f"$VAR[{var_name(pid)}]", cond) for pid, _, _, cond in focused),
        value("$VAR[NextAccent]"),
    ], "The preview's accent: the focused swatch's, else the stored one."))

    # Both modes' variants of the focused swatch, else of the stored pick.
    for mode in accent.ROOM:
        cap = mode.capitalize()
        custom = f"Skin.String(Next.AccentCustom{cap})"
        stored = f"Skin.String(Next.Accent{cap})"
        colour, text = [], []
        for pid, _, hexes, cond in focused:
            if hexes:
                colour.append(value(f"FF{hexes[mode]}", cond))
                text.append(value(f"#{hexes[mode]}", cond))
            else:
                full = f"{cond} + !String.IsEmpty({custom})"
                colour += [value(f"$INFO[{custom},FF]", full), value(f"FF{default[mode]}", cond)]
                text += [value(f"$INFO[{custom},#]", full), value(f"#{default[mode]}", cond)]
        colour += [value(f"$INFO[{stored},FF]", f"!String.IsEmpty({stored})"), value(f"FF{default[mode]}")]
        text += [value(f"$INFO[{stored},#]", f"!String.IsEmpty({stored})"), value(f"#{default[mode]}")]
        out.append(variable(f"NextVariant{cap}", colour))
        out.append(variable(f"NextVariant{cap}Hex", text))

    out.append(variable("NextAccentName", [
        *(value(name, picked(pid)) for pid, name, _ in items),
        value(accent.NAMES[accent.DEFAULT]),
    ], "The stored pick's name, and the focused swatch's while one has focus."))
    out.append(variable("NextVariantName", [
        *(value(name, cond) for _, name, _, cond in focused),
        value("$VAR[NextAccentName]"),
    ]))
    custom_cond = f"Control.HasFocus({ids[accent.CUSTOM]})"
    any_focus = " | ".join(f"Control.HasFocus({i})" for i in ids.values())
    out.append(variable("NextVariantNote", [
        value("$LOCALIZE[31817]", custom_cond),
        value("$LOCALIZE[31817]", f"![{any_focus}] + {picked(accent.CUSTOM)}"),
        value("$LOCALIZE[31818]"),
    ]))
    # Right or Select on the Accent row lands on the stored pick's swatch.
    # Actions take no $VAR, so it's one conditional SetFocus per swatch.
    focus = []
    for pid, _, _ in items:
        cond = escape(picked(pid))
        focus += [f'\t\t<{tag} condition="{cond}">SetFocus({ids[pid]})</{tag}>'
                  for tag in ("onright", "onclick")]
    out.append("\n".join([
        "\t<!-- Right or Select on the Accent row: focus the stored pick's swatch. -->",
        '\t<include name="NextSwatchFocusStored">', *focus, "\t</include>"]))

    controls = []
    for r, row in enumerate(rows):
        for c, (pid, _, _) in enumerate(row):
            cid = ids[pid]
            nav = {"onleft": rows[r][c - 1][0] if c else None,
                   "onright": rows[r][c + 1][0] if c + 1 < len(row) else pid,
                   "onup": rows[r - 1][min(c, len(rows[r - 1]) - 1)][0] if r else pid,
                   "ondown": rows[r + 1][min(c, len(rows[r + 1]) - 1)][0] if r + 1 < len(rows) else pid}
            nav["onback"] = None   # Back returns to the Accent row, as in the prototype
            moves = "".join(
                f"\t\t\t\t<{k}>{ids[v] if v else ACCENT_ROW}</{k}>\n" for k, v in nav.items())
            if pid == accent.CUSTOM:
                click = "RunScript(script.next.helper,accent_input)"
                glyph = (
                    "\t\t\t<control type=\"label\">\n"
                    f"\t\t\t\t<width>{PICK}</width>\n\t\t\t\t<height>{PICK}</height>\n"
                    "\t\t\t\t<align>center</align>\n\t\t\t\t<aligny>center</aligny>\n"
                    "\t\t\t\t<font>next_display_xb40</font>\n"
                    "\t\t\t\t<textcolor>$VAR[NextRoom]</textcolor>\n"
                    "\t\t\t\t<label>#</label>\n"
                    f"\t\t\t\t<animation effect=\"zoom\" end=\"108\" center=\"auto\" time=\"240\" tween=\"cubic\" easing=\"out\" condition=\"Control.HasFocus({cid}) + !Skin.HasSetting(Next.ReduceMotion) + !Skin.HasSetting(Next.Lite)\">Conditional</animation>\n"
                    "\t\t\t</control>\n")
            else:
                click = f"RunScript(script.next.helper,accent,{pid})"
                glyph = ""
            sel_at = (PICK - SEL) // 2
            ring = PICK + 2 * RING_INSET
            controls.append(
                "\t\t<control type=\"group\">\n"
                f"\t\t\t<left>{round(c * step)}</left>\n"
                f"\t\t\t<top>{r * (PICK + ROW_GAP)}</top>\n"
                f"\t\t\t<control type=\"button\" id=\"{cid}\">\n"
                f"\t\t\t\t<width>{PICK}</width>\n\t\t\t\t<height>{PICK}</height>\n"
                "\t\t\t\t<texturefocus />\n\t\t\t\t<texturenofocus />\n"
                f"{moves}"
                f"\t\t\t\t<onclick>{click}</onclick>\n"
                "\t\t\t</control>\n"
                "\t\t\t<control type=\"image\">\n"
                f"\t\t\t\t<width>{PICK}</width>\n\t\t\t\t<height>{PICK}</height>\n"
                f"\t\t\t\t<texture>next/disc{PICK}.png</texture>\n"
                f"\t\t\t\t<colordiffuse>$VAR[{var_name(pid)}]</colordiffuse>\n"
                f"\t\t\t\t<animation effect=\"zoom\" end=\"108\" center=\"auto\" time=\"240\" tween=\"cubic\" easing=\"out\" condition=\"Control.HasFocus({cid}) + !Skin.HasSetting(Next.ReduceMotion) + !Skin.HasSetting(Next.Lite)\">Conditional</animation>\n"
                "\t\t\t</control>\n"
                f"{glyph}"
                "\t\t\t<control type=\"image\">\n"
                f"\t\t\t\t<left>{sel_at}</left>\n\t\t\t\t<top>{sel_at}</top>\n"
                f"\t\t\t\t<width>{SEL}</width>\n\t\t\t\t<height>{SEL}</height>\n"
                f"\t\t\t\t<texture>next/disc{SEL}.png</texture>\n"
                "\t\t\t\t<colordiffuse>$VAR[NextRoom]</colordiffuse>\n"
                f"\t\t\t\t<visible>{escape(picked(pid))}</visible>\n"
                "\t\t\t</control>\n"
                "\t\t\t<control type=\"image\">\n"
                f"\t\t\t\t<left>-{RING_INSET}</left>\n\t\t\t\t<top>-{RING_INSET}</top>\n"
                f"\t\t\t\t<width>{ring}</width>\n\t\t\t\t<height>{ring}</height>\n"
                f"\t\t\t\t<texture>next/ring{ring}.png</texture>\n"
                "\t\t\t\t<colordiffuse>$VAR[NextScreen]</colordiffuse>\n"
                f"\t\t\t\t<visible>Control.HasFocus({cid})</visible>\n"
                "\t\t\t\t<animation effect=\"fade\" time=\"240\" tween=\"cubic\" easing=\"out\" condition=\"!Skin.HasSetting(Next.Lite)\">VisibleChange</animation>\n"
                "\t\t\t</control>\n"
                "\t\t</control>")
    out.insert(0, "\n".join([
        "\t<!-- Two rows of swatches, each a bare button for focus under its disc, the",
        "\t     stored pick's dot and the focus ring. Focus previews; Select stores. -->",
        '\t<include name="NextSwatches">',
        *controls,
        "\t</include>",
    ]))
    return "\n".join([
        '<?xml version="1.0" encoding="UTF-8"?>',
        "<!-- Generated by tools/brand/build_swatches.py from script.next.helper's",
        "     accent.py. Don't edit: change the presets there and rerun it. -->",
        "<includes>",
        "\n\n".join(out),
        "</includes>",
        "",
    ])


def main(argv):
    text = build()
    if "--check" in argv:
        if not OUT.exists() or OUT.read_text(encoding="utf-8") != text:
            print(f"{OUT.relative_to(REPO)} is stale: run {Path(__file__).name}", file=sys.stderr)
            return 1
        print(f"{OUT.relative_to(REPO)} is current")
        return 0
    OUT.write_text(text, encoding="utf-8")
    print(f"wrote {OUT.relative_to(REPO)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
