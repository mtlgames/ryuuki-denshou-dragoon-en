# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 4. Extract, not started. Last build: dumpsxiso/mkpsxiso repack, byte-identical to the dump.
- **Done:** repo wiring (0). Recon (1): `docs/re/`. Debug tool (2): `tools/debug/` (warp, scene list, string
  viewer), described in `docs/re/scenes.md`; 723/723 scenes, its check takes about 35 min; states fill
  `work/states` (18 GB, safe to delete). Identity build (3): `build.py`, `tests/test_identity.py`.
- **Next:** phase 4: extract script text to the repo's format with a roundtrip test (`docs/re/text.md`,
  `references/pipeline.md` §Extract). Set the phase-4 `check` in status.json. Patch a copy of `work/tree`,
  never the tree itself (the identity test packs it).
- **Debug tool gaps** (close before phase 8): 47 script files have no warp (`docs/re/scenes.md`); shop buy/sell,
  mid-battle menus and movies not scripted; no save editor, so no `--sav-cases` (needed for stress saves);
  viewer shows one string per box the carrier scene opens (bulk text coverage needs a longer carrier).
- **Later:** VM jump/offset opcodes before changing string lengths (phase 4/7); movies other than the opening are
  unchecked for text and speech; half-width font hook (phase 5).
- **Not checked:** keyboard input in the PCSX-Redux window (headless input is verified).
- **Harness:** runs checks with an invalid stdin handle. A `subprocess` call that redirects any stream must also
  pass `stdin` (`DEVNULL` or `input=`), else WinError 6.
- **Open bugs:** none.
- **Waiting on the user:** nothing.
