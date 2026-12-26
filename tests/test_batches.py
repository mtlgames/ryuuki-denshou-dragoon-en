"""tools/batches.py: English is wrapped to its box and checked against this game's text format."""
import unittest

import batches
import boxtext

HERO = [(["セディ"], ["Sedon"], ["Sedy"])]


class Wrap(unittest.TestCase):
    def test_rows_fill_and_breaks_stay(self):
        self.assertEqual(boxtext.wrap("word " * 9 + "end", 168), "word word word word word[n]word word word word end")
        self.assertEqual(boxtext.wrap("One[n]Two", 168), "One[n]Two")

    def test_no_short_last_row(self):
        for row in boxtext.wrap("There is nothing here for you to see, so go", 168).split("[n]"):
            self.assertGreater(len(row), 7)

    def test_codes_are_not_split(self):
        self.assertIn("[%-5H024]", boxtext.wrap("You have [%-5H024] gel " + "and more " * 5, 168))


class Check(unittest.TestCase):
    def setUp(self):
        self.old = batches._limits
        batches._limits = {"x": (168, 2)}

    def tearDown(self):
        batches._limits = self.old

    def bad(self, jp, en):
        e = {"id": "x", "jp": jp, "box": "dialogue"}
        return batches.problems(e, batches.arrange(e, en), HERO)

    def test_good(self):
        self.assertEqual(self.bad("セディ、行こう！", "Let's go, Sedon!"), [])
        self.assertEqual(self.bad("[!0]　はい[@]　いいえ", "[!0]　Yes[@]　No"), [])
        self.assertEqual(self.bad("ＨＰ：[%-2H229]", "HP:[%-3H229]"), [])

    def test_number_field_is_not_narrower(self):
        self.assertIn("a number field is narrower than in the JP", self.bad("ＨＰ：[%-3H229]", "HP:[%-2H229]"))

    def test_problems(self):
        for jp, en, want in (
                ("セディ、行こう！", "Let's go!", "Sedon"),
                ("セディと、セディ", "Sedon and Sedy", "Sedy"),
                ("[#40]剣[#70]だ", "It's a sword", "control codes"),
                ("長い", "far too long " * 8, "the box holds 2"),
                ("[!0]　はい[@]　いいえ", "[!0]Yes[@]No", "full-width spaces"),
                ("[>]大[<]小", "[>]Big[<][n]small", "[<][@][n]"),
        ):
            with self.subTest(en=en):
                self.assertIn(want, " / ".join(self.bad(jp, en)))

    def test_honorific_and_lisp(self):
        self.assertEqual(self.bad("セディ殿下、ご無事で", "Your Highness Sedon, you're safe"), [])
        self.assertIn("-dono", " / ".join(self.bad("セディ殿、ご無事で", "Sedon, you're safe")))
        self.assertEqual(self.bad("セディしゃん！", "Shedon-shan!"), [])

    def test_title_is_centred_within_its_bytes(self):
        e = {"id": "t", "jp": "　森　", "box": "title", "max": 24}
        self.assertRegex(batches.arrange(e, "Mana Village"), r"^ +Mana Village$")
        self.assertEqual(batches.arrange(e, "m" * 24), "m" * 24)


class Speaker(unittest.TestCase):
    def test_reviewers_see_the_name_the_game_shows(self):
        entries = batches.index()
        for i, name in (("393018:19A0", "Gene"), ("393021:17C4", "Jean"),  # two people called ジーン
                        ("396013:0FDF", "Lahry"), ("394021:8A51", "Hailad Times")):  # its speaker ends in a blank
            self.assertEqual(batches.speaker(entries[i]), name, i)


if __name__ == "__main__":
    unittest.main()
