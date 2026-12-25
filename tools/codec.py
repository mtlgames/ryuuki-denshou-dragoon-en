"""Game text <-> script text. The game stores cp932; ASCII inside a string is control codes.

Control codes become [tokens] (`[!4][#70]`, `[;]` line break, `[%-5H024]` number, `[H223]` value, `[I214]` name);
bytes cp932 can't round-trip become [$XXXX]. encode(decode(b)) == b.
"""
import re
from itertools import groupby

import font

CODE = re.compile(r"%(?:-\d)?[A-Za-z]\d{3}|%\d\d|![0-9]|#[0-9A-F]{2}|[A-Za-z]\d{3}|[+-]\d|[\x20-\x7e]")
TOKEN = re.compile(r"\[(\$(?:[0-9A-F]{2})+|[^\[\]]+)\]")


def _chars(data):
    """[(is_ascii, text)] per character; an undecodable or non-canonical one as a [$..] token."""
    i = 0
    while i < len(data):
        b = data[i]
        n = 2 if (0x81 <= b <= 0x9F or 0xE0 <= b <= 0xFC) and i + 1 < len(data) else 1
        raw = data[i:i + n]
        i += n
        if n == 1 and 0x20 <= b <= 0x7E:
            yield True, chr(b)
            continue
        try:
            c = raw.decode("cp932")
            if c.encode("cp932") != raw:
                raise UnicodeError
        except UnicodeError:
            c = f"[${raw.hex().upper()}]"
        yield False, c


def decode(data):
    out, run = [], ""

    def flush():
        nonlocal run
        out.extend(f"[$5B]" if m == "[" else "[$5D]" if m == "]" else f"[{m}]" for m in CODE.findall(run))
        run = ""

    for ascii_, c in _chars(data):
        if ascii_:
            run += c
        else:
            flush()
            out.append(c)
    flush()
    return "".join(out)


def encode(text, english=False):
    """Bytes of a script string. Text outside [tokens] is cp932; with english, characters of the English font
    become its letter pairs (a full-width space stays: it is the column tab)."""
    out = bytearray()
    for i, part in enumerate(TOKEN.split(text)):
        if i % 2 == 0:
            for letters, run in groupby(part, lambda c: english and font.is_english(c)):
                run = "".join(run)
                out += font.encode(run) if letters else run.encode("cp932")
        elif part.startswith("$"):
            out += bytes.fromhex(part[1:])
        else:
            out += part.encode("ascii")
    return bytes(out)
