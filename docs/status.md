# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 1. Research and recon, not started (phase 0 setup passed 2026-12-26). Last build: unmodified copy of the disc.
- **Done:** repo wiring, pre-commit hook, emulator selfcheck (boot, input, Lua), in-session guard canary blocked.
- **Next:** phase 1. Disc unpacked with `dumpsxiso -x tree -s layout.xml` run from `work/` (gitignored): `SLPS_010.35` (EXE), `RYUKI.BIN` (156,815,360 bytes, everything else), `RYUKI.STR` (42,092,384 bytes, movies), one CD audio track.
- **Seen in the emulator:** `tools/routes/boot.txt` ends on the title menu (graphics text). From there circle starts a new game, whose opening shows serif Japanese lines typed out on a white screen.
- **Not checked:** keyboard input in the PCSX-Redux window (headless input is verified).
- **Open bugs:** none.
- **Waiting on the user:** nothing.
