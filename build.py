"""build.py: checks the dump, then writes build/dragoon_en.cue + .bin tracks.

shortcut: copies the disc unchanged; replace the track 1 copy with the mkpsxiso repack in phase 3 (identity build)."""
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "tools"))
import check_rom  # noqa: E402

NAME = "Ryuuki Denshou - Dragoon (Japan)"


def main():
    check_rom.check()
    out = ROOT / "build"
    out.mkdir(exist_ok=True)
    cue = (ROOT / "rom" / f"{NAME}.cue").read_text(encoding="utf-8")
    for n in (1, 2):
        src, dst = f"{NAME} (Track {n}).bin", f"dragoon_en (Track {n}).bin"
        assert src in cue, f"{src} not named in the cue"
        shutil.copyfile(ROOT / "rom" / src, out / dst)
        cue = cue.replace(src, dst)
    (out / "dragoon_en.cue").write_text(cue, encoding="utf-8")
    print("built build/dragoon_en.cue")


if __name__ == "__main__":
    main()
