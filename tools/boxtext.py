"""Which box every text is drawn in and what fits there; the text table for the skill's width gate (boxes.py).

    python -X utf8 tools/boxtext.py            writes work/boxtext.tsv, then runs the gate against docs/boxes.tsv
Script text: the window comes from the bytecode (tools/windows.py), checked in game (tools/debug/boxreport.py).
Exit 1 when a box has no measured row and shot, or an English text does not fit its box.
Blind spot: a row the script draws in pieces (a text ending in [;] goes on in the next one) is checked piece by piece;
a tour's WRAP lines (tools/debug/boxreport.py) show the ones that are too wide together.
"""
import json
import re
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache

import codec
import disc
import extract
import font
import vm
import windows

CELL = 12
PICTURE = 552  # windows this wide are on 640 px screens: their text is double size, with or without a [>]
FIELDS = {"title": 144}  # 24 bytes, so 144 px at most
DIALOGUE = (168, 264)  # px beside a portrait, and without one
# Window widths seen in game with a shot (docs/boxes.tsv). The eight other widths (60, 84, 120, 156, 180, 228,
# 252, 300) are in no toured scene, so their texts get the next measured width down.
MEASURED = (48, 72, 96, 108, 132, 144, 168, 192, 204, 216, 240, 264, 276, 288, 360, 552, 576)


NAMES = {"C": ("title",), "L": ("terrain",), "M": ("spell",), "N": ("party", "enemy"), "I": ("class-item",), "c": ("class-item",)}
STATS = {f"{n}" for n in range(221, 229)}  # STR .. SPE: two digits, or the Japanese rows would not fit either
FIRST_ITEM = "exe:075B10"  # Copper Sword
CLEARS = {0x90, 0x91, 0x92, 0x94}  # ops that open, define, empty or close a window


@lru_cache
def widest(kind):
    """The widest English name the code [I214], [N250] ... can insert. Classes and items share one area of the EXE."""
    names = [e["en"].strip() for p in extract.SCRIPT.glob("*.json") if kind == "C" or p.stem == "exe"
             for e in json.loads(p.read_text(encoding="utf-8"))["entries"] if e["box"] in NAMES[kind] and not e.get("same")
             and not (kind == "I" and e["id"] < FIRST_ITEM) and not (kind == "c" and e["id"] >= FIRST_ITEM)]
    return max(names, key=font.width) if all(names) else "W" * 20


def inserted(token):
    """What a control code draws: a number's digits, a name at its longest, else nothing."""
    if n := re.fullmatch(r"(?:%-?(\d))?H(\d+)", token):
        return "0" * int(n[1] or (2 if n[2] in STATS else 3))
    kind = re.match(r"([ILMNcC])\d", token)
    return widest(kind[1]) if kind else ""


def plain(line):
    """The line as drawn."""
    return codec.TOKEN.sub(lambda m: inserted(m[1]), line)


def cells(line):
    """The 2-byte codes the line is drawn with. A control code ends a letter pair, and each digit is its own cell."""
    out = b""
    for i, part in enumerate(codec.TOKEN.split(line)):
        text = inserted(part) if i % 2 else part
        for run in text if i % 2 and text.isdigit() else [text]:
            out += codec.encode(run, english=True)
    return out


def rows(text, px=0):
    """[(row, scale)] in a window px wide: [n] and [@] end a row, [>] doubles the size up to [<]."""
    out, scale = [], 1
    for row in re.split(r"\[n\]|\[@\]", text):
        out.append((row, 2 if px >= PICTURE or scale == 2 or "[>]" in row else 1))
        for code in re.findall(r"\[([<>])\]", row):
            scale = 2 if code == ">" else 1
    return out


def jp_width(text):
    return max(scale * CELL * len(codec.TOKEN.sub("", row).rstrip("　")) for row, scale in rows(text))


def width(entry, sizes):
    """px of the window a script entry is drawn in: the narrowest that can be open there and holds the Japanese. A
    longer Japanese row is no sign of a wider window than 168: the game wraps many of them by itself."""
    need = DIALOGUE[0] if entry["box"] == "plate" else min(jp_width(entry["jp"]), DIALOGUE[0])
    known = {s[0] for s in sizes if s} or DIALOGUE
    return min((w for w in known if w >= need), default=max(known))


