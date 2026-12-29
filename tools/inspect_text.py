"""Look up text records: by ID, by what is on screen, or by difference between two builds.

    py -3.11 tools/inspect_text.py show me:27 01:532          # one record with source, English, layout, users
    py -3.11 tools/inspect_text.py find "can I add the Type 61s"   # screen text -> record (part of a line is enough)
    py -3.11 tools/inspect_text.py diff OLD_DISC NEW_DISC [TABLE]  # records that differ between two disc folders
Options: --disc FOLDER picks the build to read (default: the newest folder in work/output that has a disc).
"""
import argparse
import json
from pathlib import Path
import re
import sys

import build
from cpk import CPK
from csvb import LangTable
from layout import Layout, SURFACES, Surfaces

squash = lambda s: re.sub(r"[\s\W_]+", "", re.sub(r"@\w\([^)]*\)", "", s)).lower()


def newest():
    found = [p.parents[2] for p in (build.ROOT / "work/output").glob("*/*/" + build.CPK_PATH)
             if p.parents[3].name != "debug"]
    if not found:
        sys.exit("no built disc in work/output; run tools/build.py first")
    return max(found, key=lambda p: (p / build.CPK_PATH).stat().st_mtime)


def tables(disc):
    archive = CPK(disc / build.CPK_PATH)
    return {Path(n).stem.removeprefix("lang_"): LangTable(archive.raw(n)).rows
            for n in archive.entries if n.startswith("language/jp/")}


def show(ref, stock, built, layout, surfaces):
    table, _, row = ref.partition(":")
    row, text = int(row), json.loads((build.ROOT / f"work/source/text/{table}.json").read_text("utf-8"))
    unit = next((u for u in text if row in u["rows"]), None)
    print(f"== {table}:{row}  key {stock[table][row][0]:08x}")
    if unit:
        surface = surfaces.of(table, unit["rows"][0], unit["keys"])
        face, limit, most, _ = SURFACES[surface]
        print(f"name     {', '.join(surfaces.labels.get(k, '?') for k in unit['keys'])}")
        print(f"used by  {', '.join(r for k in unit['keys'] for r in surfaces.refs.get(k, [])) or 'the program or a mission script, by name'}")
        print(f"area     {surface}: font {face}, {limit or 'no'} px limit")
        print(f"rows     {unit['rows']}")
    print("Japanese"), print("  " + stock[table][row][3].replace("\n", "\n  "))
    print("English")
    for line in built[table][row][3].split("\n"):
        print(f"  {line}" + (f"   <{layout.width(face, line)} px, {len(line)} characters>" if unit else ""))
    if unit:
        for p in layout.problems(surface, built[table][row][3], unit["jp"]):
            print("  PROBLEM", p)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=("show", "find", "diff"))
    ap.add_argument("what", nargs="+")
    ap.add_argument("--disc", type=Path)
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    if a.command == "diff":
        old, new = tables(Path(a.what[0])), tables(Path(a.what[1]))
        count = 0
        for name in sorted(new):
            if a.what[2:] and name not in a.what[2:]:
                continue
            for i, (x, y) in enumerate(zip(old[name], new[name], strict=True)):
                if x[3] != y[3]:
                    count += 1
                    print(f"{name}:{i}\n  - {x[3]!r}\n  + {y[3]!r}")
        print(f"{count} records differ")
        return
    disc = a.disc or newest()
    print(f"build {disc}")
    stock, built = tables(build.DISC), tables(disc)
    layout, surfaces = Layout(build.BUILD / "font/jp"), Surfaces()
    refs = a.what
    if a.command == "find":
        want = squash(" ".join(a.what))
        refs = [f"{t}:{i}" for t, rows in built.items() for i, r in enumerate(rows)
                if want and (want in squash(r[3]) or want in squash(stock[t][i][3]))]
        print(f"{len(refs)} records" + (", first 12 shown" if len(refs) > 12 else ""))
    for ref in refs[:12]:
        show(ref, stock, built, layout, surfaces)


if __name__ == "__main__":
    main()
