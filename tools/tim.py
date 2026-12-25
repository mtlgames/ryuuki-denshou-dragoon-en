"""Find and render PlayStation TIM images inside a (decompressed) RYUKI.BIN entry."""
import struct

from PIL import Image


def _rgb(v):
    return ((v & 31) << 3, (v >> 5 & 31) << 3, (v >> 10 & 31) << 3)


def parse(d, at):
    """(info dict, end offset) for a valid TIM at `at`, else None."""
    if at + 20 > len(d):
        return None
    magic, flags = struct.unpack_from("<II", d, at)
    if magic != 0x10 or flags not in (0, 1, 2, 3, 8, 9):
        return None
    p, clut = at + 8, None
    bpp = (4, 8, 16, 24)[flags & 3]
    if flags & 8:
        if p + 12 > len(d):
            return None
        n, x, y, w, h = struct.unpack_from("<IHHHH", d, p)
        if not w or not h or n != 12 + 2 * w * h or p + n > len(d):
            return None
        clut = (w, h, p + 12, x, y)
        p += n
    if p + 12 > len(d):
        return None
    n, x, y, w, h = struct.unpack_from("<IHHHH", d, p)
    if not w or not h or w > 1024 or h > 512 or n != 12 + 2 * w * h or p + n > len(d):
        return None
    info = dict(at=at, bpp=bpp, clut=clut, x=x, y=y, width=w * 16 // bpp, height=h, data=p + 12, words=w)
    return info, p + n


def scan(d):
    at = 0
    while True:
        at = d.find(b"\x10\0\0\0", at)
        if at < 0:
            return
        r = parse(d, at) if at % 4 == 0 else None
        if r:
            yield r[0]
            at = r[1]
        else:
            at += 1


def render(d, t, clut_row=0):
    w, h, p, bpp = t["width"], t["height"], t["data"], t["bpp"]
    if bpp <= 8:
        n = 1 << bpp
        if t["clut"]:
            cw, ch, cp = t["clut"][:3]
            cp += 2 * cw * min(clut_row, ch - 1)
            pal = [_rgb(v) for v in struct.unpack_from(f"<{min(cw, n)}H", d, cp)]
        else:
            pal = [(i * 255 // (n - 1),) * 3 for i in range(n)]
        pal += [(0, 0, 0)] * (n - len(pal))
        raw = d[p:p + t["words"] * 2 * h]
        px = bytearray(b for v in raw for b in (v & 15, v >> 4)) if bpp == 4 else raw
        im = Image.frombytes("P", (w, h), bytes(px[:w * h]))
        im.putpalette([c for rgb in pal for c in rgb])
        return im.convert("RGB")
    if bpp == 16:
        vals = struct.unpack_from(f"<{w * h}H", d, p)
        im = Image.new("RGB", (w, h))
        im.putdata([_rgb(v) for v in vals])
        return im
    stride = t["words"] * 2
    return Image.frombytes("RGB", (w, h), b"".join(d[p + y * stride:p + y * stride + w * 3] for y in range(h)))
