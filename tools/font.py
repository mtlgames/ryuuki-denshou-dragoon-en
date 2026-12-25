"""The half-width English font: glyph table for asm/text.asm, text encoder and pixel widths (docs/re/font.md).

Two letters share one 2-byte code: lead 0xA0 + index of the first (one of the 64 LEAD glyphs), trail 0x80 + index of
the second. A letter that can't lead goes after the zero-width PAD.
"""
from pathlib import Path

BDF = Path(__file__).resolve().parents[1] / "fonts" / "6x12.bdf"
PAD, FIGURE_SPACE = "\0", "\1"  # zero width; as wide as a digit
LEAD = PAD + " ABCDEFGHIKLMNOPRSTUVWYabcdefghiklmnoprstuvwy" + "0123456789" + ".,'!?-:\""
TRAIL_ONLY = FIGURE_SPACE + "JQXZjqxz" + "/#$%&()*+;<=>@[\\]^_`{|}~" + "—…"
ROWS, DIGIT_WIDTH, SPACE_WIDTH = 11, 6, 4
SAME = str.maketrans({"’": "'", "‘": "'", "“": '"', "”": '"', "–": "-"})


def bdf():
    """{char: 12 rows of 8 bits, bit 7 = left pixel of the 6 px cell}."""
    out, rows, code, box = {}, None, 0, None
    for line in BDF.read_text(encoding="latin-1").splitlines():
        w = line.split()
        if w[0] == "ENCODING":
            code = int(w[1])
        elif w[0] == "BBX":
            box = list(map(int, w[1:]))
        elif w[0] == "BITMAP":
            rows = []
        elif w[0] == "ENDCHAR":
            cell = [0] * 12
            top = 10 - box[3] - box[1]  # ascent 10
            for i, r in enumerate(rows):
                if r:
                    cell[top + i] = r >> box[2]
            out[chr(code)], rows = cell, None
        elif rows is not None:
            rows.append(int(w[0], 16))
    return out


def glyphs():
    """{char: (11 rows, advance)}: trimmed to its ink; the advance leaves 1 px, where the game draws the shadow."""
    out = {PAD: ([0] * ROWS, 0), " ": ([0] * ROWS, SPACE_WIDTH), FIGURE_SPACE: ([0] * ROWS, DIGIT_WIDTH)}
    for c, cell in bdf().items():
        ink = 0
        for r in cell:
            ink |= r
        if not ink:
            continue
        assert not cell[0], f"{c}: ink above the 11 rows"
        if c.isdigit():
            left, width = 0, DIGIT_WIDTH
        else:
            left = 8 - ink.bit_length()
            width = 8 - left - ((ink & -ink).bit_length() - 1) + 1
        out[c] = ([r << left & 0xFF for r in cell[1:]], width)
    return out


ORDER = LEAD + TRAIL_ONLY
GLYPHS = glyphs()
INDEX = {c: i for i, c in enumerate(ORDER)}
assert len(LEAD) == 64
assert len(ORDER) == len(INDEX) == len(GLYPHS) <= 0x7F, (len(ORDER), len(GLYPHS))
assert max(w for _, w in GLYPHS.values()) <= 6, "a full-width space can only catch up, never step back"


def table():
    """12 bytes a glyph, in ORDER: 11 rows, advance."""
    return b"".join(bytes(GLYPHS[c][0]) + bytes([GLYPHS[c][1]]) for c in ORDER)


def code(a, b=PAD):
    """The 2 bytes of a letter pair."""
    if INDEX[a] >= 64:
        raise ValueError(f"{a!r} can't be the first of a pair")
    return bytes([0xA0 + INDEX[a], 0x80 + INDEX[b]])


def encode(text):
    """Bytes of a run of English text (no tokens, no Japanese)."""
    text, out, i = text.translate(SAME), bytearray(), 0
    while i < len(text):
        if INDEX[text[i]] >= 64:
            out += code(PAD, text[i])
            i += 1
        else:
            out += code(*text[i:i + 2])
            i += 2
    return bytes(out)


def layout(raw):
    """x of every 2-byte code of a line, then the line's end: the engine's own steps (asm/text.asm)."""
    xs, short = [0], 0
    for a, b in zip(raw[::2], raw[1::2]):
        if 0xA0 <= a <= 0xDF:
            step = GLYPHS[ORDER[a - 0xA0]][1] + GLYPHS[ORDER[b - 0x80]][1]
            short += 12 - step
        else:
            step = 12
            if (a, b) == (0x81, 0x40):  # full-width space: next column of the 12 px grid
                step, short = 12 + short, 0
        xs.append(xs[-1] + step)
    return xs


def width(text):
    """Pixels a run of text takes; anything outside the font is a 12 px Japanese cell."""
    return sum(GLYPHS[c][1] if c in GLYPHS else 12 for c in text.translate(SAME))


def is_english(c):
    return c.translate(SAME) in GLYPHS
