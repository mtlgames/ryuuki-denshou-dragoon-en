"""Walk an event script (the bytecode VM at 0x80014300): every reachable instruction, string and script offset.

Operand forms, read off the EXE's handlers (table 0x80054050, ops 0x64..0xF7):
  E  4 bytes  an evaluated argument (literal or variable), via 0x8001B6E8
  D  2 bytes  an absolute u16 offset of a halfword table in the script (F7: variable = table[index], 0x8001AF88)
  A  2 bytes  an absolute u16 offset into the script
A script is a table of u16 entry offsets (it runs up to the lowest one; past-the-end values are unused slots), then
code and data mixed (colour tables follow `return` and some ops), so code is found by following control flow.
"""
import struct

SIZE = {"E": 4, "D": 2, "A": 2}
E_FLAGS = {0, 1, 3, 0xFFFF}  # an E argument's high half: literal, variable, indirect, -1. Anything else is not code

# operand forms of the fixed-length opcodes
FIXED = {
    0x64: "A", 0x65: "EE", 0x66: "A", 0x67: "EE", 0x68: "", 0x69: "A", 0x6A: "A", 0x6B: "A", 0x6C: "A", 0x73: "E",
    0x74: "E", 0x79: "E", 0x7A: "EA", 0x7B: "EA", 0x7C: "EE", 0x7D: "EE", 0x89: "E", 0x8A: "E", 0x8B: "", 0x8C: "",
    0x92: "", 0x93: "E", 0x94: "", 0x97: "E", 0x99: "", 0x9A: "", 0x9B: "EE", 0x9C: "E", 0x9E: "E", 0x9F: "E",
    0xA6: "", 0xA8: "", 0xA9: "E", 0xAA: "E", 0xAB: "", 0xAC: "", 0xAD: "", 0xAE: "EEE", 0xB2: "", 0xB6: "E",
    0xB8: "", 0xB9: "", 0xBA: "", 0xBB: "", 0xBD: "EEE", 0xC1: "EA", 0xC6: "", 0xC7: "E",
    0xDB: "E", 0xDC: "E", 0xDD: "E", 0xF0: "", 0xF1: "", 0xF2: "", 0xF3: "", 0xF4: "", 0xF7: "EDE",
}
for _ops, _form in (
    (range(0x6D, 0x73), "EEA"), (range(0x75, 0x79), "EE"), (range(0x7E, 0x89), "EE"), ((0x8D, 0x8E, 0x8F), "EE"),
    ((0x90, 0x91, 0xC9), "EEEEE"), ((0xA0, 0xA2, 0xA3, 0xA4, 0xAF, 0xB0, 0xB1), "EE"),
    ((0xA5, 0xDA, 0xDE), "EEE"), ((0xA7,), "E" * 12), ((0xB5, 0xC5), "E" * 11), ((0xB7, 0xC2, 0xEF), "E" * 7),
    ((0xBC, 0xBE, 0xBF, 0xC0, 0xC8, 0xCA, 0xCB, 0xCC, 0xCE, 0xCF), "EE"), (range(0xD0, 0xD8), "EE"),
    ((0xCD, 0xD2), "EEE"), ((0xC4,), "E" * 8), ((0xD9, 0xE9, 0xEA), "E" * 6),
    ((0xE1, 0xEB, 0xEC, 0xED, 0xEE, 0xF5, 0xF6), "EE"), (range(0xE2, 0xE9), ""),
):
    for _op in _ops:
        FIXED[_op] = _form
# C3 <sub-opcode>: the sub-dispatcher at 0x80014380, by number of E arguments
EXTENDED = {0x64: 1, 0x65: 1, 0x66: 2, 0x67: 1, 0x68: 9, 0x69: 0, 0x6A: 6, 0x6B: 1, 0x6C: 3, 0x6D: 1, 0x6E: 0,
            0x6F: 1, 0x70: 2, 0x71: 2, 0x72: 2, 0x73: 3, 0x74: 2, 0x75: 2, 0x76: 2, 0x77: 1, 0x78: 3, 0x79: 3,
            0x7A: 0, 0x7B: 0, 0x7C: 22, 0x7D: 3, 0x7E: 2, 0x7F: 0}
NO_FALL = {0x64, 0x68, 0xB3, 0xD8}  # jump, return, switch, choice
NO_FALL |= {0x65, 0xBC, 0xC8, 0xF5}  # jumps to an entry, after loading a map


class Ins:
    """One instruction: op at `at`, next byte at `end`; `refs` = positions of u16 script offsets, `data` = those of
    data tables; `text` = (start, end)."""
    def __init__(self, at, op):
        self.at, self.op, self.end, self.refs, self.data, self.text = at, op, at + 1, [], [], None


def u16(d, p):
    return struct.unpack_from("<H", d, p)[0]


