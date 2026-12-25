"""check.py: the repo's one-command check (pre-commit runs it). Runs every tests/test_*.py with unittest, side by side.

Tests that need the disc image skip themselves when rom/ is absent, so a fresh clone still passes. Exit 1 on any failure."""
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT)]  # ROOT for build.py

if __name__ == "__main__":
    import disc
    if disc.CUE.is_file():
        disc.unpack()  # once, before the tests share it
    env = os.environ | {"PYTHONPATH": os.pathsep.join(sys.path[:2]), "PYTHONUTF8": "1"}
    runs = [(p.name, subprocess.Popen([sys.executable, str(p)], cwd=ROOT, env=env, stdin=subprocess.DEVNULL,
                                      stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8"))
            for p in sorted((ROOT / "tests").glob("test_*.py"))]
    failed = []
    for name, run in runs:
        out = run.communicate()[0]
        print(f"== {name}\n{out}")
        if run.returncode:
            failed.append(name)
    print("FAILED: " + ", ".join(failed) if failed or not runs else f"{len(runs)} test files OK")
    sys.exit(1 if failed or not runs else 0)
