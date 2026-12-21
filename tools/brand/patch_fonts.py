#!/usr/bin/env python3
"""Add the glyphs our text faces lack, built from glyphs they already have.

Kodi has no per-glyph fallback, so a character missing from a face draws as
a box. This script rebuilds the five faces in skin.next/fonts from the
upstream files and composes what real metadata and our language strings
need. It never edits a binary in place: rerun it to rebuild from scratch.

Upstream (pinned, checked by SHA-256, cached in .scratch/fonts-upstream):
  - Bricolage Grotesque 1.001, github.com/ateliertriay/bricolage at
    84745e5b, fonts/ttf: SemiBold and ExtraBold.
  - Atkinson Hyperlegible Next 2.001, github.com/googlefonts/
    atkinson-hyperlegible-next at 7925f50f, fonts/ttf: Regular, Medium,
    Bold; and fonts/variable/AtkinsonHyperlegibleNext[wght].ttf, used only
    as the heavier master for small figures (see below).
Both are OFL with no Reserved Font Name, so the files keep their names.

What gets added, to each face that lacks it:
  - Vulgar fractions U+2150-215F and U+2189. Bricolage ships designer-drawn
    small figures (X.dnom, raised for numerators as its own ⅓ does), so its
    fractions are components of those and its fraction slash. Atkinson draws
    only ¹²³ and a 4 (inside ¼): those are used as they are, and the other
    figures come from the variable font at a heavier weight, scaled to the
    designer's figure size. Scaling thins the strokes by the same factor, so
    the weight is fitted, per face, until the scaled 1's stem equals the
    designer's ¹ (Bold takes the axis maximum, the heaviest master there
    is); --check prints the stems to compare. Numerator, slash and
    denominator are spaced with the clearances the face's own ½ ¼ ¾ use.
    The target is the face's own fraction figures, not its full-size stem:
    both designers draw them lighter than the text, and a new ⅓ has to sit
    next to their ½.
  - Atkinson's missing superiors ⁰⁴⁵⁶⁷⁸⁹, from the same figures.
  - Every Latin letter with one accent (U+0100-024F, U+1E00-1EFF) whose
    base and mark the face has: placed by the face's own GPOS mark anchors.
    A mark with no anchor takes one from a letter the face already builds
    with it, or, for the grave, the acute's mirrored. Atkinson's dot below is its dot above, moved under the baseline.
  - Atkinson's arrows ←↑→↓: its minus as the shaft and its ‹ as the head.
  - Aliases to glyphs the face already has (µ/μ, Ω, Δ/∆, the hyphens, ʻ ʼ),
    the Unicode spaces, and invisible zero-width marks (soft hyphen, ZWSP,
    ZWNJ, ZWJ, LRM, RLM, word joiner, BOM).
Other scripts (Greek, Cyrillic, CJK, ...) are the fallback fontset's job.
Each patched file's version string (name ID 5) says it was extended here.

Usage:
  python3 -I tools/brand/patch_fonts.py           fetch if needed, rebuild
  python3 -I tools/brand/patch_fonts.py --check   report what each output
                                                  face covers and its stems
"""
import hashlib
import statistics
import sys
import unicodedata
import urllib.request
from pathlib import Path

from fontTools.pens.basePen import BasePen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphComponent
from fontTools.varLib.instancer import instantiateVariableFont

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "skin.next" / "fonts"
CACHE = ROOT / ".scratch" / "fonts-upstream"

BRICOLAGE = ("https://raw.githubusercontent.com/ateliertriay/bricolage/"
             "84745e5b96261ae5f8c6c856e262fe78d1d6efdd/fonts/")
ATKINSON = ("https://raw.githubusercontent.com/googlefonts/atkinson-hyperlegible-next/"
            "7925f50f649b3813257faf2f4c0b381011f434f1/fonts/")
