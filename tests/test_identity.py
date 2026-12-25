"""Unpack then repack with no edits gives the dump back byte for byte; skipped on a clone without it."""
import tempfile
import unittest
from pathlib import Path

import check_rom
import disc

import build


class IdentityTest(unittest.TestCase):
    @unittest.skipUnless(disc.CUE.is_file(), "no dump in rom/")
    def test_repack_is_identical(self):
        with tempfile.TemporaryDirectory() as tmp:
            build.repack(Path(tmp))
            for n in (1, 2):
                built = (Path(tmp) / f"dragoon_en (Track {n}).bin").read_bytes()
                original = (check_rom.ROOT / "rom" / f"{build.NAME} (Track {n}).bin").read_bytes()
                self.assertTrue(built == original, f"track {n} differs")


if __name__ == "__main__":
    unittest.main()
