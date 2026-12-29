"""Create the project glossary from the approved U.C. terms and the verified cast list.

Refuses to overwrite an existing glossary: later corrections are made in the JSON itself.
"""
import argparse
import json
from pathlib import Path

JAWIKI = "https://ja.wikipedia.org/wiki/機動戦士ガンダム_サイドストーリーズ"
ACDB = "https://www.animecharactersdatabase.com/source.php?id=109633"
# Terms specific to Battlefield Record's own mechanics and cast are not carried over.
CARRY = {"location", "mobile_suit", "mobile_armor", "weapon", "vehicle", "rank", "calendar", "conflict", "technology", "identity", "nickname", "person", "faction"}
# jp, en, gender, role, voice, confirmed (False = spelling still needs a source)
CAST = [
    ("トラヴィス・カークランド", "Travis Kirkland", "male", "First Lieutenant, Slave Wraith leader, codename Fixer", "Easygoing, wry, very capable, protective of subordinates", True),
    ("フレッド・リーバー", "Fred Reber", None, "Sergeant, Slave Wraith, codename Ripper", "Aggressive, eager for close combat", True),
    ("マーヴィン・ヘリオット", "Marvin Heriot", None, "Second Lieutenant, Slave Wraith, codename Bomber", "Sniper and explosives expert, mentally fragile", False),
    ("エドワード・リー", "Edward Lee", None, "Corporal, Slave Wraith, codename Hire", "Big reactions, expert with vehicles", False),
    ("ドリス・ブラント", "Doris Brandt", "female", "Sergeant Major, Slave Wraith, codename Diver", "Hacker and forger", False),
    ("グレイヴ", "Grave", None, "Federation commander over Slave Wraith", "Cold, ruthless", False),
    ("クロエ・クローチェ", "Chloe Croce", "female", "Pale Rider pilot", None, True),
    ("ヴィンセント・グライスナー", "Vincent Gleissner", None, "Sergeant Major, later Second Lieutenant, Marchosias G Platoon", "Earnest and balanced", True),
    ("ダグ・シュナイド", "Doug Schneid", None, "Captain, Marchosias commander and instructor", "Father figure of the squad", True),
    ("リベリオ・リンケ", "Riberio Linke", None, "Corporal, Marchosias G Platoon", "Light-hearted joker with a cold side", False),
    ("ギー・ヘルムート", "Guy Helmut", None, "Sergeant, Marchosias F Platoon leader", "Self-serving, later proud of the unit", False),
    ("セベロ・オズワルド", "Severo Oswald", None, "Sergeant Major, Marchosias A Platoon leader", "Proud and narrow-minded", False),
    ("アルバート・ベル", "Albert Bell", None, "Corporal, Marchosias", "Timid, looks up to Vincent", False),
    ("アンネローゼ・ローゼンハイン", "Annerose Rosenheim", None, "Sergeant, Marchosias, Newtype potential", "Sharp intuition", True),
]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("base", type=Path, help="approved U.C. glossary JSON")
    ap.add_argument("output", type=Path)
    args = ap.parse_args()
    base = json.loads(args.base.read_text(encoding="utf-8"))
    kinds = sorted({t["kind"] for t in base["terms"]})
    terms = [{"kind": t["kind"], "jp": t["jp"], "en": t["en"], "sources": ["battlefield-record"]}
             for t in base["terms"] if t["kind"] in CARRY or t["jp"] in ("地球連邦軍", "ジオン公国")]
    cast = [{"jp": j, "en": e, "gender": g, "role": r, "voice": v, "confirmed": c,
             "sources": ["jawiki"] + (["acdb"] if c else [])} for j, e, g, r, v, c in CAST]
    data = {"schema": 1, "sources": {"jawiki": JAWIKI, "acdb": ACDB,
            "battlefield-record": "https://github.com/retro-trans/Gundam-Battlefield-Record"},
            "characters": cast, "terms": terms}
    with args.output.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print("kinds in base:", kinds)
    print(len(cast), "characters,", len(terms), "terms")


if __name__ == "__main__":
    main()
