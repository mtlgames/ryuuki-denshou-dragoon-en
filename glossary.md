# Glossary - Ryuuki Denshou: Dragoon

Binding for every translator and reviewer. Agents propose additions in reports; only the controller edits this file.
Names of minor speakers, items, spells, classes and enemies are not listed here: `batches.py` takes them from their
translated entries in `script/` (`minor_names`), puts the ones a batch needs in its terms file and checks them.

## Rulings (options and reasons in docs/decisions.md)
- Honorifics: kept, hyphenated (Layne-san, May-chan, Merine-sama, Lawid-dono). Not kept: kinship words (rule below).
- Name order: Western (given name first).
- Romanisation source: official English names, else an earlier fan patch, else Hepburn without macrons. The OVA's
  English release (ADV Films) names Sedon, May, Millie, Layne, Bubb, Lilith, Raymond, Bashua, Gabriel; Fairoud too.
- Credits: English.
- Register: a young-adult fantasy adventure in plain, lively modern English; contractions; no slang that dates it.
- Abbreviations: full names and terms everywhere, prefer engine changes over shortening.

## Style rules
- Punctuation map: 「」 -> "...", 『』 -> '...', ・・・ and …… -> ... (three dots, `......` only for a line that is nothing else),
  ！？ -> !?, （） (thought or whisper) -> (...), ＜＞ -> <...>. ！！ -> ! or !! (at most two marks, three for a scream).
- Opening "…" of a Japanese line is a beat, not a pause word: keep `...` only where the English line hesitates too.
- Kinship words used as address: お兄ちゃん -> Big Brother (young Millie to Sedon; Bubb-age children too), 兄さん -> Brother
  (Millie grown), お姉ちゃん / お姉さん -> Big Sis / miss (stranger), 父さん -> Father, お父ちゃん -> Daddy (young Millie), 母さん -> Mother,
  お母ちゃん -> Mommy, おじさん -> mister (Din hates it: "old man"), 婆ちゃん -> Granny, じっちゃん -> Gramps, おじいさん -> old man / Grandpa.
  "Sedon-niichan" forms are not used: セディ兄ちゃん -> Big Brother Sedon.
- Titles come before the name: 村長 -> Village Chief, 町長 -> Mayor, 船長 -> Captain, 博士 -> Dr., 先生 -> Teacher, 神父 -> Father, 王子 -> Prince,
  姫 -> Princess, 殿下 -> Your Highness, 陛下 -> Your Majesty, 大臣 -> Minister, 首相 -> Prime Minister.
- Numbers in digits for amounts, words in speech for small counts. Money: 100 gel (no plural s).

