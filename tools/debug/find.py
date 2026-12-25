"""Find lines of the script: every entry whose Japanese or English matches.

    python -X utf8 tools/debug/find.py JP_REGEX [EN_REGEX] [--not EN_REGEX] [--files 392,393] [--max 60]
    python -X utf8 tools/debug/find.py --ids 392012:0B6E,392012:3DE6 [--near 2]   those entries and their neighbours

One row per entry: id, speaker, JP, English (line breaks as /, other codes dropped).
"""
import argparse
import json
import re
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[2] / "script"


def text(s):
    return re.sub(r"\[[^\]]*\]", "", s.replace("[n]", "/").replace("\n", "/")).replace("　", " ").strip()


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("jp", nargs="?", default="")
    p.add_argument("en", nargs="?", default="")
    p.add_argument("--not", dest="without")
    p.add_argument("--files", default="")
    p.add_argument("--ids", default="")
    p.add_argument("--near", type=int, default=0)
    p.add_argument("--max", type=int, default=60)
    a = p.parse_args()
    ids, n = {i for i in a.ids.split(",") if i}, 0
    for path in sorted(SCRIPT.glob("*.json")):
        if a.files and not path.stem.startswith(tuple(a.files.split(","))):
            continue
        entries = json.loads(path.read_text(encoding="utf-8"))["entries"]
        for k, e in enumerate(entries):
            jp, en = text(e["jp"]), text(e["en"])
            if ids:
                hit = any(x["id"] in ids for x in entries[max(0, k - a.near):k + a.near + 1])
            else:
                hit = re.search(a.jp, jp.replace("/", "")) and re.search(a.en, en.replace("/", " ")) and not (
                    a.without and re.search(a.without, en.replace("/", " ")))
            if hit and (n := n + 1) <= a.max:
                print(e["id"], e.get("speaker") or "-", jp, en, sep=" | ")
    print(f"{n} entries")


if __name__ == "__main__":
    main()
