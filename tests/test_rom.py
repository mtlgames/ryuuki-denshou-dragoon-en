"""The dump in rom/ is the supported one; skipped on a clone without it."""
import unittest

import check_rom


class RomTest(unittest.TestCase):
    @unittest.skipUnless(any((check_rom.ROOT / "rom").glob("*.bin")), "no dump in rom/")
    def test_sha1(self):
        check_rom.check()


if __name__ == "__main__":
    unittest.main()
