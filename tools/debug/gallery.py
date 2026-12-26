"""Show every text of the built disc in the game's own windows (gallery.lua): contact sheets, overflow log, coverage.

    python -X utf8 tools/debug/gallery.py [--files 391001,392000] [--limit N] [--out work/qa/gallery]
A page is what stands in one window together (name plate + lines), read from the scripts of the built archive and drawn
at its real window size by the game; EXE names are shown five a page through the codes that insert them. Inserted values
are the widest ones (longest name, all digits 9). Leaves in OUT:
  shots/<block>/<page>.png   sheets/<group>_NN.png (a page the script repeats is drawn, but shot once)
  report.txt                 pages that wrapped or scrolled by themselves; pages never drawn
  cover/log.txt, cover/strings.tsv   for textcover.py: each entry of script/ and whether the game drew it
Exit 1 when a page was not drawn. An unchanged block of pages is not run again.
Blind spots: positions, portraits and pictures around the window (the scene tours show those).
"""
import argparse
import hashlib
import json
import re
import shutil
import struct
import subprocess
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT), str(Path(__file__).parent)]
import boxreport  # noqa: E402
import boxtext  # noqa: E402
import build  # noqa: E402
import codec  # noqa: E402
import disc  # noqa: E402
import extract  # noqa: E402
import gfx  # noqa: E402
import insert  # noqa: E402
import lzik  # noqa: E402
import vm  # noqa: E402
from skill import SKILL  # noqa: E402

sys.path.append(str(Path(SKILL) / "scripts"))
from pool import run_cmd, run_pool  # noqa: E402

CARRIER = "m1001_0"
PAGE_AT, LOOP_AT = 0x100, 0x20
DONE, NEXT = 998, 999
BLOCK = 400  # pages per cold boot
BREAKS = boxtext.CLEARS | {0x64, 0x65, 0x68}
# EXE name tables: {box: (letter of the code that inserts one, file offset of the name of value 0, record size)}
TABLES = {"spell": ("M", 0x77CF8 - 53, 53), "terrain": ("L", 0x78D88, 38), "item": ("I", 0x75AD2, 62),
          "class": ("c", 0x74210 - 50, 50), "party": ("N", 0x6AF3D, 76), "enemy": ("N", 0x6AF3D, 76)}
KIND = {t[0]: k for k, t in TABLES.items()}  # N: enemy (the longer names)


def arg(value, flag=0):
    return struct.pack("<HH", value % 0x10000, flag)


def setvar(n, value):
    return b"\x7c" + arg(n, 1) + arg(value)


def head():
    """Fade in, then: wait until NEXT differs from DONE, run the page."""
    intro = b"\x9b" + arg(-1, 0xFFFF) + arg(20) + b"\x8c"
    loop = b"\x8a" + arg(1) + b"\x6e" + arg(NEXT, 1) + arg(DONE, 1) + struct.pack("<H", PAGE_AT) \
        + b"\x64" + struct.pack("<H", LOOP_AT)
    start = struct.pack("<HH", 4, 4) + intro
    return start + b"\x64" + struct.pack("<H", LOOP_AT) + bytes(LOOP_AT - len(start) - 3) + loop


def table(entry):
    """(kind, value) of the EXE name entry."""
    kind = entry["box"]
    if kind == "class-item":
        kind = "class" if entry["id"] < boxtext.FIRST_ITEM else "item"
    if kind not in TABLES:
        return None
    _, base, size = TABLES[kind]
    value, rest = divmod(int(entry["at"][0], 16) - base, size)
    return (kind, value) if not rest else None


