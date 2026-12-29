"""Write English-only copies (*.en.json) of the working translation, safe to commit.

    py -3.11 tools/strip_jp.py
Each copy maps row number -> [source fingerprint, English]. The Japanese itself stays in work/source.
Also checks that nothing else meant for git contains long Japanese text.
"""
import json
from pathlib import Path
import re
import sys

from batch import JP, OUT, ROOT

RUN = re.compile(r"[\u3041-\u30ff\u3400-\u9fff\u3001\u3002\uff01-\uff60]{18,}")  # names and UI terms are shorter


def main():
    total = 0
    for path in sorted(OUT.glob("*.json")):
        if path.name.endswith(".en.json"):
            continue
        data = json.loads(path.read_text("utf-8"))
        text = data if path.stem in ("eboot", "trophies") else {k: [v["sha"], v["en"]] for k, v in data.items()}
        out = json.dumps(text, ensure_ascii=False, indent=1) + "\n"
        if JP.search(out):
            sys.exit(f"{path.name}: Japanese in the English text")
        path.with_name(f"{path.stem}.en.json").write_text(out, encoding="utf-8", newline="\n")
        total += len(text)
    print(f"{total} records written as *.en.json")
    found = [p.relative_to(ROOT).as_posix() for folder in ("tools", "docs", "work/glossary", "work/translation")
             for p in (ROOT / folder).rglob("*") if p.is_file() and p.suffix in (".py", ".md", ".json", ".txt")
             and not (p.suffix == ".json" and "translation" in p.parts and not p.name.endswith(".en.json"))
             and RUN.search(p.read_text("utf-8"))]
    print("files with long Japanese text:", ", ".join(found) or "none")
    sys.exit(bool(found))


if __name__ == "__main__":
    main()
