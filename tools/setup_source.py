"""Prepare a fresh copy of this repository for building, from your own disc image.

    py -3.11 tools/setup_source.py "ORIGINAL.iso"

Checks the image, unpacks it to work/source, exports the Japanese text there, and makes the working translation
files from the English-only *.en.json files. Nothing that already exists is overwritten. Needs about 21 GB.
The decrypted program for eboot.py is not made here: see TRANSLATING.md.
"""
import argparse
from hashlib import md5
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent.parent
SOURCE, ENGLISH = ROOT / "work/source", ROOT / "work/translation/en"
SIZE, MD5 = 13_640_531_968, "8a433429b66ba03e9a9f049dd2c997fd"


def run(tool, *args):
    subprocess.run([sys.executable, ROOT / "tools" / tool, *map(str, args)], check=True, stdout=subprocess.DEVNULL)


def check(image):
    if image.stat().st_size != SIZE:
        sys.exit(f"{image.name} has {image.stat().st_size} bytes, not {SIZE}. This is a different disc or an encrypted image.")
    digest = md5()
    with image.open("rb") as f:
        while block := f.read(16 << 20):
            digest.update(block)
    if digest.hexdigest() != MD5:
        sys.exit(f"MD5 {digest.hexdigest()} does not match {MD5}")


def working_copies():
    for path in sorted(ENGLISH.glob("*.en.json")):
        target = path.with_name(path.name.replace(".en.json", ".json"))
        if target.exists():
            continue
        data = json.loads(path.read_text("utf-8"))
        if path.name not in ("eboot.en.json", "trophies.en.json"):
            data = {row: {"sha": sha, "en": en} for row, (sha, en) in data.items()}
        target.write_text(json.dumps(data, ensure_ascii=False, indent=0) + "\n", encoding="utf-8", newline="\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("image", type=Path)
    a = ap.parse_args()
    disc, game = SOURCE / "disc/BLJS10270", SOURCE / "game"
    print("checking the image")
    check(a.image)
    if not disc.exists():
        print("unpacking the disc")
        disc.parent.mkdir(parents=True, exist_ok=True)
        run("ps3_disc.py", a.image, "--expect", "BLJS10270", "--extract", disc, "--write")
    if not game.exists():
        print("unpacking the game archive")
        run("cpk.py", disc / "PS3_GAME/USRDIR/ps3_game.cpk", "--extract", game, "--write")
    if not (SOURCE / "text").exists():
        run("extract_text.py", game / "language/jp", SOURCE / "text")
    if not (SOURCE / "movie_captions.json").exists():
        run("movie_captions.py")
    working_copies()
    print("ready: work/source and work/translation/en")


if __name__ == "__main__":
    main()
