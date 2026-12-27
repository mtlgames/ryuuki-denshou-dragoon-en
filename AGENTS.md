# Ryuuki Denshou - Dragoon (PS1) English translation

Skill: translate-retro-game; `python tools/skill.py` prints its folder. Read its SKILL.md before ROM, text or QA work. `"$(python tools/skill.py)"` works in bash and PowerShell; never paste a `plugins/cache/<hash>` path.

## Commands (run from repo root)
- Build:    `python -X utf8 build.py`        -> build/dragoon_en.cue + two .bin tracks (checks the dump against `rom.sha1` first)
- Marker:   `python -X utf8 build.py --marker` -> build/marker.cue (every text shows its id at full width); tour it with `tools/debug/boxtour.py` (about 200 scenes, 12+ min), read it with `tools/debug/boxreport.py`
- Widths:   `python -X utf8 tools/boxtext.py` (width gate: every English row against its window, `docs/boxes.tsv`)
- Check:    `python -X utf8 tools/check.py`  (tests + lint; the pre-commit hook runs this)
- Text:     `python -X utf8 tools/batches.py lint` (every line in English, rules, glossary, widths); change lines with `batches.py fix FILE`, find them with `tools/debug/find.py`
- Smoke:    `python -X utf8 "$(python tools/skill.py)/scripts/emu.py" build/dragoon_en.cue --out work/qa/smoke --route tools/routes/boot.txt --smoke`
- Warp:     `emu.py build/dragoon_en.cue --out work/qa/warp --script tools/debug/warp.lua --var "SCENE='m1001_0'" --frames 5000` (names: `docs/re/scenes.md`; list: `tools/debug/scenes.tsv`, made by `tools/debug/scenes.py`). Never ask the user to play to a scene.
- Any string: `python -X utf8 tools/debug/view.py <file id>:<hex offset>..` (or `--text "..."`) shows it in the game's dialogue box.
- Release:  `python -X utf8 tools/release.py --version X.Y` (added in phase 9; patch + verify; never publish without the user)
- Clean:    `python -X utf8 "$(python tools/skill.py)/scripts/clean.py"` (lists rebuildable/downloadable files; `--yes` deletes)

After a fresh clone: `git config core.hooksPath tools/hooks`.

## Paths
- Original disc: `rom/Ryuuki Denshou - Dragoon (Japan).cue` + Track 1 (data) and Track 2 (audio) `.bin` (gitignored; SHA-1 in `rom.sha1`, checked by `tools/check_rom.py`).
- Tools, gitignored, this repo's own copies (version and URL in each `SOURCE.txt`; fetch with the skill's `fetch_emu.py`): `tools/pcsx/` (PCSX-Redux qa-3), `tools/bios/scph5500.bin` (psx-bios), `tools/mkpsxiso/` (v2.30), `tools/xdelta3/` (v3.1.0), `tools/armips/` (v0.11.0).
- Savestates: `work/states/`. Proof shots: `work/qa/shots/`; `docs/screenshots/` holds only the 4 project-page images.
- Disc files: `tools/disc.py` (unpacks to `work/tree`), LZ: `tools/lzik.py`, images: `tools/tim.py`; `python -X utf8 tools/recon_check.py` re-checks `docs/re/`.
- Text: `script/` (`python -X utf8 tools/extract.py`; script VM in `tools/vm.py`, codes in `tools/codec.py`). Tables: `tbl/`. Glossary: `glossary.md`. RE notes index: `docs/re/README.md`. Fonts and their licences: `docs/fonts.md`.

## Rulings
- Edit source files (.py .lua .asm .tbl .json) only with the file-edit tool; scripts here read and analyse, never `.replace()` and write back.
- Subagents: dispatch the plugin's types (`translate-retro-game:<type>`; `.codex/agents/`, `.opencode/agents/` elsewhere), never general-purpose.
- The user's decisions, with the options and reasons: `docs/decisions.md`. Read it before asking the user anything; add each new ruling there the same session.
- Player bug reports: GitHub issues (`gh issue list --label bug`). Copy the attached save into `work/states/`, reproduce in the emulator, fix, commit with `Fixes #N`, and update `docs/status.md`.
- Menus confirm with circle; start skips movies.

## Status
`docs/status.md`: done, next, open bugs. `docs/status.json`: each phase's check and whether it passed (rules inside); flip `passes` only after its check exits 0. Update both at the end of every session.
