"""Marker text for build.py --marker: every text shows its id and its first line fills its box to the exact limit.

In a tour (tools/debug/boxtour.py) a line that wraps by itself means a wrong limit in tools/boxtext.py, and Japanese on
screen is text the extractor missed.
"""
import re

import boxtext
import codec
import exe
import extract
import font
import insert

FILL = "The quick brown fox jumps over the lazy dog, 0123456789! Pack my box with five dozen liquor jugs? "
TORTURE = "".join(chr(c) for c in range(0x21, 0x7F) if chr(c) not in "[]") + "  two  spaces"


def fill(start, width):
    """start, then filler, as long as it draws inside width."""
    text = start
    while text and font.width(text) > width:
        text = text[:-1]
    best = text
    for c in FILL * 9:
        text += c
        if font.width(text) > width:
            break
        if boxtext.fits(text, width):
            best = text
    return best


def line_marker(line, start, width, box):
    """The Japanese of a line replaced by the marker, filling width px of a box px wide: control codes and full-width
    spaces (column tabs) stay."""
    parts = re.split(r"(\[[^\[\]]+\]|　+)", line)
    cores = [k for k, t in enumerate(parts) if t and not t.startswith(("[", "　"))]
    alone = len(cores) == 1 and not re.search(r"\[[A-Za-z%]", line) and "　" not in line
    for n, k in enumerate(cores):
        room = max(width, boxtext.CELL * len(parts[k])) if alone else boxtext.CELL * len(parts[k])
        parts[k] = fill(start if n == 0 else "", room)
    if not re.search(r"\[[A-Za-z%]", line):  # tabs round up, so the parts together can be wider than the Japanese
        for k in reversed(cores):
            while parts[k] and not boxtext.fits("".join(parts), box):
                parts[k] = parts[k][:-1]
    return "".join(parts)


def marker(e, width, box):
    if e["box"] == "plate":
        head = "".join(f"[{t}]" for t in codec.TOKEN.findall(e["jp"])[:2])
        return head + "Speaker " + e["id"].split(":")[1]
    if "max" in e:
        text = e["id"][-4:] + " " + FILL
        while len(exe.field(e, text)) > e["max"]:
            text = text[:-1]
        return text
    # only the first line is full: all of them at full width would overrun the 64 KiB script buffer
    return "[n]".join(line_marker(line, f"{e['id'][3:]}.{k} ", width if k == 0 else 0, box)
                      for k, line in enumerate(e["jp"].split("[n]")))


def growth(rows):
    return sum(len(codec.encode(t, english=True)) - len(codec.encode(e["jp"])) for e, t in rows)


def texts(entries):
    room = {str(fid): insert.LIMIT - len(d) for fid, d in extract.scripts().items()}
    where, out = boxtext.boxes(entries), {}
    for name, es in entries.items():
        for limit in (999, 168, 100, 0):
            rows = [(e, marker(e, min(limit, where[e["id"]][1]), where[e["id"]][1])) for e in es if e["id"] in where]
            if name not in room or growth(rows) <= room[name]:
                break
        out[name] = rows
    return out
