emulator-qa.md: PCSX-Redux `--var KEYS=...` is silently lost, pcsx_lib.lua defines its own global `KEYS`; use another name.
emulator-qa.md: PS1 warp without the interpreter: patch the `jal`/delay-slot words of the New Game load in RAM from Lua; regen then needs no --debugger.
pipeline.md §Marker: a marker build must open menus and a battle, not just dialogue: two unrelocated offset tables (choice jump table, number table) only broke the menus. A test that no script byte is unexplained finds them without playing.
pipeline.md §Marker: after a rebuild, ignore tour logs and shots older than the disc, or stale ones read as extractor misses.
platform-ps1.md: "unused" zeros after the EXE's last strings can be live gp-relative variables; filling them hung the boot.
emulator-qa.md: the unicorn engine maps PS1 RAM at physical 0, not 0x80000000.
platform-ps1.md: mkpsxiso 2.30 writes a data+audio dump as one .bin (= the tracks concatenated); split at the generated cue's INDEX 00 to get the dump's two tracks back.
