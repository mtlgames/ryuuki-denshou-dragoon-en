"""PNG of every TIM in the given RYUKI.BIN files: python -X utf8 tools/debug/gfxdump.py [--out DIR] [--rom TREE] 409852 408000-408006

Writes DIR/<file id>_<n>.png (n = the TIM's number in the file) and prints id, n, size, bits per pixel, palettes, VRAM place.
"""
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT / "tools"))
import disc  # noqa: E402
import lzik  # noqa: E402
import tim  # noqa: E402


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--out", type=Path, default=ROOT / "work/gfx/jp")
    p.add_argument("--tree", type=Path, help="unpacked disc, e.g. a build's tree (default: the original)")
    p.add_argument("ids", nargs="+")
    a = p.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    entries = dict(disc.entries(((a.tree or disc.unpack()) / "RYUKI.BIN").read_bytes()))
    for spec in a.ids:
        lo, _, hi = spec.partition("-")
        for fid in range(int(lo), int(hi or lo) + 1):
            if fid not in entries:
                continue
            d = entries[fid]
            packed = d.startswith(lzik.MAGIC)
            d = lzik.decompress(d) if packed else d
            for n, t in enumerate(tim.scan(d)):
                tim.render(d, t).save(a.out / f"{fid}_{n}.png")
                clut = t["clut"] and (t["clut"][0], t["clut"][1], t["clut"][3], t["clut"][4])
                print(f"{fid}_{n}  {t['width']}x{t['height']}  {t['bpp']}bpp  palette {clut}  at {t['x']},{t['y']}"
                      f"  bytes {len(d)}{' LZ' if packed else ''}")


if __name__ == "__main__":
    main()
