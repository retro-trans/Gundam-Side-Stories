"""List and export the pictures inside the game's .fpk packs.

    py -3.11 tools/ui_textures.py list
    py -3.11 tools/ui_textures.py sheet OUT_DIR [REGEX]
"""
from pathlib import Path
import argparse
import re
import struct

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
GAME = ROOT / "work/source/game"


def fpk_files(data):
    """Return [(name, offset, size)] of an FPK pack; offsets are absolute."""
    magic, count, table, start = struct.unpack_from(">4sIII", data)
    if magic != b"FPK\0" or table != 16:
        raise ValueError("not an FPK pack")
    files = []
    for i in range(count):
        name, offset, size, stored, _ = struct.unpack_from(">64sIIII", data, table + 80 * i)
        if size > stored or start + offset + size > len(data):
            raise ValueError("unexpected FPK entry")
        files.append((name.split(b"\0")[0].decode(), start + offset, size))
    return files


def decode_gtf(gtf):
    """Decode the top mipmap of a GTF texture to RGBA."""
    data_offset, = struct.unpack_from(">I", gtf, 16)
    fmt, mips, dim, cube, remap, w, h, depth, loc, pad, pitch = struct.unpack_from(">BBBBIHHHBBI", gtf, 24)
    linear, kind, body = bool(fmt & 0x20), fmt & 0x9F, gtf[data_offset:]
    if kind in (0x86, 0x87, 0x88):
        n = {0x86: 1, 0x87: 2, 0x88: 3}[kind]
        size = ((w + 3) // 4) * ((h + 3) // 4) * (8 if n == 1 else 16)
        return Image.frombytes("RGBA", (w, h), body[:size], "bcn", (n, "DXT%d" % (1 if n == 1 else 2 * n - 1)))
    if kind == 0x85:
        if linear:
            return Image.frombytes("RGBA", (w, h), body[:pitch * h], "raw", "ARGB", pitch)
        lw, lh = w.bit_length() - 1, h.bit_length() - 1
        out = bytearray(w * h * 4)
        for y in range(h):
            for x in range(w):
                i = bit = 0
                for b in range(max(lw, lh)):
                    if b < lw:
                        i |= (x >> b & 1) << bit; bit += 1
                    if b < lh:
                        i |= (y >> b & 1) << bit; bit += 1
                a, r, g, bl = body[i * 4:i * 4 + 4]
                out[(y * w + x) * 4:(y * w + x) * 4 + 4] = bytes((r, g, bl, a))
        return Image.frombytes("RGBA", (w, h), bytes(out))
    raise ValueError(f"format {fmt:#x}")


def pictures(name_filter=""):
    for path in sorted(GAME.rglob("*")):
        rel = path.relative_to(GAME).as_posix()
        if path.suffix not in (".fpk", ".gtf") or not re.search(name_filter, rel) or rel.startswith("font/"):
            continue
        data = path.read_bytes()
        if path.suffix == ".gtf":
            yield rel, "", data
            continue
        for name, offset, size in fpk_files(data):
            if name.endswith(".gtf"):
                yield rel, name, data[offset:offset + size]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("action", choices=("list", "sheet"))
    p.add_argument("out", nargs="?", type=Path)
    p.add_argument("filter", nargs="?", default="")
    a = p.parse_args()
    if a.action == "list":
        for rel, name, gtf in pictures(a.filter):
            fmt, = struct.unpack_from(">B", gtf, 24)
            print(rel, name, "%dx%d" % struct.unpack_from(">HH", gtf, 32), hex(fmt))
        return
    a.out.mkdir(parents=True, exist_ok=True)
    seen, tiles = set(), []
    for rel, name, gtf in pictures(a.filter):
        if gtf in seen:
            continue
        seen.add(gtf)
        try:
            image = decode_gtf(gtf)
        except (ValueError, struct.error) as error:
            print("skipped", rel, name, error)
            continue
        bg = Image.new("RGBA", image.size, (70, 70, 90, 255))
        image = Image.alpha_composite(bg, image)
        image.thumbnail((320, 220))
        tiles.append((f"{Path(rel).stem}/{Path(name).stem}", image))
    # shelf packing: similar heights share a row
    tiles.sort(key=lambda t: (-t[1].height, t[0]))
    page, x, y, row, n = None, 0, 0, 0, 0
    for label, image in tiles + [("", None)]:
        if image is not None:
            width = max(image.width, 7 * min(len(label), 24)) + 6
            if x + width > 1900:
                x, y, row = 0, y + row, 0
        if page is None or image is None or y + image.height + 16 > 1500:
            if page is not None:
                page.save(a.out / f"sheet-{n:03d}.png")
                n += 1
            if image is None:
                break
            page = Image.new("RGB", (1900, 1500), "black")
            x = y = row = 0
        page.paste(image.convert("RGB"), (x, y + 12))
        ImageDraw.Draw(page).text((x, y), label[-24:], fill="yellow")
        x, row = x + width, max(row, image.height + 16)
    print(len(tiles), "pictures")


if __name__ == "__main__":
    main()
