"""Read, extend and write the game's proportional fonts (.pgf metrics + .gtf 8-bit linear atlas)."""
from dataclasses import dataclass
from pathlib import Path
import struct

from PIL import Image

RECORD = struct.Struct(">IHBBbbBBHH")   # UTF-8 bytes as a number, code point, w, h, x bearing, y bearing, advance, 0, u, v


def utf8_key(ch):
    return int.from_bytes(ch.encode("utf-8"), "big")


@dataclass
class Glyph:
    image: Image.Image      # 8-bit coverage
    x: int                  # left bearing
    y: int                  # rows from the baseline up to the glyph top
    advance: int


class Font:
    def __init__(self, stem):
        stem = Path(stem)
        self.head = stem.with_suffix(".pgf").read_bytes()[:32]
        pgf, self.gtf = stem.with_suffix(".pgf").read_bytes(), stem.with_suffix(".gtf").read_bytes()
        start, count = struct.unpack_from(">HH", pgf, 4)
        self.w, self.h = struct.unpack_from(">HH", self.gtf, 0x20)
        if start != 32 or len(pgf) != 32 + 16 * count or struct.unpack_from(">HH", pgf, 16) != (self.w, self.h):
            raise ValueError(f"{stem}: unexpected PGF layout")
        if self.gtf[0x18] != 0xA1 or struct.unpack_from(">I", self.gtf, 0x28)[0] != self.w:
            raise ValueError(f"{stem}: expected a linear 8-bit texture")
        self.records = [list(RECORD.unpack_from(pgf, 32 + 16 * i)) for i in range(count)]
        codes = [r[0] for r in self.records]
        if codes != sorted(set(codes)) or any(r[0] != utf8_key(chr(r[1])) or r[7] for r in self.records):
            raise ValueError(f"{stem}: records are not sorted by UTF-8 key")
        self.atlas = Image.frombytes("L", (self.w, self.h), self.gtf[128:128 + self.w * self.h])
        self.index = {chr(r[1]): r for r in self.records}
        self.new = {}

    def __contains__(self, ch):
        return ch in self.index or ch in self.new

    def glyph(self, ch):
        if ch in self.new:
            return self.new[ch]
        _, _, w, h, x, y, adv, _, u, v = self.index[ch]
        return Glyph(self.atlas.crop((u, v, u + w, v + h)), x, y, adv)

    def width(self, text):
        return sum(self.glyph(c).advance for c in text)

    def save(self, stem):
        """Put added glyphs in new columns on the right."""
        records = {r[0]: list(r) for r in self.records}
        # added glyphs go in new columns, tallest first, so no original texel moves
        items = sorted(self.new.items(), key=lambda kv: (-kv[1].image.height, kv[0]))
        placed, u, v, column = [], self.w, 0, 0
        for ch, g in items:
            if v + g.image.height > self.h:
                u, v, column = u + column + 1, 0, 0
            placed.append((ch, g, u, v))
            v += g.image.height + 1
            column = max(column, g.image.width)
        width = (u + column + 4) & ~3 if items else self.w
        atlas = Image.new("L", (width, self.h))
        atlas.paste(self.atlas, (0, 0))
        for ch, g, u, v in placed:
            atlas.paste(g.image, (u, v))
            records[utf8_key(ch)] = [utf8_key(ch), ord(ch), g.image.width, g.image.height, g.x, g.y, g.advance, 0, u, v]
        head = bytearray(self.head)
        struct.pack_into(">H", head, 6, len(records))
        struct.pack_into(">HH", head, 16, width, self.h)
        body = b"".join(RECORD.pack(*records[c]) for c in sorted(records))
        pixels = atlas.tobytes()
        size = (len(pixels) + 127) & ~127
        gtf = bytearray(self.gtf[:128])
        old_total, = struct.unpack_from(">I", gtf, 4)
        for off in (4, 0x14):
            value, = struct.unpack_from(">I", gtf, off)
            struct.pack_into(">I", gtf, off, size if value == old_total and value % 128 == 0 else len(pixels))
        struct.pack_into(">HH", gtf, 0x20, width, self.h)
        struct.pack_into(">I", gtf, 0x28, width)          # pitch
        Path(stem).with_suffix(".pgf").write_bytes(bytes(head) + body)
        Path(stem).with_suffix(".gtf").write_bytes(bytes(gtf) + pixels + bytes(size - len(pixels)))