UPSTREAM = {
    "BricolageGrotesque-SemiBold.ttf": (BRICOLAGE + "ttf/BricolageGrotesque-SemiBold.ttf",
        "25534ff95de6305903a3f74b237f07d9e32adefec13d0f0a0d99a4b820c6a8cf"),
    "BricolageGrotesque-ExtraBold.ttf": (BRICOLAGE + "ttf/BricolageGrotesque-ExtraBold.ttf",
        "20ca28c496aef07993031176c1a02da6959682abbc4cbf73776f83e63ef80c00"),
    "AtkinsonHyperlegibleNext-Regular.ttf": (ATKINSON + "ttf/AtkinsonHyperlegibleNext-Regular.ttf",
        "88ed5c31a71584c7772963b02d04bef1eb7e3d2e9c8b9cb204339b1f82cf432c"),
    "AtkinsonHyperlegibleNext-Medium.ttf": (ATKINSON + "ttf/AtkinsonHyperlegibleNext-Medium.ttf",
        "dd50b08b3c560846097d23baaaf6a97ffa20dd077115d23c59df68083b9ea05e"),
    "AtkinsonHyperlegibleNext-Bold.ttf": (ATKINSON + "ttf/AtkinsonHyperlegibleNext-Bold.ttf",
        "994414047df66bb4998d01c1cb1eeb4a2ddc4622d1aa56bbb8adbeca7645b041"),
    "AtkinsonHyperlegibleNext-VF.ttf": (ATKINSON + "variable/AtkinsonHyperlegibleNext%5Bwght%5D.ttf",
        "5a455d1cfa099b601ab70751bb9673e8fe1854dc4500c80e1a220d0d75e31745"),
}
FACES = [n for n in UPSTREAM if not n.endswith("-VF.ttf")]

DIGITS = "zero one two three four five six seven eight nine".split()
# U+2150-215F and U+2189: (numerator, denominator); "" for ⅟'s empty one.
FRACTIONS = {0x2150: ("1", "7"), 0x2151: ("1", "9"), 0x2152: ("1", "10"),
             0x2153: ("1", "3"), 0x2154: ("2", "3"), 0x2155: ("1", "5"),
             0x2156: ("2", "5"), 0x2157: ("3", "5"), 0x2158: ("4", "5"),
             0x2159: ("1", "6"), 0x215A: ("5", "6"), 0x215B: ("1", "8"),
             0x215C: ("3", "8"), 0x215D: ("5", "8"), 0x215E: ("7", "8"),
             0x215F: ("1", ""), 0x2189: ("0", "3")}
SUPERIORS = {0x2070: 0, 0x00B9: 1, 0x00B2: 2, 0x00B3: 3, 0x2074: 4, 0x2075: 5,
             0x2076: 6, 0x2077: 7, 0x2078: 8, 0x2079: 9}
# Codepoint -> codepoints whose glyph it may share, in order of preference.
ALIASES = {0x00B5: [0x03BC], 0x03BC: [0x00B5], 0x03A9: [0x2126], 0x2126: [0x03A9],
           0x0394: [0x2206], 0x2206: [0x0394], 0x2010: [0x002D], 0x2011: [0x002D],
           0x02BB: [0x2018], 0x02BC: [0x2019]}
# Unicode spaces as fractions of the em, or the advance of a glyph's codepoint.
SPACES = {0x2002: 1 / 2, 0x2003: 1.0, 0x2004: 1 / 3, 0x2005: 1 / 4, 0x2006: 1 / 6,
          0x2007: 0x0030, 0x2008: 0x002E, 0x2009: 1 / 5, 0x200A: 1 / 10,
          0x202F: 0x2009}
ZERO_WIDTH = [0x00AD, 0x200B, 0x200C, 0x200D, 0x200E, 0x200F, 0x2060, 0xFEFF]
ARROWS = [0x2190, 0x2191, 0x2192, 0x2193]
LATIN = list(range(0x0100, 0x0250)) + list(range(0x1E00, 0x1F00))
VERSION_NOTE = "; extended by tools/brand/patch_fonts.py"
# The weight fit: the height of the cut through the 1's stem (font units,
# below Atkinson's flag), and the bisection's steps (8 halve 400 units of
# wght to under 2).
STEM_CUT_Y = 334
FIT_STEPS = 8
# Measuring cuts (font units): mid-stem heights for the l and the slash, and
# a small offset that keeps a cut off on-curve points, where it can miss.
FACE_STEM_Y = 300
SLASH_CUT_Y = 330
OFF_POINT = 0.37
# What every output face must cover, beyond expected_latin(); --check and
# tools/dev/check_fonts.py test both.
REQUIRED = (sorted(FRACTIONS) + [0x00BC, 0x00BD, 0x00BE] + sorted(SUPERIORS)
            + sorted(ALIASES) + sorted(SPACES) + ZERO_WIDTH + ARROWS
            + [ord(c) for c in "ĈĉĜĝĤĥĨĩĴĵŌōŎŏŜŝŨũŬŭẸẹỌọṢṣẠạỊịỤụ"])


