# Reverse-engineering notes

One file per subsystem (text engine, pointers, compression, font, graphics). Mark every finding with how far it is
proven, so a later session doesn't build on a guess:

- **verified** - and how: a decoded known string, a corrupt-and-boot test, a breakpoint hit on the drawing path, a
  passing roundtrip test. Name the test or savestate.
- **guess** - and why it seems likely (byte pattern, another game, an earlier patch's notes). Promote it to verified
  before code depends on it.

Addresses are for the dump in `rom.sha1` unless a note says otherwise.

| File | Covers | State |
|---|---|---|
| disc.md | files, `RYUKI.BIN` table, LZ format, free space | verified; EXE free space guessed |
| text.md | encoding, script strings, pointers, text ranges | strings verified; VM and control codes partly guessed |
| font.md | glyph tables and lookup in the EXE | verified |
| graphics.md | text drawn as graphics | surveyed from TIMs; movies and marker tour open |
| scenes.md | scene loading, script VM, warp and string viewer | verified in the emulator |
