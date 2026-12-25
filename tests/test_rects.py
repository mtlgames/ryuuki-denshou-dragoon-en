"""Every redrawn picture's rects cover the original lettering (skill's rectcover.py)."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import disc
import gfx
from skill import SKILL

# Waived, checked by eye: rows inside a full clear or neighbours in the atlas trip the overshoot report.
WAIVED = {409855, *range(409971, 409978)}
WRAPS = {409995}  # a rect runs on into the next band, which rectcover cannot read


@unittest.skipUnless(disc.CUE.is_file(), "no disc")
class Rects(unittest.TestCase):
    def test_cover(self):
        raw = dict(disc.entries((disc.unpack() / "RYUKI.BIN").read_bytes()))
        rects = {}
        for r in gfx.rows(gfx.ROOT / "gfx/text.tsv", gfx.COLUMNS):
            rects.setdefault(int(r["image"]), []).append(r["rect"])
        english = gfx.pictures()
        with tempfile.TemporaryDirectory() as tmp:
            for fid in sorted(rects.keys() - WAIVED - WRAPS):
                png, new = Path(tmp) / f"{fid}.png", Path(tmp) / f"{fid}_en.png"
                gfx.Picture(raw[fid]).image().save(png)
                english[fid].image().save(new)  # --new: nothing outside the rects changed
                run = subprocess.run([sys.executable, str(Path(SKILL) / "scripts/rectcover.py"), str(png), *rects[fid],
                                      "--new", str(new)],
                                     capture_output=True, encoding="utf-8", stdin=subprocess.DEVNULL)
                self.assertEqual(run.returncode, 0, f"{fid}: {run.stdout}{run.stderr}")


if __name__ == "__main__":
    unittest.main()