# --- fetching ---------------------------------------------------------------

def fetch():
    CACHE.mkdir(parents=True, exist_ok=True)
    for name, (url, sha) in UPSTREAM.items():
        path = CACHE / name
        if path.exists() and hashlib.sha256(path.read_bytes()).hexdigest() == sha:
            print(f"{name}: cached, sha256 checked against pin {sha[:12]}")
            continue
        print(f"{name}: fetching {url}")
        with urllib.request.urlopen(url, timeout=60) as r:
            data = r.read()
        got = hashlib.sha256(data).hexdigest()
        if got != sha:
            sys.exit(f"{name}: sha256 {got} is not the pinned {sha}")
        print(f"  sha256 checked against pin {sha[:12]}")
        path.write_bytes(data)


# --- outline geometry -------------------------------------------------------

class _Flatten(BasePen):
    """Outline to closed polylines, for measuring."""

    def __init__(self, gs):
        super().__init__(gs)
        self.polys, self.cur = [], None

    def _moveTo(self, p):
        self.cur = [p]
        self.polys.append(self.cur)

    def _lineTo(self, p):
        self.cur.append(p)

    def _curveToOne(self, a, b, c):
        p0 = self.cur[-1]
        for i in range(1, 25):
            t = i / 24; m = 1 - t
            self.cur.append((m**3*p0[0] + 3*m*m*t*a[0] + 3*m*t*t*b[0] + t**3*c[0],
                             m**3*p0[1] + 3*m*m*t*a[1] + 3*m*t*t*b[1] + t**3*c[1]))

    def _qCurveToOne(self, a, b):
        p0 = self.cur[-1]
        for i in range(1, 25):
            t = i / 24; m = 1 - t
            self.cur.append((m*m*p0[0] + 2*m*t*a[0] + t*t*b[0], m*m*p0[1] + 2*m*t*a[1] + t*t*b[1]))

    def _closePath(self):
        pass


def polys_of(gs, name, dx=0, dy=0):
    pen = _Flatten(gs)
    gs[name].draw(TransformPen(pen, (1, 0, 0, 1, dx, dy)))
    return pen.polys


def crossings(polys, axis, v):
    """Sorted crossings of the outline with y=v (axis 'y') or x=v (axis 'x')."""
    a = 1 if axis == "y" else 0
    out = []
    for poly in polys:
        for p0, p1 in zip(poly, poly[1:] + poly[:1]):
            if (p0[a] - v) * (p1[a] - v) < 0:
                t = (v - p0[a]) / (p1[a] - p0[a])
                out.append(p0[1 - a] + t * (p1[1 - a] - p0[1 - a]))
    return sorted(out)


def runs(polys, axis, v):
    """Ink run lengths along a cut: the stroke thicknesses it crosses."""
    xs = crossings(polys, axis, v)
    return [round(xs[i + 1] - xs[i]) for i in range(0, len(xs) - 1, 2)]


def clearance(left, right):
    """Smallest horizontal gap between two outlines, over the heights where
    both have ink."""
    ys = [p[1] for poly in left + right for p in poly]
    gap = None
    for y in range(int(min(ys)), int(max(ys)) + 1, 4):
        lx, rx = crossings(left, "y", y + 0.5), crossings(right, "y", y + 0.5)
        if lx and rx:
            g = rx[0] - lx[-1]
            gap = g if gap is None else min(gap, g)
    return gap


# --- font plumbing ----------------------------------------------------------

def cmap_add(font, cp, glyph):
    for t in font["cmap"].tables:
        if t.isUnicode() and (cp <= 0xFFFF or t.format in (12, 13)):
            t.cmap[cp] = glyph


def add_glyph(font, name, glyph, advance):
    glyf = font["glyf"]
    if name not in glyf.glyphs:
        font.setGlyphOrder(font.getGlyphOrder() + [name])
    glyf[name] = glyph
    glyph.recalcBounds(glyf)
    font["hmtx"][name] = (round(advance), getattr(glyph, "xMin", 0) if glyph.numberOfContours else 0)


