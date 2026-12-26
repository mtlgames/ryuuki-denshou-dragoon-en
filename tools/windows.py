"""The text window each string is drawn in, read from the script: which window ops can run before it (docs/re/text.md).

Ops: 91 / 90 (id, x*2, y*2, width px, height px) open or define a window and select it, 93 (id) selects one, 7C (var,
value) sets a variable (7D adds, 7E subtracts, 7F multiplies), C3 6D (lines) opens a picture caption, 66 calls a
subroutine, 65 calls another script. The shared window code (scripts 390010, 390093) takes the box in variables 60-63 as
x, y, columns, rows.
"""
import struct

import vm

TRACKED = (60, 61, 62, 63, 1000, 1001)  # the box, and the scratch variables some scripts compute it in
SET = {0x7C: lambda old, new: new, 0x7D: lambda old, new: old + new, 0x7E: lambda old, new: old - new,
       0x7F: lambda old, new: old * new}
CAPTION = 0x6D  # C3 6D <lines>: a caption over a 640 px picture, its text at double width
CALL, CALL_FAR, RETURN, SWITCH_CALL = 0x66, 0x65, 0x68, 0xB4
CLOSE = 0x94
STATES = 80 # per instruction; more means the box depends on the caller


def _arg(d, p, var):
    v, flags = struct.unpack_from("<HH", d, p)
    return v if flags == 0 else dict(var).get(v) if flags == 1 else None


def _pixels(w, h):
    """(width, height) in px: the shared code's columns and rows are 12 px each."""
    if w is None or h is None:
        return None
    return (w * 12, h * 12) if w <= 48 and h <= 12 else (w, h)


def _step(d, ins, state):
    """(selected id, {id: size}, {var: value}) after one instruction."""
    cur, wins, var = state
    p = ins.at + 1
    if ins.op in SET and vm.u16(d, p) in TRACKED:
        old, new = dict(var).get(vm.u16(d, p)), _arg(d, p + 4, var)
        value = None if new is None or old is None and ins.op != 0x7C else SET[ins.op](old, new)
        var = tuple(sorted({**dict(var), vm.u16(d, p): value}.items()))
    elif ins.op == 0xC3 and d[p] == CAPTION:
        lines = _arg(d, p + 1, var)
        cur, wins = 0, tuple(sorted({**dict(wins), 0: lines and (552, 12 * lines)}.items(), key=str))
    elif ins.op in (0x90, 0x91):
        cur = _arg(d, p, var)
        size = _pixels(_arg(d, p + 12, var), _arg(d, p + 16, var))
        wins = tuple(sorted({**dict(wins), cur: size}.items(), key=str))
    elif ins.op == 0x93:
        cur = _arg(d, p, var)
    elif ins.op == CLOSE:  # a closed window holds no later text
        cur = None
    return cur, wins, var


def windows(d):
    """{text offset: set of (width, height) px, None where it is not known}."""
    code = vm.walk(d)
    seen, out = {}, {}
    memo = {}

    def run(start, state, depth=0):
        """States at the returns reached from start."""
        key = (start, state)
        if key in memo:
            return memo[key]
        memo[key] = result = set()
        todo = [(start, state)]
        while todo:
            at, st = todo.pop()
            ins = code.get(at)
            if ins is None or st in seen.setdefault(at, set()) and depth == 0:
                continue
            if len(seen[at]) >= STATES:
                continue
            if (at, st, start, state) in visited:
                continue
            visited.add((at, st, start, state))
            seen[at].add(st)
            if ins.text:
                out.setdefault(ins.text[0], set()).add(dict(st[1]).get(st[0]))
            if ins.op == RETURN:
                result.add(st)
                continue
            new = _step(d, ins, st)
            targets = [] if ins.text else [vm.u16(d, r) for r in ins.refs]
            if ins.op in (CALL, SWITCH_CALL):
                after = set()
                for t in targets:
                    after |= run(t, new, depth + 1) if depth < 12 else {new}
                todo += [(ins.end, s) for s in after or {new}]
                continue
            todo += [(t, new) for t in targets]
            if ins.op not in vm.NO_FALL or ins.op == CALL_FAR:
                todo.append((ins.end, new))
        return result

    visited = set()
    empty = (None, (), ())
    for r in vm.entries(d):
        run(vm.u16(d, r), empty)
    for at in sorted(code):  # code no entry reaches (native code or another script enters it)
        if at not in seen:
            run(at, empty)
    return {i.text[0]: out.get(i.text[0], {None}) for i in code.values() if i.text}
