# Text: encoding, scripts, pointers, ranges

## Encoding (verified: strings decode as readable Japanese)
Shift-JIS (cp932), 2-byte. No table file needed. Inline ASCII is control codes.

## Script files (groups 311, 390-396, 398; decompressed)
Bytecode run by a VM in the EXE. Opcode tables 0x80010A88 (ops 0x64-0x7F) and 0x80054050 (ops 0x80-0xFA, guess
from size; xref not found). Script RAM at 0x801129A8, PC in `gp+0x190` (verified in the dispatcher 0x80014380).
The file starts with a u16 count and u16 offset table (event entry points; guess: seen on 392000).

- **String:** `95 <u16 end> <cp932 bytes>`, `end` = absolute file offset just past the text (verified: ends match
  across 29,946 Japanese strings).
- **Second string form:** `A1 <var/args> <u16 end> <text>` (location titles, save messages; 103 of 109 leftover
  Japanese runs match). Exact argument layout not yet decoded.
- **Pointers:** 16-bit absolute offsets inside the script (string ends, jumps such as `7B .. <u16>`, the entry
  table). **Changing a string's length moves every later offset.** Phase 4/7 must either decode the VM fully or
  keep original bytes in place and jump to appended text (needs the jump opcode verified). 16-bit caps a script at
  64 KiB (largest today 60,987 B); the RAM buffer limit is not measured.
- **Control codes (guess, from counts):** `!4#70`, `!0#50` (speaker colour/voice), `;` newline, `@`, `<`, `>`
  (window/wait), `%-5H0..`, `%-2H2..` (number formatting).

## EXE strings (verified by decode; layout guess)
NUL-terminated cp932 in file 0x6AF3D-0x791B6: party names, enemy names (leading letter = a flag char), classes,
items, spells, terrain, in fixed-size records (strides seen 0x4B-0x4C, 0x32). Debug errors at 0x800-0x91A and
save messages at 0x14B8-0x150C (kanji-code and text-overflow errors: not shown in normal play).

## Ranges to extract (phase 4)
All `95`/`A1` strings in the groups above (about 30k, ~260k Japanese characters, 1,898 distinct), plus the EXE
records above. Other groups had no Japanese strings (hits there were binary noise).