def composite(parts):
    """parts: [(glyph, dx, dy)] or [(glyph, dx, dy, (xx, xy, yx, yy))]."""
    g = Glyph()
    g.numberOfContours = -1
    g.components = []
    for p in parts:
        c = GlyphComponent()
        c.glyphName, c.x, c.y = p[0], round(p[1]), round(p[2])
        c.flags = 0x4  # ROUND_XY_TO_GRID
        if len(p) > 3:
            c.transform = [[p[3][0], p[3][1]], [p[3][2], p[3][3]]]
        g.components.append(c)
    return g


def empty():
    g = Glyph()
    g.numberOfContours = 0
    return g


def outline_glyph(gs, name, transform):
    pen = TTGlyphPen(None)
    gs[name].draw(TransformPen(pen, transform))
    return pen.glyph()


def split_contours(gs, name):
    rp = RecordingPen()
    gs[name].draw(rp)
    out, cur = [], []
    for op, args in rp.value:
        cur.append((op, args))
        if op in ("closePath", "endPath"):
            out.append(cur); cur = []
    return out


def bbox(contours):
    pts = [p for c in contours for _, args in c for p in args]
    return (min(p[0] for p in pts), min(p[1] for p in pts),
            max(p[0] for p in pts), max(p[1] for p in pts))


def replay(contours, pen):
    for c in contours:
        for op, args in c:
            getattr(pen, op)(*args)


def contour_polys(contours):
    pen = _Flatten(None)
    replay(contours, pen)
    return pen.polys


def split_fraction(gs, name):
    """A drawn fraction's contours: (numerator, slash, denominator). The
    slash is the contour as wide as U+2044; the numerator is left of its
    centre."""
    sx0, _, sx1, _ = bbox(split_contours(gs, "fraction"))
    cs = split_contours(gs, name)
    slash = [c for c in cs if abs((bbox([c])[2] - bbox([c])[0]) - (sx1 - sx0)) < 2]
    mid = (bbox(slash)[0] + bbox(slash)[2]) / 2
    rest = [c for c in cs if c not in slash]
    num = [c for c in rest if (bbox([c])[0] + bbox([c])[2]) / 2 < mid]
    return num, slash, [c for c in rest if c not in num]


# --- small figures ----------------------------------------------------------

class Figures:
    """A face's small figures: glyph and raise for numerators and
    denominators, the slash, and the clearances its own fractions use."""
    slash = "fraction"


def bricolage_figures(font):
    """Designer-drawn: X.dnom on the baseline, raised for numerators."""
    f = Figures()
    gs = font.getGlyphSet()
    raise_ = font["glyf"]["uni2153"].components[0].y  # as its own ⅓
    f.num = {d: (DIGITS[d] + ".dnom", raise_) for d in range(10)}
    f.den = {d: (DIGITS[d] + ".dnom", 0) for d in range(10)}
    gaps_ns, gaps_sd = [], []
    for name in ("onehalf", "onequarter", "threequarters", "uni2153"):
        n, s, d = [polys_of(gs, c.glyphName, c.x, c.y) for c in font["glyf"][name].components]
        gaps_ns.append(clearance(n, s))
        gaps_sd.append(clearance(s, d))
    f.gap_ns, f.gap_sd = statistics.median(gaps_ns), statistics.median(gaps_sd)
    return f


def fit_weight(vf_path, target_stem, scale):
    """The variable font's weight whose 1, scaled by `scale`, has the stem.
    Searched from the default weight up to the axis maximum, read from fvar."""
    axis = next(a for a in TTFont(vf_path)["fvar"].axes if a.axisTag == "wght")
    lo, hi = axis.defaultValue, axis.maxValue

    def stem(w):
        inst = instantiateVariableFont(TTFont(vf_path), {"wght": w})
        return runs(polys_of(inst.getGlyphSet(), "one"), "y", STEM_CUT_Y)[0] * scale
    if stem(hi) <= target_stem:
        return hi
    for _ in range(FIT_STEPS):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if stem(mid) < target_stem else (lo, mid)
    return round((lo + hi) / 2)


