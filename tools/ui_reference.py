"""Draw the text areas on in-game screenshots: work/ui/screens/*.png and work/ui/screens.json.

    py -3.11 tools/ui_reference.py FOLDER_WITH_SOURCE_FRAMES
The list below names each frame as SESSION/step. Coordinates are 1280x720 pixels, read off the screenshots.
"""
import json
from pathlib import Path
import sys

from PIL import Image, ImageDraw, ImageFont

from layout import MOST_CHARACTERS, SURFACES

ROOT = Path(__file__).resolve().parent.parent
# name: (frame, [(label, surface in tools/layout.py or None, x, y, width, height)])
SCREENS = {
    "main_menu": ("en-7/68", [("menu items", None, 170, 115, 240, 275), ("help line", "help", 450, 40, 760, 34),
                              ("button guide", None, 820, 640, 330, 34)]),
    "mission_select": ("en-7/104", [("mission name", None, 170, 130, 580, 34), ("mission text", "mission", 804, 380, 372, 200)]),
    "briefing": ("en-8/41", [("briefing text", "brief", 178, 498, 1000, 110)]),
    "conditions": ("en-7/123", [("clear / fail conditions", "condition", 205, 200, 400, 190)]),
    "formation": ("en-7/125", [("unit names", None, 320, 90, 900, 28), ("unit stats", None, 320, 350, 900, 270)]),
    "weapons": ("en-7/143", [("weapon names", None, 325, 330, 900, 170)]),
    "dialog": ("en-7/127", [("INFORMATION window", "dialog", 250, 295, 700, 65)]),
    "prologue": ("en-8/38", [("prologue", "prologue", 96, 60, 640, 640)]),
    "caption": ("en-7/170", [("cutscene caption, two lines at a time", "subtitle", 100, 555, 1080, 80)]),
    "movie_caption": ("en-8/61", [("movie caption", "movie", 100, 580, 1080, 62)]),
    "radio": ("dbg-3/102", [("pilot window: name + two lines", "radio", 970, 182, 240, 66)]),
    "tutorial": ("en-7/43", [("tutorial window: name + two lines", "tutorial", 400, 400, 530, 118)]),
    "gallery_text": ("en-7/84", [("gallery text", "unit", 112, 145, 405, 340)]),
    "result": ("en-5/220", [("result rows", None, 80, 55, 480, 640)]),
    "pause": ("en-5/77", [("menu", None, 85, 115, 440, 160), ("conditions", "condition", 95, 305, 400, 260)]),
}


def main():
    frames, out = Path(sys.argv[1]), ROOT / "work/ui/screens"
    out.mkdir(parents=True, exist_ok=True)
    font, record = ImageFont.load_default(18), {}
    for name, (frame, areas) in SCREENS.items():
        session, step = frame.split("/")
        image = Image.open(frames / f"{session}-out" / f"step-{int(step):04}.png").convert("RGB")
        if image.size != (1280, 720):
            sys.exit(f"{frame}: expected 1280x720, got {image.size}")
        draw, rows = ImageDraw.Draw(image), []
        for label, surface, x, y, w, h in areas:
            draw.rectangle((x - 4, y - 4, x + w + 4, y + h + 4), outline=(255, 60, 60), width=2)
            draw.rectangle((x - 4, y - 26, x + 6 + draw.textlength(label, font), y - 4), fill=(255, 60, 60))
            draw.text((x, y - 25), label, font=font, fill="white")
            row = {"label": label, "x": x, "y": y, "width": w, "height": h}
            if surface:
                face, limit, most, centred = SURFACES[surface]
                row |= {"area": surface, "font": face, "line_px": limit, "lines": most if most < 99 else "scrolls", "balanced": centred}
                if surface in MOST_CHARACTERS:
                    row["line_characters"] = MOST_CHARACTERS[surface]
            rows.append(row)
        image.save(out / f"{name}.png")
        record[name] = rows
    (ROOT / "work/ui/screens.json").write_text(json.dumps(record, indent=1) + "\n", "utf-8")
    print(len(record), "screens")


if __name__ == "__main__":
    main()
