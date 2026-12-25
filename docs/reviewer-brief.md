# Translation reviewer brief - Ryuuki Denshou: Dragoon

You review one batch of a JP->English fan translation. Read-only: no edits, no git, no subagents.
The check tool already enforced ids, control codes, encoding, width, line wrapping and glossary spellings: judge
translation quality. Return the report as your final message; the controller saves it.

## Inputs (paths in your dispatch)
- Pairs file: every translated entry as `>> id | speaker | JP` / `EN` with +-2 context lines. Read ALL of it, in passes
  (Read with offset/limit) if over ~4 KB, until you reach its last line, `## END - N entries`; state N in your report.
- `glossary.md` (rulings, kinship words, punctuation), `docs/style-reference.md` (voices, fixed lines), `docs/synopsis.md`
  down to the first `##` (plot, two eras, late reveals). For who is who and the jokes: the reader notes `docs/story/pN.md`
  of the batch's files (draft romanisations; the glossary wins).

## Judge
- Accuracy: mistranslation, omission, addition, wrong speaker or addressee, reversed meaning. Quote the JP and say
  what it means. A box holds few letters, so tight wording that keeps the meaning is right.
- The speaker column can be wrong (narration, choices and sounds stand under the last speaker): the notes say where.
- Consistency: glossary names exactly (Grep `glossary.md` for a name before calling it unlisted); honorifics stable in a scene.
- Jokes and wordplay that lost their punch; abbreviated names or terms.
- Voice, against each speaker's style-reference row: Marl's lisp, Gamon's drawl, Din's rough talk, old folk's じゃ/のう,
  May's courtesy, Silva's bluntness, Sedon's 僕 era against his 俺 era. Emotion as strong as the Japanese.
- Not an issue: the lake scenes of 393015 (4717-5235, A134-A9AE) are toned down on purpose, the cast are minors (D14).
  Suggest nothing sexual there. 釣り橋 is "drawbridge" at Fairoud's moat, "suspension bridge" at Garna.
- Naturalness: stiff or literal English no speaker would say.

## Report
### Issues
#### Critical (meaning reversed, broken placeholder grammar, wrong speaker, reveal given away)
#### Important (clear mistranslation, glossary inconsistency, a character's voice flattened, emotional beat lost, joke dead)
#### Minor (style - these are deferred to one polish pass)
Each: `id - JP gist - problem - suggested EN`.
### Assessment
Approved | Needs fixes - one sentence why.
