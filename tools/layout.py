"""Word-wrap English for each text surface, measured with the patched fonts."""
import json
from pathlib import Path
import re

from pgf import Font

ROOT = Path(__file__).resolve().parent.parent
TOKEN = re.compile(r"@i\(\d+\)|@[crs]\([^)]*\)|\[\$\w+\]|%0?\d*[dsu]")

# surface: (face, pixel width, usual maximum of lines, balance the lines)
SURFACES = {
    "subtitle": ("subtitle", 1080, 2, True),       # cutscene captions, centred
    "movie": ("newcine32", 1080, 2, True),         # captions over movies, centred
    "radio": ("chikugo16", 236, 99, False),       # in-mission pilot window: scrolls two lines at a time
    "tutorial": ("chikugo20", 530, 99, False),    # tutorial window: scrolls two lines at a time
    "brief": ("chikugo24", 1000, 3, False),        # mission briefing dialogue
    "prologue": ("newcine32", 1024, 1, False),    # monologue before a briefing: one record is one line, squeezed if wider
    "condition": ("chikugo20", 400, 4, False),    # win/lose conditions; the pause panel is the narrow one
    "dialog": ("chikugo24", 700, 7, True),        # INFORMATION windows, centred
    "mission": ("chikugo20", 372, 6, False),      # mission select description
    "unit": ("chikugo20", 405, 99, False),        # gallery descriptions
    "help": ("chikugo20", 505, 1, False),         # one-line help beside the header, squeezed if wider
    "none": ("chikugo24", 0, 99, False),
}


# These windows cut lines after a number of characters, whatever their width. Several forced cuts in one record
# also damage its first letters, so a line must never be longer. Button icons count with their full code here,
# which is on the safe side.
MOST_CHARACTERS = {"radio": 28, "tutorial": 40}


class Layout:
    def __init__(self, fonts):
        self.fonts = {p.stem: Font(p.with_suffix("")) for p in Path(fonts).glob("*.pgf")}
        self.space = {}

    def width(self, face, text):
        font, total = self.fonts[face], 0
        for part in re.split(f"({TOKEN.pattern})", text):
            if part.startswith("@i("):
                total += font.glyph("H").advance * 2
            elif part.startswith(("@c", "@r", "@s")):
                continue
            elif TOKEN.fullmatch(part or ""):
                total += font.width("0") * 4
            else:
                total += font.width(part)
        return total

    def wrap_line(self, face, text, limit, most=9999):
        lines, line = [], ""
        for word in text.split(" "):
            trial = f"{line} {word}" if line else word
            if line and (self.width(face, trial) > limit or len(trial) > most):
                lines.append(line)
                line = word
            else:
                line = trial
        if lines and len(line) < 5 and " " in lines[-1]:  # do not leave "2." alone on the last line
            rest, word = lines[-1].rsplit(" ", 1)
            trial = f"{word} {line}"
            if self.width(face, trial) <= limit and len(trial) <= most and "(" not in word:
                lines[-1], line = rest, trial
        return lines + [line]

    def wrap(self, surface, text):
        """`|` in the translation is a fixed break; everything else flows."""
        face, limit, _, balance = SURFACES[surface]
        out = []
        for para in text.split("\n"):
            if not limit:
                out.append(para)
                continue
            lines = self.wrap_line(face, para, limit, MOST_CHARACTERS.get(surface, 9999))
            if balance and len(lines) > 1:
                lo, hi = limit // len(lines), limit
                while hi - lo > 4:
                    mid = (lo + hi) // 2
                    if len(self.wrap_line(face, para, mid)) > len(lines):
                        lo = mid
                    else:
                        hi = mid
                lines = self.wrap_line(face, para, hi)
            out += lines
        return "\n".join(out)

    def problems(self, surface, wrapped, source=""):
        """A cutscene caption may be as tall as the Japanese caption it replaces."""
        face, limit, most, _ = SURFACES[surface]
        if surface in ("subtitle", "movie"):
            most = max(2, source.count("\n") + 1)
        lines = wrapped.split("\n")
        bad = [f"{self.width(face, s)}px > {limit}px: {s}" for s in lines if limit and self.width(face, s) > limit]
        bad += [f"over {MOST_CHARACTERS[surface]} characters: {s}" for s in lines
                if len(s) > MOST_CHARACTERS.get(surface, 9999)]
        if len(lines) > most:
            bad.append(f"{len(lines)} lines > {most}")
        font = self.fonts[face]
        missing = {c for c in TOKEN.sub("", wrapped) if c != "\n" and c not in font}
        return bad + ([f"no glyph for {''.join(sorted(missing))}"] if missing else [])


def fnv(name):
    """Record key of a label: 32-bit FNV-1, as 8 hex digits."""
    key = 0x811C9DC5
    for c in name.encode():
        key = (key * 0x01000193 & 0xFFFFFFFF) ^ c
    return f"{key:08x}"


class Surfaces:
    """Decide which surface shows a row."""
    def __init__(self):
        self.labels = json.loads((ROOT / "tools/data/labels.json").read_text("utf-8"))
        self.refs = json.loads((ROOT / "tools/data/refs.json").read_text("utf-8"))
        cues = json.loads((ROOT / "work/source/movie_captions.json").read_text("utf-8"))
        self.movie = {fnv(cue["text"]) for movie in cues.values() for cue in movie}
        path = ROOT / "work/ui/surfaces.json"
        self.ranges = json.loads(path.read_text("utf-8")) if path.exists() else {}

    def of(self, table, row, keys):
        for first, last, name in self.ranges.get(table, []):
            if first <= row <= last:
                return name
        if self.movie.intersection(keys):
            return "movie"
        captions = any(r.startswith("H:evc/") for k in keys for r in self.refs.get(k, []))
        if table == "01" and 748 <= row <= 3406:
            return "subtitle" if captions else "brief"
        if table == "tu":
            return "tutorial"
        if table in ("00", "01"):
            return "none"
        if captions:
            return "subtitle"
        return "radio"
