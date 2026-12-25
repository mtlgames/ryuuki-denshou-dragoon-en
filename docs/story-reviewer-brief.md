# Story reviewer brief - Ryuuki Denshou: Dragoon

You read one chapter of a JP->English fan translation straight through, in story order, the way a player
meets it, judging what per-batch review (single lines, +-2 context) can't see.
Read-only: no edits, no git, no subagents. Return the report as your final message.

## Inputs (paths in your dispatch)
- Chapter file: every line of the chapter in story order, `>> id | speaker | JP` / `EN`. Read ALL of it before
  judging, in passes (Read with offset/limit) if over ~4 KB, until you reach its last line, `## END - N entries`.
- `docs/synopsis.md` (plot, who is who, late reveals), `docs/style-reference.md` (voice per character),
  `glossary.md` (rulings at the top), `docs/story/pN.md` (scene notes; draft romanisations, the glossary wins).
- Town files hold lines of both eras and of scenes that are far apart: order inside a file is not always play order.

## Judge, across the whole chapter
- Continuity: each line follows from the one before; setups, callbacks and references back are kept; who knows what
  stays coherent; nothing gives a later reveal away early.
- Voice: each character sounds like the same person all chapter and matches their style-reference row: speech quirks,
  register, how they address others. Name the line where a voice drifts or goes neutral.
- Emotion: anger, fear, grief and comedy beats are as strong as the Japanese; a running gag keeps its punchline.
- Not an issue: the lake scenes of 393015 (4717-5235, A134-A9AE) are toned down on purpose, the cast are minors (D14).
  Suggest nothing sexual there. 釣り橋 is "drawbridge" at Fairoud's moat, "suspension bridge" at Garna.
- Accuracy only where a line breaks one of the above; single-line accuracy was reviewed already.

## Report
### Issues
#### Critical (continuity break, reveal given away, wrong speaker)
#### Important (voice drift or flattened, emotional beat lost, setup or callback dropped, joke dead)
#### Minor (deferred to the polish pass)
Each: `id - JP gist - problem - suggested EN`.
### Assessment
`ok` (no Critical/Important) | `issue` - one sentence why.
