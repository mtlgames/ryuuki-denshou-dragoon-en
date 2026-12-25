# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 5. Engine spike and marker build, not started. Last build: dumpsxiso/mkpsxiso repack, byte-identical
  to the dump.
- **Done:** repo wiring (0). Recon (1): `docs/re/`. Debug tool (2): `tools/debug/` (warp, scene list, string
  viewer), described in `docs/re/scenes.md`; 723/723 scenes, its check takes about 35 min; states fill
  `work/states` (18 GB, safe to delete). Identity build (3): `build.py`, `tests/test_identity.py`. Extract (4):
  `tools/vm.py` (script VM walker), `tools/extract.py` -> `script/`, `tests/test_extract.py` (`docs/re/text.md`).
- **Next:** phase 5: half-width font hook on the game's text draw (`docs/re/font.md`), marker build, box widths per
  `box` group (`references/pipeline.md` §Marker). The encoder must tell English letters from the ASCII control codes
  (`docs/re/text.md`). Patch a copy of `work/tree`, never the tree itself (the identity test packs it).
- **For phase 6:** the `batches.py` adapter must count punctuation-only lines (`……。`) as untranslated and skip
  entries with `same`; glossary names first (plates, `script/exe.json`).
- **Debug tool gaps** (close before phase 8): 47 script files have no warp (`docs/re/scenes.md`); shop buy/sell,
  mid-battle menus and movies not scripted; no save editor, so no `--sav-cases` (needed for stress saves);
  viewer shows one string per box the carrier scene opens (bulk text coverage needs a longer carrier).
- **Later:** phase 7 relocates every `A` operand, string end and entry offset (`tools/vm.py`); movies other than
  the opening are unchecked for text and speech.
- **Not checked:** keyboard input in the PCSX-Redux window (headless input is verified).
- **Harness:** runs checks with an invalid stdin handle. A `subprocess` call that redirects any stream must also
  pass `stdin` (`DEVNULL` or `input=`), else WinError 6.
- **Open bugs:** none.
- **Waiting on the user:** nothing.
