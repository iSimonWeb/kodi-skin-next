#!/usr/bin/env python3
"""Build the skeleton cards' sweeps: one looping APNG per card shape.

Each is white on alpha at its mask's size (build_masks.sh), cut to the same
rounded shape: a soft diagonal band crosses the card in SWEEP_FRAMES steps,
then an empty frame holds until the next pass. The skin tints it with
colordiffuse over the card's seat (NextCardSkeleton in Includes_Next.xml).
Every shape shares the band's lean, width and speed, so a pass looks the
same on a poster and a landscape card, and the hold pads each loop to
PERIOD_MS, so the shapes keep one cadence.

Kodi animates only files named .gif or .apng, and keeps every frame as a full
RGBA texture: frames cost width x height x 4 bytes each, so keep them few.

Standard library only: the frames are drawn here and written as APNG chunks.
Usage: python3 -I tools/brand/build_skeletons.py
"""
import math
import struct
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "skin.next" / "media" / "next"

# name: (width, height, corner radius), as in build_masks.sh.
SHAPES = {
    "poster216": (216, 324, 14),
    "landscape": (400, 225, 18),
    "square": (250, 250, 14),
    "cast": (160, 160, 80),
}
SWEEP_FRAMES = 12
BAND = 160          # the band's full width across its lean, in px
LEAN = 20           # degrees the band leans from vertical
SPEED = 1000        # px per second along the card's width
PERIOD_MS = 1800    # one loop: the pass plus the hold
PEAK = 1.0          # the band's alpha at its centre


def coverage(i, j, w, h, r):
    """The rounded rect's antialiased coverage of pixel (i, j), as build_masks.sh."""
    qx = abs(i + 0.5 - w / 2) - (w / 2 - r)
    qy = abs(j + 0.5 - h / 2) - (h / 2 - r)
    d = math.hypot(max(qx, 0), max(qy, 0)) + min(max(qx, qy), 0) - r
    return min(max(0.5 - d, 0), 1)


def frame(w, h, r, centre):
    """One RGBA frame, rows prefixed with PNG filter 0: the band at `centre`."""
    slope = math.tan(math.radians(LEAN))
    half = BAND / 2
    rows = bytearray()
    for j in range(h):
        rows.append(0)
        for i in range(w):
            # u runs along the width, sheared by the lean: bottom-left leads.
            t = (i + 0.5 + (h - j - 0.5) * slope - centre) / half
            a = PEAK * 0.5 * (1 + math.cos(math.pi * t)) if abs(t) < 1 else 0
            a *= coverage(i, j, w, h, r) if a else 0
            rows += bytes((255, 255, 255, round(a * 255)))
    return bytes(rows)


def chunk(kind, data):
    return (struct.pack(">I", len(data)) + kind + data
            + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))


def apng(path, w, h, frames):
    """Write frames, a list of (rgba rows, delay in ms), as a looping APNG."""
    out = [b"\x89PNG\r\n\x1a\n",
           chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)),
           chunk(b"acTL", struct.pack(">II", len(frames), 0))]
    seq = 0
    for n, (rows, delay) in enumerate(frames):
        # Each frame replaces the last whole (dispose none, blend source).
        out.append(chunk(b"fcTL", struct.pack(">IIIIIHHBB", seq, w, h, 0, 0,
                                              delay, 1000, 0, 0)))
        seq += 1
        data = zlib.compress(rows, 9)
        if n == 0:
            out.append(chunk(b"IDAT", data))
        else:
            out.append(chunk(b"fdAT", struct.pack(">I", seq) + data))
            seq += 1
    out.append(chunk(b"IEND", b""))
    path.write_bytes(b"".join(out))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for name, (w, h, r) in SHAPES.items():
        # The band enters fully off the left edge and leaves fully off the right.
        travel = w + h * math.tan(math.radians(LEAN)) + BAND
        step = travel / (SWEEP_FRAMES + 1)
        delay = round(step / SPEED * 1000)
        frames = [(frame(w, h, r, -BAND / 2 + (k + 1) * step), delay)
                  for k in range(SWEEP_FRAMES)]
        blank = frame(w, h, r, -BAND)
        frames.append((blank, PERIOD_MS - SWEEP_FRAMES * delay))
        path = OUT / f"{name}_sweep.apng"
        apng(path, w, h, frames)
        print(f"{path.relative_to(ROOT)}: {len(frames)} frames, {delay} ms each, "
              f"{w * h * 4 * len(frames) / 1e6:.2f} MB decoded")


if __name__ == "__main__":
    main()
