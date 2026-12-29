"""Bring names and terms in the finished translation in line with the glossary.

    py -3.11 tools/fix_names.py            show what would change
    py -3.11 tools/fix_names.py --write    change it

The rules live in work/glossary/spelling.json: [pattern, replacement] pairs, applied in order.
"""
import json
from pathlib import Path
import re
import sys

import batch

RULES = json.loads((batch.ROOT / "work/glossary/spelling.json").read_text("utf-8"))


def main():
    total = 0
    for path in sorted(batch.SRC.glob("*.json")):
        units, data = {u["id"].split(":")[1]: u for u in batch.source(path.stem)}, batch.working(path.stem)
        hits = 0
        for row, entry in data.items():
            new = entry["en"]
            for old, good in RULES:
                new = re.sub(old, good, new)
            if new == entry["en"]:
                continue
            if problem := batch.check(units[row], new):
                sys.exit(f"{path.stem}:{row}: {problem}")
            hits += 1
            i = next((i for i, (a, b) in enumerate(zip(entry["en"], new)) if a != b), 0)
            print(f"{path.stem}:{row}  {entry['en'][max(0, i - 25):i + 30]!r} -> {new[max(0, i - 25):i + 30]!r}")
            entry["en"] = new
        total += hits
        if hits and "--write" in sys.argv:
            batch.save(path.stem, data)
    print(total, "rows", "changed" if "--write" in sys.argv else "would change")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
