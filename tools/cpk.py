"""Read CRI CPK archives directly from the disc image, without unpacking the disc.

    py -3.11 tools/cpk.py <iso-or-cpk> [--member PS3_GAME/USRDIR/ps3_game.cpk] [--list] [--include GLOB]
                          [--extract DIR --write]
"""
import argparse
from fnmatch import fnmatchcase
from pathlib import Path
import struct

import ps3_disc

ZERO, CONSTANT, PERROW = 0x10, 0x30, 0x50
TYPES = {0: ">B", 1: ">b", 2: ">H", 3: ">h", 4: ">I", 5: ">i", 6: ">Q", 7: ">q", 8: ">f", 9: ">d"}


class UTF:
    """One @UTF table. `cells` keeps the absolute position of every per-row value."""

    def __init__(self, buf):
        if buf[:4] != b"@UTF":
            raise ValueError("Not an @UTF table (it may be encrypted)")
        self.buf = buf
        rows, strings, data, name, ncol, rowlen, nrow = struct.unpack_from(">IIIIHHI", buf, 8)
        self._s, self._d = 8 + strings, 8 + data
        self.name = self.string(name)
        self.columns, self.rows, self.cells = [], [], {}
        p = 0x20
        for _ in range(ncol):
            flags, off = struct.unpack_from(">BI", buf, p)
            p += 5
            const = None
            if flags & 0xF0 == CONSTANT:
                const, p = self.value(p, flags & 15)
            self.columns.append((self.string(off), flags, const))
        for r in range(nrow):
            p = 8 + rows + r * rowlen
            row = {}
            for col, flags, const in self.columns:
                if flags & 0xF0 == PERROW:
                    self.cells[r, col] = p, flags & 15
                    row[col], p = self.value(p, flags & 15)
                else:
                    row[col] = const
            self.rows.append(row)

    def string(self, off):
        start = self._s + off
        return self.buf[start:self.buf.index(b"\0", start)].decode("utf-8")

    def value(self, p, kind):
        if kind == 0xA:
            return self.string(struct.unpack_from(">I", self.buf, p)[0]), p + 4
        if kind == 0xB:
            off, n = struct.unpack_from(">II", self.buf, p)
            return self.buf[self._d + off:self._d + off + n], p + 8
        fmt = TYPES[kind]
        return struct.unpack_from(fmt, self.buf, p)[0], p + struct.calcsize(fmt)


def decompress(src):
    """CRILAYLA: LZ whose bits and output both run back to front."""
    usize, dsize = struct.unpack_from("<II", src, 8)
    out = bytearray(usize)
    # Bits are consumed from the top of the last byte downwards.
    chunk, have, pos = 0, 0, 16 + dsize

    def take(n):
        nonlocal chunk, have, pos
        while have < n:
            pos -= 1
            chunk = (chunk << 8 | src[pos]) & 0xFFFFFFFF
            have += 8
        have -= n
        return chunk >> have & ((1 << n) - 1)

    o = usize
    while o > 0:
        if take(1):
            dist = take(13) + 3
            n = 3
            for width in (2, 3, 5, 8):
                d = take(width)
                n += d
                if d != (1 << width) - 1:
                    break
            else:
                while d == 255:
                    d = take(8)
                    n += d
            for _ in range(min(n, o)):
                o -= 1
                out[o] = out[o + dist]
        else:
            o -= 1
            out[o] = take(8)
    return src[16 + dsize:16 + dsize + 256] + bytes(out)


class CPK:
    def __init__(self, path, member=None):
        self.stream = open(path, "rb")
        self.base = 0
        if member:
            root, enc = ps3_disc.volume_root(self.stream)
            files = dict(ps3_disc.logical_files(ps3_disc.walk(self.stream, root, enc)))
            extents = files[member]
            for a, b in zip(extents, extents[1:]):
                if a.sector + a.size // 2048 != b.sector:
                    raise ValueError(f"{member} is not stored contiguously")
            self.base, self.size = extents[0].sector * 2048, sum(e.size for e in extents)
        self.header = self.table(0, b"CPK ")
        h = self.h = self.header.rows[0]
        if not h.get("TocOffset"):
            raise ValueError("This CPK has no TOC")
        self.toc = self.table(h["TocOffset"], b"TOC ")
        start = min(h["TocOffset"], h["ContentOffset"])
        self.entries = {}
        for i, r in enumerate(self.toc.rows):
            path = "/".join(filter(None, (r["DirName"], r["FileName"])))
            if path in self.entries:
                raise ValueError(f"Duplicate path {path}")
            self.entries[path] = dict(row=i, offset=start + r["FileOffset"], size=r["FileSize"],
                                      extract=r["ExtractSize"], id=r.get("ID"))

    def at(self, offset, size):
        self.stream.seek(self.base + offset)
        data = self.stream.read(size)
        if len(data) != size:
            raise ValueError(f"Truncated read at {offset:#x}")
        return data

    def table(self, offset, magic):
        head = self.at(offset, 16)
        if head[:4] != magic:
            raise ValueError(f"Expected {magic} at {offset:#x}")
        return UTF(self.at(offset + 16, struct.unpack_from("<Q", head, 8)[0]))

    def raw(self, path):
        e = self.entries[path]
        return self.at(e["offset"], e["size"])

    def read(self, path):
        data = self.raw(path)
        return decompress(data) if data[:8] == b"CRILAYLA" else data


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("source", type=Path)
    ap.add_argument("--member")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--include", action="append", default=[])
    ap.add_argument("--extract", type=Path)
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()
    cpk = CPK(a.source, a.member)
    chosen = [p for p in cpk.entries if not a.include or any(fnmatchcase(p, g) for g in a.include)]
    print({k: v for k, v in cpk.h.items() if v and not isinstance(v, bytes)})
    print(len(chosen), "of", len(cpk.entries), "files")
    if a.list:
        for p in chosen:
            e = cpk.entries[p]
            print(f"{e['offset']:#011x} {e['size']:10d} {e['extract']:10d} {p}")
    if a.extract and a.write:
        for p in chosen:
            dest = a.extract / p
            if ".." in Path(p).parts or Path(p).is_absolute() or ":" in p:
                raise ValueError(f"Unsafe path {p}")
            dest.parent.mkdir(parents=True, exist_ok=True)
            with dest.open("xb") as f:
                f.write(cpk.read(p))


if __name__ == "__main__":
    main()
