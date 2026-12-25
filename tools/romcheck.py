"""Phase 7 gate: builds into a temp folder, checks the build writes only where it may, and docs/polish.md is ticked.

    python -X utf8 tools/romcheck.py

SLPS_010.35 may differ at exe.HOOKS (whose original bytes are checked), in the payload's glyph area and in the name
fields; RYUKI.BIN in translated scripts, redrawn pictures and the preload packs that copy them.
"""
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT)]
import build  # noqa: E402
import codec  # noqa: E402
import disc  # noqa: E402
import exe  # noqa: E402
import gfx  # noqa: E402


def check_exe(built, names):
    """romdiff.py --writes: each hook and name field holds the original we expect and the bytes we meant."""
    before, after = (disc.TREE / "SLPS_010.35").read_bytes(), built.read_bytes()
    assert len(before) == len(after), "the EXE changed size"
    writes = [(a - exe.BASE, old, after[a - exe.BASE:a - exe.BASE + len(old)], f"hook {a:#x}")
              for a, old in exe.HOOKS.items()]
    for e, en in names:
        raw, jp = exe.field(e, en), codec.encode(e["jp"])
        size = max(len(raw), len(jp))
        writes.append((int(e["at"][0], 16), jp.ljust(size, b"\0"), raw.ljust(size, b"\0"), e["id"]))
    log = built.with_name("writes.txt")
    log.write_text("".join(f"{at:X} {old.hex()} {new.hex()} {who}\n" for at, old, new, who in writes), encoding="utf-8")
    lo, hi = (a - exe.BASE for a in exe.KANJI_FREE)
    subprocess.run([sys.executable, str(ROOT / "tools" / "romdiff.py"), str(disc.TREE / "SLPS_010.35"), str(built),
                    f"{lo:X}-{hi - 1:X}", "--writes", str(log)], check=True, stdin=subprocess.DEVNULL)


def check_archive(before, after, allowed):
    """Only allowed files changed, inside the 35xxxx packs too, and every copy of a changed file is the new one."""
    old, new = dict(disc.entries(before)), dict(disc.entries(after))
    assert old.keys() == new.keys(), "RYUKI.BIN: the file list changed"
    changed = {i for i in old if old[i] != new[i]}
    packs = {i for i in old if 350000 <= i < 360000}
    stray = sorted(changed - allowed - packs)
    assert not stray, f"RYUKI.BIN: files changed that hold no text or picture: {stray[:10]}"
    for p in sorted(packs):
        was, now = disc.parts(old[p]), disc.parts(new[p])
        assert [f for f, _ in was] == [f for f, _ in now], f"pack {p}: the file list changed"
        for (fid, a), (_, b) in zip(was, now):
            if fid in changed:
                assert b[:len(new[fid])] == new[fid] and not any(b[len(new[fid]):]), f"pack {p}: stale copy of {fid}"
            else:
                assert a == b, f"pack {p}: file {fid} changed only in the pack"
    return len(changed)


def main():
    texts = build.translated(build.committed())
    with tempfile.TemporaryDirectory(dir=disc.WORK) as tmp:
        tree = Path(tmp)
        build.write_tree(texts, tree)
        check_exe(tree / "SLPS_010.35", texts.get("exe", []))
        allowed = {int(n) for n, t in texts.items() if n != "exe" and t} | set(gfx.pictures())
        n = check_archive((disc.TREE / "RYUKI.BIN").read_bytes(), (tree / "RYUKI.BIN").read_bytes(), allowed)

    open_items = (ROOT / "docs" / "polish.md").read_text(encoding="utf-8").count("\n- [ ]")
    assert not open_items, f"docs/polish.md: {open_items} findings not ticked"
    print(f"romcheck OK: {n} files of RYUKI.BIN and the EXE changed, all in allowed ranges; polish ticked")


if __name__ == "__main__":
    main()