def fits(row, px, scale=1):
    """After each letter pair the game wraps when the next one would start past px - 12. Only the pair that ends a string
    is exempt: it breaks the line instead. A string that ends in a control code has none (docs/re/text.md)."""
    xs = [x * scale for x in font.layout(cells(row))]
    last = px - CELL * scale
    return xs[-1] <= (px if scale == 1 and not row.endswith("]") else last) and all(x <= last for x in xs[:-1])


def wrap(text, px):
    """text with [n] put in where a row is full; the breaks it has stay. A last row of one short word is avoided."""
    out, scale = [], 1
    for part in re.split(r"(\[n\]|\[@\])", text):
        if part in ("[n]", "[@]"):
            out.append(part)
            continue
        big = 2 if px >= PICTURE or scale == 2 or "[>]" in part else 1
        rows = _fill(part, px, big)
        if len(rows) > 1 and len(codec.TOKEN.sub("", rows[-1])) < 8:
            for less in range(CELL, px // 3, CELL):
                even = _fill(part, px - less, big)
                if len(even) > len(rows):
                    break
                if len(codec.TOKEN.sub("", even[-1])) >= 8:
                    rows = even
                    break
        out.append("[n]".join(rows))
        for code in re.findall(r"\[([<>])\]", part):
            scale = 2 if code == ">" else 1
    return "".join(out)


def _fill(text, px, scale):
    rows = []
    for word in re.split(r" (?![^\[]*\])", text):  # not the space of a [ ] token
        if rows and fits(f"{rows[-1]} {word}", px, scale):
            rows[-1] += " " + word
        else:
            rows.append(word)
    return rows


def found_windows(entries_by_file):
    """{file: windows.windows of its script, with the sizes gfx/sprites.tsv changes}"""
    import gfx  # imports this module
    scripts, names = extract.scripts(), [n for n in entries_by_file if n != "exe"]
    with ProcessPoolExecutor(6) as pool:
        return dict(zip(names, pool.map(windows.windows, (gfx.patch(int(n), scripts[int(n)]) for n in names), chunksize=4)))


def _clears(code, d, at):
    """Does the subroutine at `at` empty or change the window before its return?"""
    while at in code and code[at].op not in (0x68, 0x64):
        i = code[at]
        if i.op in CLEARS or i.op == 0x66 and _clears(code, d, vm.u16(d, at + 1)):
            return True
        at = i.end
    return False


def pages(d, entries, sizes):
    """[(rows of the window, [entry, ..])]: the texts, name plate too, that stand in one box together."""
    code, at, out, page = vm.walk(d), {int(a, 16): e for e in entries for a in e["at"]}, [], []
    for a, i in sorted(code.items()):
        if i.text:
            e = at.get(i.text[0])
            if e and (not page or page[-1] is not e):
                page.append(e)
        elif i.op in CLEARS or i.op in (0x64, 0x65, 0x68) or i.op == 0xC3 and d[a + 1] in (0x6D, 0x6E) \
                or i.op == 0x66 and _clears(code, d, vm.u16(d, a + 1)):
            out.append(page)
            page = []
    heights = lambda p: [s[1] for e in p for s in sizes[int(e["at"][0], 16)] if s]  # noqa: E731
    return [(min(heights(p)) // CELL, p) for p in [*out, page] if len(p) > 1 and heights(p)]


def used(texts):
    """Rows that texts drawn after each other in one box take."""
    return sum(t.replace("[@][n]", "[n]").count("[n]") + t.replace("[@][n]", "[n]").count("[@]") for t in texts) \
        + sum(not t.endswith(("[;]", "[@]")) for t in texts[:-1]) + 1


def shared(entries_by_file, found=None):
    """{file: pages with more than a name plate and one text}"""
    scripts, found = extract.scripts(), found or found_windows(entries_by_file)
    return {n: [(rows, p) for rows, p in pages(scripts[int(n)], es, found[n]) if sum(e["box"] != "plate" for e in p) > 1]
            for n, es in entries_by_file.items() if n != "exe"}


def limits(entries_by_file, found=None, together=None):
    """{entry id: (px, rows)} for script text: the rows a window holds under its name plate before it scrolls without
    waiting for a button. A text the script repeats (`same`) gets the tightest of its places."""
    found = found or found_windows(entries_by_file)
    where, out = boxes(entries_by_file, found), {}
    for name, entries in entries_by_file.items():
        before = None
        for e in entries:
            if name != "exe" and e["id"] in where:
                px, japanese = where[e["id"]][1], e["jp"].count("[n]") + 1
                sizes = [s for s in found[name][int(e["at"][0], 16)] if s and s[0] >= min(px, DIALOGUE[0])]
                plate = before is not None and before["box"] == "plate" and e["box"] != "plate"
                rows = min(h for _, h in sizes) // CELL - plate if sizes else 4 if e["speaker"] else japanese
                if e["box"] in ("plate", "title"):
                    rows = 1
                key = e.get("same") or e["id"]
                old = out.get(key, (px, 99))
                out[key] = min(px, old[0]), min(max(rows, japanese), old[1])
            before = e
    for in_file in (together or shared(entries_by_file, found)).values():
        for rows, page in in_file:
            spare = max(0, rows - used([e["jp"] for e in page]))
            for e in page:
                key, own = e.get("same") or e["id"], used([e["jp"]])
                if e["box"] != "plate" and key in out:
                    out[key] = out[key][0], min(out[key][1], own + spare)
    return out


def boxes(entries_by_file, found=None):
    """{entry id: (group, px)}; one group per width, since only the width wraps a row (the height just scrolls)."""
    out, found = {}, found or found_windows(entries_by_file)
    for name, entries in entries_by_file.items():
        for e in entries:
            if e["box"] in ("debug", "save-title"):
                continue  # developer menus stay Japanese; the console draws the save title, not the game (exe.field)
            if name == "exe":
                out[e["id"]] = f"exe-{e['box']}", CELL * e["max"] // 2
            elif e["box"] in FIELDS:
                out[e["id"]] = e["box"], FIELDS[e["box"]]
            else:
                px = max(m for m in MEASURED if m <= width(e, found[name][int(e["at"][0], 16)]))
                out[e["id"]] = f"w{px}", 336 if px == 360 else px  # x -20 to 340 on a 320 px screen; the Japanese keeps to 336
    return out


def problems(texts, where):
    """English that is wider than its box or takes more bytes than its field. texts: build.translated()."""
    for e, english in (t for ts in texts.values() for t in ts if t[0]["id"] in where):
        group, px = where[e["id"]]
        if "max" in e:
            size = len(codec.encode(english, english=True))
            if size > e["max"]:
                yield f"{e['id']}: {size} bytes, {group} takes {e['max']}: {english}"
            continue
        if m := re.search(r"(\[(?!@)[^\]]+\])\[n\]", english):  # the original loses some too: 392030:11D8, 311046:06F7
            yield f"{e['id']}: the line break is lost after {m[1]}: end the row with a letter, or write {m[1]}[@][n]"
        for row, scale in rows(english, px):
            if not fits(row, px, scale):
                yield f"{e['id']}: {scale * font.width(plain(row))} px, {group} takes {px}: {row}"


def main():
    import build
    entries = build.committed()
    where = boxes(entries)
    texts = build.translated(entries)
    english = {e["id"]: en for ts in texts.values() for e, en in ts}
    out = disc.WORK / "boxtext.tsv"
    drawn = lambda text: "\\n".join(plain(row) for row, _ in rows(text)).replace("\t", " ")  # noqa: E731
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        for e in (e for es in entries.values() for e in es if e["id"] in where):
            f.write("\t".join((e["id"], where[e["id"]][0], drawn(e["jp"]), drawn(english.get(e["id"], "")))) + "\n")
    bad = list(problems(texts, where))
    print("\n".join(bad))
    gate = subprocess.run([sys.executable, "-X", "utf8", str(disc.ROOT / "tools" / "run_skill.py"), "boxes.py", str(out),
                           str(disc.ROOT / "docs" / "boxes.tsv"), "--root", str(disc.ROOT)], stdin=subprocess.DEVNULL)
    return 1 if bad or gate.returncode else 0


if __name__ == "__main__":
    sys.path.insert(0, str(disc.ROOT))
    sys.exit(main())
