"""Phase 5: the English font, the letter-pair engine (asm/text.asm) and strings put back into scripts at any length."""
import os
import struct
import tempfile
import unittest
from bisect import bisect_left
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import boxtext
import codec
import disc
import exe
import extract
import font
import gfx
import insert
import lzik
import marker
import vm

import build

try:
    import unicorn
    from unicorn import mips_const as mips
except ImportError:
    unicorn = None

ASCII = "".join(map(chr, range(0x20, 0x7F)))


class Font(unittest.TestCase):
    def test_every_letter_and_pair_encodes(self):
        for text in (ASCII, ASCII[::-1], "Jazz quiz: xXqQ", "‘It’s’ “ok”…—"):
            raw = font.encode(text)
            self.assertTrue(all(0xA0 <= a <= 0xDF and 0x80 <= b <= 0xFE for a, b in zip(raw[::2], raw[1::2])), text)
            shown = "".join(font.ORDER[a - 0xA0] + font.ORDER[b - 0x80] for a, b in zip(raw[::2], raw[1::2]))
            self.assertEqual(shown.replace(font.PAD, ""), text.translate(font.SAME))

    def test_tokens_and_tabs_stay(self):
        self.assertEqual(codec.encode("[!0]HP[;]　[H223]", english=True),
                         b"!0" + font.encode("HP") + b";" + "　".encode("cp932") + b"H223")

    def test_width(self):
        self.assertEqual(font.width("Hi, 10　"), 6 + 4 + 4 + 4 + 12 + 12)


def script(a, b):
    """entry table (1), call sub, jump end, sub: 'a' newline 'b' return, end: return."""
    say = lambda at, t: b"\x95" + struct.pack("<H", at + 3 + len(t)) + t  # noqa: E731
    sub = 2 + 3 + 3
    first = say(sub, a)
    second = say(sub + len(first) + 1, b)
    end = sub + len(first) + 1 + len(second) + 1
    return struct.pack("<H", 2) + b"\x66" + struct.pack("<H", sub) + b"\x64" + struct.pack("<H", end) + first + b"\x8b" \
        + second + b"\x68\x68"


class Insert(unittest.TestCase):
    def test_lines_grow_and_change_in_number(self):
        jp = ["あ".encode("cp932"), "いう".encode("cp932")]
        d = script(*jp)
        e = {"id": "t", "at": [f"{8 + 3:04X}", f"{8 + 5 + 1 + 3:04X}"], "styles": ["", ""]}
        out = insert.rebuild(d, [(e, "Hello there![n]Second line")])
        self.assertEqual(out, script(font.encode("Hello there!"), font.encode("Second line")))
        for text, count in (("One", 1), ("One[n]Two[n]Three", 3)):
            out = insert.rebuild(d, [(e, text)])
            says = [i for i in vm.walk(out).values() if i.text]
            self.assertEqual(b"".join(out[i.text[0]:i.text[1]] for i in says),
                             b"".join(font.encode(t) for t in text.split("[n]")))
            self.assertEqual(len(says), count)

    def test_buffer_limit(self):
        e = {"id": "t", "at": ["000B"], "styles": [""]}
        with self.assertRaisesRegex(ValueError, "over the 64 KiB buffer"):
            insert.rebuild(script(b"\x82\xa0", b"\x82\xa0"), [(e, "ab" * 40000)])