## Characters
| JP | EN | max | notes | Avoid |
|---|---|---|---|---|
| セディ | Sedon | | hero, M, 15 then 18 | Sedi, Sedy, Cedi |
| キャリバー | Caliber | | Sedon's family name | Caliver |
| ミュウ | May | | amnesiac girl, F | Myuu, Mew, Myu |
| ミリィ | Millie | | Sedon's little sister, F | Milly, Miry, Milli |
| レイン | Layne | | prince, M, 21 | Rain, Rein, Lane |
| デューク | Duke | | Layne Duke Fairoud, "Layne D. Fairoud" | |
| リリス | Lilith | | sorceress, F | Lilis |
| バブレート | Bubbrett | | wild boy, M | Babrate, Bubbret |
| バブ | Bubb | | his nickname | Bab, Bub |
| シルバ | Silva | | archer, F with a mannish voice: she/her | Shiruba, Silver |
| キュイ | Kyui | | dragon boy, M | Cui, Kui |
| プティル | Petil | | May's kitten-like pet | Putil |
| マール | Marl | | little porter girl, F, lisps | Maaru |
| ジェノア | Genoa | | inventor boy with glasses, M | Jenoa |
| ディン | Din | | gunman, M, 26 | |
| バイアランス | Bialance | | Din's family name | |
| ディーン | Dean | | Fairoud guard, Layne's friend, M; not Din | |
| ゲイト | Gate | | first Prime Minister of Fairoud, M | Gates |
| グランパス | Grampus | | Gate's family name | |
| メル | Mel | | healer, F | |
| スターダスト | Stardust | | Mel Stardust; the Stardust Church | |
| バシュア | Bashua | | assassin in black, M | |
| ランドール | Randall | | Prime Minister of Fairoud, villain, M | Randor |
| ガプルアード | Gapluard | | Randall's family name | |
| マーシュ | Marsh | | imperial chief strategist, M | |
| ギアハザード | Gearhazard | | Marsh's family name | |
| ジェダイ | Jedai | | the Emperor, M | Jedi |
| アルファ | Alpha | | Marsh's girl, F | |
| ＡＬＰＨＡタイプ | ALPHA type | | | |
| ドゥフト | Duft | | Archmage, F | |
| ジークハルト | Sieghart | | knight of the Mighty Sword, M; ジーク -> Sieg | Siegharth |
| ガモン | Gamon | | butler, beast tamer, M | |
| ガブリエル | Gabriel | | Dr. Gabriel, M | Gabrielle |
| マリア | Maria | | his daughter, F | |
| レイモンド | Raymond | | Sedon's father | |
| テセラ | Tessera | | Sedon's mother | |
| エリーネ | Eline | | Queen of Fairoud, Layne's mother | |
| ガウェイン | Gawain | | late king of Fairoud | |
| クエール | Quayle | | old minister of Fairoud, M | |
| ビネア | Vinea | | Queen of Rafale | Binea |
| メリィーヌ | Merine | | Princess of Rafale, F | Meryne |
| バブリード / バブリート | Bublied | | Rafale's old minister, one man | |
| アークランド | Arkland | | merchant lord of Booid, M; アーク -> Ark | |
| ミレム | Mirem | | widow, F | |
| ミレン | Miren | | neighbour in Norston (392010), F; not Mirem | |
| カッシュ | Cash | | her late husband | |
| フィルソレイナ | Filsoreina | | goddess of the stars; also a title handed down | Philsoreina |
| ベレト | Beretto | | arms maker of Hailad, M; ベレト＝チェザーレ -> Beretto Cesare | |
| ベンディ | Bendy | | Dr. Bendy; ベン博士 -> Dr. Ben | |
| ジェイン | Jayne | | townsman of Noverl, M, rough speech | Jane |
| ジェーン | Jane | | little girl in Star Town, speaks of herself by name | Jayne |

## Places and groups
| JP | EN | max | notes | Avoid |
|---|---|---|---|---|
| プリアティーズ | Priaties | | the world | |
| レムリア | Lemuria | | northern continent | |
| エストリア | Estoria | | eastern continent | Estria |
| アザンドラ | Azandra | | southern continent | |
| フェアルード | Fairoud | | Layne's kingdom | Fairlude |
| ラファール | Rafale | | kingdom and royal capital | Rafarl |
| ガルバード | Galbard | | the Empire; ガルバード帝国 -> Galbard Empire | Garbard, Garubado |
| ノーストン | Norston | | Sedon's village | |
| ブーイッド | Booid | | port town | Buid, Vooit |
| ベスティーン | Bestine | | hidden village | |
| ノベール | Nober | | port town | Novel, Novele |
| ハイラッド | Hailad | | industrial city | Hairad, Hilad |
| ブルック | Brook | | town | |
| ウェルディーン / ウエルディーン | Weldeen | | city of magic, Lilith's home | |
| マナ | Mana | | village | |
| アインホルン | Einhorn | | lake, forest, mountains | |
| ガーナ | Garna | | the great suspension bridge | Ghana |
| ガーナの大釣り橋 | Great Bridge of Garna | | | |
| プルト | Pluto | | desert; プルト砂漠 -> Pluto Desert | |
| バレンシア | Valencia | | mountains | |
| ガルキメア | Galkimea | | mountains | |
| 静寂の森 | Forest of Silence | | | |
| 天地の塔 | Tower of Heaven and Earth / Heaven-Earth Tower | | short form only in the place title | |
| 三日月島 | Crescent Isle | | | |
| 星降る町 | Town of Falling Stars | | | |
| ソルフォルス / ソルフォス | Solfors | | the resistance; Estorian for "sun" | Solforce |
| 解放軍 | Liberation Army / Liberation / Liberator | | the Solfors' soldiers; 解放組織 -> liberation movement | |
| 帝国 | Empire / Imperial / Emperor | | | |
| 帝王 / 皇帝 | Emperor / Imperial | | 帝王閣下 -> Your Majesty / the Emperor | |
| 帝国兵 | Imperial | | Imperial soldier(s) | |
| ハイラッドテクニクス | Hailad Technics | | arms company | |
| スターダスト教会 | Stardust Church | | | |
| サンライズ号 | Sunrise | | Captain Powell's ship | |
| ワイルドグース号 | Wild Goose | | | |

