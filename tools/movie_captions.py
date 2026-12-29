"""List the subtitle cues inside the pre-rendered movies (ps3_movie.cpk).

    py -3.11 tools/movie_captions.py            # writes work/source/movie_captions.json
Each cue holds a time and the name of a language record, or literal text if the game has any.
"""
from collections import Counter
import json
import mmap
from pathlib import Path
import struct

from cpk import CPK

ROOT = Path(__file__).resolve().parent.parent
MOVIES = ROOT / "work/source/disc/BLJS10270/PS3_GAME/USRDIR/ps3_movie.cpk"


def chunks(data, start, end):
    """Walk CRI USM chunks: tag, size, header offset, padding, channel, type."""
    pos = start
    while pos + 32 <= end:
        tag, size, _, head, pad, channel, _, kind, time, rate = struct.unpack_from(">4sIBBHBHBII", data, pos)
        if not tag.strip(b"\0"):
            break
        yield tag, channel, kind, time, rate, pos + 8 + head, pos + 8 + size - pad
        pos += 8 + size


def main():
    archive, out = CPK(MOVIES), {}
    seen = Counter()
    with MOVIES.open("rb") as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as data:
        for name, e in sorted(archive.entries.items()):
            cues = []
            for tag, channel, kind, time, rate, a, b in chunks(data, e["offset"], e["offset"] + e["size"]):
                seen[tag.decode("latin1"), kind & 3] += 1
                if tag == b"@SBT" and kind & 3 == 0:
                    lang, unit, begin, length, size = struct.unpack_from("<5I", data, a)
                    cues.append({"channel": channel, "language": lang, "begin": begin, "length": length, "unit": unit,
                                 "text": data[a + 20:a + 20 + size].rstrip(b"\0").decode("utf-8", "replace")})
            out[name] = cues
    print(dict(seen))
    print(sum(map(len, out.values())), "cues in", sum(bool(c) for c in out.values()), "of", len(out), "movies")
    (ROOT / "work/source/movie_captions.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), "utf-8")


if __name__ == "__main__":
    main()
