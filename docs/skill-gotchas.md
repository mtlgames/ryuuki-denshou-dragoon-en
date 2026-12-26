emulator-qa.md: PCSX-Redux `--var KEYS=...` is silently lost, pcsx_lib.lua defines its own global `KEYS`; use another name.
emulator-qa.md: PS1 warp without the interpreter: patch the `jal`/delay-slot words of the New Game load in RAM from Lua; regen then needs no --debugger.
pipeline.md §Marker: a marker build must open menus and a battle, not just dialogue: two unrelocated offset tables (choice jump table, number table) only broke the menus. A test that no script byte is unexplained finds them without playing.
pipeline.md §Marker: after a rebuild, ignore tour logs and shots older than the disc, or stale ones read as extractor misses.
platform-ps1.md: "unused" zeros after the EXE's last strings can be live gp-relative variables; filling them hung the boot.
emulator-qa.md: the unicorn engine maps PS1 RAM at physical 0, not 0x80000000.
platform-ps1.md: mkpsxiso 2.30 writes a data+audio dump as one .bin (= the tracks concatenated); split at the generated cue's INDEX 00 to get the dump's two tracks back.
graphics.md: a redrawn image that still shows Japanese in game: the archive had a second copy inside a per-scene "pack" file; search the archive for the original's packed bytes before and after the build.
graphics.md: sprites cut one glyph (a currency letter) out of a list picture; after moving a column, look for other draws with the old u.
translation.md: rows of two texts that share one box need a joint row check, not one per text.
translation.md: a name + title check (殿 -> -dono) must skip 殿下.
emulator-qa.md: `--var ROUTE` clashes with a driver global like KEYS does; pick project-prefixed names.
emulator-qa.md: with another repo's emulators running, emu.py waits for a slot; that wait counts against pool.py `run_cmd` timeouts, so a tour "times out" scene after scene. Give tours a long timeout.
emulator-qa.md: a bulk text viewer that replaces a scene's script with a loop of the game's own bytecode (gallery.py) drew 21,105 of 21,171 strings in 27 boots, about 5 minutes.
platform-ps1.md: Ryuuki Denshou's line-break op only flags the last queued glyph, so after an instant row it can be lost; Japanese rows that fill the window exactly hide it (build.py FILL). Tour the English build and compare row positions, not only WRAP lines.
emulator-qa.md: PCSX-Redux savestate made mid-box (play.py, one per step) can lose an uploaded glyph, so a resumed shot shows a letter missing; confirm with one continuous emu.py --route-str run from the chapter state before filing it.