## Items / skills / terms
| JP | EN | max | notes | Avoid |
|---|---|---|---|---|
| ドラグーン | Dragoon | | weapon, castle, title word | Dragon |
| 竜騎兵 | dragoon | | the soldiers | |
| 黄昏し週末 | Twilight Weekend | | the war 10-12 years ago; it fell on a weekend, and 週末 puns on 終末, the end | |
| 永遠の週末 | Eternal Weekend | | Marsh's operation; pairs with the Twilight Weekend | |
| ジェル | gel | | money, no plural s | jel, gels |
| 希望のきのみ | Seed of Hope | | it is planted and grows | Nut of Hope |
| 思い出のペンダント | Pendant of Memories | | | |
| 千年樹 | Thousand-Year Tree | | | |
| 魔法石 | magic stone | | fuel of the flying machine | |
| 飛行機械 | flying machine | | Genoa's | |
| 飛行艇 / 飛空艇 / 飛空船 / 飛行挺 | airship | | | |
| 飛空機械 | airship | | the enemy's, 393058 | |
| 空飛ぶ箱船 | flying ark | | | |
| 飛空技術 | flight technology | | | |
| 城塞 | fortress / castle | | | |
| 城下町 | castle town | | | |
| 攻撃艇 / 飛空攻撃艇 / 攻撃挺 | gunship | | | |
| 飛空巡洋艦 | cruiser | | imperial cruiser | |
| 空飛ぶ船 | flying ship | | what people who know no airships say | |
| 星の民 | Star Folk | | | |
| 地の民 | people of the earth / People of the Earth | | | |
| 蒼き飛竜 | Azure Dragon | | Kyui's true form | |
| 蒼い目の竜 | Blue-Eyed Dragon | | villagers add 様: the great Blue-Eyed Dragon | |
| 蒼い目の竜様 | great Blue-Eyed Dragon | | | |
| 魔獣 | demon beast / beast | | short form when it repeats | |
| 魔物 | monster | | | |
| 獣操師 | beast tamer | | | |
| 白魔法 | white magic | | | |
| 魔導師 | mage / sorcerer / sorceress | | | |
| 大魔導 | Archmage | | | |
| 白ドングリ | white acorn | | | |
| 出国許可証 | exit permit | | | |
| 潮風健康法 | Sea Breeze Cure | | quack health fad | |
| 建国祭 | Founding Festival | | | |
| 雪オオカミ | snow wolf / snow wolves | | | |
| 参謀 | strategist | | Marsh | |
| 近衛兵 | Royal Guard | | | |
| オーク | orc | | | |
| 微笑然 | Pretty Bou | | sake; pun on 美少年 "pretty boy" | |

## Decisions from earlier batches
