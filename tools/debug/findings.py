"""Turn review reports (tools/debug/review.py) into a list to judge and a fix file for `batches.py fix`.

    python -X utf8 tools/debug/findings.py work/review/b050.md .. --out work/review/fix_a.tsv [--level Important]
        prints each finding at that level or above: id, the English now, the suggestion, the reason; writes the
        suggestions (id<TAB>English) to --out. Delete the rows you reject, then `batches.py fix FILE --since none`.
    python -X utf8 tools/debug/findings.py work/review/*.md --polish docs/polish.md     files the Minors there

The control codes the English opens or ends with now are put back round the suggestion.
"""
import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LEVELS = ["Critical", "Important", "Minor"]


def findings(path):
    """[(level, id, suggestion, reason)] of one report."""
    level, out = None, []
    for line in path.read_text(encoding="utf-8").splitlines():
        if m := re.match(r"#+\s*(Critical|Important|Minor|Assessment)", line):
            level = m[1]
        elif level in LEVELS and (m := re.match(r"\s*[-*]\s*[`*]*((?:\d{6}|exe):[0-9A-Fa-f]{4,6})", line)):
            body = line[m.end():].strip("`* -:")
            quoted = re.findall(r"(?:-|:|\u2014|\u2192|->) ?`([^`]*)`", line[m.end():])
            good = quoted[-1] if quoted else body.rsplit(" - ", 1)[-1].strip("`* ")
            out.append((level, m[1], good.replace(" / ", " "), body))
    return out


def codes(en):
    """The control codes at both ends of an English line, line breaks left out."""
    head = re.match(r"(?:\[[^\]]*\])*", en)[0]
    tail = re.search(r"(?:\[[^\]]*\])*$", en[len(head):])[0]
    return head, tail


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("reports", nargs="+", type=Path)
    p.add_argument("--out", type=Path)
    p.add_argument("--level", default="Important", choices=LEVELS)
    p.add_argument("--why", action="store_true", help="also the reviewer's reason")
    p.add_argument("--polish", type=Path)
    a = p.parse_args()
    now = {e["id"]: e for f in (ROOT / "script").glob("*.json") for e in json.loads(f.read_text(encoding="utf-8"))["entries"]}
    rows, minors = [], []
    for path in (p for p in a.reports if not p.name.endswith((".prompt.md", ".failed.md"))):
        for level, i, good, body in findings(path):
            if i not in now:
                print(f"?? {path.stem} {i}: no such entry")
                continue
            if a.polish:
                if level == "Minor":
                    minors.append(f"- [ ] {i} - {body}")
            elif LEVELS.index(level) <= LEVELS.index(a.level):
                e = now[i]
                source = e if e["en"] or not e.get("same") else now[e["same"]]
                head, tail = codes(source["en"]) if not good.startswith("[") else ("", "")
                if source["en"].replace("[n]", " ").replace("\n", " ") == f"{head}{good}{tail}":
                    continue  # applied already
                rows.append(f"{source['id']}\t{head}{good}{tail}")
                jp, en = (s.replace("[n]", " ").replace("\n", " ") for s in (e["jp"], source["en"]))
                print(f"{level[0]} {source['id']} {e.get('speaker') or ''}: {jp}\n  NOW {en}\n  NEW {good}")
                for other in dict.fromkeys(re.findall(r"(?:\d{6}|exe):[0-9A-Fa-f]{4,6}", body)):
                    if other in now and other != i:  # a finding on two lines gives one suggestion: judge the rest by hand
                        print(f"  ALSO {other} {now[other]['en'].replace('[n]', ' ')}")
                if a.why:
                    print(f"  WHY {body[:600]}")
    if a.polish:
        old = a.polish.read_text(encoding="utf-8") if a.polish.is_file() else "# Polish list\n"
        new = [m for m in minors if m not in old]
        a.polish.write_text(old.rstrip("\n") + "\n" + "\n".join(new) + "\n", encoding="utf-8")
        print(f"{len(new)} minors added to {a.polish}")
    elif a.out:
        a.out.write_text("\n".join(rows) + "\n", encoding="utf-8")
        print(f"{len(rows)} suggestions in {a.out}")


if __name__ == "__main__":
    main()
