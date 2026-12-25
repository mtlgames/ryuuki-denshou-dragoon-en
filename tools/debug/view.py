"""Show strings in the game's own dialogue box: one shot per string in work/qa/view/.

    python -X utf8 tools/debug/view.py 392000:00EC [ID..] [--rom build/dragoon_en.cue] [--scene m1001_0]
    python -X utf8 tools/debug/view.py --text "Any text" [--text "[#40]More"]
An id is <script file id>:<hex offset of the text in the decompressed script>, i.e. after its 95 <end> op. Shows its
English when script/ has it, else the Japanese.
"""
import argparse
import json
import struct
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT / "tools"))
import codec  # noqa: E402
import disc  # noqa: E402
import extract  # noqa: E402
import lzik  # noqa: E402
from skill import SKILL  # noqa: E402


def text_at(script, offset):
    """The bytes of the string whose text starts at offset (95 <u16 end> <text>)."""
    if offset < 3 or script[offset - 3] != 0x95:
        raise ValueError(f"no 95 string op before {offset:#x}")
    end = struct.unpack_from("<H", script, offset - 2)[0]
    if not offset < end <= len(script):
        raise ValueError(f"bad end {end:#x} for {offset:#x}")
    return script[offset:end]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("ids", nargs="*")
    p.add_argument("--text", action="append", default=[], help="show this text (script/ format) instead of an id")
    p.add_argument("--rom", default="build/dragoon_en.cue")
    p.add_argument("--scene", default="m1001_0")
    p.add_argument("--out", default="work/qa/view")
    a = p.parse_args()
    files = dict(disc.entries())
    rows = ['{"text%d","%s"}' % (k, codec.encode(t, english=True).hex()) for k, t in enumerate(a.text)]
    for sid in a.ids:
        fid, off = sid.split(":")
        entries = json.loads((extract.SCRIPT / f"{fid}.json").read_text(encoding="utf-8"))["entries"]
        english = next((e["en"] for e in entries if e["id"] == sid), "")
        if english:  # its lines run on: this box draws one string
            rows.append('{"%s","%s"}' % (sid, codec.encode(english.replace("[n]", " "), english=True).hex()))
            continue
        d = files[int(fid)]
        if d[:4] == b"\x9d\x89ik":
            d = lzik.decompress(d)
        rows.append('{"%s","%s"}' % (sid, text_at(d, int(off, 16)).hex()))
    return subprocess.run([sys.executable, "-X", "utf8", str(Path(SKILL) / "scripts" / "emu.py"), a.rom, "--out", a.out,
                           "--script", "tools/debug/warp.lua", "--script", "tools/debug/view.lua", "--debugger",
                           "--var", f"SCENE='{a.scene}'", "--var", "VIEW={%s}" % ",".join(rows),
                           "--frames", str(4000 + 300 * len(rows)), "--sheet"], cwd=ROOT).returncode


if __name__ == "__main__":
    sys.exit(main())