def atkinson_figures(font, vf_path, log):
    """¹²³ and the ¼'s 4 as drawn; the rest from a heavier instance. Adds
    the superiors it makes (as glyphs, not yet in the cmap)."""
    f = Figures()
    gs = font.getGlyphSet()
    glyf = font["glyf"]
    sup1, one = glyf["uni00B9"], glyf["one"]
    for g in (sup1, one):
        g.recalcBounds(glyf)
    scale = (sup1.yMax - sup1.yMin) / (one.yMax - one.yMin)
    side = font["hmtx"]["uni00B9"][1]            # the superiors' side bearing
    raise_ = round(sup1.yMin - one.yMin * scale)  # the superiors' baseline
    # The designer's fractions are superiors moved down for the numerator
    # and onto the baseline for the denominator, around U+2044.
    num_dy = round(bbox(split_fraction(gs, "onehalf")[0])[1] - sup1.yMin)
    target = runs(polys_of(gs, "uni00B9"), "y", (sup1.yMin + sup1.yMax) / 2)[0]
    weight = fit_weight(vf_path, target, scale)
    log.append(f"figures from wght {weight:g} at scale {scale:.3f} (designer ¹ stem {target})")
    names = {1: "uni00B9", 2: "uni00B2", 3: "uni00B3", 4: "uni2074"}
    four = split_fraction(gs, "onequarter")[2]
    fb = bbox(four)
    pen = TTGlyphPen(None)
    replay(four, TransformPen(pen, (1, 0, 0, 1, side - fb[0], raise_)))
    add_glyph(font, "uni2074", pen.glyph(), fb[2] - fb[0] + 2 * side)
    igs = instantiateVariableFont(TTFont(vf_path), {"wght": weight}).getGlyphSet()
    for d, cp in ((0, 0x2070), (5, 0x2075), (6, 0x2076), (7, 0x2077), (8, 0x2078), (9, 0x2079)):
        xs = [x for poly in polys_of(igs, DIGITS[d]) for x, _ in poly]
        names[d] = "uni%04X" % cp
        g = outline_glyph(igs, DIGITS[d], (scale, 0, 0, scale, side - min(xs) * scale, raise_))
        add_glyph(font, names[d], g, (max(xs) - min(xs)) * scale + 2 * side)
    f.sup_names = names
    f.num = {d: (names[d], num_dy) for d in range(10)}
    f.den = {d: (names[d], -raise_) for d in range(10)}
    gaps_ns, gaps_sd = [], []
    for name in ("onehalf", "onequarter", "threequarters"):
        n, s, d = [contour_polys(c) for c in split_fraction(gs, name)]
        gaps_ns.append(clearance(n, s))
        gaps_sd.append(clearance(s, d))
    f.gap_ns, f.gap_sd = statistics.median(gaps_ns), statistics.median(gaps_sd)
    return f


def add_fractions(font, f, added):
    """Numerator, slash, denominator, spaced by the face's own clearances."""
    cmap = font.getBestCmap()
    gs = font.getGlyphSet()
    adv = font["hmtx"]
    left = lambda polys: min(p[0] for poly in polys for p in poly)
    right = lambda polys: max(p[0] for poly in polys for p in poly)
    for cp, (num, den) in sorted(FRACTIONS.items()):
        if cp in cmap:
            continue
        parts, num_polys, x = [], [], 0
        for ch in num:
            g, dy = f.num[int(ch)]
            parts.append((g, x, dy))
            num_polys += polys_of(gs, g, x, dy)
            x += adv[g][0]
        s_dx = right(num_polys) - left(polys_of(gs, f.slash))
        s_dx += f.gap_ns - clearance(num_polys, polys_of(gs, f.slash, s_dx, 0))
        parts.append((f.slash, s_dx, 0))
        end = s_dx + adv[f.slash][0]
        if den:
            sp = polys_of(gs, f.slash, s_dx, 0)
            g, dy = f.den[int(den[0])]
            x = right(sp)
            x += f.gap_sd - clearance(sp, polys_of(gs, g, x, dy))
            for ch in den:
                g, dy = f.den[int(ch)]
                parts.append((g, x, dy))
                x += adv[g][0]
            end = x
        name = "uni%04X" % cp
        add_glyph(font, name, composite(parts), end)
        cmap_add(font, cp, name)
        added.append(cp)


# --- Latin with one accent --------------------------------------------------

