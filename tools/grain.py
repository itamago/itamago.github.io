"""Grain of the paper of the site : assets/site/grain.png, a tile of specks of ink, almost transparent.

    py -3 tools/grain.py [spread]     # spread of the opacity of the specks, in 255ths (default 2.8)

Laid over the paper and the large surfaces (site.css), each speck darkens its pixel by its opacity : a level or two of
255, the same on every background, a level on average. Python 3, standard library ; the same seed writes the same file.
"""
import os
import random
import struct
import sys
import zlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(ROOT, "assets", "site", "grain.png")
SIZE = 128
INK  = (0x24, 0x21, 0x1D)


def chunk(kind, data):
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)


def main():
    spread = float(sys.argv[1]) if len(sys.argv) > 1 else 2.8
    rng    = random.Random(1880770)
    rows   = bytearray()
    for _ in range(SIZE):
        rows.append(0)                                          # No filter
        for _ in range(SIZE):
            alpha = max(0, min(255, round(rng.gauss(0.0, spread))))   # Half the pixels clear, the others a speck
            rows += bytes(INK) + bytes([alpha])
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", SIZE, SIZE, 8, 6, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(rows), 9)) + chunk(b"IEND", b""))
    with open(PATH, "wb") as file:
        file.write(png)
    print("assets/site/grain.png  %d x %d, spread %.1f, %.1f KB" % (SIZE, SIZE, spread, len(png) / 1024))


if __name__ == "__main__":
    main()
