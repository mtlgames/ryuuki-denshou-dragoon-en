emulator-qa.md: PCSX-Redux `--var KEYS=...` is silently lost, pcsx_lib.lua defines its own global `KEYS`; use another name.
emulator-qa.md: PS1 warp without the interpreter: patch the `jal`/delay-slot words of the New Game load in RAM from Lua; regen then needs no --debugger.
