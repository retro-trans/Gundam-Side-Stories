"""Put the English system messages into the game program.

    py -3.11 tools/eboot.py                write work/build/disc/PS3_GAME/USRDIR/EBOOT.BIN (debug SELF)
    py -3.11 tools/eboot.py --elf FILE     also write the plain patched ELF

Every message stays at its original address and inside its original space, so no code or pointer changes.
A retail program cannot be signed again, so the result is a debug SELF: RPCS3 and consoles with custom
firmware that accept fSELF files load it; a stock console does not. If a console refuses it, the original
EBOOT.BIN works with the rest of the patch and only these messages stay Japanese.
"""
import argparse
from hashlib import sha1, sha256
import json
from pathlib import Path
import re
import struct

ROOT = Path(__file__).resolve().parent.parent
STOCK_SELF = ROOT / "work/source/disc/BLJS10270/PS3_GAME/USRDIR/EBOOT.BIN"
STOCK_ELF = ROOT / "work/source/eboot/EBOOT.elf"
OUT = ROOT / "work/build/disc/PS3_GAME/USRDIR/EBOOT.BIN"
PROGRAM_HEADER = struct.Struct(">IIQQQQQQ")
ELF_HEADER = struct.Struct(">16sHHIQQQIHHHHHH")
SECTION_HEADER = struct.Struct(">IIQQQQIIQQ")
SELF_HEADER = struct.Struct(">4sIHHI12Q")
SECTION_INFO = struct.Struct(">QQ4I")
SCE_VERSION = struct.Struct(">4IHH3I2Q")
CONTROL = struct.Struct(">IIQ")
VERSION_NAME = b".sceversion\0"


def elf_tables(data):
    ident, kind, machine, _, _, phoff, shoff, _, size, phsize, phnum, shsize, shnum, names = ELF_HEADER.unpack_from(data)
    if (ident[:7], kind, machine, size, phsize, shsize) != (
        b"\x7fELF\x02\x02\x01", 2, 21, ELF_HEADER.size, PROGRAM_HEADER.size, SECTION_HEADER.size
    ):
        raise ValueError("Expected a big-endian PPU executable")
    if not size <= phoff <= phoff + phnum * phsize <= len(data) or not 0 < names < shnum:
        raise ValueError("Invalid ELF program headers or section name index")
    if not size <= shoff <= shoff + shnum * shsize <= len(data):
        raise ValueError("Invalid ELF section headers")
    programs = [PROGRAM_HEADER.unpack_from(data, phoff + i * phsize) for i in range(phnum)]
    sections = [SECTION_HEADER.unpack_from(data, shoff + i * shsize) for i in range(shnum)]
    if any(offset + filesize > len(data) for _, _, offset, _, _, filesize, _, _ in programs):
        raise ValueError("ELF program segment extends beyond the file")
    return phoff, shoff, programs, sections, names


def restore_version(elf, stock):
    """Put back the SDK version section, which decryption leaves out. It lies outside every segment."""
    _, _, programs, sections, names = elf_tables(elf)
    version = SCE_VERSION.unpack_from(stock, SELF_HEADER.unpack_from(stock)[13])
    section, (start, size) = sections[version[4]], version[-2:]
    out = bytearray(elf)
    for at, data in ((section[4], stock[start:start + size]), (sections[names][4] + section[0], VERSION_NAME)):
        if section[5] != size or any(p[5] and at < p[2] + p[5] and p[2] < at + len(data) for p in programs):
            raise ValueError("SDK version section does not match")
        if any(elf[at:at + len(data)]) and elf[at:at + len(data)] != data:
            raise ValueError("SDK version section is already filled with something else")
        out[at:at + len(data)] = data
    return bytes(out)


def wrap(elf, stock):
    """Build a debug SELF: the stock header with plain sections and a new digest, then the whole ELF."""
    header = list(SELF_HEADER.unpack_from(stock))
    base = header[5]
    _, shoff, programs, sections, _ = elf_tables(elf)
    ctrl = header[14]
    if header[6] != len(elf) or elf[:ELF_HEADER.size] != stock[header[9]:header[9] + ELF_HEADER.size]:
        raise ValueError("The program no longer matches the stock header")
    out = bytearray(stock[:ctrl + header[15]]) + bytes(base - ctrl - header[15])
    header[2], header[11] = 0x8000, base + shoff
    SELF_HEADER.pack_into(out, 0, *header)
    for i, p in enumerate(programs):
        SECTION_INFO.pack_into(out, header[12] + i * SECTION_INFO.size, base + p[2], p[5], 1, 0, 0,
                               2 if p[0] == 1 else 0)
    version = list(SCE_VERSION.unpack_from(stock, header[13]))
    version[-2] = base + sections[version[4]][4]
    SCE_VERSION.pack_into(out, header[13], *version)
    out[ctrl + 84:ctrl + 104] = sha1(elf).digest()
    return bytes(out) + elf


def patch(elf, messages):
    out = bytearray(elf)
    for key, english in messages.items():
        start = int(key, 16)
        end = elf.index(b"\0", start)
        stock = elf[start:end].decode("utf-8")
        room = end
        while elf[room] == 0:
            room += 1
        data = english.encode("utf-8")
        if elf[start - 1] or not re.search("[ぁ-ヶ一-龥]", stock):
            raise ValueError(f"{key} is not the start of a Japanese message")
        if len(data) > room - start - 1:
            raise ValueError(f"{key} is {len(data)} bytes, room for {room - start - 1}")
        if re.findall(r"%\w", stock) != re.findall(r"%\w", english):
            raise ValueError(f"{key} changes the message's values")
        out[start:room] = data + bytes(room - start - len(data))
    return bytes(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--elf", type=Path)
    a = ap.parse_args()
    messages = json.loads((ROOT / "work/translation/en/eboot.json").read_text("utf-8"))
    stock = STOCK_SELF.read_bytes()
    elf = patch(STOCK_ELF.read_bytes(), messages)
    if a.elf:
        a.elf.write_bytes(elf)
    payload = restore_version(elf, stock)
    data = wrap(payload, stock)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_bytes(data)
    print(f"{len(messages)} messages, {len(data)} bytes, sha256 {sha256(data).hexdigest()}")


if __name__ == "__main__":
    main()
