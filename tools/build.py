"""Build the English test disc folder from the verified source.

    py -3.11 tools/build.py 0.1.1 [--allow-missing]
    py -3.11 tools/build.py debug --show me:30=co:217 --show me:31=be:270
    py -3.11 tools/build.py debug --show "me:30=text:Any words"
--show puts one record's text in another record's place, laid out for that place, so a late line can be
checked in an early scene. It only works for the version name "debug".
Files that still fit keep their place inside ps3_game.cpk; larger ones are appended to its end and the
archive's table of contents is updated. Unchanged disc files are hard links, never edited.
"""
import argparse
import json
import os
from pathlib import Path
import shutil
import struct
import sys

from batch import JP
from cpk import CPK
from csvb import LangTable
from layout import Layout, Surfaces

ROOT = Path(__file__).resolve().parent.parent
DISC = ROOT / "work/source/disc/BLJS10270"
BUILD = ROOT / "work/build"
# Japanese on purpose: the list of characters a developer tool puts in the font. The game never shows it.
KEEP = {("00", 7)}
CPK_PATH = "PS3_GAME/USRDIR/ps3_game.cpk"


def language_tables(layout, allow_missing, show={}):
    surfaces, files, missing, wide = Surfaces(), {}, 0, []
    for path in sorted((ROOT / "work/source/game/language/jp").glob("*.bin")):
        name = path.stem.removeprefix("lang_")
        table = LangTable(path.read_bytes())
        done_path = ROOT / f"work/translation/en/{name}.json"
        done = json.loads(done_path.read_text("utf-8")) if done_path.exists() else {}
        texts = {}
        for unit in json.loads((ROOT / f"work/source/text/{name}.json").read_text("utf-8")):
            row = unit["rows"][0]
            entry = done.get(str(row))
            if not entry or entry["sha"] != unit["sha"]:
                missing += bool(JP.search(unit["jp"])) and (name, row) not in KEEP
                continue
            surface = surfaces.of(name, row, unit["keys"])
            english = entry["en"]
            if f"{name}:{row}" in show:
                other, _, number = show[f"{name}:{row}"].partition(":")
                english = number.replace("|", "\n") if other == "text" else json.loads((ROOT / f"work/translation/en/{other}.json").read_text("utf-8"))[number]["en"]
            literal = show.get(f"{name}:{row}", "").startswith("text:")
            text = english if literal else layout.wrap(surface, english)
            wide += [f"{name}:{row} {surface}: {p}" for p in layout.problems(surface, text, unit["jp"])]
            texts.update({r: text for r in unit["rows"]})
        files[f"language/jp/{path.name}"] = table.rebuild(texts)
        back = LangTable(files[f"language/jp/{path.name}"])
        if any(back.rows[r][3] != texts.get(r, table.rows[r][3]) or back.rows[r][0] != table.rows[r][0]
               for r in range(len(table.rows))):
            sys.exit(f"{path.name}: rebuilt table does not read back")
    (BUILD / "layout_report.txt").write_text("\n".join(wide), "utf-8")
    print(f"{len(wide)} layout notes in work/build/layout_report.txt, {missing} untranslated")
    if missing and not allow_missing:
        sys.exit("Untranslated text remains; pass --allow-missing for a test build")
    return files


def patch_cpk(path, files):
    """Edit an owned copy of the archive in place."""
    stock = CPK(DISC / CPK_PATH)
    stock_size = (DISC / CPK_PATH).stat().st_size
    h = stock.h
    base = min(h["TocOffset"], h["ContentOffset"])
    order = sorted(e["offset"] for e in stock.entries.values()) + [h["EtocOffset"]]
    after = dict(zip(order, order[1:]))
    moved = 0
    with path.open("r+b") as f:
        f.truncate(stock_size)
        end = (stock_size + 2047) & ~2047
        for name, data in files.items():
            e = stock.entries[name]
            room = after[e["offset"]] - e["offset"]
            where = e["offset"]
            if len(data) > room:
                where, end, moved = end, (end + len(data) + 2047) & ~2047, moved + 1
            f.seek(where)
            f.write(data + bytes(-len(data) % 2048))
            for col, value in (("FileSize", len(data)), ("ExtractSize", len(data)), ("FileOffset", where - base)):
                at, kind = stock.toc.cells[e["row"], col]
                f.seek(h["TocOffset"] + 16 + at)
                f.write(struct.pack({4: ">I", 6: ">Q"}[kind], value))
        f.truncate(end)
    print(f"{len(files)} archive files written, {moved} moved to the end; archive {end - stock_size:+} bytes")


def verify(path, files):
    stock, built = CPK(DISC / CPK_PATH), CPK(path)
    if list(stock.entries) != list(built.entries):
        sys.exit("Archive listing changed")
    spans = sorted((e["offset"], e["offset"] + e["size"]) for e in built.entries.values())
    if any(a[1] > b[0] for a, b in zip(spans, spans[1:])):
        sys.exit("Archive files overlap")
    for name, e in built.entries.items():
        if name in files:
            if built.raw(name) != files[name]:
                sys.exit(f"{name} was not written correctly")
        elif (e["offset"], e["size"]) != (stock.entries[name]["offset"], stock.entries[name]["size"]):
            sys.exit(f"{name} moved unexpectedly")
    print("archive verified:", len(files), "changed,", len(built.entries) - len(files), "untouched")


def link_disc(out):
    for src in DISC.rglob("*"):
        dest = out / src.relative_to(DISC)
        if src.is_dir():
            dest.mkdir(parents=True, exist_ok=True)
        elif src.relative_to(DISC).as_posix() != CPK_PATH and not dest.exists():
            dest.parent.mkdir(parents=True, exist_ok=True)
            os.link(src, dest)
    target = out / CPK_PATH
    if not target.exists():
        shutil.copyfile(DISC / CPK_PATH, target)
    if os.path.samefile(target, DISC / CPK_PATH):
        sys.exit("The output archive must be its own copy")
    return target


def replace_file(out, relative, data):
    """Swap a hard link for a changed copy without touching the source."""
    dest = out / relative
    tmp = dest.with_name(dest.name + ".new")
    tmp.write_bytes(data)
    os.replace(tmp, dest)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("version")
    ap.add_argument("--allow-missing", action="store_true")
    ap.add_argument("--show", action="append", default=[], metavar="PLACE=RECORD")
    a = ap.parse_args()
    if a.show and a.version != "debug":
        ap.error('--show needs the version name "debug"')
    files = {}
    for p in sorted((BUILD / "font/jp").iterdir()):
        files[f"font/jp/{p.name}"] = p.read_bytes()
    files |= language_tables(Layout(BUILD / "font/jp"), a.allow_missing,
                             dict(x.split("=", 1) for x in a.show))
    for p in sorted((BUILD / "archive").rglob("*")) if (BUILD / "archive").exists() else []:
        if p.is_file():
            files[p.relative_to(BUILD / "archive").as_posix()] = p.read_bytes()
    out = ROOT / "work/output" / a.version / "BLJS10270"
    target = link_disc(out)
    patch_cpk(target, files)
    verify(target, files)
    for p in sorted((BUILD / "disc").rglob("*")) if (BUILD / "disc").exists() else []:
        if p.is_file():
            replace_file(out, p.relative_to(BUILD / "disc"), p.read_bytes())
    print(out)


if __name__ == "__main__":
    main()
