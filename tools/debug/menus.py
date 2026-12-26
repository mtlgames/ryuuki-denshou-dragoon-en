"""Menus under stress (stress.lua: full party, longest class, bag of 99s) and every redrawn picture, shot from the
current build as sheets for the visual-QA gate.

    python -X utf8 tools/debug/menus.py [NAME..]
Runs go to work/qa/menus/<name>, sheets to work/qa/gallery/menus/<name>_sheet*.png. Exit 1 when a run fails.
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT / "tools"))
from skill import SKILL  # noqa: E402

sys.path.append(str(Path(SKILL) / "scripts"))
from pool import run_cmd, run_pool  # noqa: E402

OUT, SHEETS = ROOT / "work/qa/menus", ROOT / "work/qa/gallery/menus"
MENU = {  # keys from the hub m2012_0; triangle opens the menu
    "status": "circle.circle.circle.right.right", "class": "circle.down.circle.circle.circle.circle.circle",
    "use": "down.circle.circle.circle.circle", "equip": "down.circle.down.circle.circle.circle",
    "trade": "down.circle.down.down.circle.circle.circle.circle",
    "discard": "down.circle.down.down.down.circle.down.down.down.circle.circle",
    "list": "down.circle.down.down.down.down.circle.circle", "settings": "down.down.circle",
    "save": "down.down.down.circle.circle", "load": "down.down.down.down.circle",
}
STRESS = ["--script", "tools/debug/stress.lua"]
# name: (emu.py arguments, first frame of the sheet)
RUNS = {f"stress_{n}": ([*STRESS, "--var", f"SCENE='m2012_0+triangle.{keys}'", "--frames", "5400"], 3900)
        for n, keys in MENU.items()}
RUNS |= {
    "pic_shop": (["--var", "SCENE='s94_0+circle.down.down'", "--var", "VARS='960=7502,300=1,301=2,302=11,303=0'",
                  "--frames", "5000"], 3900),
    "pic_time": (["--var", "SCENE='m2015_10'", "--var", "ADVANCE=100", "--frames", "6000"], 5000),
    "pic_radio": (["--var", "SCENE='s2040_0'", "--var", "ADVANCE=200", "--frames", "7000"], 3900),
    "pic_credits": (["--var", "SCENE='s1051_2'", "--frames", "16000", "--shot-every", "600"], 4800),
    "pic_victory": (["--script", "tools/debug/call.lua", "--debugger", "--var", "SCENE='e1000_0'", "--var", "CALL='@E0'",
                     "--frames", "5400", "--shot-every", "45"], 3600),
    "battle": (None, 300),
}


def emu(name, *args):
    cmd = [sys.executable, "-X", "utf8", str(Path(SKILL) / "scripts/emu.py"), "build/dragoon_en.cue", "--out", str(OUT / name),
           *([] if "--shot-every" in args else ["--shot-every", "60"]), *args]
    return run_cmd(cmd, OUT / f"{name}.log", timeout=1200)  # emu.py may wait for a free slot first


def job(name):
    warp = ["--script", "tools/debug/warp.lua"]
    if name == "battle":  # the party select, then its menus without the warp's own button presses
        state = str(OUT / "party.state")
        return emu("party", *warp, *STRESS, "--var", "SCENE='m1002_0'", "--var", "ADVANCE=100", "--var", "STRESS_AT=3000",
                   "--frames", "5900", "--state-out", state) \
            or emu(name, "--state-in", state, "--route", "tools/routes/battle.txt", "--shot-every", "40")
    if name == "stress_load":  # a card with a save of the stress party on it
        return emu("saved", *warp, *RUNS["stress_save"][0]) \
            or emu(name, *warp, *RUNS[name][0], "--sav", str(OUT / "saved/memcard1.mcd"))
    return emu(name, *warp, *RUNS[name][0])


def main():
    names = sys.argv[1:] or list(RUNS)
    if bad := set(names) - set(RUNS):
        sys.exit(f"no run {', '.join(sorted(bad))}; runs: {' '.join(RUNS)}")
    SHEETS.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    result = run_pool(names, job)
    for name in names:
        for old in SHEETS.glob(f"{name}_sheet*.png"):
            old.unlink()
        code = subprocess.run([sys.executable, "-X", "utf8", str(Path(SKILL) / "scripts/sheet.py"), str(OUT / name), "--from",
                               str(RUNS[name][1]), "--changed", "0.01", "--zoom", "2", "--cols", "3", "--max", "9",
                               "--out", str(SHEETS / f"{name}_sheet.png")], stdin=subprocess.DEVNULL).returncode
        if code:
            result[name] = "FAIL sheet"
    print(result)
    return int(any(r.startswith("FAIL") for r in result.values()))


if __name__ == "__main__":
    sys.exit(main())
