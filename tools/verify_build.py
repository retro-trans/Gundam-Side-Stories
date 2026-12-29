"""Re-extract a finished build and compare it with the source, record by record.

    py -3.11 tools/verify_build.py work/output/0.1.1/BLJS10270 [--json REPORT]
Reads only the built disc folder, the source disc and the translation. Exits with an error on any problem.
"""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import struct
import sys
import tempfile

from batch import JP, source, tokens, working
import build
from cpk import CPK
from csvb import LangTable
import eboot
from pgf import Font

FACE_OF = {"subtitle", "chikugo16", "chikugo20", "chikugo24", "newcine32"}
plain = lambda text: re.sub(r"\s+", " ", text).strip()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("disc", type=Path)
    ap.add_argument("--json", type=Path)
    a = ap.parse_args()
    problems, report = [], {}
    stock, built = CPK(build.DISC / build.CPK_PATH), CPK(a.disc / build.CPK_PATH)

    with tempfile.TemporaryDirectory() as tmp:
        fonts = []
        for name in built.entries:
            if name.startswith("font/jp/"):
                (Path(tmp) / Path(name).name).write_bytes(built.raw(name))
        for p in sorted(Path(tmp).glob("*.pgf")):
            fonts.append((p.stem, Font(p.with_suffix(""))))
        # Characters that every face the game uses for running text can draw
        drawable = lambda c: all(c in f for n, f in fonts if n in FACE_OF)

        for name in sorted(n for n in built.entries if n.startswith("language/jp/")):
            table = Path(name).stem.removeprefix("lang_")
            old, new = LangTable(stock.raw(name)), LangTable(built.raw(name))
            if [r[0] for r in old.rows] != [r[0] for r in new.rows]:
                problems.append(f"{table}: record labels changed")
                continue
            done, count = working(table), Counter()
            for unit in source(table):
                for row in unit["rows"]:
                    jp, en = old.rows[row][3], new.rows[row][3]
                    want = done.get(str(unit["rows"][0]))
                    here = f"{table}:{row}"
                    if jp != unit["jp"]:
                        problems.append(f"{here}: extracted source differs from the disc")
                    if not JP.search(jp):
                        count["no Japanese"] += 1
                    elif (table, unit["rows"][0]) in build.KEEP:
                        count["kept on purpose"] += 1
                        if en != jp:
                            problems.append(f"{here}: should be untouched")
                    elif not want or JP.search(en) or plain(want["en"]) != plain(en):
                        problems.append(f"{here}: translation missing or different")
                    else:
                        count["translated"] += 1
                        if tokens(jp) != tokens(en):
                            problems.append(f"{here}: control codes differ")
                        bad = {c for c in re.sub(r"@\w\([^)]*\)", "", en) if c != "\n" and not drawable(c)}
                        if bad:
                            problems.append(f"{here}: no glyph for {bad}")
            covered = {r for u in source(table) for r in u["rows"]}
            for r in range(len(old.rows)):
                if r not in covered:
                    count["empty or shared"] += 1
                    if JP.search(old.rows[r][3]):
                        problems.append(f"{table}:{r}: Japanese record is not in the inventory")
                    if old.rows[r][3] != new.rows[r][3]:
                        problems.append(f"{table}:{r}: record outside the inventory changed")
            report[table] = dict(count)

    allowed = ("language/jp/", "font/jp/")
    for name in stock.entries:
        if not name.startswith(allowed) and (stock.entries[name]["offset"], stock.entries[name]["size"]) != (
                built.entries[name]["offset"], built.entries[name]["size"]):
            problems.append(f"{name}: moved")
    changed = []
    for p in sorted(a.disc.rglob("*")):
        rel = p.relative_to(a.disc)
        if p.is_file() and not p.samefile(build.DISC / rel):
            changed.append(rel.as_posix())
    program_path = "PS3_GAME/USRDIR/EBOOT.BIN"
    with_program = program_path in changed or eboot.STOCK_ELF.exists()
    if set(changed) != {build.CPK_PATH} | ({program_path} if with_program else set()):
        problems.append(f"unexpected changed disc files: {changed}")

    messages = json.loads((build.ROOT / "work/translation/en/eboot.json").read_text("utf-8"))
    if with_program:
        program = (a.disc / program_path).read_bytes()
        stock_self = eboot.STOCK_SELF.read_bytes()
        base = eboot.SELF_HEADER.unpack_from(program)[5]
        if program[base:] != eboot.restore_version(eboot.patch(eboot.STOCK_ELF.read_bytes(), messages), stock_self):
            problems.append("program differs from stock plus messages")
        for key, text in messages.items():
            at = base + int(key, 16)
            if program[at:program.index(b"\0", at)].decode("utf-8") != text:
                problems.append(f"program message {key} does not read back")
        report["EBOOT.BIN messages"] = {"translated": len(messages)}
    else:
        print(f"EBOOT.BIN is the original: its {len(messages)} messages stay in Japanese (see TRANSLATING.md)")

    total = sum((Counter(c) for c in report.values()), Counter())
    for name, c in report.items():
        print(f"{name:20}", ", ".join(f"{k} {v}" for k, v in sorted(c.items())))
    print("total               ", dict(total))
    if a.json:
        a.json.write_text(json.dumps({"tables": report, "total": total, "problems": problems}, indent=1), "utf-8")
    print("\n".join(problems[:40]) or "no problems")
    sys.exit(bool(problems))


if __name__ == "__main__":
    main()
