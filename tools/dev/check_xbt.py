#!/usr/bin/env python3
"""Checks that a packed Textures.xbt holds every file of the media folder it
was made from, at its size, since the packer skips what it can't read. The
.apng files it has no reader for, and licences, ship loose. The layout is
CXBTFReader::Open's, in Kodi's xbmc/guilib/XBTFReader.cpp.
Run: python3 tools/dev/check_xbt.py Textures.xbt skin.next/media
"""
import struct
import sys
from pathlib import Path

LOOSE = (".apng", ".txt")
PATH_LENGTH = 256   # CXBTFFile::MaximumPathLength
FRAME = struct.Struct("<IIIQQIQ")   # width, height, format, packed, unpacked, duration, offset


def packed(xbt):
    """The size of each image in xbt, by its path."""
    data = xbt.read_bytes()
    count, = struct.unpack_from("<I", data, 5)   # after "XBTF" and the version
    at, images = 9, {}
    for _ in range(count):
        path = data[at:at + PATH_LENGTH].split(b"\0")[0].decode().replace("\\", "/")
        _loop, frames = struct.unpack_from("<II", data, at + PATH_LENGTH)
        at += PATH_LENGTH + 8
        images[path.lower()] = FRAME.unpack_from(data, at)[:2]
        at += frames * FRAME.size
    return images


def png_size(path):
    head = path.read_bytes()[:24]
    return struct.unpack(">II", head[16:24]) if head[:4] == b"\x89PNG" else None


def main():
    images = packed(Path(sys.argv[1]))
    media = Path(sys.argv[2])
    files = {p.relative_to(media).as_posix().lower(): p for p in media.rglob("*")
             if p.is_file() and p.suffix not in LOOSE}
    failures = [f"not packed: {f}" for f in sorted(files.keys() - images.keys())]
    failures += [f"packed from nowhere: {f}" for f in sorted(images.keys() - files.keys())]
    failures += [f"packed at {images[f]}, not {size}: {f}" for f in sorted(files.keys() & images.keys())
                 if (size := png_size(files[f])) and size != images[f]]
    for f in failures:
        print(f"FAIL {f}")
    print("xbt: ok" if not failures else f"xbt: {len(failures)} failed")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
