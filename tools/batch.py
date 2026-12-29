"""Show untranslated text for translation, and import finished batches.

    py -3.11 tools/batch.py show me 0 80       # source rows of table "me", unit positions 0-79
    py -3.11 tools/batch.py load FILE          # lines "table:row<TAB>English", or "row English" after "#table me"
    py -3.11 tools/batch.py pair me 0 80 OUT   # write source and English side by side for review
    py -3.11 tools/batch.py check FILE         # test a batch file without importing it
    py -3.11 tools/batch.py status
    py -3.11 tools/batch.py fill               # copy finished lines to identical source text with the same script label
In batch files "|" is a forced line break. Dialogue is wrapped at build time, so "|" is only for real breaks.
"""
import difflib
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
SRC, OUT = ROOT / "work/source/text", ROOT / "work/translation/en"
TOKEN = re.compile(r"@[a-z]\([^)]*\)|%[-0-9.]*[a-z]|\[\$\w+\]?")
JP = re.compile(r"[\u3041-\u30ff\u3400-\u9fff\uff01-\uff60]")


def source(table):
    return json.loads((SRC / f"{table}.json").read_text(encoding="utf-8"))


def working(table):
    path = OUT / f"{table}.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def tokens(text):
    """Ruby markup collapses in English, so only its presence elsewhere matters."""
    return sorted(t for t in TOKEN.findall(text) if not t.startswith("@r("))


def check(unit, en):
    if tokens(unit["jp"]) != tokens(en):
        return f"tokens {tokens(unit['jp'])} != {tokens(en)}"
    if JP.search(en):
        return "Japanese left in English"
    odd = {c for c in en if not (c == "\n" or 32 <= ord(c) < 127 or c in "é©®™→α≫≪♪…")}
    return f"characters outside the font plan: {odd}" if odd else None


def save(table, data):
    OUT.mkdir(parents=True, exist_ok=True)
    keys = sorted(data, key=lambda k: int(k))
    (OUT / f"{table}.json").write_text(json.dumps({k: data[k] for k in keys}, ensure_ascii=False, indent=0) + "\n",
                                       encoding="utf-8", newline="\n")


def load(path, write=True):
    table, pending, bad = None, {}, 0
    for n, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        if line.startswith("#table "):
            table = line.split()[1]
            continue
        row, _, en = line.partition(" ")
        units = pending.setdefault(table, ({u["id"].split(":")[1]: u for u in source(table)}, working(table)))
        unit = units[0].get(row)
        en = en.replace("|", "\n")
        problem = f"no unit {table}:{row}" if unit is None else check(unit, en)
        if problem:
            bad += 1
            print(f"line {n} {table}:{row}: {problem}")
            continue
        units[1][row] = {"sha": unit["sha"], "en": en}
    for table, (_, data) in pending.items():
        if write:
            save(table, data)
        print(table, len(data), "translated" if write else "after loading (check only)")
    return bad


def status():
    done = total = 0
    for path in sorted(SRC.glob("*.json")):
        units, data = source(path.stem), working(path.stem)
        need = [u for u in units if JP.search(u["jp"])]
        ok = sum(data.get(u["id"].split(":")[1], {}).get("sha") == u["sha"] for u in need)
        done, total = done + ok, total + len(need)
        print(f"{path.stem:7} {ok:5}/{len(need)}")
    print(f"total   {done:5}/{total}")


def fill():
    """The same voice line is stored in several tables; keep every copy identical."""
    known = {}
    tables = {p.stem: (source(p.stem), working(p.stem)) for p in sorted(SRC.glob("*.json"))}
    for units, data in tables.values():
        for u in units:
            row = u["id"].split(":")[1]
            if row in data:
                known.setdefault((u["keys"][0], u["jp"]), data[row]["en"])
    by_key = {}
    for (key, jp), en in known.items():
        by_key.setdefault(key, []).append((jp, en))
    for table, (units, data) in tables.items():
        before = len(data)
        for u in units:
            row, hit = u["id"].split(":")[1], known.get((u["keys"][0], u["jp"]))
            if not hit and row not in data:  # same voice line, line breaks or punctuation differ
                near = [(difflib.SequenceMatcher(None, jp, u["jp"]).ratio(), en) for jp, en in by_key.get(u["keys"][0], [])]
                hit = max(near)[1] if near and max(near)[0] > 0.7 and not check(u, max(near)[1]) else None
            if hit and row not in data:
                data[row] = {"sha": u["sha"], "en": hit}
        if len(data) > before:
            save(table, data)
            print(table, len(data) - before, "copied")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if sys.argv[1] == "show":
        labels = json.loads((ROOT / "tools/data/labels.json").read_text())
        data = working(sys.argv[2])
        for u in source(sys.argv[2])[int(sys.argv[3]):int(sys.argv[4])]:
            row = u["id"].split(":")[1]
            if JP.search(u["jp"]) and row not in data:
                print(row, labels.get(u["keys"][0], ""), u["jp"].replace("\n", "|"))
    elif sys.argv[1] == "pair":
        labels = json.loads((ROOT / "tools/data/labels.json").read_text())
        data, lines = working(sys.argv[2]), [f"#table {sys.argv[2]}"]
        for u in source(sys.argv[2])[int(sys.argv[3]):int(sys.argv[4])]:
            row = u["id"].split(":")[1]
            if row in data and JP.search(u["jp"]):
                lines += [f"{row} [{labels.get(u['keys'][0], '')}] " + u["jp"].replace("\n", "|"),
                          "  = " + data[row]["en"].replace("\n", "|")]
        with open(sys.argv[5], "a", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(lines) + "\n")
    elif sys.argv[1] == "load":
        sys.exit(bool(load(sys.argv[2])))
    elif sys.argv[1] == "check":
        sys.exit(bool(load(sys.argv[2], write=False)))
    elif sys.argv[1] == "fill":
        fill()
    else:
        status()