def mark_anchors(font):
    """GPOS mark-to-base anchors: {mark: (key, x, y)}, {key: {base: (x, y)}}."""
    marks, bases = {}, {}
    gpos = font["GPOS"].table
    for li, lk in enumerate(gpos.LookupList.Lookup):
        for st in lk.SubTable:
            st = getattr(st, "ExtSubTable", st)
            if getattr(st, "LookupType", lk.LookupType) != 4 or not hasattr(st, "BaseCoverage"):
                continue
            for g, rec in zip(st.MarkCoverage.glyphs, st.MarkArray.MarkRecord):
                marks.setdefault(g, ((li, rec.Class), rec.MarkAnchor.XCoordinate, rec.MarkAnchor.YCoordinate))
            for g, rec in zip(st.BaseCoverage.glyphs, st.BaseArray.BaseRecord):
                for cls, a in enumerate(rec.BaseAnchor):
                    if a is not None:
                        bases.setdefault((li, cls), {}).setdefault(g, (a.XCoordinate, a.YCoordinate))
    return marks, bases


def add_dot_below(font, marks, bases):
    """Atkinson has no U+0323: its dot above, moved under the baseline."""
    cmap = font.getBestCmap()
    if 0x0323 in cmap or 0x0307 not in cmap or 0x0326 not in cmap:
        return
    glyf = font["glyf"]
    dot = cmap[0x0307]
    glyf[dot].recalcBounds(glyf)
    xh = font["OS/2"].sxHeight
    m_key, mx, my = marks[dot]
    above = bases[m_key]["x"][1] if "x" in bases[m_key] else xh
    # Mirror the dot's clearance over the x-height under the baseline.
    clear = glyf[dot].yMin + (above - my) - xh
    dy = -clear - glyf[dot].yMax
    add_glyph(font, "uni0323", composite([(dot, 0, dy)]), 0)
    cmap_add(font, 0x0323, "uni0323")
    # Give it the comma accent's bottom anchor, centred like the dot above.
    c_key = marks[cmap[0x0326]][0]
    marks["uni0323"] = (c_key, mx, 0)
    gdef = font["GDEF"].table
    if gdef.GlyphClassDef:
        gdef.GlyphClassDef.classDefs["uni0323"] = 3


def borrow_anchors(font, marks, bases):
    """Give a mark with no GPOS anchor one from a letter the face already
    builds with it: the base's anchor minus the mark's offset there, in the
    class the other marks on that side of the base use."""
    glyf = font["glyf"]
    for g in font.getGlyphOrder():
        gl = glyf[g]
        if not gl.isComposite() or len(gl.components) != 2:
            continue
        base, mark = gl.components
        if mark.glyphName in marks or base.x or base.y:
            continue
        top = mark.y >= 0
        for key, anchored in bases.items():
            sides = [m for m, v in marks.items() if v[0] == key and (v[2] > 0) == top]
            if base.glyphName in anchored and sides:
                bx, by = anchored[base.glyphName]
                marks[mark.glyphName] = (key, bx - mark.x, by - mark.y)
                break
    # A grave with neither takes the acute's anchor, mirrored: same class,
    # same height over the mark's foot, the same offset from its centre.
    for mark, twin in (("gravecomb", "acutecomb"), ("gravecomb.case", "acutecomb.case")):
        if mark in glyf.glyphs and mark not in marks and twin in marks:
            for g in (mark, twin):
                glyf[g].recalcBounds(glyf)
            m, t = glyf[mark], glyf[twin]
            key, tx, ty = marks[twin]
            mid_m, mid_t = (m.xMin + m.xMax) / 2, (t.xMin + t.xMax) / 2
            marks[mark] = (key, mid_m - (tx - mid_t), m.yMin + (ty - t.yMin))


def add_latin(font, added):
    """Returns the letters it couldn't build, with the reason."""
    marks, bases = mark_anchors(font)
    borrow_anchors(font, marks, bases)
    add_dot_below(font, marks, bases)
    cmap = font.getBestCmap()
    glyf = font["glyf"]
    adv = font["hmtx"]
    # A capital takes a mark's .case variant only where the face's own
    # capitals do (Atkinson's use the plain marks).
    cap_variant = {}
    for cp, g in cmap.items():
        if unicodedata.category(chr(cp)) == "Lu" and glyf[g].isComposite():
            for c in glyf[g].components[1:]:
                if c.glyphName.endswith(".case"):
                    cap_variant[c.glyphName[:-5]] = c.glyphName
    skipped = []
    for cp in expected_latin(cmap):
        if cp in cmap:
            continue
        nfd = unicodedata.normalize("NFD", chr(cp))
        base, mark = cmap[ord(nfd[0])], cmap[ord(nfd[1])]
        if unicodedata.category(chr(cp)) == "Lu":
            mark = cap_variant.get(mark, mark)
        if mark not in marks:
            skipped.append((cp, f"no anchor for {mark}"))
            continue
        key, mx, my = marks[mark]
        top = my > 0
        if top and nfd[0] in "ij":
            dotless = cmap.get(0x0131 if nfd[0] == "i" else 0x0237)
            if dotless and dotless in bases.get(key, {}):
                base = dotless
        if base not in bases.get(key, {}):
            skipped.append((cp, f"{base} has no anchor for {mark}"))
            continue
        bx, by = bases[key][base]
        name = "uni%04X" % cp
        add_glyph(font, name, composite([(base, 0, 0), (mark, bx - mx, by - my)]),
                  adv[base][0])
        cmap_add(font, cp, name)
        added.append(cp)
    return skipped


