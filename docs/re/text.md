# Text: encoding, script VM, extraction

## Encoding (verified: roundtrip test)
Shift-JIS (cp932), 2-byte. No table file. ASCII inside a string is control codes (`tools/codec.py` shows them as
`[tokens]`). Guesses from use: `!0`..`!8` window style, `#40`/`#50`/`#70`/`#F0` colour, `;` newline, `<` `>` `@`
window/column marks, `%-5H024` formatted number, `H223` value, `I214` name, `C042` unknown.

## Script VM (groups 311, 390-396, 398; decompressed; `tools/vm.py`)
Bytecode run at 0x80014300: handler table 0x80054050 for ops 0x64-0xF7; op 0xC3 has a sub-opcode (0x80014380).
Script RAM 0x801129A8, PC in `gp+0x190`.
- **Arguments:** `E` 4 bytes (u16 value, u16 flags 0/1/3/0xFFFF: literal, variable, indirect, -1), `h` u16, `A` u16
  absolute script offset. Forms per opcode: the tables in `vm.py` (verified: all 224 scripts walk, 99.4% of bytes
  decode, no overlap, no Japanese outside the strings).
- **Entry table:** u16 offsets from byte 0 up to the first instruction.
- **Data in code:** colour tables after 0x96 and 0xD8, record lists (0x98, 0x9D), jump tables (0xB3, 0xB4), tables
  after `return` (0x68). Code is found by following control flow.
- **Strings:** `95 <u16 end> <text>` and `A1 <E> <u16 end> <text>` (titles).
- **Offsets to fix when a string grows** (phase 7): every `A` operand, each string's `end`, the entry table.
  16-bit, so a script caps at 64 KiB (largest today 60,987 B); the RAM buffer limit is not measured.
- **Box layout (guess from the bytecode; confirm in phase 5):** a line is `[95 codes] 95 text`, `0x8B` ends it; the
  speaker's name plate is its own line starting `!0#50`.

## EXE strings (`tools/extract.py` EXE_RECORDS / EXE_AREAS)
NUL-terminated cp932. Fixed records: party names 0x6AF3D (stride 76), enemy names 0x6BC4C (stride 76, byte 0 is a
letter flag), terrain 0x78D88 (stride 38). Scanned areas: classes/items/ships 0x74210, spells 0x77CF8, save title
0x69E98, system/debug messages 0x800, 0x1488, 0x92750.

## Extracted format
`python -X utf8 tools/extract.py` -> `script/<file id>.json` + `script/exe.json`; keeps `en`.
Entry: `id` (`<file>:<text offset>` or `exe:<offset>`), `speaker`, `box` (dialogue, plate, debug, party, enemy, ...),
`jp` (a box's lines joined by `[n]`), `en`, `at` (text offset per line), `styles` (codes-only string before each line),
`max` (EXE: bytes the field can take), `same` (id of the first entry with the same box, speaker and text: translate
once). 21,640 entries, 11,419 distinct outside debug menus (files 390000, 390096), about 303k characters.
Roundtrip and coverage: `tests/test_extract.py`.