def script_pages(job):
    """[(entry ids, (w, h), [instruction bytes or (bytes before the end offset, text)])] of one built script."""
    fid, d, new, texts, entries = job
    _, back, sizes = boxreport.offsets((fid, d, texts))
    code, owner = vm.walk(new, vm.entries(d)), {int(a, 16): e for e in entries for a in e["at"]}
    out, ids, items, boxes = [], [], [], []

    def flush():
        nonlocal ids, items, boxes
        if ids:
            w = min(b[0] for b in boxes) if boxes else boxtext.DIALOGUE[0]
            h = min((b[1] for b in boxes if b[0] == w), default=60)
            out.append((ids, (w, h), items))
        ids, items, boxes = [], [], []

    for at, i in sorted(code.items()):
        if i.text:
            a, b = i.text
            items.append((bytes(new[at:a - 2]), bytes(new[a:b])))
            e = owner.get(back.get(a))
            if e and e["id"] not in ids:
                ids.append(e["id"])
                need = boxtext.width(e, sizes[back[a]])
                boxes += [s for s in sizes[back[a]] if s and s[0] == need]
        elif i.op == insert.NEWLINE[0]:
            items.append((bytes(new[at:i.end]), None))
        elif i.op in BREAKS or i.op == 0xC3 and new[at + 1] in (0x6D, 0x6E) \
                or i.op == 0x66 and boxtext._clears(code, new, vm.u16(new, at + 1)):
            flush()
    flush()
    return fid, out


def values(items):
    """{variable: value}: the widest value for every code in the texts."""
    out = {}
    for _, text in items:
        for token in codec.CODE.findall(re.sub(CELL, b"\0", text or b"").decode("ascii")):
            if n := re.fullmatch(r"(?:%-?\d)?H(\d{3})", token):
                out.setdefault(int(n[1]), min(int("9" * len(boxtext.inserted(token))), 0xFFFF))
            elif (n := re.fullmatch(r"([ILMNc])(\d{3})", token)) and WIDEST:
                out[int(n[2])] = WIDEST[KIND[n[1]]]
    return out


WIDEST = {}  # kind -> value of its widest English name
CELL = rb"[\x80-\xff][\0-\xff]"  # codec.decode() can lose its place in English letter pairs
HIDE = re.compile(CELL + rb"|%-\d|(-\d)")  # [-n]: menus draw a page hidden, then show it with [+n]