# --- arrows, aliases, spaces ------------------------------------------------

def add_arrows(font, added):
    """Atkinson: ← from its minus (shaft) and ‹ (head); → ↑ ↓ are it turned,
    the side arrows on the minus's axis and the upright ones on the caps."""
    cmap = font.getBestCmap()
    if all(cp in cmap for cp in ARROWS):
        return
    glyf = font["glyf"]
    minus, head = cmap[0x2212], cmap[0x2039]
    for g in (minus, head):
        glyf[g].recalcBounds(glyf)
    m, h = glyf[minus], glyf[head]
    side = font["hmtx"][minus][1]
    # The shaft starts inside the head's tip so the two read as one stroke.
    stroke = runs(polys_of(font.getGlyphSet(), head), "y", (h.yMin + h.yMax) / 2 + OFF_POINT)[0]
    axis = (m.yMin + m.yMax) / 2
    shaft_dx = side + stroke / 2 - m.xMin
    left = [(head, side - h.xMin, axis - (h.yMin + h.yMax) / 2), (minus, shaft_dx, 0)]
    end = shaft_dx + m.xMax
    c = ((side + end) / 2, axis)
    upright = (h.yMax - h.yMin) + 2 * side
    C = (upright / 2, font["OS/2"].sCapHeight / 2)
    # A part at offset d turned by R about c, landing c on C: offset R(d - c) + C.
    turns = {
        0x2190: (lambda v: v, (1, 0, 0, 1), c, end + side),
        0x2192: (lambda v: (-v[0], -v[1]), (-1, 0, 0, -1), c, end + side),
        0x2191: (lambda v: (v[1], -v[0]), (0, -1, 1, 0), C, upright),
        0x2193: (lambda v: (-v[1], v[0]), (0, 1, -1, 0), C, upright),
    }
    for cp in ARROWS:
        if cp in cmap:
            continue
        rot, mat, centre, width = turns[cp]
        parts = []
        for g, dx, dy in left:
            r = rot((dx - c[0], dy - c[1]))
            parts.append((g, r[0] + centre[0], r[1] + centre[1], mat))
        name = "uni%04X" % cp
        add_glyph(font, name, composite(parts), width)
        cmap_add(font, cp, name)
        added.append(cp)


def add_aliases(font, added):
    cmap = font.getBestCmap()
    for cp, sources in ALIASES.items():
        if cp in cmap:
            continue
        for s in sources:
            if s in cmap:
                cmap_add(font, cp, cmap[s])
                added.append(cp)
                break


def add_spaces(font, added):
    upm = font["head"].unitsPerEm
    for cp, w in SPACES.items():
        cmap = font.getBestCmap()
        if cp in cmap:
            continue
        adv = font["hmtx"][cmap[w]][0] if isinstance(w, int) else round(upm * w)
        name = "uni%04X" % cp
        add_glyph(font, name, empty(), adv)
        cmap_add(font, cp, name)
        added.append(cp)
    cmap = font.getBestCmap()
    if any(cp not in cmap for cp in ZERO_WIDTH):
        name = cmap.get(0x200B, "uni200B")
        if name not in font["glyf"].glyphs:
            add_glyph(font, name, empty(), 0)
        for cp in ZERO_WIDTH:
            if cp not in cmap:
                cmap_add(font, cp, name)
                added.append(cp)


# --- driver -----------------------------------------------------------------

