#!/usr/bin/env python3
"""Build the Kodi brand variants used by the skin and the web prototype.

Masters live in brand/src (copied from the original artwork). This script
writes SVG variants to brand/ and PNG textures to the skin's media/logo.
Kodi does not load SVG textures, so everything the skin shows is a PNG.

Recolouring in the skin works by tinting white PNGs with `colordiffuse`:
the *-icon layers take the accent colour, the *-type layers take the text
colour of the current light/dark mode. Each pair shares one canvas, so the
two images stack at the same rect and line up exactly.

Requires ImageMagick's `convert` (its internal SVG renderer is enough).
Usage: python3 -I tools/brand/build_logos.py
"""
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "brand" / "src"
OUT_SVG = ROOT / "brand"
OUT_PNG = ROOT / "skin.next" / "media" / "logo"

BRAND_BLUE = "#30aee0"
INK = "#1b1b1b"
WHITE = "#ffffff"
SUPERSAMPLE = 4  # render larger, then downsample for clean edges
ICON_PADDING = 0.04  # margin around the standalone mark, per side, as a share of its size


def layers(svg: str) -> dict:
    """Return the three named paths (logotype, tm, icon) of a master SVG."""
    found = {m.group(1): m.group(0) for m in re.finditer(r'<path id="(\w+)"[^>]*/>', svg)}
    missing = {"logotype", "tm", "icon"} - found.keys()
    if missing:
        sys.exit(f"master SVG is missing layers: {sorted(missing)}")
    return found


def viewbox(svg: str) -> list:
    return [float(v) for v in re.search(r'viewBox="([^"]+)"', svg).group(1).split()]


def compose(vb, paths, fills) -> str:
    """Write a minimal SVG from the chosen layers, each with its own fill."""
    body = "\n".join(
        "  " + re.sub(r'fill="[^"]*"', f'fill="{fills[name]}"', paths[name])
        for name in fills
    )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{" ".join(f"{v:g}" for v in vb)}">\n'
        f"{body}\n</svg>\n"
    )


def render(svg_text: str, out: Path, height: int, trim=False) -> None:
    """Rasterise an SVG to a transparent PNG of the given pixel height."""
    vb = viewbox(svg_text)
    density = 96 * SUPERSAMPLE * height / vb[3]
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "in.svg"
        src.write_text(svg_text)
        cmd = ["convert", "-background", "none", "-density", f"{density:.3f}", str(src)]
        if trim:
            cmd += ["-trim", "+repage"]
        cmd += ["-resize", f"x{height}", "-strip", f"PNG32:{out}"]
        subprocess.run(cmd, check=True)


def bbox(vb, paths, names) -> list:
    """Measure the bounding box of some layers, in viewBox units."""
    svg = compose(vb, paths, {n: "#000000" for n in names})
    scale = 8  # px per unit for the measurement render
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "in.svg"
        src.write_text(svg)
        geo = subprocess.run(
            ["convert", "-background", "none", "-density", str(96 * scale), str(src),
             "-trim", "-format", "%w %h %X %Y", "info:"],
            check=True, capture_output=True, text=True,
        ).stdout.split()
    w, h, x, y = (float(v) for v in geo)
    return [vb[0] + x / scale, vb[1] + y / scale, w / scale, h / scale]


def square(box, pad_ratio=0.0) -> list:
    x, y, w, h = box
    side = max(w, h) * (1 + 2 * pad_ratio)
    return [x + w / 2 - side / 2, y + h / 2 - side / 2, side, side]


def main() -> None:
    OUT_PNG.mkdir(parents=True, exist_ok=True)
    masters = {
        "horizontal": (SRC / "kodi-logo-horizontal.svg").read_text(),
        "vertical": (SRC / "kodi-logo-vertical.svg").read_text(),
    }
    full = {"icon": BRAND_BLUE, "logotype": INK, "tm": INK}
    negative = {"icon": BRAND_BLUE, "logotype": WHITE, "tm": WHITE}

    for kind, svg in masters.items():
        vb, p = viewbox(svg), layers(svg)
        variants = {
            f"kodi-logo-{kind}.svg": compose(vb, p, full),
            f"kodi-logo-{kind}-negative.svg": compose(vb, p, negative),
            f"kodi-logo-{kind}-mono.svg": compose(vb, p, {k: WHITE for k in full}),
        }
        for name, text in variants.items():
            (OUT_SVG / name).write_text(text)

        # Skin textures. Horizontal logos are sized for a top bar, vertical
        # ones for splash and credits screens.
        h = 192 if kind == "horizontal" else 768
        render(variants[f"kodi-logo-{kind}.svg"], OUT_PNG / f"logo-{kind}.png", h)
        render(variants[f"kodi-logo-{kind}-negative.svg"], OUT_PNG / f"logo-{kind}-negative.png", h)
        # Tintable layer pair on a shared canvas.
        render(compose(vb, p, {"icon": WHITE}), OUT_PNG / f"logo-{kind}-icon.png", h)
        render(compose(vb, p, {"logotype": WHITE, "tm": WHITE}), OUT_PNG / f"logo-{kind}-type.png", h)

    # Standalone icon, cropped to a square around the mark.
    svg = masters["horizontal"]
    vb, p = viewbox(svg), layers(svg)
    icon_vb = square(bbox(vb, p, ["icon"]), pad_ratio=ICON_PADDING)
    (OUT_SVG / "kodi-icon.svg").write_text(compose(icon_vb, p, {"icon": BRAND_BLUE}))
    (OUT_SVG / "kodi-icon-mono.svg").write_text(compose(icon_vb, p, {"icon": WHITE}))
    render(compose(icon_vb, p, {"icon": BRAND_BLUE}), OUT_PNG / "icon-color.png", 512)
    render(compose(icon_vb, p, {"icon": WHITE}), OUT_PNG / "icon.png", 512)

    for f in sorted(OUT_SVG.glob("*.svg")) + sorted(OUT_PNG.glob("*.png")):
        print(f.relative_to(ROOT))


if __name__ == "__main__":
    main()
