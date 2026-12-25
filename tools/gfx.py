"""Text drawn as pictures, in English: the TIMs of RYUKI.BIN redrawn from gfx/text.tsv, shop price lists from the scripts.

    python -X utf8 tools/gfx.py [--out work/gfx/en]     write every redrawn image as PNG (build.py puts them on the disc)

gfx/text.tsv: image, rect (x,y,w,h: cleared to colour 0 or `bg`), align (l c r), font, ink, outline, text. Colours are
palette numbers of the image; an empty outline draws none. A font is fonts/<name>.bdf, or <name>:<size> of a .ttf. `|`
starts a new line. A text wider or higher than its rect
is an error. Rows of one image are drawn in order. gfx/sprites.tsv: operands of script ops that draw these images.
"""
import argparse
import struct
import sys
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT =Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT)]
import batches  # noqa: E402
import boxtext  # noqa: E402
import disc  # noqa: E402
import extract  # noqa: E402
import lzik  # noqa: E402
import tim  # noqa: E402
import vm  # noqa: E402

COLUMNS = ["image", "rect", "align", "font", "ink", "outline", "bg", "text"]
SPACE = 4
SHOPS = range(407500, 407544)
SHOP_IMAGE, SHOP_ITEMS = 0x10000 + 960, 0x10000 + 300  # VM variables: picture of the price list, first of its item ids
PRICE, SHIFT = (96, 121), 34  # x of the price in the original lists; how far right it goes for longer names


@lru_cache
def font(name):
    """{char: (rows of 0/1 lists trimmed to the ink, rows above the ink, advance)} of fonts/<name>.bdf"""
    out, rows, code, box, ascent = {}, None, 0, None, 0
    for line in (ROOT / "fonts" / f"{name}.bdf").read_text(encoding="latin-1").splitlines():
        w = line.split()
        if w[0] == "FONT_ASCENT":
            ascent = int(w[1])
        elif w[0] == "ENCODING":
            code = int(w[1])
        elif w[0] == "BBX":
            box = list(map(int, w[1:]))
        elif w[0] == "BITMAP":
            rows = []
        elif w[0] == "ENDCHAR":
            ink = [x for r in rows for x, on in enumerate(r) if on]
            lo, hi = (min(ink), max(ink) + 1) if ink else (0, 0)
            if chr(code) not in out:
                out[chr(code)] = [r[lo:hi] for r in rows], ascent - box[3] - box[1], hi - lo + 1
            rows = None
        elif rows is not None:
            bits = len(w[0]) * 4
            rows.append([int(w[0], 16) >> bits - 1 - x & 1 for x in range(box[0])])
    out[" "] = [], 0, SPACE
    return out


def width(text, name):
    return sum(font(name)[c][2] for c in text) - 1


def height(name):
    """Rows from the top of a capital to the foot of a g."""
    glyphs = font(name)
    ys = [glyphs[c][1] + y for c in "Hg" for y, r in enumerate(glyphs[c][0]) if any(r)]
    return min(ys), max(ys) + 1


