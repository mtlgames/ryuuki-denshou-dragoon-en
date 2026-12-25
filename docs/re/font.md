# Font and the English text engine

In the EXE, not the BIOS (verified: rendered `ＡＢａあア１！。` from these tables).

- Glyphs: 1bpp, 22 bytes each = 11 rows of 16 bits, first byte is the left 8 pixels, MSB leftmost.
- Lookup `0x80025948(sjis)`; renderer to 4bpp `0x80025B38`; glyph cache/draw `0x800235D8` (256 cells of 16x16).
- 0x8140-0x853F (symbols, kana, full-width Latin): base 0x800545BC, 524 glyphs, ranges 0x800794E8 (18 x {u16 code,
  u16 index}).
- Level-1 kanji: base 0x800572C4 (2,965), table 0x80079580. Level-2: base 0x80067194 (3,390), table 0x80079600.
- 0xF040+: 32-byte user glyphs in RAM (0x800A5F2C).

## Drawing (verified in the emulator and by `tests/test_english.py`)
- `0x8001C27C` queues each 2-byte code as an 8-byte record at 0x800BC9C8 (cell, code, colours, delay, scale); the
  typewriter `0x8001BE28` draws one record at a time. Every name reader (`0x8001C968`..) steps 2 bytes.
- Text state at 0x80131558: cursor x, y, left, top, width, height, x gap, line gap, vertical flag (all u16).
- After a glyph, x += (12 + gap) * scale; the next one wraps when it would start past left + width - 12.
- Another text path (`0x80025394`-`0x800257F8`, op 0x98) is used by no script.

## English (asm/text.asm, tools/font.py)
- A code with lead 0xA0-0xDF is **two letters in one cell**: lead = 0xA0 + first (64 letters), trail = 0x80 + second
  (99). One byte a letter, and every 2-byte reader works unchanged. A letter that can't lead (J Q X Z j q x z and rare
  signs) costs one extra byte.
- Proportional: 2-6 px a letter, 5.5 on average. Numbers are 6 px digits, right-aligned as before.
- A **full-width space is a tab**: it moves to the next column of the 12 px grid, so stat columns keep lining up.
  Translators keep them where the Japanese has them.
- The renderer lost the shadow pixel at x = 4, 8 and 12; fixed for all text.
- Payload: level-2 kanji glyphs 2000-2679 (0x80071D74, 14,960 bytes, about 1,600 used). No string of the game uses those
  kanji; `exe.lost_kanji` fails the build if one ever does.
