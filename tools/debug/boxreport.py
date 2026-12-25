"""Compare the windows a tour logged (boxtour.py) with the ones tools/windows.py reads from the scripts.

    python -X utf8 tools/debug/boxreport.py [--out work/qa/boxes]
Prints, per window size: strings seen, self-wraps, scrolls and a shot; then every string whose real window is not one
of its static ones. Offsets in the log are those of the marker build, so they are mapped back through insert.rebuild.
"""
import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT)]
import boxtext  # noqa: E402
import build  # noqa: E402
import extract  # noqa: E402
import insert  # noqa: E402
import vm  # noqa: E402
import windows  # noqa: E402

TEXT = re.compile(r"TEXT (\d+) ([0-9A-F]{4}) (\d+) (\d+) (\d+) (\d+) (\d+) (\d+) frame (\d+)")


def file_id(script):
    return 390000 + script if script < 10000 else 300000 + script


def offsets(job):
    """(file id, {offset in the marker build: original offset}, {original offset: static sizes})"""
    fid, d, texts = job
    table = vm.entries(d)
    new = insert.rebuild(d, texts) if texts else d
    code = vm.walk(d)
    texted = [(at, i.text[0]) for at, i in sorted(code.items()) if i.text]
    at_of = {text: at for at, text in texted}
    ats = {at_of[int(e["at"][0], 16)]: [int(a, 16) for a in e["at"]] for e, _ in texts}
    # a box's English may have more or fewer rows and style strings than the Japanese
    spans = insert.plan(d, code, texts)
    kept = [(at, o) for at, o in texted if not any(a <= at < b for a, b, _ in spans)]
    for a, _, items in spans:
        row = 0
        for _, text in items:
            if text is None:
                row += 1
            else:
                kept.append((a, ats[a][min(row, len(ats[a]) - 1)]))
    old = [o for _, o in sorted(kept, key=lambda x: x[0])]  # stable: rows of one box keep their order
    built = [i.text[0] for _, i in sorted(vm.walk(new, table).items()) if i.text]
    assert len(old) == len(built), fid
    return fid, dict(zip(built, old)), windows.windows(d)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--out", default="work/qa/boxes")
    p.add_argument("--english", action="store_true", help="the tour ran build/dragoon_en.cue")
    a = p.parse_args()
    disc_file = "build/dragoon_en.cue" if a.english else "build/marker.json"
    built = (ROOT / disc_file).stat().st_mtime  # older logs and shots are of another disc
    logs = {f.parent.name: f.read_text(encoding="utf-8", errors="replace") for f in (ROOT / a.out).glob("*/log.txt")
            if f.stat().st_mtime > built}
    rows = [(scene, *map(int, (m[1],)), int(m[2], 16), *(int(m[k]) for k in range(3, 10)))
            for scene, log in logs.items() for m in TEXT.finditer(log)]
    fids = {file_id(r[1]) for r in rows}
    scripts, entries = extract.scripts(), {e["id"]: e for es in build.committed().values() for e in es}
    if a.english:
        texts = {n: [(e, build.fill(e["id"], t)) for e, t in rows]
                 for n, rows in build.translated(build.committed()).items()}
    else:
        texts = {n: [(entries[i], t) for i, t in rows]
                 for n, rows in json.loads((ROOT / "build/marker.json").read_text(encoding="utf-8")).items()}
    ids = {i: {int(at, 16) for at in e["at"]} for i, e in entries.items()}
    owner = {(i.split(":")[0], at): i for i, ats in ids.items() for at in ats}
    where = boxtext.boxes(build.committed())
    with ProcessPoolExecutor(6) as pool:
        known = {f: (m, w) for f, m, w in pool.map(offsets, [(f, scripts[f], texts.get(str(f), [])) for f in fids
                                                             if f in scripts])}
    seen, shots, wrong, unknown, groups = Counter(), {}, defaultdict(set), Counter(), {}
    for scene, script, off, left, top, w, h, *_ in rows:
        back, sizes = known.get(file_id(script), ({}, {}))
        if off not in back:
            unknown[script] += 1
            continue
        old = back[off]
        seen[w, h] += 1
        shot = ROOT / a.out / scene / f"b{script}_{off:04X}.png"
        if shot.is_file() and shot.stat().st_mtime > built:
            shots.setdefault((w, h), []).append(shot.relative_to(ROOT).as_posix())
            entry = owner.get((str(file_id(script)), old))
            if entry in where:
                groups.setdefault(where[entry][0], []).append(f"{entry} {shot.relative_to(ROOT).as_posix()}")
        if (w, h) not in sizes.get(old, ()):
            wrong[tuple(sorted(sizes.get(old, ()), key=str)), (w, h)].add(f"{file_id(script)}:{old:04X}@{scene}")
    print(f"{len(logs)} scenes, {len(rows)} strings, {sum(unknown.values())} at unknown offsets {dict(unknown)}")
    for size, n in seen.most_common():
        print(size, n, "shots", len(shots.get(size, [])), shots.get(size, ["-"])[0])
    print("\ngroup: shots")
    for group in sorted({g for g, *_ in where.values()}):
        print(group, len(groups.get(group, [])), *groups.get(group, ["-"])[:3], sep="  ")
    wraps = defaultdict(list)  # a line that wrapped by itself: the string drawn last before the WRAP
    for scene, log in logs.items():
        last = None
        for line in log.splitlines():
            if m := TEXT.match(line):
                last = m
            elif line.startswith("WRAP") and last:
                old = known.get(file_id(int(last[1])), ({}, {}))[0].get(int(last[2], 16))
                entry = owner.get((str(file_id(int(last[1]))), old))
                wraps[where[entry] if entry in where else None, (int(last[5]), int(last[6]))].append(f"{entry}@{scene}")
    print("\nself-wraps (group, px, lines), real window:")
    for (group, real), at in sorted(wraps.items(), key=lambda kv: -len(kv[1])):
        print(group, real, len(at), at[:3])
    print("\nstatic -> real:")
    for (static, real), ids in sorted(wrong.items(), key=lambda kv: -len(kv[1])):
        print(static, "->", real, len(ids), sorted(ids)[:2])


if __name__ == "__main__":
    main()