class Boxes(unittest.TestCase):
    def test_width(self):
        """Windows are (w, h) px; None = unknown to the bytecode walk."""
        width = lambda jp, *sizes, box="dialogue": boxtext.width({"jp": jp, "box": box}, sizes)  # noqa: E731
        self.assertEqual(width("あ" * 10, (264, 60), (168, 60), None), 168)
        self.assertEqual(width("あ" * 20, (264, 60), (168, 60)), 168)  # the game wraps it by itself
        self.assertEqual(width("　はい[@]　いいえ", (48, 24), (168, 60)), 48)
        self.assertEqual(width("セディ", (48, 24), (168, 60), box="plate"), 168)
        self.assertEqual(width("あ", None), 168)

    def test_problems(self):
        entry = lambda box: {"id": box, "box": box}  # noqa: E731
        where = {"a": ("w168", 168), "p": ("w552", 552)}
        bad = lambda i, en: len(list(boxtext.problems({"x": [(entry(i), en)]}, where)))  # noqa: E731
        self.assertEqual([bad("a", "m" * 28), bad("a", "m" * 29), bad("a", "ok[n]" + "m" * 29)], [0, 1, 1])
        name = boxtext.widest("I")  # an inserted item name counts at its widest
        self.assertEqual(bad("a", f"{name}[n]" + "m" * 28), 0)
        self.assertEqual(boxtext.plain("[I250]"), name)
        self.assertEqual([bad("a", "[I250]"), bad("a", "[I250]" + "m" * 28)], [0, 1])
        self.assertEqual([bad("p", "m" * 44), bad("p", "m" * 46), bad("p", "[>]Hi[<][n]you")], [0, 1, 1])


def shape(d, table):
    """The script without its text: every op with its operands, offsets as the number of the op they point to."""
    code = vm.walk(d, table)
    kept = [i for _, i in sorted(code.items()) if not i.text and i.op != extract.NEWLINE_OP]
    order = [i.at for i in kept]
    number = lambda t: bisect_left(order, t)  # noqa: E731
    out = [[number(vm.u16(d, r)) for r in table]]
    for i in kept:
        raw = bytearray(d[i.at:i.end])
        for r in i.refs + i.data:
            raw[r - i.at:r - i.at + 2] = b"\0\0"
        out.append((bytes(raw), [number(vm.u16(d, r)) for r in i.refs],
                    [d[vm.u16(d, r):vm.u16(d, r) + 16] for r in i.data]))
    return out


def relocated(job):
    fid, d, texts = job
    table = vm.entries(d)
    return fid, shape(d, table) == shape(insert.rebuild(d, texts), table)


