# Font

In the EXE, not the BIOS (verified: rendered `ＡＢａあア１！。` from these tables).

- Glyphs: 1bpp, 22 bytes each = 11 rows of 16 bits, first byte is the left 8 pixels, MSB leftmost.
- Lookup `0x80025948(sjis)`; renderer to 4bpp `0x80025B38`; glyph cache/draw `0x800235D8`.
- 0x8140-0x853F (symbols, kana, full-width Latin): base 0x800545BC, 524 glyphs, ranges 0x800794E8 (18 x {u16 code,
  u16 index}).
- Level-1 kanji: base 0x800572C4 (2,965), table 0x80079580. Level-2: base 0x80067194 (3,390), table 0x80079600.
- 0xF040+: 32-byte user glyphs in RAM (0x800A5F2C).
- **English:** only 2-byte codes reach the renderer as far as seen; half-width text needs a hook (phase 5). The
  kanji area (~140 KB) is a space source only once no Japanese is left (guess).
