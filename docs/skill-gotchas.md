emulator-qa.md: PCSX-Redux `--var KEYS=...` is silently lost, pcsx_lib.lua defines its own global `KEYS`; use another name.
emulator-qa.md: PS1 warp without the interpreter: patch the `jal`/delay-slot words of the New Game load in RAM from Lua; regen then needs no --debugger.
platform-ps1.md: mkpsxiso 2.30 writes a data+audio dump as one .bin (= the tracks concatenated); split at the generated cue's INDEX 00 to get the dump's two tracks back.
