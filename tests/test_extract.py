"""Phase 4: script/ holds every string of the game, and encoding it gives the original bytes back."""
import json
import unittest

import codec
import disc
import extract
import recon_check
import vm


def committed():
    return {p.name: json.loads(p.read_text(encoding="utf-8"))["entries"] for p in extract.SCRIPT.glob("*.json")}


class Codec(unittest.TestCase):
    def test_tokens(self):
        for text, shown in (("!4#70;", "[!4][#70][;]"), ("%-5H024%00", "[%-5H024][%00]"), ("H223@", "[H223][@]")):
            self.assertEqual(codec.decode(text.encode("ascii")), shown)
            self.assertEqual(codec.encode(shown), text.encode("ascii"))

    def test_bad_bytes(self):
        for raw in (b"\x81", b"\x01[a]", b"\xeb\xb4\x82\xa0"):
            self.assertEqual(codec.encode(codec.decode(raw)), raw)


@unittest.skipUnless(disc.CUE.is_file(), "needs rom/")
class Extract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.scripts = extract.scripts()
        cls.exe = (disc.unpack() / "SLPS_010.35").read_bytes()
        cls.script = committed()

    def test_script_folder_is_current(self):
        keys = lambda es: [(e["id"], e["jp"], e["at"], e.get("styles"), e["box"], e.get("same")) for e in es]  # noqa: E731
        fresh = extract.extract()
        self.assertEqual(sorted(fresh), sorted(self.script))
        for name in fresh:
            self.assertEqual(keys(fresh[name]), keys(self.script[name]), name)

    def test_roundtrip(self):
        for fid, d in self.scripts.items():
            strings = {i.text[0]: d[i.text[0]:i.text[1]] for i in vm.walk(d).values() if i.text}
            for off, raw in strings.items():
                self.assertEqual(codec.encode(codec.decode(raw)), raw, f"{fid}:{off:04X}")
            for e in self.script.get(f"{fid}.json", []):
                lines = e["jp"].split("[n]")
                self.assertEqual(len(lines), len(e["at"]), e["id"])
                for line, at in zip(lines, e["at"]):
                    self.assertEqual(codec.encode(line), strings[int(at, 16)], e["id"])
        for e in self.script["exe.json"]:
            raw = codec.encode(e["jp"])
            at = int(e["at"][0], 16)
            self.assertEqual(self.exe[at:at + len(raw) + 1], raw + b"\0", e["id"])
            self.assertLessEqual(len(raw), e["max"], e["id"])

    def test_cursor_menu_jumps(self):
        """Op 0x96 ends in one jump per cell. Unmoved, they crashed the English Equip Gear menu (390098:08A3)."""
        d = self.scripts[390098]
        code = vm.walk(d)
        menu = code[0x8A3]
        self.assertEqual(menu.op, 0x96)
        self.assertEqual(len(menu.refs), 4)
        self.assertTrue(all(vm.u16(d, r) in code for r in menu.refs))

    def test_scripts_are_covered(self):
        for fid, d in self.scripts.items():
            strings = {i.text[0]: i.text[1] for i in vm.walk(d).values() if i.text}
            taken = {int(at, 16) for e in self.script.get(f"{fid}.json", []) for at in e["at"]}
            for off, end in strings.items():  # a string with text is in an entry
                self.assertTrue(off in taken or extract.is_codes(codec.decode(d[off:end])), f"{fid}:{off:04X}")
            # and a byte scan that knows nothing of the VM finds no other Japanese string
            for at, _, text in recon_check.segments(d):
                if recon_check.is_jp(text):
                    self.assertTrue(any(a <= at + 3 < b for a, b in strings.items()), f"{fid} at {at:#x}: {text}")

    def test_no_unexplained_bytes(self):
        """After the entry table, every byte is an instruction or a table an F7 names: an unknown jump table would keep
        its old offsets when the text grows (the choice menus and the battle menu broke that way)."""
        for fid, d in self.scripts.items():
            code = vm.walk(d)
            tables = {vm.u16(d, r) for i in code.values() for r in i.data}
            at = min(code)
            for i in (code[a] for a in sorted(code)):
                self.assertTrue(i.at <= at or any(at <= t < i.at for t in tables), f"{fid}: {at:04X}-{i.at:04X}")
                at = max(at, i.end)
            self.assertTrue(at == len(d) or any(at <= t for t in tables), f"{fid}: {at:04X}-end")

    def test_exe_is_covered(self):
        spans = [(int(e["at"][0], 16), int(e["at"][0], 16) + len(codec.encode(e["jp"]))) for e in self.script["exe.json"]]
        missed = []
        for m in extract.SJIS_RUN.finditer(self.exe, 0x69E98, 0x92810):
            text = m.group()[:-1].decode("cp932", "replace")
            if sum("぀" <= c <= "ヿ" for c in text) < 1:  # names all carry kana or are listed below
                continue
            if not any(m.start() < b and a < m.end() for a, b in spans):
                missed.append(f"{m.start():#x} {text!r}")
        self.assertEqual(missed, [])


if __name__ == "__main__":
    unittest.main()
