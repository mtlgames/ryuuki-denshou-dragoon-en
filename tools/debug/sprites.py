"""Which rectangles of an image the scripts draw: python -X utf8 tools/debug/sprites.py 409855 [409853 ..]

Op 8D (slot, n) loads image 400000 + n into a texture slot; op A7 (object, x, y, w, h, slot, u, v, scale x, scale y, ..)
draws from it, all in half pixels. A value of 0x10000 + n is VM variable n. Prints one line per different sprite: image,
u v w h and screen x y in pixels (`$n` = half of variable n), script:offset of the first use, number of uses.
"""
import struct
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT / "tools"))
import extract  # noqa: E402
import vm  # noqa: E402


def px(v):
    return f"${v & 0xFFFF}" if v & 0x10000 else f"{struct.unpack('<i', struct.pack('<I', v))[0] / 2:g}"


def main():
    want = {int(a) - 400000 for a in sys.argv[1:]}
    if not want:
        sys.exit(__doc__)
    found = defaultdict(list)
    for fid, d in extract.scripts().items():
        code = [i for _, i in sorted(vm.walk(d).items()) if i.op in (0x8D, 0xA7) and not i.text]
        args = [(i, struct.unpack_from(f"<{(i.end - i.at - 1) // 4}I", d, i.at + 1)) for i in code]
        slots = defaultdict(set)
        for i, a in args:
            if i.op == 0x8D:
                slots[a[0]].add(a[1])
        for i, a in args:
            for image in slots[a[5]] & want if i.op == 0xA7 else ():
                found[image, tuple(map(px, (a[6], a[7], a[3], a[4])))].append(f"{fid}:{i.at:04X} at {px(a[1])},{px(a[2])}")
    for (image, rect), uses in sorted(found.items()):
        print(400000 + image, " ".join(rect), " ", uses[0], f"x{len(uses)}")


if __name__ == "__main__":
    main()
