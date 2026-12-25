"""The game's LZ format ("9D 89 'ik' 65"), from SLPS_010.35's decoder at 0x8002996C.

Header (13 bytes): magic, version 0x65, u16 body length (file size - 13), u16 unknown (not read by the decoder),
u8 out-size bits 16.. << 2, u16 out-size bits 0..15. Then the stream: 16-bit flag words, LSB first, refilled as soon
as the 16th bit is used (so the next word sits before any data bytes of the token in progress).
"""
MAGIC = b"\x9d\x89ik\x65\x00"


def out_size(d):
    return d[11] | d[12] << 8 | (d[10] >> 2) << 16


def decompress(d, with_end=False):
    if d[:6] != MAGIC:
        raise ValueError("not an ik block")
    pos, out = 13, bytearray()
    flags, left = 0, 0

    def refill():
        nonlocal pos, flags, left
        flags, left = d[pos] | d[pos + 1] << 8, 16
        pos += 2

    def bit():
        nonlocal flags, left
        b = flags & 1
        flags >>= 1
        left -= 1
        if not left:
            refill()
        return b

    def byte():
        nonlocal pos
        pos += 1
        return d[pos - 1]

    refill()
    while True:
        if bit():
            out.append(byte())
            continue
        if not bit():                       # length 2
            long_ = None
            off = byte() - 256
            if bit():
                off -= 0x100
                if not bit():
                    off -= 0x400
                if not bit():
                    off -= 0x200
                if not bit():
                    off -= 0x100
            elif off == -1:
                if bit():
                    continue
                break
            n = 2
        else:                               # length 3+
            off = byte() - 256
            hi = 0 if bit() else 0x100
            if not bit():
                off -= 0x200
                if not bit():
                    hi <<= 1
                    if not bit():
                        hi += 0x100
                    off -= 0x200
                    if not bit():
                        hi <<= 1
                        if not bit():
                            hi += 0x100
                        off -= 0x400
                        if not bit():
                            off -= 0x800
                            hi <<= 1
                            if not bit():
                                hi += 0x100
            off -= hi
            if bit():
                n = 3
            elif bit():
                n = 4
            elif bit():
                n = 5
            elif bit():
                n = 6
            elif bit():
                n = 8 if bit() else 7
            elif bit():
                n = byte() + 17
            else:
                n = 13 if bit() else 9
                n += 2 * bit()
                n += bit()
        src = len(out) + off
        if src < 0:
            raise ValueError("back-reference before start")
        for i in range(n):
            out.append(out[src + i])
    if len(out) != out_size(d):
        raise ValueError(f"size {len(out)} != header {out_size(d)}")
    return (bytes(out), pos) if with_end else bytes(out)


def _length_bits(n):
    """(flag bits, extra byte or None) for a length >= 3."""
    if n <= 6:
        return [0] * (n - 3) + [1], None
    if n <= 8:
        return [0, 0, 0, 0, 1, n - 7], None
    if n >= 17:
        return [0, 0, 0, 0, 0, 1], n - 17
    base = n - 9
    return [0, 0, 0, 0, 0, 0, base >> 2, base >> 1 & 1, base & 1], None


def _long_offsets():
    """distance -> flag bits for length >= 3, by running the decoder's offset tree over every path."""
    table = {}

    def walk(bits, off, hi):
        for low in range(256):
            table.setdefault(-(low - 256 + off - hi), (low, bits))

    for c1 in (1, 0):
        h = 0 if c1 else 0x100
        walk([c1, 1], 0, h)
        walk([c1, 0, 1], -0x200, h)
        for c4 in (1, 0):
            h4 = h * 2 + (0 if c4 else 0x100)
            walk([c1, 0, 0, c4, 1], -0x400, h4)
            for c6 in (1, 0):
                h6 = h4 * 2 + (0 if c6 else 0x100)
                walk([c1, 0, 0, c4, 0, c6, 1], -0x800, h6)
                for c8 in (1, 0):
                    h8 = h6 * 2 + (0 if c8 else 0x100)
                    walk([c1, 0, 0, c4, 0, c6, 0, c8], -0x1000, h8)
    return table


def _short_offsets():
    """distance -> (byte, flag bits) for length 2."""
    table = {d: (256 - d, [0]) for d in range(2, 257)}     # byte 0xFF with bit 0 is the end/no-op escape
    for b4 in (1, 0):
        for b5 in (1, 0):
            for b6 in (1, 0):
                off = -0x100 - 0x400 * (not b4) - 0x200 * (not b5) - 0x100 * (not b6)
                for low in range(256):
                    table.setdefault(-(low - 256 + off), (low, [1, b4, b5, b6]))
    return table


LONG, SHORT = _long_offsets(), _short_offsets()
MAX_LEN = 272


def compress(data, unknown=b"\0\0", depth=64):
    """Greedy LZ with a hash chain. Not byte-identical to the game's packer; the decoder's output is."""
    body = bytearray()
    at, mask, count = 0, 0, 0

    def new_word():
        nonlocal at, mask, count
        at, mask, count = len(body), 0, 0
        body.extend(b"\0\0")

    def put(b):
        nonlocal mask, count
        mask |= b << count
        count += 1
        if count == 16:
            body[at], body[at + 1] = mask & 255, mask >> 8
            new_word()

    new_word()
    heads, i, n = {}, 0, len(data)
    far_long = max(LONG)

    def index(j):
        if j + 1 < n:
            heads.setdefault(data[j:j + 2], []).append(j)

    while i < n:
        best, dist = 1, 0
        for j in reversed(heads.get(data[i:i + 2], [])[-depth:]):
            d = i - j
            if d > far_long:
                break
            ln = 2
            while ln < MAX_LEN and i + ln < n and data[j + ln] == data[i + ln]:
                ln += 1
            if ln > best and d in (SHORT if ln == 2 else LONG):
                best, dist = ln, d
        if best < 2:
            put(1)
            body.append(data[i])
            best = 1
        elif best == 2:
            low, bits = SHORT[dist]
            put(0)
            put(0)
            body.append(low)
            for b in bits:
                put(b)
        else:
            low, bits = LONG[dist]
            put(0)
            put(1)
            body.append(low)
            for b in bits:
                put(b)
            bits, extra = _length_bits(best)
            for k, b in enumerate(bits):
                put(b)
            if extra is not None:
                body.append(extra)
        for j in range(i, i + best):
            index(j)
        i += best
    put(0)
    put(0)
    body.append(0xFF)
    put(0)
    put(0)
    body[at], body[at + 1] = mask & 255, mask >> 8
    head = MAGIC + (len(body) & 0xFFFF).to_bytes(2, "little") + unknown
    return head + bytes([(n >> 16) << 2, n & 255, n >> 8 & 255]) + bytes(body)