@unittest.skipUnless(disc.CUE.is_file(), "needs rom/")
class Game(unittest.TestCase):
    def test_every_script_keeps_its_code(self):
        """With the marker texts, and as built: English, patched operands, filled rows. rebuild() holds the 64 KiB."""
        entries, scripts = build.committed(), extract.scripts()
        marked, english = marker.texts(entries), build.translated(entries)
        jobs = [(f, d, marked[str(f)]) for f, d in scripts.items() if marked.get(str(f))]
        jobs += [(f, gfx.patch(f, d), [(e, build.fill(e["id"], en)) for e, en in english[str(f)]])
                 for f, d in scripts.items() if english.get(str(f))]
        jobs.sort(key=lambda job: -len(job[1]))  # the longest first, so no worker ends alone
        with ProcessPoolExecutor(min(12, max(2, (os.cpu_count() or 4) - 4))) as pool:
            self.assertEqual([f for f, ok in pool.map(relocated, jobs) if not ok], [])

    def test_archive_replace(self):
        archive = (disc.unpack() / "RYUKI.BIN").read_bytes()
        self.assertTrue(disc.replace(archive, {}) == archive)
        fid = disc.records(archive)[5][0]
        old, new = dict(disc.entries(archive)), dict(disc.entries(disc.replace(archive, {fid: b"x" * 9999})))
        self.assertEqual(new.pop(fid), b"x" * 9999)
        old.pop(fid)
        self.assertTrue(old == new)

    def test_packs(self):
        """A changed file is changed in the 35xxxx packs too: the game reads that copy when a scene has one."""
        archive = (disc.unpack() / "RYUKI.BIN").read_bytes()
        files = dict(disc.entries(archive))
        self.assertEqual([f for f, raw in files.items() if 350000 <= f < 360000 and disc.repack(raw, {}) != raw], [])
        new = disc.packs(archive, {409995: b"x" * 9999})
        self.assertEqual(list(new), [352040])
        self.assertEqual(new[352040].count(b"x" * 9999), 1)
        self.assertNotIn(files[409995], new[352040])

    def test_pictures(self):
        """Redrawn pictures keep the original's header, palette and size; script operands still are what we patch."""
        files, scripts = dict(disc.entries((disc.unpack() / "RYUKI.BIN").read_bytes())), extract.scripts()
        pictures = gfx.pictures()
        self.assertEqual(set(pictures) & {400000, 407500, 409855, 409971, 409995}, {400000, 407500, 409855, 409971, 409995})
        for fid in (400000, 409855, 409995):
            old, new = lzik.decompress(files[fid]), lzik.decompress(pictures[fid].raw())
            self.assertEqual(len(old), len(new), fid)
            self.assertEqual(old[:pictures[fid].t["data"]], new[:pictures[fid].t["data"]], fid)
            self.assertNotEqual(old, new, fid)
        for fid in gfx.patches():
            self.assertNotEqual(gfx.patch(fid, scripts[fid]), bytes(scripts[fid]))

    @unittest.skipUnless(unicorn, "needs unicorn")
    def test_engine(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "exe"
            path.write_bytes((disc.unpack() / "SLPS_010.35").read_bytes())
            exe.patch(path)
            data = path.read_bytes()[0x800:]
        uc = unicorn.Uc(unicorn.UC_ARCH_MIPS, unicorn.UC_MODE_MIPS32 | unicorn.UC_MODE_LITTLE_ENDIAN)
        uc.mem_map(0, 0x200000)  # 0x80000000 is a window on physical 0
        uc.mem_write(0x10000, data)
        write = lambda at, raw: uc.mem_write(at & 0x1FFFFF, raw)  # noqa: E731
        read = lambda at, n: uc.mem_read(at & 0x1FFFFF, n)  # noqa: E731
        gp, stop = 0x800A1F50, 0x80000100

        def call(at, code):
            for reg, v in ((mips.UC_MIPS_REG_A0, code), (mips.UC_MIPS_REG_RA, stop), (mips.UC_MIPS_REG_GP, gp),
                           (mips.UC_MIPS_REG_SP, 0x801FFF00)):
                uc.reg_write(reg, v)
            uc.emu_start(at, stop, count=5000)
            self.assertEqual(uc.reg_read(mips.UC_MIPS_REG_PC), stop)
            return uc.reg_read(mips.UC_MIPS_REG_V0) & 0xFFFFFFFF

        lookup = (struct.unpack_from("<I", data, 0x800235F4 - 0x80010000)[0] & 0x3FFFFFF) << 2 | 0x80000000
        for a, b in ("Hi", "Wg", (font.PAD, "x"), ("l", font.PAD)):
            at = call(lookup, int.from_bytes(font.code(a, b), "big"))
            rows = [int.from_bytes(read(at + 2 * r, 2), "big") for r in range(11)]
            (left, w), (right, _) = font.GLYPHS[a], font.GLYPHS[b]
            self.assertEqual(rows, [x << 8 | y << 8 >> w for x, y in zip(left, right)])
        self.assertEqual(call(lookup, 0x82A0), call(0x80025948, 0x82A0))

        def cursor(text, scale=1):
            """x after a line of text, from the game's own advance routine 0x8001C19C."""
            write(0x80131558, struct.pack("<9H", 22, 0, 22, 0, 264, 60, 0, 12, 0))
            write(gp + 0x16, b"\0\0")
            write(0x800BC9CF, bytes([scale]))
            raw = codec.encode(text, english=True)
            for k in range(0, len(raw), 2):
                call(0x8001C19C, int.from_bytes(raw[k:k + 2], "big"))
            return struct.unpack("<H", read(0x80131558, 2))[0] - 22

        for text in ("Hello, world", "Lv　5　quiz　　x", "日 a　b"):
            self.assertEqual(cursor(text), font.layout(codec.encode(text, english=True))[-1])
        self.assertEqual(cursor("Hello, world"), font.width("Hello, world"))
        self.assertEqual(cursor("Hello", 2), 2 * font.width("Hello"))
        self.assertEqual(cursor("セディ"), 36)
        self.assertEqual(cursor("HP:　"), 36)  # a full-width space returns to the 12 px grid
        self.assertEqual(cursor("Lv　　"), cursor("HP　　"))


if __name__ == "__main__":
    unittest.main()
