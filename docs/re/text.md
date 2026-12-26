# Text: encoding, script VM, extraction

## Encoding (verified: roundtrip test)
Shift-JIS (cp932), 2-byte. No table file. ASCII inside a string is control codes (`tools/codec.py` shows them as
`[tokens]`). Guesses from use: `!0`..`!8` window style, `#40`/`#50`/`#70`/`#F0` colour, `;` newline, `<` `>` `@`
window/column marks, `%-5H024` formatted number, `H223` value, `I214` name, `C042` unknown.

## Script VM (groups 311, 390-396, 398; decompressed; `tools/vm.py`)
Bytecode run at 0x80014300: handler table 0x80054050 for ops 0x64-0xF7; op 0xC3 has a sub-opcode (0x80014380).
Script RAM 0x801129A8, PC in `gp+0x190`.
- **Arguments:** `E` 4 bytes (u16 value, u16 flags 0/1/3/0xFFFF: literal, variable, indirect, -1), `A` u16 absolute
  script offset, `D` u16 offset of a halfword table (F7). Forms per opcode: the tables in `vm.py` (verified: all 224
  scripts walk, every byte is an instruction or a table some F7 names, no overlap, no Japanese outside the strings).
- **Entry table:** u16 offsets from byte 0 up to the first instruction.
- **Data in code:** cursor menus (0x96: 8 arguments, then one jump per cell, columns x rows), record lists (0x98, 0x9D),
  jump tables (0xB3, 0xB4, choices 0xD8),
  F7's number tables after `return` (0x68). Code is found by following control flow.
- **Strings:** `95 <u16 end> <text>` and `A1 <E> <u16 end> <text>` (titles).
- **Offsets fixed when a string grows** (`tools/insert.py`): every `A` and `D` operand, each string's `end`, the entry table.
  A script caps at 64 KiB: its RAM buffer is 0x801129A8-0x801229A8 (verified: the EXE's next variables start there).
  Tightest: 394015 (4,549 B free), 393551, 393051, 392016. The build fails when one is over.
- **Box layout (verified in game):** a line is `[95 codes] 95 text`, `0x8B` ends it; the speaker's name plate is its own
  line starting `!0#50`. A box may get more or fewer lines than the Japanese.
- **Titles** (`A1`): place and chapter names, copied to one of 8 slots at 0x8012ABB8 (28 bytes: u16 id, text, FF), so
  24 bytes at most; `[C042]` and the like draw them.

## Windows (verified: `tools/debug/boxreport.py` against a tour)
Ops 0x90/0x91 (id, x*2, y*2, width px, height px), 0x93 (select), C3 6D (picture caption, 552 px at double width).
`tools/windows.py` reads each string's window from the bytecode; `tools/boxtext.py` turns it into px and lines, and is
the width gate with `docs/boxes.tsv`. Common boxes: 168x60 beside a portrait, 264x60 without, both name plate + 4 lines.

What fits (`boxtext.fits`): the last letter pair of a row must start by width - 12, else the game wraps it mid-word.
168 px holds about 28 letters, 264 px 44. `[>]`..`[<]` draws at double width (captions: 46 letters in 552 px). A name
can be 20 letters (terrain 16, titles 24); rows with an inserted name are checked with the longest. A row drawn in
pieces (`[;]`) is only checked piece by piece: re-tour the English build and read the WRAP lines. The 360 px narration window starts at x -20:
336 px, rows centred with full-width spaces (12 px each). A line break right after `[<]` is dropped by the game: write
`[<][@][n]`. Class names over 18 letters wrap the level in the party list (390098:1D0C). Yes/no boxes are 48 px: 4 letters after the cursor's tab.

J, Q, X, Z, j, q, x, z and most symbols take a code of their own (`font.encode`), so a full-width space after such a row lands
one column later: `DEX:` takes one full-width space where `MAG:` takes two. The code `[m<var>]` (skill school name) exists in the
engine but no script uses it, so those 65 names never show (`docs/text_unshown.tsv`).

Inserted names (`[I..]`, `[N..]`, `[c..]`, `[M..]`) are padded to 20 bytes: the menu lists need it for their columns. Put the name
last in a row, with no "!" after it (`Can't use [I282]`). A text ends its row by itself only when its last code is a letter or
a space; one that ends in a control code runs on into the next text (390098:04B7 ends in a full-width space for that).

## EXE strings (`tools/extract.py` EXE_RECORDS / EXE_AREAS)
NUL-terminated cp932. Fixed records: party names 0x6AF3D (stride 76), enemy names 0x6BC4C (stride 76, byte 0 is a
letter flag), terrain 0x78D88 (stride 38). Scanned areas: classes/items/ships 0x74210, spells 0x77CF8, save title
0x69E98 (drawn by the console's memory card screen: full-width Shift-JIS, `exe.field`), engine assert messages 0x800,
0x1488, 0x92750 (box `debug`: no player sees them, they stay Japanese).

## Extracted format
`python -X utf8 tools/extract.py` -> `script/<file id>.json` + `script/exe.json`; keeps `en`.
Entry: `id` (`<file>:<text offset>` or `exe:<offset>`), `speaker`, `box` (dialogue, plate, debug, party, enemy, ...),
`jp` (a box's lines joined by `[n]`), `en`, `at` (text offset per line), `styles` (codes-only string before each line),
`max` (EXE names and titles: bytes the field can take; the zeros after the messages at 0x92750 are live variables), `same` (id of the first entry with the same box, speaker and text: translate
once). 21,640 entries, 11,419 distinct outside debug menus (files 390000, 390096), about 303k characters.
Roundtrip and coverage: `tests/test_extract.py`.
