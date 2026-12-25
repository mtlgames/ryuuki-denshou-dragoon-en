"""The recompressor's output decodes back with the game's algorithm: literals, short, long and far matches."""
import random
import unittest

import lzik


class LzikTest(unittest.TestCase):
    def test_round_trip(self):
        rnd = random.Random(1)
        far = bytes(rnd.randrange(256) for _ in range(5000))
        parts = [b"", b"a", b"ab" * 3, b"\0" * 70000, far + far, bytes(rnd.randrange(4) for _ in range(20000))]
        for data in parts:
            self.assertEqual(lzik.decompress(lzik.compress(data)), data, len(data))


if __name__ == "__main__":
    unittest.main()
