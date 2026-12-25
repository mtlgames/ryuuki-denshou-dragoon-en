"""Patch the EXE: half-width text engine (asm/text.asm) and the font (docs/re/font.md)."""
import subprocess

import codec
import disc
import font

KANJI_FREE = (0x80071D74, 0x800757E4)  # level-2 glyphs 2000-2679: where text.asm puts its payload
# the EXE ranges asm/text.asm may change: hooks, number formatter, shadow fix, shop item line, payload
ALLOWED = ((0x800235F4, 0x800235F8), (0x8001C1D0, 0x8001C1D8), (0x8001DF04, 0x8001E224), (0x80025B60, 0x80025DF8),
           (0x80020AD4, 0x80020F6C), KANJI_FREE)
BASE = 0x8000F800


def patch(path):
    """Assemble asm/text.asm over the EXE at path."""
    before = path.read_bytes()
    table = disc.WORK / "font.bin"
    table.write_bytes(font.table())
    fig = {n: int.from_bytes(font.code(font.PAD, c), "little") - 0x10000
           for n, c in (("FIG_ZERO", "0"), ("FIG_SPACE", font.FIGURE_SPACE))}
    subprocess.run([str(disc.ROOT / "tools" / "armips" / "armips.exe"), "asm/text.asm", "-erroronwarning",
                    "-strequ", "SLPS", path.as_posix(), "-strequ", "FONT_BIN", table.as_posix(),
                    *(a for n, v in fig.items() for a in ("-equ", n, f"({v})"))],
                   cwd=disc.ROOT, check=True, stdin=subprocess.DEVNULL)
    after = path.read_bytes()
    assert len(before) == len(after)
    stray = [i for i, (a, b) in enumerate(zip(before, after))
             if a != b and not any(lo <= i + BASE < hi for lo, hi in ALLOWED)]
    assert not stray, f"text.asm wrote outside its ranges at {stray[0] + BASE:#x}"


def field(e, english):
    """Bytes of an EXE name. The console's memory card screen draws the save title: full-width Shift-JIS there."""
    if e["box"] == "save-title":
        return "".join("　" if c == " " else chr(ord(c) + 0xFEE0) if "!" <= c <= "~" else c for c in english).encode("cp932")
    return codec.encode(english, english=True)


def lost_kanji(text):
    """Characters of text whose glyph the payload replaced."""
    lo, hi = 0x9940, 0xEA9E
    out = set()
    for c in text:
        b = c.encode("cp932", "ignore")
        n = int.from_bytes(b, "big")
        if len(b) == 2 and lo <= n <= hi:
            row, cell = (b[0] - 0x81 if b[0] < 0xA0 else b[0] - 0xC1), b[1] - 0x40 - (b[1] > 0x7E)
            index = (row * 188 + cell) - ((0x98 - 0x81) * 188 + 94)  # from 0x989F
            if 2000 <= index < 2680:
                out.add(c)
    return out
