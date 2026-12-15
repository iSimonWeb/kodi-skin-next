#!/usr/bin/env python3
"""Builds the skin's add-on icon from its master, brand/next-logo.png.

Kodi wants 512 px without transparency. The master's dark gradients span few
8-bit steps, so we shrink in 16 bits and dither down, which keeps them from
banding on a large TV. The noise is seeded: the same master gives the same
icon. Needs ImageMagick: python3 -I tools/brand/build_icon.py
"""
import random
import struct
import subprocess
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
MASTER = REPO / "brand" / "next-logo.png"
OUT = REPO / "skin.next" / "resources" / "icon.png"
SIZE = 512
SEED = 1

raw = subprocess.run(
    ["convert", str(MASTER), "-alpha", "off", "-depth", "16", "-filter", "Lanczos",
     "-resize", f"{SIZE}x{SIZE}", "-depth", "16", "-endian", "LSB", "rgb:-"],
    check=True, capture_output=True).stdout
noise = random.Random(SEED)
pixels = bytes(min(255, int(v / 257 + noise.random()))
               for v in struct.unpack(f"<{len(raw) // 2}H", raw))
subprocess.run(
    ["convert", "-size", f"{SIZE}x{SIZE}", "-depth", "8", "rgb:-",
     "-define", "png:exclude-chunk=tEXt,zTXt,iTXt,tIME", f"PNG24:{OUT}"],
    input=pixels, check=True)
