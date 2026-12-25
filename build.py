"""build.py: checks the dump, unpacks it, repacks with mkpsxiso, writes build/dragoon_en.cue + .bin tracks.

No edits yet, so the tracks equal the dump's (tests/test_identity.py)."""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "tools"))
import check_rom  # noqa: E402
import disc  # noqa: E402

NAME = "Ryuuki Denshou - Dragoon (Japan)"


def repack(out, layout=disc.WORK / "layout.xml"):
    """Pack the tree in layout into out/, split back into the dump's two tracks."""
    disc.unpack()
    out.mkdir(parents=True, exist_ok=True)
    image, image_cue = out / "image.bin", out / "image.cue"
    subprocess.run([disc.tool("mkpsxiso"), "-q", "-y", "-o", str(image), "-c", str(image_cue), str(layout)],
                   check=True, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL)  # harness stdin is invalid
    # mkpsxiso writes one .bin; the audio track starts at its INDEX 00
    m, s, f = map(int, re.search(r"INDEX 00 (\d+):(\d+):(\d+)", image_cue.read_text()).groups())
    split = (m * 60 * 75 + s * 75 + f) * 2352
    cue = disc.CUE.read_text(encoding="utf-8")
    with open(image, "rb") as src:
        for n, size in ((1, split), (2, -1)):
            old, new = f"{NAME} (Track {n}).bin", f"dragoon_en (Track {n}).bin"
            assert old in cue, f"{old} not named in the cue"
            (out / new).write_bytes(src.read(size))
            cue = cue.replace(old, new)
    (out / "dragoon_en.cue").write_text(cue, encoding="utf-8")
    image.unlink()
    image_cue.unlink()


def main():
    check_rom.check()
    repack(ROOT / "build")
    print("built build/dragoon_en.cue")


if __name__ == "__main__":
    main()
