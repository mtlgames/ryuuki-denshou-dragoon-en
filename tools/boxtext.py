"""Which box every text is drawn in and what fits there; the text table for the skill's width gate (boxes.py).

    python -X utf8 tools/boxtext.py            writes work/boxtext.tsv, then runs the gate against docs/boxes.tsv
Script text: the window comes from the bytecode (tools/windows.py), checked in game (tools/debug/boxreport.py).
Exit 1 when a box has no measured row and shot, or an English text does not fit its box.
"""
import re
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor

import codec
import disc
import extract
import font
import windows

CELL = 12
PICTURE = 552  # windows this wide are on 640 px screens, where the text is drawn at double width
FIELDS = {"title": (144, 1)}  # 24 bytes, so 144 px at most
DIALOGUE = ((168, 60), (264, 60))


def plain(line):
    """The line as drawn: a number as its digits, a name as the widest name (20 letters)."""
    def token(m):
        code = m[1]
        if re.match(r"H\d", code):
            return "0" * 5
        return "W" * 20 if re.match(r"[ILMNc]\d", code) else "　" * 12 if re.match(r"C\d", code) else ""
    return codec.TOKEN.sub(token, line)


def jp_width(line):
    return CELL * len(codec.TOKEN.sub("", line))


def usable(size):
    """(text px per line, lines) of a window."""
    w, h = size
    return (w // 2 if w >= PICTURE else w), max(1, h // CELL)


def box(entry, sizes):
    """(group, px, lines) for a script entry: the narrowest window that can be open there and holds the Japanese."""
    if entry["box"] in FIELDS:
        return (entry["box"], *FIELDS[entry["box"]])
    lines = entry["jp"].split("[n]")
    need = max(jp_width(t.rstrip("　")) for t in lines)
    known = sorted((s for s in sizes if s and (entry["box"] != "plate" or s[0] >= DIALOGUE[0][0])), key=usable)
    fits = [s for s in known if usable(s)[0] >= need] or [s for s in DIALOGUE if s[0] >= need] or known[-1:] or [DIALOGUE[1]]
    size = fits[0]
    return (f"w{size[0]}", *usable(size))  # one group per width: only the width wraps a line, the height just scrolls


def fits(line, px):
    """The game wraps when the next letter pair would start past px - 12."""
    xs = font.layout(codec.encode(plain(line), english=True))
    return xs[-1] <= px and all(x <= px - CELL for x in xs[:-1])


def boxes(entries_by_file):
    """{entry id: (group, px, lines)}"""
    scripts, out = extract.scripts(), {}
    names = [n for n in entries_by_file if n != "exe"]
    with ProcessPoolExecutor(6) as pool:
        found = dict(zip(names, pool.map(windows.windows, (scripts[int(n)] for n in names), chunksize=4)))
    for name, entries in entries_by_file.items():
        sizes = found.get(name, {})
        for e in entries:
            if e["box"] in ("debug", "save-title"):
                continue  # developer menus stay Japanese; the console draws the save title, not the game (exe.field)
            if name == "exe":
                out[e["id"]] = (f"exe-{e['box']}", CELL * e["max"] // 2, 1)
            else:
                out[e["id"]] = box(e, sizes[int(e["at"][0], 16)])
    return out


def problems(entries_by_file, where):
    """English that is wider than its box or takes more bytes than its field."""
    for e in (e for es in entries_by_file.values() for e in es if e["en"] and e["id"] in where):
        group, px, _ = where[e["id"]]
        if "max" in e:
            size = len(codec.encode(e["en"], english=True))
            if size > e["max"]:
                yield f"{e['id']}: {size} bytes, {group} takes {e['max']}: {e['en']}"
            continue
        for line in e["en"].split("[n]"):
            if not fits(line, px):
                yield f"{e['id']}: {font.width(plain(line))} px, {group} takes {px}: {line}"


def main():
    import build
    entries = build.committed()
    where = boxes(entries)
    out = disc.WORK / "boxtext.tsv"
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        for e in (e for es in entries.values() for e in es if e["id"] in where):
            f.write("\t".join((e["id"], where[e["id"]][0], plain(e["jp"].replace("[n]", "\\n")).replace("\t", " "),
                               e["en"].replace("[n]", "\\n"))) + "\n")
    bad = list(problems(entries, where))
    print("\n".join(bad))
    gate = subprocess.run([sys.executable, "-X", "utf8", str(disc.ROOT / "tools" / "run_skill.py"), "boxes.py", str(out),
                           str(disc.ROOT / "docs" / "boxes.tsv"), "--root", str(disc.ROOT)], stdin=subprocess.DEVNULL)
    return 1 if bad or gate.returncode else 0


if __name__ == "__main__":
    sys.path.insert(0, str(disc.ROOT))
    sys.exit(main())
