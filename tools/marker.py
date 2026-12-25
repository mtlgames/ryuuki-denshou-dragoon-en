"""Marker text for build.py --marker: every text shows its id and its first line fills its box to the exact limit.

In a tour (tools/debug/boxtour.py) a line that wraps by itself means a wrong limit in tools/boxtext.py, and Japanese on
screen is text the extractor missed.
"""
import re
from bisect import bisect_right
from concurrent.futures import ProcessPoolExecutor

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
    text = start + FILL * 9
    n = bisect_right(range(len(text) + 1), width, key=lambda n: font.width(text[:n])) - 1
    while n > len(start) and not boxtext.fits(text[:n], width):
        n -= 1
    return text[:n]


def row_marker(line, start, width, box, scale):
    """The Japanese of a row replaced by the marker, filling width px of a box px wide: control codes and full-width
    spaces (column tabs) stay."""
    parts = re.split(r"(\[[^\[\]]+\]|　+)", line)
    cores = [k for k, t in enumerate(parts) if t and not t.startswith(("[", "　"))]
    alone = len(cores) == 1 and not re.search(r"\[[A-Za-z%;]", line) and "　" not in line  # [;]: more text follows
    for n, k in enumerate(cores):
        room = max(width // scale, boxtext.CELL * len(parts[k])) if alone else boxtext.CELL * len(parts[k])
        parts[k] = fill(start if n == 0 else "", room)
    for k in reversed(cores):  # tabs round up and names can be long: together the parts can be wider than the Japanese
        while parts[k] and not boxtext.fits("".join(parts), box, scale):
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
    # only the first row is full: all of them at full width would overrun the 64 KiB script buffer
    breaks = re.findall(r"\[n\]|\[@\]", e["jp"]) + [""]
    return "".join(row_marker(row, f"{e['id'][3:]}.{k} ", width if k == 0 else 0, box, scale) + breaks[k]
                   for k, (row, scale) in enumerate(boxtext.rows(e["jp"], box)))


def growth(rows):
    return sum(len(codec.encode(t, english=True)) - len(codec.encode(e["jp"])) for e, t in rows)


def file_texts(job):
    """[(entry, marker)] of one file, its rows as full as the script buffer allows. room: bytes free, None = no limit."""
    rows, room = job
    for limit in (999, 168, 100, 0):
        out = [(e, marker(e, min(limit, px), px)) for e, px in rows]
        if room is None or growth(out) <= room:
            break
    return out


def texts(entries):
    room = {str(fid): insert.LIMIT - len(d) for fid, d in extract.scripts().items()}
    where = boxtext.boxes(entries)
    jobs = [([(e, where[e["id"]][1]) for e in es if e["id"] in where], room.get(name)) for name, es in entries.items()]
    with ProcessPoolExecutor(8) as pool:
        return dict(zip(entries, pool.map(file_texts, jobs)))
