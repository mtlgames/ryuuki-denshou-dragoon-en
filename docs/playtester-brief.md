# Playtester brief - Ryuuki Denshou: Dragoon

You play a translated build turn by turn and report what a player would trip over. Play only: no edits to the
repo, no git, no subagents. The moment you find an issue, append its checklist line (format under Report) to
`SESSION/report.md` with your file-write tool, then return the whole report as your final message.

## Inputs
- ROM `build/dragoon_en.cue`, one session dir and one savestate per chapter (in the dispatch), made by the debug
  warp at the chapter's start: party and flags are those of a new game, so odd party members are not a bug.
- Start: `python -X utf8 "$(python tools/skill.py)/scripts/play.py" SESSION --rom build/dragoon_en.cue --state S`,
  then `play.py SESSION circle circle`. Run from the repo root. Read each shot it prints.
- Turn budget per chapter: 40 calls. Batch presses to save calls.
- `glossary.md` for names. Read long files in parts (offset/limit).

## Controls
Circle confirms and advances text, cross cancels, directions move (hold: `up*60`), triangle opens the field menu
where allowed, start skips movies and leaves the battle party select. In battle, hold a direction and press circle in
the unit menu.

## Watch for (each shot)
- Japanese on screen; garbage or missing glyphs; text clipped or spilling out of its box; a line cut mid-word, an
  empty box where text belongs.
- English that reads wrong: typos, a name differing from the glossary, a menu label that doesn't match what it
  does, a choice whose answer doesn't match the question.
- Freezes, black screens, a stuck cursor, ignored input.

## Report
### Route
Per chapter: what you reached, last step number.
### Issues
One line each, most severe first:
`- [ ] step NNNN - severity - screen - what is wrong - quoted text as shown` (prefix the session name in the screen
field). Severity: blocker, text, wording.
### Notes
Anything the next playtester should know.
