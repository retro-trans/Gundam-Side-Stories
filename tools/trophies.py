"""Build the optional English trophy list (RPCS3 only).

    py -3.11 tools/trophies.py OUT.TRP

The trophy list carries Sony's signature over its text. A console refuses an edited list, so this file is
never part of the main patch. RPCS3 does not check the signature.
"""
import html
import json
from pathlib import Path
import re
import struct
import sys

ROOT = Path(__file__).resolve().parent.parent
STOCK = ROOT / "work/source/disc/BLJS10270/PS3_GAME/TROPDIR/NPWR06202_00/TROPHY.TRP"
ENTRY = struct.Struct(">32sQQ16s")


def translate(xml, texts):
    xml = re.sub(r"<title-detail>.*?</title-detail>",
                 "<title-detail>" + texts["title-detail"] + "</title-detail>", xml)

    def one(m):
        name, detail = texts[m[1]]
        block = re.sub(r"<name>.*?</name>", lambda _: f"<name>{html.escape(name, False)}</name>", m[0], flags=re.S)
        return re.sub(r"<detail>.*?</detail>", lambda _: f"<detail>{html.escape(detail, False)}</detail>",
                      block, flags=re.S)
    return re.sub(r'<trophy id="(\d+)".*?</trophy>', one, xml, flags=re.S)


def files(data):
    count, = struct.unpack_from(">I", data, 16)
    for i in range(count):
        name, offset, size, extra = ENTRY.unpack_from(data, 64 + 64 * i)
        yield name.rstrip(b"\0").decode(), data[offset:offset + size], extra


def main():
    stock = STOCK.read_bytes()
    texts = json.loads((ROOT / "work/translation/en/trophies.json").read_text("utf-8"))
    count, = struct.unpack_from(">I", stock, 16)
    table, body, where = b"", b"", 64 + 64 * count
    for name, data, extra in files(stock):
        if name.endswith(".SFM"):
            data = translate(data.decode("utf-8"), texts).encode("utf-8")
        table += ENTRY.pack(name.encode(), where, len(data), extra)
        data += bytes(-len(data) % 16)
        body += data
        where += len(data)
    out = bytearray(stock[:64] + table + body)
    struct.pack_into(">Q", out, 8, len(out))
    old, new = list(files(stock)), list(files(out))
    if [(n, d) for n, d, _ in old if n.endswith(".PNG")] != [(n, d) for n, d, _ in new if n.endswith(".PNG")]:
        sys.exit("Trophy pictures changed")
    left = [n for n, d, _ in new if n.endswith(".SFM") and re.search("[ぁ-んァ-ヶ一-龥]", d.decode("utf-8"))]
    if left:
        sys.exit(f"Japanese left in {left}")
    Path(sys.argv[1]).write_bytes(out)
    print(len(new), "files,", len(texts) - 1, "trophies,", len(out), "bytes")


if __name__ == "__main__":
    main()
