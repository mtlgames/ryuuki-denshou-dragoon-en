# Decisions

The user's rulings on scope, style and trade-offs, newest last. Read before asking the user anything; if a later
decision replaces one, mark the old one "replaced by D<n>" instead of deleting it. Binding term spellings live in
`glossary.md`; this file holds the why.

D1-D9 are the owner's standing answers for unattended runs (harness prompt), not answers given for this game alone.

| # | Date | Question | Options offered | Decision and reason |
|---|---|---|---|---|
| D1 | 2026-12-26 | Honorifics and name order | keep (-san), drop; JP or Western order | Keep honorifics; Western order (given name first). |
| D2 | 2026-12-26 | Romanization source for names | official art, earlier patch, Hepburn | Official English names where they exist, else an earlier fan patch, else Hepburn without macrons. |
| D3 | 2026-12-26 | Credits | stay Japanese, translate | English. |
| D4 | 2026-12-26 | Abbreviations | engine work first (default), abbreviate | Not asked; the skill's default applies: engine work first. |
| D5 | 2026-12-26 | Graphics text left in Japanese | none (default), list | Translate all of it. The Japanese logo stays only if it has no official English version. |
| D6 | 2026-12-26 | Specs and plans | need approval, pre-approved | Pre-approved: keep going through every checkpoint. |
| D7 | 2026-12-26 | Existing saves or states | provide, none | None; build the debug tool. |
| D8 | 2026-12-26 | Review agent | agent:model:effort | `antigravity:gemini-4-neon-high`, run with the skill's `review_agent.py`. |
| D9 | 2026-12-26 | Publishing | agent, owner | Owner only: no `gh release create`, no visibility change. The run ends at a verified release zip. |
| D10 | 2026-12-26 | Names the OVA's English release has | game romanisation, OVA release | OVA (ADV Films): Sedon, May, Millie, Layne, Bubb, Lilith, Raymond, Bashua, Gabriel. Follows D2. |
| D11 | 2026-12-26 | 黄昏し週末 / 永遠の週末 | keep the "weekend", use "end of days" | Twilight Weekend / Eternal Weekend: 392067 explains that the war fell on a weekend, and the pun on 終末 is lost either way. |
| D12 | 2026-12-26 | Kinship words as address (お兄ちゃん) | keep Japanese, English | English (Big Brother, Granny); name honorifics stay (D1). |
| D13 | 2026-12-26 | Line breaks | translators, tool | The tool wraps (`batches.py arrange`); four rows a box is the limit, because a full box scrolls without waiting. |
| D14 | 2026-12-26 | Bathing-scene jokes about the teenage cast (393015 lake scenes) | literal, toned down | Toned down: the jokes and plot stay, remarks on the characters' bodies are mild. They are minors. |
| D15 | 2026-12-26 | Marl's lisp | plain English, lisp | Lisp: "Shedon-shan", "Shilva-shan", "cashtle"; `batches.py` accepts those forms. |
| D16 | 2026-12-26 | Review findings not applied | apply, reject | Rejected: anything sexual in 393015 (D14); -san dropped where the Japanese keeps it (392018:04B1, 393010:15F5: Sedon and May slip back to -san in the source); "suspension bridge" at Fairoud (it is the castle's drawbridge); desert 盗賊 stay "bandits" in talk, "Thief" on plates; 393034:1C13 keeps "flying ship" (glossary); 394012:369E keeps "Great Bridge of Garna", the name in all 18 other places and on the place title (393017:0F86 says it is a suspension bridge); 391043:101C and 311043:09D5 keep "Duft-sama" (D1: she says ドゥフト様 of herself); 392035:6445/674D keep Silva-san, then Silva-kun, as Sadin says them; 393015:A57D is "embarrassed", not a remark on her body (D14). |
| D17 | 2026-12-26 | Din's top class マシーナリィー (exe:074882), flagged again as a miswritten "mercenary" | Machinist, Master Mercenary | Keep "Machinist": the katakana reads "machinery" (mercenary is マーセナリー), the suggestion is a guess and near-doubles tier 1's "Mercenary". |
| D18 | 2026-12-27 | Review agent from phase 9 on | antigravity (D8), codex | codex: the harness setting wins over D8. |
| D19 | 2026-12-27 | Publish v1.0 | owner's request | Owner asked the agent to publish v1.0, then clean up. D9 still holds for later versions: publish only when the owner asks. |
