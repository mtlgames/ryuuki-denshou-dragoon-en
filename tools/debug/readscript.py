"""Print script files as plain dialogue in story order, for reading: speaker: text, one box a line, repeats left out.

    python -X utf8 tools/debug/readscript.py 392010 392011 ... > work/read/part1.txt      (add --en for the English)
"""
import json
import re
import sys
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[2] / "script"
TOKEN = re.compile(r"\[[^\]]*\]")


def text(e, field):
    return TOKEN.sub("", e[field].replace("[n]", " " if field == "en" else "")).strip("　 ")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    field = "en" if "--en" in sys.argv else "jp"
    for name in (a for a in sys.argv[1:] if a != "--en"):
        print(f"\n## {name}")
        for e in json.loads((SCRIPT / f"{name}.json").read_text(encoding="utf-8"))["entries"]:
            if e["box"] == "title":
                print(f"[{text(e, field)}]")
            elif e["box"] == "dialogue" and not e.get("same") and text(e, field):
                print(f"{e['speaker']}: {text(e, field)}")
