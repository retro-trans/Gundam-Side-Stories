"""Give every Japanese font face a complete English character set.

    py -3.11 tools/build_fonts.py work/source/game/font/jp OUT_DIR [--preview FILE.png]
The game already spaces glyphs by their own advance, so English is proportional once the glyphs exist.
Faces with a usable Latin alphabet keep it and only gain the missing characters. Faces with half an
alphabet, and the brush-style subtitle faces, get one matching set. Glyphs are drawn from the OFL fonts
Noto Sans JP / Noto Serif JP, sized and weighted to the capital H of each face.
"""
import argparse
from pathlib import Path
import sys

from PIL import Image, ImageDraw, ImageFont

from pgf import Font, Glyph

FONT_DIR = Path("C:/Windows/Fonts")
SANS, SERIF = FONT_DIR / "NotoSansJP-VF.ttf", FONT_DIR / "NotoSerifJP-VF.ttf"
CHARS = [chr(c) for c in range(33, 127)] + list("é©®™→α≫≪♪…")
FULL = {"chikugo32", "chikumin72", "subtitle", "newcine24", "newcine32"}     # replace the whole Latin set
PAD = 1


def bbox_ink(image):
    return image.point(lambda v: 255 if v > 96 else 0).getbbox()


def coverage(image):
    box = image.getbbox()
    return sum(image.crop(box).tobytes()) / 255 / ((box[2] - box[0]) * (box[3] - box[1]))


class Pen:
    """Render one typeface so that its H matches a target cap height and stroke weight."""
    def __init__(self, path, cap, ink):
        best = None
        for weight in range(300, 901, 50):
            font = self.sized(path, cap, weight)
            score = abs(coverage(self.draw(font, "H")[0]) - ink)
            if best is None or score < best[0]:
                best = score, weight, font
        _, self.weight, self.font = best

    @staticmethod
    def sized(path, cap, weight):
        lo, hi = 6.0, 160.0
        for _ in range(14):
            mid = (lo + hi) / 2
            font = ImageFont.truetype(str(path), mid)
            font.set_variation_by_axes([weight])
            box = font.getbbox("H", anchor="ls")
            if font.getmask("H").getbbox()[3] and -box[1] > cap or font.getlength("H") > cap * 1.5:
                hi = mid
            else:
                lo = mid
        font = ImageFont.truetype(str(path), lo)
        font.set_variation_by_axes([weight])
        return font

    @staticmethod
    def draw(font, ch):
        x0, y0, x1, y1 = font.getbbox(ch, anchor="ls")
        x0, y0, x1, y1 = int(x0) - PAD, int(y0) - PAD, int(x1) + PAD + 1, int(y1) + PAD + 1
        image = Image.new("L", (x1 - x0, y1 - y0))
        ImageDraw.Draw(image).text((-x0, -y0), ch, font=font, fill=255, anchor="ls")
        return image, x0, y0

    def glyph(self, ch):
        image, x0, y0 = self.draw(self.font, ch)
        return Glyph(image, x0, -y0 - 1, max(1, round(self.font.getlength(ch))))


def extend(font, name):
    """Add glyphs to one face; returns the list of characters drawn."""
    source = "H" if "H" in font else "Ｈ"
    if source in font:
        g = font.glyph(source)
        top, _, bottom = [bbox_ink(g.image)[i] for i in (1, 0, 3)]
        cap, ink = bottom - top, coverage(g.image)
        baseline = g.y - top - cap                 # rows between our baseline and the face's
    else:                                          # newcine32 has kanji and a few capitals only
        cap, ink, baseline = 23, 0.36, 0
    if name == "newcine32":
        cap, ink, baseline = 23, 0.36, 0
    pen = Pen(SERIF if name == "chikumin72" else SANS, cap, ink)
    added = []
    for ch in CHARS:
        if ch in font and name not in FULL:
            continue
        g = pen.glyph(ch)
        g.y += baseline + 1
        font.new[ch] = g
        added.append(ch)
    if " " not in font or name in FULL:
        # must stay 0x0: the renderer draws one glyph fewer per space, so a visible space cuts the end off
        font.new[" "] = Glyph(Image.new("L", (0, 0)), -1, 1, max(3, round(pen.font.getlength(" "))))
    print(f"{name:13} cap {cap:2} weight {pen.weight} baseline {baseline:+} added {len(added)}")
    return added


def preview(fonts, path):
    line = "The Zaku's HP: 1,250/3,000! \"Who's there?\" #7 & 50% (Q-J) Efreet é…"
    out = Image.new("L", (1500, sum(f.h0 for f in fonts.values())), 0)
    y = 0
    for f in fonts.values():
        x, base = 4, y + int(f.h0 * 0.72)
        for ch in line:
            if ch in f:
                g = f.glyph(ch)
                out.paste(255, (x + g.x, base - g.y), g.image)
                x += g.advance
        y += f.h0
    out.save(path)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("source", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--preview", type=Path)
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    fonts = {}
    for pgf in sorted(a.source.glob("*.pgf")):
        font = Font(pgf.with_suffix(""))
        extend(font, pgf.stem)
        font.save(a.out / pgf.stem)
        back = Font(a.out / pgf.stem)
        missing = [c for c in CHARS + [" "] if c not in back]
        same = all(back.glyph(c).image.tobytes() == g.image.tobytes() for c, g in font.new.items())
        if missing or not same:
            sys.exit(f"{pgf.stem}: written face is wrong, missing {missing}")
        back.h0 = font.head[14] + 6
        fonts[pgf.stem] = back
    if a.preview:
        preview(fonts, a.preview)


if __name__ == "__main__":
    main()
