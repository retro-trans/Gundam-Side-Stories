"""Final proofreading checks over the finished translation. Prints rows to look at; changes nothing."""
import re
import sys

import batch

CHECKS = [
    ("double word", re.compile(r"\b(\w+) \1\b(?<!had had)(?<!that that)", re.I)),
    ("spacing", re.compile(r"[^\n ]  +\S| [,.!?;:](?!\.)|[a-z][,;!?][A-Za-z]|\( | \)| \n|\n ")),
    ("punctuation", re.compile(r"\.\.\.\.|,,|\?\?\?|;;|[^.]\.\.(?!\.)(?<!\.\.\.)|!\.|\?\.|,\.|\.,")),
    ("British spelling", re.compile(r"\b\w*(colour|armour|defence|honour|favour|manoeuv|grey|centre|metre|behaviour|"
                                    r"travell|cancell(?!ation)|recognis|realis(?!t|m)|organis(?!m)|towards|whilst|licence)\w*", re.I)),
    ("typographic mark", re.compile("[\u2018\u2019\u201c\u201d\u2026\u2013\u2014]")),
    ("a/an", re.compile(r"\ba (?=[aeio]\w)(?!one\b|once\b|One )|\ban (?=[bcdfgjklpqtvwyz][a-z])", re.I)),
    ("spelling", re.compile(r"\b(teh|recieve|seperate|definately|occured|untill|wich|thier|beseige|accomodate|supress|"
                            r"ocurr\w*|agressive|persue|manuever|lieutenent|sargeant|wierd|refered|sucess\w*)\b", re.I)),
]


def main():
    count = 0
    for path in sorted(batch.SRC.glob("*.json")):
        data = batch.working(path.stem)
        for u in batch.source(path.stem):
            row = u["id"].split(":")[1]
            en = data.get(row, {}).get("en")
            if en is None:
                continue
            found = [(name, m) for name, rx in CHECKS if (m := rx.search(en))]
            if en.count('"') % 2:
                found.append(("unpaired quote", re.search('"', en)))
            for name, m in found:
                count += 1
                print(f"{path.stem}:{row} {name}: {en[max(0, m.start() - 30):m.end() + 25]!r}")
    print(count, "notes")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
