# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 3. Identity build, not started (phase 2 debug tool passed 2026-12-26: 723/723 scenes). Last build:
  unmodified copy of the disc.
- **Done:** repo wiring (0). Recon (1): `docs/re/`. Debug tool (2): `tools/debug/` (warp, scene list, string
  viewer), described in `docs/re/scenes.md`. The phase-2 check takes about 35 min; states fill `work/states`
  (18 GB, safe to delete).
- **Next:** phase 3: unpack and repack with no edits, byte-identical, as a test (dumpsxiso/mkpsxiso;
  `references/platform-ps1.md`). Set the phase-3 `check` in status.json.
- **Debug tool gaps** (close before phase 8): 47 script files have no warp (`docs/re/scenes.md`); shop buy/sell,
  mid-battle menus and movies not scripted; no save editor, so no `--sav-cases` (needed for stress saves);
  viewer shows one string per box the carrier scene opens (bulk text coverage needs a longer carrier).
- **Later:** VM jump/offset opcodes before changing string lengths (phase 4/7); movies other than the opening are
  unchecked for text and speech; half-width font hook (phase 5).
- **Not checked:** keyboard input in the PCSX-Redux window (headless input is verified).
- **Open bugs:** none.
- **Waiting on the user:** nothing.