def decode(d, at, targets=()):
    """The instruction at `at`. `targets`: known jump targets, which bound a switch table."""
    op = d[at]
    ins = Ins(at, op)
    p = at + 1

    def args(form):
        nonlocal p
        for c in form:
            if c == "A":
                ins.refs.append(p)
            elif c == "D":
                ins.data.append(p)
            elif u16(d, p + 2) not in E_FLAGS:
                raise ValueError(f"bad argument flags at {at:#x}")
            p += SIZE[c]

    if op in (0x95, 0xA1):  # strings: (A1: E) u16 end, cp932 text up to end
        if op == 0xA1:
            args("E")
        end = u16(d, p)
        ins.refs.append(p)
        if not p + 2 <= end <= len(d):
            raise ValueError(f"bad string end {end:#x} at {at:#x}")
        ins.text = (p + 2, end)
        p = end
    elif op == 0x96:  # cursor menu: 8 args, then a jump target for each of the arg7 x arg8 cells
        args("E" * 8)
        args("A" * (u16(d, p - 8) * u16(d, p - 4)))
    elif op == 0xD8:  # choice: 4 args, then a table of jump targets up to the u16 end
        args("EEEE")
        end = u16(d, p)
        args("A" + "A" * ((end - p - 2) // 2))
        if p != end:
            raise ValueError(f"bad choice table at {at:#x}")
    elif op == 0x98:  # 6 args, then a byte list ended by FF
        args("E" * 6)
        p = d.index(0xFF, p) + 1
    elif op == 0x9D:  # 3 args, then 9-byte records ended by FF
        args("EEE")
        while d[p] != 0xFF:
            p += 9
        p += 1
    elif op == 0xB3:  # switch: index, then a table that runs up to its first target
        args("E")
        first = len(d)
        while p < first and p not in targets:
            if u16(d, p) > at:  # a backward case does not bound the table
                first = min(first, u16(d, p))
            args("A")
    elif op == 0xB4:  # switch call: index, count, count targets
        args("E")
        n = u16(d, p)
        args("E" + "A" * n)
    elif op == 0xC3:
        sub = d[p]
        p += 1
        args("E" * EXTENDED[sub])
    elif op in FIXED:
        args(FIXED[op])
    else:
        raise ValueError(f"unknown opcode {op:#x} at {at:#x}")
    if p > len(d):
        raise ValueError(f"instruction at {at:#x} runs past the end")
    ins.end = p
    return ins


def entries(d):
    """Positions of the used entry-table offsets at the start of a script.

    The table ends where code begins: the first slot from which instructions run exactly onto the lowest entry
    (usually the lowest entry itself; a few scripts have code before it).
    """
    out, p, low = [], 0, len(d)
    while p < low and not (out and _runs_to(d, p, low)):
        v = u16(d, p)
        if 0 < v < len(d):
            out.append(p)
            low = min(low, v)
        p += 2
    return out


def _runs_to(d, at, end):
    try:
        while at < end:
            at = decode(d, at).end
    except (ValueError, IndexError, KeyError, struct.error):
        return False
    return at == end


def walk(d, table=None):
    """{offset: Ins} of every instruction reachable from the entry table, plus unreferenced code: a chain that starts
    where reached code stops and runs cleanly into a jump, a return or reached code (dead or externally entered).
    table: entries() of the original, for a rebuilt script (new offsets can look like code and end the table early)."""
    table = table or entries(d)
    todo = [u16(d, r) for r in table]
    if table:
        todo.append(table[-1] + 2)  # code before the lowest entry, when there is any
    targets, seen, inside, gaps = set(todo), {}, bytearray(len(d)), []

    def add(ins):
        gaps.append(ins.end)  # unreferenced code may start here
        seen[ins.at] = ins
        inside[ins.at:ins.end] = b"\1" * (ins.end - ins.at)
        new = [] if ins.text else [u16(d, r) for r in ins.refs]
        targets.update(new)
        todo.extend(new)

    def follow(strict):
        switches = []
        while todo or switches:
            at = todo.pop() if todo else switches.pop()  # switch tables last: their bounds come from other jumps
            if at in seen or at >= len(d):
                continue
            if d[at] == 0xB3 and todo:
                switches.append(at)
                continue
            try:
                ins = decode(d, at, targets)
            except (ValueError, IndexError, KeyError, struct.error):
                if strict:
                    raise
                continue
            add(ins)
            if ins.op not in NO_FALL:
                todo.append(ins.end)

    follow(True)
    while gaps:
        at = gaps.pop()
        if at < len(d) and not inside[at]:
            for ins in _orphan(d, at, seen, inside, targets):
                add(ins)
            follow(False)  # a jump out of unreferenced code may be bogus
    return seen


def _orphan(d, at, seen, inside, targets):
    """A clean chain from `at`: ending in a jump, a return or reached code, or at least 4 instructions long."""
    chain = []
    while at < len(d):
        if at in seen:
            return chain
        try:
            ins = decode(d, at, targets)
        except (ValueError, IndexError, KeyError, struct.error):
            break
        if any(inside[ins.at:ins.end]) or (not ins.text and any(u16(d, r) > len(d) for r in ins.refs)):
            break
        chain.append(ins)
        if not ins.text:
            targets |= {u16(d, r) for r in ins.refs}  # bounds a switch table later in the chain
        if ins.op in NO_FALL:
            return chain
        at = ins.end
    return chain if len(chain) >= 4 else []
