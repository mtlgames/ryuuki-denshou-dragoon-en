"""Phase 7 gate, after build.py: the build writes only where it may, and docs/polish.md is fully ticked.

    python -X utf8 tools/romcheck.py

SLPS_010.35 may differ in exe.ALLOWED and the EXE's name fields; RYUKI.BIN in translated scripts, redrawn pictures
and the preload packs that copy them.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT)]
import build  # noqa: E402
import codec  # noqa: E402
import disc  # noqa: E402
import exe  # noqa: E402
import gfx  # noqa: E402


def main():
    texts = build.translated(build.committed())
    tree = disc.WORK / "tree_dragoon_en"

    before, after = ((d / "SLPS_010.35").read_bytes() for d in (disc.TREE, tree))
    assert len(before) == len(after), "the EXE changed size"
    fields = [(int(e["at"][0], 16), max(len(exe.field(e, en)), len(codec.encode(e["jp"])))) for e, en in texts["exe"]]
    spans = [(lo - exe.BASE, hi - exe.BASE) for lo, hi in exe.ALLOWED] + [(at, at + n) for at, n in fields]
    stray = [i for i, (a, b) in enumerate(zip(before, after)) if a != b and not any(lo <= i < hi for lo, hi in spans)]
    assert not stray, f"SLPS_010.35: {len(stray)} bytes outside the allowed ranges, first at file offset {stray[0]:#x}"

    old = dict(disc.entries((disc.TREE / "RYUKI.BIN").read_bytes()))
    new = dict(disc.entries((tree / "RYUKI.BIN").read_bytes()))
    assert old.keys() == new.keys(), "RYUKI.BIN: the file list changed"
    changed = {i for i in old if old[i] != new[i].rstrip(b"\0") and old[i] != new[i]}
    allowed = {int(n) for n, t in texts.items() if n != "exe" and t} | set(gfx.pictures())
    stray = sorted(i for i in changed - allowed if not 350000 <= i < 360000)
    assert not stray, f"RYUKI.BIN: files changed that hold no text or picture: {stray[:10]}"

    open_items = (ROOT / "docs" / "polish.md").read_text(encoding="utf-8").count("\n- [ ]")
    assert not open_items, f"docs/polish.md: {open_items} findings not ticked"
    print(f"romcheck OK: {len(changed)} files of RYUKI.BIN and the EXE changed, all in allowed ranges; polish ticked")


if __name__ == "__main__":
    main()
