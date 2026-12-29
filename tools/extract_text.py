"""Export every language-table string with a stable ID, hash key and source fingerprint.

    py -3.11 tools/extract_text.py work/source/game/language/jp work/source/text
Rows that share one pool string are exported once, with every row index listed.
"""
import argparse
from hashlib import sha1
import json
from pathlib import Path

from csvb import LangTable


def units(table, name):
    groups = {}
    for i, (key, off, idx, text) in enumerate(table.rows):
        groups.setdefault((off, text), []).append(i)
    for (off, text), rows in groups.items():
        yield {"id": f"{name}:{rows[0]}", "rows": rows, "keys": [f"{table.rows[r][0]:08x}" for r in rows[:4]],
               "sha": sha1(text.encode()).hexdigest()[:10], "jp": text}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("tables", type=Path)
    ap.add_argument("output", type=Path)
    a = ap.parse_args()
    a.output.mkdir(parents=True, exist_ok=True)
    total = 0
    for path in sorted(a.tables.glob("*.bin")):
        name = path.stem.removeprefix("lang_")
        rows = list(units(LangTable(path.read_bytes()), name))
        total += len(rows)
        (a.output / f"{name}.json").write_text(json.dumps(rows, ensure_ascii=False, indent=0), encoding="utf-8")
        print(name, len(rows))
    print("units", total)


if __name__ == "__main__":
    main()