def build(name):
    font = TTFont(CACHE / name, recalcTimestamp=False)
    added, log = [], []
    if name.startswith("Bricolage"):
        figs = bricolage_figures(font)
    else:
        figs = atkinson_figures(font, CACHE / "AtkinsonHyperlegibleNext-VF.ttf", log)
        cmap = font.getBestCmap()
        for d, g in figs.sup_names.items():
            cp = [c for c, v in SUPERIORS.items() if v == d][0]
            if cp not in cmap:
                cmap_add(font, cp, g)
                added.append(cp)
    log.append(f"clearances numerator-slash {figs.gap_ns:.0f}, slash-denominator {figs.gap_sd:.0f}")
    add_fractions(font, figs, added)
    skipped = add_latin(font, added)
    add_arrows(font, added)
    add_aliases(font, added)
    add_spaces(font, added)
    for rec in font["name"].names:
        if rec.nameID == 5 and VERSION_NOTE not in rec.toUnicode():
            rec.string = rec.toUnicode() + VERSION_NOTE
    before = (CACHE / name).stat().st_size
    OUT.mkdir(parents=True, exist_ok=True)
    font.save(OUT / name)
    after = (OUT / name).stat().st_size
    print(f"{name}: +{len(added)} codepoints, {before} -> {after} bytes")
    log.append(f"Latin letters skipped: {len(skipped)}"
               + "".join(f"; {chr(cp)} ({why})" for cp, why in skipped))
    for line in log:
        print("  " + line)
    print("  " + "".join(chr(c) if unicodedata.category(chr(c))[0] not in "CZ" else "·" for c in sorted(added)))


def stems(font):
    """Face stem, the designer's small-figure stem, and the composed ones."""
    gs = font.getGlyphSet()
    cmap = font.getBestCmap()
    P = lambda g: polys_of(gs, g)
    face_v = runs(P("l"), "y", FACE_STEM_Y)[0]
    face_h = runs(P("H"), "x", font["hmtx"]["H"][0] / 2)[0]
    sup1 = cmap[0x00B9]
    g1 = font["glyf"][sup1]; g1.recalcBounds(font["glyf"])
    mid = (g1.yMin + g1.yMax) / 2
    designer = runs(P(sup1), "y", mid)[0]
    two = cmap[0x00B2]
    designer_h = runs(P(two), "x", (font["glyf"][two].xMin + font["glyf"][two].xMax) / 2)
    # Composed in Atkinson (designer's in Bricolage): ⁰'s sides, ⁸'s
    # horizontals at its centre line (Atkinson's 0 is slashed).
    z, e = cmap[0x2070], cmap[0x2078]
    for g in (z, e):
        font["glyf"][g].recalcBounds(font["glyf"])
    gz, ge = font["glyf"][z], font["glyf"][e]
    zero_v = runs(P(z), "y", (gz.yMin + gz.yMax) / 2 + OFF_POINT)
    zero_v = [zero_v[0], zero_v[-1]]
    eight_h = runs(P(e), "x", (ge.xMin + ge.xMax) / 2 + OFF_POINT)
    slash = runs(P(cmap[0x2044]), "y", SLASH_CUT_Y)[0]
    return (f"face l {face_v}, H bar {face_h}, slash (horizontal cut) {slash} | "
            f"designer ¹ stem {designer}, ² horizontals {designer_h} | "
            f"small ⁰ sides {zero_v}, ⁸ horizontals {eight_h}")


def expected_latin(cmap):
    """Latin letters with one accent whose base and mark the face maps."""
    out = []
    for cp in LATIN:
        nfd = unicodedata.normalize("NFD", chr(cp))
        if len(nfd) == 2 and ord(nfd[0]) in cmap and ord(nfd[1]) in cmap:
            out.append(cp)
    return out


def missing(cmap):
    """What a face lacks of REQUIRED and expected_latin(), as codepoints."""
    return [cp for cp in REQUIRED + expected_latin(cmap) if cp not in cmap]


def check():
    fails = 0
    for name in FACES:
        font = TTFont(OUT / name)
        cmap = font.getBestCmap()
        gaps = missing(cmap)
        status = "ok" if not gaps else "MISSING " + " ".join("U+%04X" % c for c in gaps)
        fails += bool(gaps)
        print(f"{name}: {len(REQUIRED)} required + {len(expected_latin(cmap))} Latin, {status}")
        print("  " + stems(font))
    return 1 if fails else 0


def main():
    if "--check" in sys.argv:
        return check()
    fetch()
    for name in FACES:
        build(name)
    return check()


if __name__ == "__main__":
    sys.exit(main())
