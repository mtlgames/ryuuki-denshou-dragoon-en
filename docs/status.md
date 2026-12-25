# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 2. Debug tool, not started (phase 1 recon passed 2026-12-26). Last build: unmodified copy of the disc.
- **Done:** repo wiring (phase 0). Recon: `docs/re/` (archive, LZ codec `tools/lzik.py`, script strings, EXE font,
  graphics-text survey).
- **Next:** phase 2: warp by scene. Start from the script VM (`docs/re/text.md`): find how a script file id is
  chosen and loaded (RAM 0x801129A8), then `tools/debug/scenes.tsv` + `scene_states.py`. A string viewer needs the
  draw path (0x800235D8). Set the phase-2 `check` in status.json.
- **Later:** VM jump/offset opcodes before changing string lengths (phase 4/7); movies other than the opening are
  unchecked for text and speech; half-width font hook (phase 5).
- **Seen in the emulator:** `tools/routes/boot.txt` ends on the title menu (English graphics). Circle there starts a
  new game; its opening is the narration cards (graphics, files 408000-408006).
- **Not checked:** keyboard input in the PCSX-Redux window (headless input is verified).
- **Open bugs:** none.
- **Waiting on the user:** nothing.
