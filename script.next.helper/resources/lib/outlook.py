# SPDX-License-Identifier: GPL-2.0-only
"""Kodi's outlook codes (0-47 and "na") as the weather page shows them: a
Phosphor glyph (tools/brand/icons.txt) and the family its glows follow."""

_GLYPHS = (
    ("", (0,)),                                    # tornado
    ("", (1, 2)),                                  # hurricane
    ("", (3, 4, 37, 38, 39, 45, 47)),              # cloud-lightning
    ("", (6, 8, 9, 10, 11, 12, 35, 40)),           # cloud-rain
    ("", (5, 7, 13, 14, 17, 18, 42, 46)),          # cloud-snow
    ("", (15, 16, 41, 43)),                        # snowflake
    ("", (19, 20, 21, 22)),                        # cloud-fog
    ("", (23, 24)),                                # wind
    ("", (25,)),                                   # thermometer-cold
    ("", (26,)),                                   # cloud
    ("", (27, 29)),                                # cloud-moon
    ("", (28, 30, 44)),                            # cloud-sun
    ("", (31,)),                                   # moon-stars
    ("", (33,)),                                   # moon
    ("", (32, 34)),                                # sun
    ("", (36,)),                                   # thermometer-hot
)
_FAMILIES = (
    ("storm", (0, 1, 2, 3, 4, 37, 38, 39, 45, 47)),
    ("rain", (6, 8, 9, 10, 11, 12, 35, 40)),
    ("snow", (5, 7, 13, 14, 15, 16, 17, 18, 25, 41, 42, 43, 46)),
    ("fog", (19, 20, 21, 22)),
    ("cloud", (23, 24, 26, 27, 28, 30, 44)),
    ("night", (29, 31, 33)),
    ("clear", (32, 34, 36)),
)
UNKNOWN = ""   # question

GLYPH = {str(code): glyph for glyph, codes in _GLYPHS for code in codes}
FAMILY = {str(code): family for family, codes in _FAMILIES for code in codes}


def glyph(code):
    """The code's glyph; none for no code, a question mark for a code without one."""
    code = (code or "").strip()
    return GLYPH.get(code, UNKNOWN) if code else ""


def family(code):
    """The code's family, or empty: the glows then keep the accent."""
    return FAMILY.get((code or "").strip(), "")