class Picture:
    """The pixels of a file's first TIM (palette numbers), changed in place."""

    def __init__(self, raw):
        self.packed = raw.startswith(lzik.MAGIC)
        self.d = bytearray(lzik.decompress(raw) if self.packed else raw)
        self.t = next(tim.scan(bytes(self.d)))
        assert self.t["bpp"] in (4, 8)
        self.w, self.h, self.stride = self.t["width"], self.t["height"], self.t["words"] * 2

    def get(self, x, y):
        if self.t["bpp"] == 8:
            return self.d[self.t["data"] + y * self.stride + x]
        return self.d[self.t["data"] + y * self.stride + x // 2] >> 4 * (x & 1) & 15

    def put(self, x, y, c):
        if self.t["bpp"] == 8:
            self.d[self.t["data"] + y * self.stride + x] = c
            return
        at = self.t["data"] + y * self.stride + x // 2
        self.d[at] = self.d[at] & (0x0F if x & 1 else 0xF0) | c << 4 * (x & 1)

    def clear(self, x, y, w, h, c=0):
        for j in range(y, y + h):
            for i in range(x, x + w):
                self.put(i, j, c)

    def text(self, text, rect, align, name, ink, outline=""):
        """outline: palette number of a line around the letters, `s14` for a shadow to the lower right, or empty"""
        x, y, w, h = rect
        if ":" in name:
            return self.smooth(text, rect, align, name, ink)
        shadow, edge = outline[:1] == "s", bool(outline)
        top, foot = height(name)
        lines = text.split("|")
        step = h // len(lines)
        dots = set()
        for k, line in enumerate(lines):
            wide = width(line, name) + 2 * edge
            assert wide <= w, f"{text!r}: {wide} px wide, {w} there"
            at = x + (edge and not shadow) + {"l": 0, "c": (w - wide) // 2, "r": w - wide}[align]
            base = y + k * step + (step - (foot - top)) // 2 - top
            if edge and not shadow and len(lines) == 1:  # keep a row above the capitals for the outline
                base = max(base, y + 1 - top)
            for c in line:
                rows, above, advance = font(name)[c]
                dots |= {(at + i, base + above + j) for j, r in enumerate(rows) for i, on in enumerate(r) if on}
                at += advance
        if edge:
            near = [(1, 1)] if shadow else [(a, b) for a in (-1, 0, 1) for b in (-1, 0, 1)]
            outline = int(outline.lstrip("s"))
            for i, j in {(i + a, j + b) for i, j in dots for a, b in near} - dots:
                if x <= i < x + w and y <= j < y + h:
                    self.put(i, j, outline)
        for i, j in dots:
            assert x <= i < x + w and y <= j < y + h, f"{text!r} leaves its rect at {i},{j}"
            self.put(i, j, ink)

    def smooth(self, text, rect, align, name, ink):
        """Lettering in a TrueType font (`file:size`), its edges in the palette's steps from the background to ink."""
        x, y, w, h = rect
        face, size = name.split(":")
        face = ImageFont.truetype(str(ROOT / "fonts" / f"{face}.ttf"), int(size), layout_engine=ImageFont.Layout.BASIC)
        lines, bg = text.split("|"), self.get(x, y)
        mask = Image.new("L", (w, h))
        for k, line in enumerate(lines):
            wide = face.getlength(line)
            assert wide <= w, f"{text!r}: {wide} px wide, {w} there"
            left = {"l": 0, "c": (w - wide) // 2, "r": w - wide}[align]
            ImageDraw.Draw(mask).text((left, (k + 0.5) * h // len(lines)), line, fill=255, font=face, anchor="lm")
        for i in range(w):
            for j in range(h):
                over = (x + i) // self.w  # a rectangle wider than the image goes on in the next row of squares
                self.put((x + i) % self.w, y + j + over * h, round(bg + (ink - bg) * mask.getpixel((i, j)) / 255))

    def image(self):
        return tim.render(bytes(self.d), self.t)

    def raw(self):
        return lzik.compress(bytes(self.d)) if self.packed else bytes(self.d)


def rows(path, columns):
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if n == 1 or not line or line.startswith("#"):
            continue
        cells = line.split("\t")
        assert len(cells) == len(columns), f"{path.name}:{n}: {len(cells)} columns, not {len(columns)}"
        yield dict(zip(columns, cells))


def shops():
    """{picture: [item ids]}: town scripts set the item variables, then the picture, before they open the shop."""
    out = {}
    for d in extract.scripts().values():
        items = {}
        for _, i in sorted(vm.walk(d).items()):
            if i.op != 0x7C or i.text:
                items = {} if i.op == 0x68 else items
                continue
            var, value = struct.unpack_from("<2I", d, i.at + 1)
            if var == SHOP_IMAGE and value + 400000 in SHOPS:
                ids = [v for _, v in sorted(items.items())]
                ids = ids[:ids.index(0)] if 0 in ids else ids
                assert out.setdefault(value + 400000, ids) == ids, value
            elif SHOP_ITEMS <= var < SHOP_ITEMS + 40:
                items[var] = value
    return out


def item_names():
    """English item names by id; id 0 is no item."""
    entries = batches.index()
    items = sorted(i for i, e in entries.items() if e["box"] == "class-item" and i >= boxtext.FIRST_ITEM)
    return [None] + [entries[i]["en"].strip() for i in items]


def shop(picture, ids, names):
    prices = [[picture.get(x, y) for x in range(*PRICE)] for y in range(12 * len(ids))]
    picture.clear(0, 0, picture.w, picture.h)  # some lists end with a test item nobody can reach
    assert not any(prices[0])
    for y, line in enumerate(prices[1:]):  # a row higher: the foot of a g must stay in the 12 rows the game shows
        for x, c in enumerate(line):
            picture.put(PRICE[0] + SHIFT + x, y, c)
    for row, i in enumerate(ids):
        assert any(map(any, prices[12 * row:12 * row + 12])), f"row {row} has no price"
        picture.text(names[i], (12, 12 * row + 2, PRICE[0] + SHIFT - 14, 12), "l", "6x12", 15)  # as high as the prices
        picture.text("G", (PRICE[1] + SHIFT + 5, 12 * row + 2, 6, 12), "l", "6x12", 11)
    assert not any(picture.get(x, 12 * len(ids)) for x in range(picture.w))


def pictures():
    """{file id: Picture} of every image with English text."""
    raw, out = dict(disc.entries((disc.unpack() / "RYUKI.BIN").read_bytes())), {}
    for r in rows(ROOT / "gfx/text.tsv", COLUMNS):
        fid = int(r["image"])
        p = out.setdefault(fid, None) or Picture(raw[fid])
        out[fid] = p
        rect = tuple(map(int, r["rect"].split(",")))
        p.clear(*rect, int(r["bg"] or 0))
        if r["text"]:
            p.text(r["text"], rect, r["align"], r["font"], int(r["ink"]), r["outline"])
    lists, names = shops(), item_names()
    assert set(lists) == set(SHOPS), sorted(set(SHOPS) - set(lists))
    for fid, ids in lists.items():
        out[fid] = Picture(raw[fid])
        shop(out[fid], ids, names)
    return out


def patches():
    """{script id: [(offset, old u32, new u32)]}: sprite operands that change with the pictures."""
    out = {}
    for r in rows(ROOT / "gfx/sprites.tsv", ["at", "operand", "old", "new", "why"]):
        fid, at = r["at"].split(":")
        out.setdefault(int(fid), []).append((int(at, 16) + 1 + 4 * int(r["operand"]), int(r["old"]), int(r["new"])))
    return out


def patch(fid, d):
    d = bytearray(d)
    for at, old, new in patches().get(fid, []):
        assert struct.unpack_from("<I", d, at)[0] == old, f"{fid}:{at:04X}"
        struct.pack_into("<I", d, at, new)
    return bytes(d)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--out", type=Path, default=ROOT / "work/gfx/en")
    a = p.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    done = pictures()
    for fid, picture in done.items():
        picture.image().save(a.out / f"{fid}_0.png")
    print(f"{len(done)} images in {a.out}")


if __name__ == "__main__":
    main()
