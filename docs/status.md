# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 6. Translate, not started. Last build: English engine in, 0 texts translated; boots to the title.
- **Done:** repo wiring (0). Recon (1): `docs/re/`. Debug tool (2): `tools/debug/` (warp, scene list, string
  viewer), described in `docs/re/scenes.md`; 723/723 scenes, its check takes about 35 min; states fill
  `work/states` (18 GB, safe to delete). Identity build (3): `tests/test_identity.py`. Extract (4): `tools/vm.py`
  (script VM walker), `tools/extract.py` -> `script/`. Engine and marker (5): `asm/text.asm`, `tools/font.py`,
  `tools/exe.py`, `tools/insert.py` (`docs/re/font.md`, `docs/re/text.md`), `build.py --marker`, windows and width
  gate (`tools/windows.py`, `tools/boxtext.py`, `docs/boxes.tsv`).
- **Next:** phase 6. Put English in `en` of `script/*.json`; `build.py` inserts it, `tools/boxtext.py` checks widths.
- **For phase 6:** the `batches.py` adapter must count punctuation-only lines (`……。`) as untranslated and skip
  entries with `same`; glossary names first (plates, `script/exe.json`). Rules for translators, all in
  `docs/re/text.md` §Windows: keep codes; a full-width space is a column tab, keep it; `[n]` may be added or
  dropped; rows hold 28 letters beside a portrait, 44 without; names 20 letters, terrain 16, place titles 24 (J Q X Z
  can cost one more). Byte budget: a script may not pass 64 KiB. English takes 1 byte a letter against 2 a kana, so
  this only bites in 394015 (4.5 KB free), 393551, 393051, 392016; the build stops when one is over.
- **For phase 7:** re-tour the English build (`boxtour.py --rom build/dragoon_en.cue`) and read the WRAP lines: rows
  drawn in pieces (`[;]`) are only checked piece by piece.
- **Debug tool gaps** (close before phase 8): 47 script files have no warp (`docs/re/scenes.md`); shop buy/sell and
  movies not scripted, battle menus only by hand; no save editor, so no `--sav-cases` (needed for stress saves);
  viewer shows one string per box the carrier scene opens (bulk text coverage needs a longer carrier).
- **Later:** movies other than the opening are unchecked for text and speech.
- **Not checked:** keyboard input in the PCSX-Redux window (headless input is verified); ten rare window widths (105
  texts) seen in no scene, budgeted as the next smaller measured one; the save title on the console's card screen.
- **Harness:** runs checks with an invalid stdin handle. A `subprocess` call that redirects any stream must also
  pass `stdin` (`DEVNULL` or `input=`), else WinError 6.
- **Open bugs:** none.
- **Waiting on the user:** nothing.
