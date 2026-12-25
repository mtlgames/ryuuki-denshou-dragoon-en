"""check.py: the repo's one-command check (pre-commit runs it): text lint, then the width gate, the ROM check and every
tests/test_*.py side by side.

Tests that need the disc image skip themselves when rom/ is absent, and the gates are not run, so a fresh clone still
passes. Exit 1 on any failure."""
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

    def start(*args):
        return subprocess.Popen([sys.executable, *args], cwd=ROOT, env=env, stdin=subprocess.DEVNULL,
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8")

    tests = sorted((ROOT / "tests").glob("test_*.py"))
    failed, runs = [], []
    if disc.CUE.is_file():
        lint = start("tools/batches.py", "lint")  # alone first: it writes work/limits.json, which tests read
        out = lint.communicate()[0]
        print(f"== batches.py lint\n{out}")
        if lint.returncode:
            failed.append("batches.py lint")
        runs = [(n, start(f"tools/{n}")) for n in ("boxtext.py", "romcheck.py")]
    runs += [(p.name, start(str(p))) for p in tests]
    for name, run in runs:
        out = run.communicate()[0]
        print(f"== {name}\n{out}")
        if run.returncode:
            failed.append(name)
    print("FAILED: " + ", ".join(failed) if failed or not tests else f"{len(tests)} test files and the gates OK")
    sys.exit(1 if failed or not tests else 0)
