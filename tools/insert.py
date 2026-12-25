"""Put text back into the event scripts: re-encode a box's lines, move the code after them, fix every script offset."""
import struct
from bisect import bisect_right

import codec
import extract
import vm

LIMIT = 0x10000  # script RAM 0x801129A8-0x801229A8, and the reach of a u16 offset
SAY = 0x95
NEWLINE = bytes([extract.NEWLINE_OP])


def plan(d, code, texts):
    """[(start, end, [(prefix bytes, text bytes or None)])]: what replaces each box of texts, {first text offset:
    (entry, English)}."""
    by_text = {i.text[0]: i for i in code.values() if i.text}
    order = sorted(code)
    pos = {at: k for k, at in enumerate(order)}
    out = []
    for entry, english in texts:
        ins = [by_text[int(a, 16)] for a in entry["at"]]
        lines = english.split("[n]")
        between = [code[at] for at in order[pos[ins[0].at] + 1:pos[ins[-1].at]]]
        if all(i.op in (SAY, extract.NEWLINE_OP) for i in between):  # a plain block: any number of lines
            items = []
            for k, line in enumerate(lines):
                style = entry.get("styles", [""])[min(k, len(ins) - 1)] if k else ""
                if k:
                    items.append((NEWLINE, None))
                if style:
                    items.append((bytes([SAY]), codec.encode(style)))
                head = d[ins[k].at:ins[k].text[0] - 2] if k < len(ins) else bytes([SAY])
                items.append((head, codec.encode(line, english=True)))
            out.append((ins[0].at, ins[-1].end, items))
        elif len(lines) != len(ins):
            raise ValueError(f"{entry['id']}: {len(lines)} lines, this box needs exactly {len(ins)}")
        else:
            out += [(i.at, i.end, [(d[i.at:i.text[0] - 2], codec.encode(t, english=True))]) for i, t in zip(ins, lines)]
    return sorted(out)


def rebuild(d, texts):
    """The script with texts [(entry, English)] in place."""
    code = vm.walk(d)
    regions = plan(d, code, texts)
    if not regions:
        return bytes(d)
    starts, ends, shifts = [a for a, _, _ in regions], [b for _, b, _ in regions], [0]
    for a, b, items in regions:
        size = sum(len(p) + (0 if t is None else 2 + len(t)) for p, t in items)
        shifts.append(shifts[-1] + size - (b - a))

    if len(d) + shifts[-1] > LIMIT:
        raise ValueError(f"script is {len(d) + shifts[-1]} bytes, {len(d) + shifts[-1] - LIMIT} over the 64 KiB buffer")

    def replaced(p, first):
        """p lies in a replaced box (first: its first byte counts too)."""
        k = bisect_right(starts, p) - 1
        return k >= 0 and p < ends[k] and (first or p > starts[k])

    def new(p):
        return p + shifts[bisect_right(ends, p)]

    out, at = bytearray(), 0
    for a, b, items in regions:
        assert at <= a, f"overlapping boxes at {a:#x}"
        out += d[at:a]
        for prefix, text in items:
            out += prefix
            if text is not None:
                out += struct.pack("<H", len(out) + 2 + len(text)) + text
        at = b
    out += d[at:]
    refs = vm.entries(d) + [r for i in code.values() for r in i.refs]
    for r in refs:
        if replaced(r, True):
            continue  # a replaced string's own end
        target = vm.u16(d, r)
        assert not replaced(target, False), f"{target:#x} (from {r:#x}) points into replaced text"
        if new(target) != target and target <= len(d):
            struct.pack_into("<H", out, new(r), new(target))
    return bytes(out)
