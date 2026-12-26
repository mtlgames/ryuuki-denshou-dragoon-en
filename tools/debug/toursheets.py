"""Contact sheets of a scene tour (boxtour.py) for the visual-QA gate: the English frame and, at the same tile, the
original's frame of the same string.

    python -X utf8 tools/debug/toursheets.py [--en work/qa/tour_en] [--jp work/qa/tour_jp_raw] [SCENE..]
Writes work/qa/gallery/tour/<scene>_sheet.png and work/qa/gallery_jp/tour/<scene>_sheet.png: up to TILES full frames a
scene, spread over the strings it showed. Prints the scenes without a frame.
"""
import argparse
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT), str(Path(__file__).parent)]
import boxreport  # noqa: E402
import build  # noqa: E402
import extract  # noqa: E402
import gfx  # noqa: E402
from skill import SKILL  # noqa: E402

TILES = 12


def spread(rows, n):
    return rows if len(rows) <= n else [rows[k * len(rows) // n] for k in range(n)]


def pairs(scene, en, jp, back):
    """[(English shot, original shot or None)] of a scene, in the order the strings were drawn."""
    out = []
    for m in boxreport.TEXT.finditer((en / scene / "log.txt").read_text(encoding="utf-8", errors="replace")):
        shot = en / scene / f"b{m[1]}_{m[2]}.png"
        if shot.is_file():
            old = back.get(boxreport.file_id(int(m[1])), {}).get(int(m[2], 16))
            twin = jp / scene / f"b{m[1]}_{old or 0:04X}.png"
            out.append((shot, twin if old and twin.is_file() else None))
    both, alone = [p for p in out if p[1]], [p for p in out if not p[1]]
    both = spread(both, TILES)
    picked = both + spread(alone, TILES - len(both))
    if "+" in scene or not picked:  # a menu route: its last screen is the point
        last = en / scene / "final.png", jp / scene / "final.png"
        if last[0].is_file():
            picked = [(last[0], last[1] if last[1].is_file() else None)] + picked[:TILES - 1]
    return picked


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("scenes", nargs="*")
    p.add_argument("--en", default="work/qa/tour_en")
    p.add_argument("--jp", default="work/qa/tour_jp_raw")
    a = p.parse_args()
    en, jp = ROOT / a.en, ROOT / a.jp
    scenes = a.scenes or sorted(f.parent.name for f in en.glob("*/log.txt"))
    raw, texts = extract.scripts(), build.translated(build.committed())
    fids = {boxreport.file_id(int(m[1])) for s in scenes
            for m in boxreport.TEXT.finditer((en / s / "log.txt").read_text(encoding="utf-8", errors="replace"))}
    with ProcessPoolExecutor(6) as pool:
        jobs = [(f, gfx.patch(f, raw[f]), texts.get(str(f), [])) for f in fids if f in raw]
        back = {f: m for f, m, _ in pool.map(boxreport.offsets, jobs)}
    empty, cmds = [], []
    for scene in scenes:
        picked = pairs(scene, en, jp, back)
        if not picked:
            empty.append(scene)
            continue
        paired = [t for _, t in picked if t]
        for folder, shots in (("gallery", [s for s, _ in picked]), ("gallery_jp", paired)):
            if shots:
                out = ROOT / "work/qa" / folder / "tour" / f"{scene}_sheet.png"
                out.parent.mkdir(parents=True, exist_ok=True)
                cmds.append([sys.executable, "-X", "utf8", str(Path(SKILL) / "scripts" / "sheet.py"), *map(str, shots), "--cols",
                             "4", "--div", "1", "--max", str(TILES), "--out", str(out)])
    with ProcessPoolExecutor(6) as pool:
        codes = list(pool.map(run, cmds))
    print(f"{len(scenes)} scenes, {len(cmds)} sheets, {sum(map(bool, codes))} failed; no frame: {' '.join(empty) or 'none'}")
    return int(any(codes))


def run(cmd):
    return subprocess.run(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL).returncode


if __name__ == "__main__":
    sys.exit(main())
