"""Tour scenes of a build and log the real text window of every string drawn (boxlog.lua).

    python -X utf8 tools/debug/boxtour.py [--rom build/marker.cue] [--out work/qa/boxes] [SCENE..]
Without scenes: the fewest scenes (tools/debug/scenes.tsv) whose events can reach every window size of every script.
Each scene leaves OUT/<scene>/log.txt and shots; an unchanged disc and scene is not run again.
"""
import argparse
import hashlib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT / "tools"))
import extract  # noqa: E402
import vm  # noqa: E402
import windows  # noqa: E402
from skill import SKILL  # noqa: E402

sys.path.append(str(Path(SKILL) / "scripts"))
from pool import run_cmd, run_pool  # noqa: E402

BASE = {"m": 390000, "s": 390000, "e": 310000}


def scene_list():
    return [r.split("\t")[0] for r in (ROOT / "tools/debug/scenes.tsv").read_text(encoding="utf-8").splitlines()
            if r and not r.startswith("#")]


def reach(code, d, start):
    """Text offsets an event can reach."""
    todo, seen, out = [start], set(), set()
    while todo:
        ins = code.get(todo.pop())
        if ins is None or ins.at in seen:
            continue
        seen.add(ins.at)
        if ins.text:
            out.add(ins.text[0])
        else:
            todo += [vm.u16(d, r) for r in ins.refs]
        if ins.op not in vm.NO_FALL:
            todo.append(ins.end)
    return out


def pick():
    """Scenes that together reach every (script, window sizes) pair, fewest first."""
    scripts, cache, options = extract.scripts(), {}, []
    for scene in scene_list():
        kind, sid, event = re.match(r"([mse])(\d+)_(\d*)", scene).groups()
        fid = BASE[kind] + int(sid)
        if fid in extract.DEBUG_FILES:
            continue
        d = scripts[fid]
        if fid not in cache:
            cache[fid] = (vm.walk(d), windows.windows(d))
        code, sizes = cache[fid]
        texts = reach(code, d, vm.u16(d, 2 * int(event or 0)))
        options.append((scene, {(fid, s) for t in texts for s in sizes[t]}))
    left, out = set().union(*(c for _, c in options)), [s for s in scene_list() if "+" in s]  # menu routes: always
    while left:
        scene, got = max(options, key=lambda o: len(o[1] & left))
        if not got & left:
            break
        out.append(scene)
        left -= got
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("scenes", nargs="*")
    p.add_argument("--rom", default="build/marker.cue")
    p.add_argument("--out", default="work/qa/boxes")
    p.add_argument("--frames", type=int, default=7000)
    p.add_argument("--workers", type=int, default=8)
    p.add_argument("--list", action="store_true", help="print the scenes and stop")
    a = p.parse_args()
    scenes = a.scenes or pick()
    print(len(scenes), "scenes")
    if a.list:
        print(" ".join(scenes))
        return 0
    out = ROOT / a.out
    tracks = sorted((ROOT / a.rom).parent.glob(f"{Path(a.rom).stem} (Track 1).bin"))
    disc_hash = hashlib.sha1(tracks[0].read_bytes()).hexdigest()

    def job(scene):
        d = out / scene
        d.mkdir(parents=True, exist_ok=True)
        for old in d.glob("*.png"):  # named by text offset: one from an earlier build passes for this one's
            old.unlink()
        cmd = [sys.executable, "-X", "utf8", str(Path(SKILL) / "scripts" / "emu.py"), a.rom, "--out", str(d),
               "--debugger", "--script", "tools/debug/warp.lua", "--script", "tools/debug/boxlog.lua",
               "--var", f"SCENE='{scene}'", "--frames", str(a.frames)]
        if "+" not in scene:  # a menu route presses its own keys
            cmd += ["--var", "ADVANCE=100"]
        return run_cmd(cmd, d / "run.log", timeout=1200)  # emu.py may wait for a free slot first

    key = hashlib.sha1((disc_hash + str(a.frames) + (ROOT / "tools/debug/boxlog.lua").read_text(encoding="utf-8")
                        + (ROOT / "tools/debug/warp.lua").read_text(encoding="utf-8")).encode()).hexdigest()
    results = run_pool(scenes, job, workers=a.workers, key=lambda s: key, marker=lambda s: out / s / "done")
    print(results if len(str(results)) < 500 else f"{len(scenes)} scenes run")
    return 0


if __name__ == "__main__":
    sys.exit(main())
