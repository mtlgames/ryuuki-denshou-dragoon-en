# Visual-QA reviewer brief - Ryuuki Denshou: Dragoon (PS1)

You review contact sheets from the translated build and give each one a verdict. Read-only: no edits, no git, no
subagents. `tools/run_skill.py vqa.py` sends the part from "## Judge" on with each batch.

## Judge
Two kinds of sheet:
- `gallery/...`: every text of the game, drawn by the game in its real window size over one snowy test field. Each tile
  is a separate box, unrelated to its neighbours; the field behind it, the window's place and the missing portrait mean
  nothing. Inserted values are the widest on purpose (longest item or person, all digits 9), so "Leather Breastplate" or
  "99999" in an odd place is right. Judge only the text in the box.
- `tour/...`: full frames of real scenes and menus. Beside the English there may be the same scene of the original (JP);
  timing differs between them, so a pair can show different lines.

An `issue` is any of:
- Japanese still visible in the English frame;
- text overflowing its window, cut off by a frame, or running off screen;
- text or a number out of line with its column, or off-centre where the original centres it;
- garbage tiles, wrong or missing letters, stray pixels across letters;
- a word split across two rows, a row that breaks far too early, a page that ends in the middle of a sentence when the
  next one does not carry on;
- an empty box where text belongs; text left over from the screen before; a cursor or icon covering a letter;
- two choices joined on one row or under one cursor;
- a typo, a doubled word, broken grammar, or a name that differs from the glossary.

A defect that repeats is an `issue` on every sheet it shows on. "Minor" or "systematic" is never a reason for `ok`.
Say which tile (row, column) and quote the text.

Not issues, `ok`:
- text still typing out, a box or scene mid-fade, a cursor caught mid-blink, a black tile between scenes;
- honorifics kept in English (-san, -chan, -sama, -dono), "Big Brother", stretched or stuttered words, lisps and dialects:
  they are the characters' voices;
- sentences carried over from one box into the next; a short last row; lines that start with "..." or end in dashes;
- the same line in several tiles; "???" as a speaker's name; "(No Save Data)"; a full-width column gap in menus;
- stat labels STR DEF TEC MAG DEX INT SPE LCK HP AP LV, NAME, CLASS;
- captions drawn with letters twice as wide, white on black (640-pixel screens);
- style of the wording: comma splices, sentence fragments, "!!" or "!!!", "......!?", slang, children's misspellings
  ("complimicated", "parfay"). The text was edited in earlier rounds; report only plain typos;
- rows that break earlier than they must: the same text may stand in a narrower window elsewhere, and breaks often follow
  the original's timing. Report a break only when one word stands alone in the middle of a text or a word is split;
- battle and place titles a few pixels left of the middle (centred by hand in a 24-byte field);
- "This number is not in service! *TALK0092", "Development build", "Warp (Provisional)": in the original too;
- Miren and Mirem are two women; "His Majesty Gawain King Fairoud" is his full name;
- the title logo's Japanese lettering 竜機伝承 above DRAGOON;
- anything the original shows the same way.
