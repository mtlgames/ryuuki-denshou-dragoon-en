# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 8. QA in the emulator: not started. Phase 7 is done (`docs/polish.md` ticked, 82+ rejections noted
  there; `tools/romcheck.py`; 200-scene tour of the English build, report by `boxreport.py --english`). The phase 7
  review's findings are fixed; `tools/check.py` now runs lint, the width gate and the ROM check too (~1.5 min), and
  all 15 chapters are `ok` again (that round's Minor findings, not applied: `docs/story-minors.md`). Phase 6 is done: whole script (21,628 entries) and all surveyed
  pictures in English; 71 batches and 15 story chapters reviewed, Critical/Important findings settled
  (`docs/decisions.md` D14, D16); after a failed phase review its findings were fixed and every chapter was reviewed
  again (all `ok`; a chapter whose text changes needs `review.py --story --again NAME` and a new verdict). The build carries all of it and boots.
- **Done:** repo wiring (0). Recon (1): `docs/re/`. Debug tool (2): `tools/debug/` (warp, scene list, string
  viewer), described in `docs/re/scenes.md`; 723/723 scenes, its check takes about 35 min; states fill
  `work/states` (18 GB, safe to delete). Identity build (3): `tests/test_identity.py`. Extract (4): `tools/vm.py`
  (script VM walker), `tools/extract.py` -> `script/`. Engine and marker (5): `asm/text.asm`, `tools/font.py`,
  `tools/exe.py`, `tools/insert.py` (`docs/re/font.md`, `docs/re/text.md`), `build.py --marker`, windows and width
  gate (`tools/windows.py`, `tools/boxtext.py`, `docs/boxes.tsv`).
- **Text tools (6):** `tools/batches.py` (split, check, merge, fix, lint, pairs, chapters; adapter notes in its head),
  `tools/debug/find.py` (search script lines), `review.py` (review agent over batches or chapters), `findings.py`
  (reports -> fix file or `docs/polish.md`), `readscript.py` (a scene in play order). Reader notes: `docs/story/`.
- **Picture tools (6):** `tools/gfx.py` + `gfx/*.tsv` (`docs/re/graphics.md`), `tools/debug/gfxdump.py`, `sprites.py`.
- **Next:** phase 8 (set its check to the skill-path form that runs here: `tools/run_skill.py qa_gate.py ...`).
- **Line breaks:** the game's newline op flags the last queued letter and can be lost after an instant row;
  `build.py` FILL pads the four exact-fill narration rows. Of those, only 394011:2EE7 was seen in game: see
  395014:6C47/82EB (talker choice) and 396013:01C7 in phase 8.
- **Byte budget:** a script may not pass 64 KiB (394015, 393551, 393051, 392016 are the tight ones); the build stops
  when one is over.
- **Debug tool gaps** (close before phase 8): 47 script files have no warp (`docs/re/scenes.md`); movies not scripted;
  no save editor, so no `--sav-cases` (needed for stress saves); viewer shows one string per box the carrier scene
  opens (bulk text coverage needs a longer carrier).
- **To see in game in phase 8:** victory banner (409854); centred verse and captions (392016:1248, 393019:061D,
  393020:0AED, 392043, 391030); padded bet amounts (393053:106C); the plate slips of the original (391010:4EB2 Lilith
  under Layne's plate, 393015:6B12 Sedon under Layne's).
- **Movies:** `RYUKI.STR` is the opening only; its audio not checked by ear for speech.
- **Not checked:** keyboard input in the PCSX-Redux window (headless input is verified); nine rare window widths (about 100
  texts) seen in no scene, budgeted as the next smaller measured one; the save title on the console's card screen;
  readings of staff names in the credits (Hepburn guesses).
- **Harness:** runs checks with an invalid stdin handle. A `subprocess` call that redirects any stream must also
  pass `stdin` (`DEVNULL` or `input=`), else WinError 6.
- **Open bugs:** none.
- **Waiting on the user:** nothing.
