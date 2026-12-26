# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 9. Release: done. v1.0 published 2026-12-27 (tag `v1.0`, repo public); the download matches `release/Dragoon_EN_v1.0.zip`.
  `tools/clean.py --yes` ran after it: before any work, run `build.py` and fetch the emulator again (AGENTS.md, Paths).
- **Phase 9:** agent playtest of all 15 chapter starts (from the previous build) found no bug. One report, a missing
  letter at 394020:0BB8, was a savestate artifact (the glyph is there in a continuous run). The story pass was stale
  after phase 8, so codex reviewed all 15 chapters again; 59 lines changed, each viewed in game. The visual tour
  was waived for those (`qa_gate.py waive`), not re-run. The playtest was shallow: opening scenes and a few menus.
- **Phase 8** is done: QA in the emulator. All 806 sheets are `ok` from codex (two passes each): every text in its own
  window, 201 scenes beside the original, menus with a full party and bag, a battle, every redrawn picture. The tour has no
  self-wrapped row; coverage 21,105 of 21,171 strings, 66 waived with reasons (`docs/text_unshown.tsv`). It found and
  fixed a crash: Equip Gear jumped into text because op 0x96's jumps were not moved (`docs/re/text.md`).
  Text changed in phase 8 (spacing, about 50 small rewordings) had the visual review, not a new story review.
- **Phase 7** is done (`docs/polish.md` ticked, 82+ rejections noted there; `tools/romcheck.py`). `tools/check.py` runs lint,
  the width gate and the ROM check too (~1.5 min); all 15 chapters are `ok` (Minor findings not applied:
  `docs/story-minors.md`). Phase 6 is done: whole script (21,628 entries) and all surveyed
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
- **QA tools (8), in the order a rebuild needs them:** `gallery.py` (every text in its own window, coverage log),
  `menus.py` (stress party, battle, pictures), `boxtour.py --rom build/dragoon_en.cue --out work/qa/tour_en` (201 scenes),
  `toursheets.py` (their sheets, English beside the original), all in `tools/debug/`; then `qa_gate.py init/todo`,
  `vqa.py codex` with `docs/visual-qa-brief.md`, `qa_gate.py check`. Set `EMU_SLOTS=14` when other projects run emulators.
  Let each finish before `qa_gate.py init`: it drops sheets that are being rewritten.
- **Next:** player bug reports (GitHub issues). Still unchecked: real money amounts and item use in the
  menus (the stress party has 0 gel). A rebuild that changes text needs a re-tour or a waiver before `release.py`.
- **Byte budget:** a script may not pass 64 KiB (394015, 393551, 393051, 392016 are the tight ones); the build stops
  when one is over.
- **Debug tool gaps:** 47 script files have no warp (`docs/re/scenes.md`; the gallery draws their texts); movies not scripted.
  Stress "saves" are RAM writes (`stress.lua`), no save editor.
- **Plate slips of the original, kept:** 391010:4EB2 (Lilith under Layne's plate), 393015:6B12 (Sedon under Layne's).
- **Movies:** `RYUKI.STR` is the opening only; its audio not checked by ear for speech.
- **Not checked:** keyboard input in the PCSX-Redux window (headless input is verified); eight rare window widths seen in no
  scene (the gallery draws their texts), budgeted as the next smaller measured one; the save title on the console's card screen;
  readings of staff names in the credits (Hepburn guesses).
- **Harness:** runs checks with an invalid stdin handle. A `subprocess` call that redirects any stream must also
  pass `stdin` (`DEVNULL` or `input=`), else WinError 6.
- **Open bugs:** none.
- **Waiting on the user:** nothing.
