# Translator brief - Ryuuki Denshou: Dragoon (PS1, 1997)

You translate part of the Japanese script of Ryuuki Denshou: Dragoon into English for a fan patch. A strategy RPG with much
talk: a village boy, a girl without memories, an empire with airships; warm and funny in the towns, tragic at the turning points.
Work only on the batches named in your dispatch, one at a time in the order given, each to a passing check before the next.
Do all translation yourself; do not dispatch subagents, and don't generate English with a script.
Read files over ~4 KB in parts (Read with offset/limit); a whole read of a big file, or a `cat`, comes back cut.

## Read first
1. `docs/style-reference.md` - voices, fixed lines, example pairs. Match them.
2. `docs/synopsis.md`, down to the first `##` - plot, the two eras, late reveals. Don't give a reveal away early.
3. `glossary.md`, §Rulings and §Style rules. Then per batch `build/terms_<batch>.txt`: its binding names (` / ` = either form).
4. The reader notes for your batch's files, `docs/story/pN.md`: story, who is who, speaker corrections, jokes and traps with
   explanations. p1: 311000-002, 391001-002, 392000-016. p2: 311003-007, 391003-007, 392017-038. p3: 392039-573. p4: 311010-018,
   391010-018, 393000-022. p5: 311020-023, 391020-023, 393023-556. p6: 311030-032, 391030-031, 394xxx. p7: 311040-042, 391040, 395xxx.
   p8: 311043-050, 391043-051, 396xxx. Their romanisations are drafts: the glossary and terms file win. (L123) and (123) are
   lines of `work/read/pN.txt`.

## Input: `work/tl/<batch>.tsv`
`id<TAB>speaker<TAB>box<TAB>limit<TAB>Japanese`. The id is `<file>:<offset>`; lines run roughly in scene order, files in story
order. Lines the game repeats are left out, so a dialogue can miss a reply. The speaker column can be wrong (the notes say
where): narration, choices, system text and sounds stand under the last speaker.
`limit` is like `100 (4x28)`: about 100 letters in all, 4 rows of 28. The rows are the hard limit; stay near or under the total.
`under 16BF` after it: this text goes on in the same box as the line ending in 16BF, below it. The check adds up the rows of
such a box ("6 rows in one box of 5"): shorten any of its lines.

## Output: `work/tl/<batch>.out.tsv`, written with your file-write tool (not a shell heredoc)
`id<TAB>English`, every input id once, same order. Plain ASCII: straight quotes, `...`, `-`. Full-width space `　` where codes ask for it.

- **Don't write line breaks.** `[n]` in the Japanese is only its line wrap; the tool wraps the English. Write `[n]` yourself
  only where a break must fall (a name line inside the text, verse, a list): the text after it starts a new row.
- **Copy every other code**: `[!0]`, `[#40]`..`[#DD]` colours, `[>]`..`[<]` double size, `[@]` new row, `[;]` text goes on in the
  next entry, `[I214]`, `[%-5H024]`, `[H223]` inserted names and numbers. A colour goes around the English of what it coloured;
  `[#70]` is the normal colour. After `[<]` write `[<][@][n]`, never `[<][n]`.
- `[;]` joins the next entry onto this row: end the text before it with a space when a word follows. `[ ]` is a pause mark, copy it.
  `[!0]　[n][!0]` at the start is a blank row above the text: copy it as it is.
- Signs like ○△◇×□☆ (cursing) become `#$%&*@`.
- **Choices and menus** (`[!0]　はい[@]　いいえ`, `[!0][#70]　戦　　う[@]`): keep the full-width spaces at the start of each row (the
  cursor stands there) and the number of rows; drop the spaces inside a word: `[!0][#70]　Fight[@]　Retreat`.
- Centred narration (rows starting with several `　`): start the English rows with full-width spaces too: (row px - text px) / 2 / 12,
  where a row of 28 letters is 168 px, 44 is 264 px, and a letter is about 5 px.

## Validate
Run `python -X utf8 tools/batches.py check <batch>` from the repo root and fix every reported id until it prints OK. Dry-run a
line: `python -X utf8 tools/batches.py fit "text" --id 392010:03D4`. A glossary hit where the word is not the name (ボール the
ball): keep good English, report it as `UNSURE`, and leave that one failure standing.

## Style
- Faithful: keep the information and order of ideas; adapt idiom, not meaning; add nothing, skip nothing. Adapt
  wordplay so the joke still lands (no translator notes).
- Natural spoken English first. Not every …, ！ and stammer needs a mark: a line opening with "…" usually starts straight.
- Keep the speaker audible (style-reference). A line any speaker could have said is a mistake.
- Use names and terms exactly as in the terms file, and keep a name the Japanese says (the check looks for it). Never abbreviate
  to fit. If a line can't fit without losing meaning, tighten the wording; still too long: keep the best fitting version and report `LONG: id`.
- Honorifics stay, hyphenated: さん -san, 様 -sama, ちゃん -chan, 君/くん -kun, 殿 -dono. Kinship words are English (glossary). Title before
  the name: "Village Chief Lawid". Western name order.
- Scenes the notes call duplicates (392062/392063, 393025/393057, 393015/393054/393016): same Japanese, same English. Grep
  `script/` and `work/tl/*.out.tsv` for the Japanese before translating the second one.
- Source typos are not copied. Developer jokes stay jokes.

## Consistency
Never edit `glossary.md`, `tools/` or `script/`. For a recurring name or term not in the terms file, pick a form, use it
consistently, and report it.

## Report (reply with only this, no summary of the plot)
Files written and entry count; then any lines: `NEW TERM: jp -> en`, `UNSURE: id - note`, `LONG: id - note`.