def bytecode(size, items, wide_before):
    """The page as a script fragment for PAGE_AT, after closing the page before it."""
    (w, h), wide = size, size[0] > 360
    out = bytearray(b"" if wide_before is None else b"\xc3\x6e" if wide_before else b"\x94")
    out += b"\x8a" + arg(1)
    if wide and not wide_before:  # 640 px mode, never back: main() draws these pages last
        out += b"\xdd" + arg(32769) + b"\x8a" + arg(2)
    for n, v in values(items).items():
        out += setvar(n, v)
    if wide:
        out += b"\xc3\x6d" + arg(h // 12)
    else:
        out += b"\x90" + arg(3) + arg(2 * (160 - w // 2)) + arg(2 * max(4, 60 - h // 4)) + arg(w) + arg(h)
    # the page before may have left double size on or off (scripts open a caption with one [>] for several windows)
    for prefix, text in [(b"\x95", b">" if wide else b"<"), *items]:
        out += prefix
        if text is not None:
            text = HIDE.sub(lambda m: b"" if m[1] else m[0], text)
            out += struct.pack("<H", PAGE_AT + len(out) + 2 + len(text)) + text
    out += b"\x7c" + arg(DONE, 1) + arg(NEXT, 1) + b"\x64" + struct.pack("<H", LOOP_AT)
    return bytes(out)


def say(text):
    return b"\x95", codec.encode(text, english=True)


def all_pages(entries, files):
    """[(name, sheet group, entry ids, size, items)] in a fixed order."""
    raw = extract.scripts()
    built = dict(disc.entries((disc.WORK / "tree_dragoon_en" / "RYUKI.BIN").read_bytes()))
    texts = build.translated(entries)
    jobs = []
    for name, es in entries.items():
        if name == "exe" or int(name) in extract.DEBUG_FILES or files and name not in files:
            continue
        new = built[int(name)]
        new = lzik.decompress(new) if new.startswith(lzik.MAGIC) else new
        jobs.append((int(name), gfx.patch(int(name), raw[int(name)]), new, texts[name], es))
    out = []
    with ProcessPoolExecutor(6) as pool:
        for fid, pages in pool.map(script_pages, jobs, chunksize=4):
            for k, (ids, size, items) in enumerate(pages):
                titles = [p[1:3] for p, t in items if p[:1] == b"\xa1"]  # the variable that gets the title's slot
                items = items + [say("[!0][C%03d]" % struct.unpack("<H", v)[0]) for v in titles]
                out.append((f"{fid}_{k:03d}", "w%dx%d" % size, ids, size, items))
    if not files:
        names = defaultdict(list)
        for e in entries["exe"]:
            if t := table(e):
                names[t[0]].append((t[1], e["id"]))
        for kind, rows in names.items():
            for k in range(0, len(rows), 5):
                items = []
                for j, (value, _) in enumerate(rows[k:k + 5]):
                    items += [(b"\x8b", None)] * bool(j) + [(setvar(214, value) + b"\x95", b"!0" + b"%s214" % TABLES[kind][0].encode())]
                out.append((f"exe_{kind}_{k // 5:03d}", f"exe-{kind}", [i for _, i in rows[k:k + 5]], (168, 60), items))
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--files", help="only these script files (comma separated); no sheets of the others are touched")
    p.add_argument("--limit", type=int, help="first N pages (a trial)")
    p.add_argument("--out", default="work/qa/gallery")
    p.add_argument("--rom", default="build/dragoon_en.cue")
    p.add_argument("--workers", type=int, default=8)
    a = p.parse_args()
    out, entries = ROOT / a.out, build.committed()
    english = {e["id"]: e["en"] for es in entries.values() for e in es}
    for e in entries["exe"]:
        if t := table(e):
            best = WIDEST.get(t[0])
            if best is None or boxtext.font.width(e["en"]) > best[0]:
                WIDEST[t[0]] = boxtext.font.width(e["en"]), t[1]
    WIDEST.update({k: v[1] for k, v in WIDEST.items()})
    pages = all_pages(entries, a.files and a.files.split(","))[:a.limit]
    pages.sort(key=lambda q: q[3][0] > 360)  # the 640 px pages last: fewer mode switches
    first, shoot = {}, []
    same = {e["id"]: e.get("same") or e["id"] for es in entries.values() for e in es}
    for q in pages:
        shoot.append(first.setdefault((q[1], tuple(same[i] for i in q[2])), q[0]) == q[0])
    blocks = {k // BLOCK: (pages[k:k + BLOCK], shoot[k:k + BLOCK]) for k in range(0, len(pages), BLOCK)}
    print(f"{len(pages)} pages, {sum(shoot)} shot, {len(blocks)} blocks", flush=True)
    exe = (disc.WORK / "tree_dragoon_en" / "SLPS_010.35").read_bytes()
    code = b"".join((ROOT / "tools/debug" / n).read_bytes() for n in ("gallery.lua", "warp.lua"))
    keys = {}

    def job(n):
        d = out / "shots" / f"{n:03d}"
        shutil.rmtree(d, ignore_errors=True)
        d.mkdir(parents=True)
        (d / "pages.lua").write_text(lua[n], encoding="utf-8")
        cmd = [sys.executable, "-X", "utf8", str(Path(SKILL) / "scripts" / "emu.py"), a.rom, "--out", str(d), "--debugger",
               "--script", "tools/debug/warp.lua", "--script", "tools/debug/gallery.lua", "--var", f"SCENE='{CARRIER}'",
               "--var", f"CARRIER={int(re.search(r'[0-9]+', CARRIER)[0])}", "--var", f"HEAD='{head().hex()}'",
               "--var", f"PAGES='{(d / 'pages.lua').relative_to(ROOT).as_posix()}'",
               "--frames", str(6000 + 400 * len(blocks[n][0])), "--timeout", "600"]
        return run_cmd(cmd, d / "run.log", timeout=700)

    lua = {}
    for n, (rows, shots) in blocks.items():
        before, lines = None, []
        for (name, _, _, size, items), shot in zip(rows, shots):
            lines.append('{"%s","%s",%s}' % (name, bytecode(size, items, before).hex(), str(shot).lower()))
            before = size[0] > 360
        lua[n] = "return {\n" + ",\n".join(lines) + "}\n"
        keys[n] = hashlib.sha1(lua[n].encode() + exe + code + head()).hexdigest()
    run_pool(blocks, job, workers=a.workers, key=keys.get, marker=lambda n: out / "shots" / f"{n:03d}" / "done")

    drawn, notes, reached = set(), defaultdict(Counter), set()
    for n in blocks:
        log = out / "shots" / f"{n:03d}" / "log.txt"
        for line in log.read_text(encoding="utf-8", errors="replace").splitlines() if log.is_file() else []:
            word, _, page = line.partition(" ")
            if word == "PAGE":
                drawn.add(page)
            elif word in ("WRAP", "SCROLL"):
                notes[page][word] += 1
    report = []
    for name, group, ids, size, _ in pages:
        if name not in drawn:
            report.append(f"NOT DRAWN {name} {ids}")
        else:
            reached |= set(ids)
        if name in notes:
            report.append(f"{dict(notes[name])} {name} {size} " + " | ".join(f"{i} {english[i] or english[same[i]]}" for i in ids))
    (out / "report.txt").write_text("\n".join(report) + "\n", encoding="utf-8")
    cover = out / "cover"
    cover.mkdir(parents=True, exist_ok=True)
    ids = [e["id"] for es in entries.values() for e in es if e["box"] != "debug"]
    (cover / "strings.tsv").write_text("".join(f"{i}\t{k:X}\n" for k, i in enumerate(ids)), encoding="utf-8", newline="\n")
    (cover / "log.txt").write_text("".join(f"TEXT {k:X}\n" for k, i in enumerate(ids) if i in reached), encoding="utf-8")
    shutil.copy(cover / "strings.tsv", ROOT / "build" / "strings.tsv")
    sheets(out, [(q, out / "shots" / f"{k // BLOCK:03d}" / f"{q[0]}.png") for k, q in enumerate(pages) if shoot[k]])
    missing = len(pages) - len(drawn & {q[0] for q in pages})
    print(f"{len(reached)} entries drawn, {missing} pages not drawn, {len(notes)} pages wrapped or scrolled: {a.out}/report.txt")
    return 1 if missing else 0


def sheets(out, shots):
    """Crops of the windows at double size, one set per window size."""
    folder, groups, cmds = out / "sheets", defaultdict(list), []
    shutil.rmtree(folder, ignore_errors=True)
    folder.mkdir(parents=True)
    for (_, group, _, size, _), png in shots:
        groups[group, size].append(png)
    for (group, (w, h)), pngs in groups.items():
        if w > 360:
            crop, zoom = "0,140,640,100", 1  # 640x240 frames; captions end at the bottom edge, whatever their height
        else:
            x, y = max(0, 160 - w // 2 - 8), max(4, 60 - h // 4) + 14  # the frame's top edge is 17 px below the op's y
            crop, zoom = f"{x},{y},{min(320 - x, w + 16)},{min(240 - y, h + 20)}", 2
        cw, ch = (int(v) * zoom + 8 for v in crop.split(",")[2:])
        cols = max(1, 1900 // cw)
        size = cols * max(1, min(12, 1500 // ch))
        for k in range(0, len(pngs), size):
            part = [str(f) for f in pngs[k:k + size] if f.is_file()]
            if part:
                cmds.append((sys.executable, "-X", "utf8", str(Path(SKILL) / "scripts" / "sheet.py"), *part, "--crop", crop,
                             "--zoom", str(zoom), "--cols", str(cols), "--max", str(size),
                             "--out", str(folder / f"{group}_{k // size:03d}_sheet.png")))
    run_pool(cmds, lambda c: subprocess.run(c, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL).returncode, workers=8)
    print(len(cmds), "sheets")


if __name__ == "__main__":
    sys.exit(main())
