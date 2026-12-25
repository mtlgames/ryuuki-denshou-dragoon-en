# Graphics text survey

Method (phase 1): every TIM in every decompressed `RYUKI.BIN` file (2,888 unique, `tools/tim.py`), reviewed as
contact sheets; opening movie frames from a cold boot. Ids are `<file id>`, all in `RYUKI.BIN`.
Read from downscaled sheets: check exact kana at full size before redrawing.

## To redraw
| Ids | What | Japanese |
|---|---|---|
| 400000, 400001 | battle UI atlas (red and grey sets) | 合計, 移動, 攻撃, 技, 道具, 終了 / 移 攻 技 道 待 |
| 407500-407543 | pre-drawn shop price lists | item names (銅の剣, ポーション, ...) |
| 408000-408006 | narration cards, handwritten style | opening story text (セディは森の入り口で…) |
| 409852 | time-passed captions | ･･･2分経過･･･, ･･･5分経過･･･ |
| 409853 | win/lose conditions | 【勝利条件】【敗北条件】敵を全滅させる, ... |
| 409854 | victory banner | 戦いに勝利しました！！ |
| 409855 | item categories, shop and status labels | 剣 爪 服 ナイフ ... 武器屋 防具屋 道具屋 銃器屋 強さ, effect lines |
| 409971-409977 | staff roll | headings and names |
| 409995 | brush-font caption | 隊長、前方に目標確認しました！！よし、各機散開しろ！ |

## Logo (D5: the logo already carries "DRAGOON"; kept unless an official English logo turns up)
409901, 409902, 409991, 409999 (竜機伝承 DRAGOON), and the same lettering burned into the opening movie.

## Already English
409900 title menu (GAME START / CONTINUE / CONFIG), 400002 GAME OVER, 400004 You Lose, battle stat labels,
409851/409990/409997 KSS logo, 430-439 battle effect frames (no lettering; 438501-438511 overlay labels are
pseudo-text).

## Not yet checked
- Movies other than the opening (`RYUKI.STR`): burned-in text and spoken lines. Check by warping (phase 2).
- Art that is not TIM, and screens built from raw tiles: the marker-build tour (phase 5) covers them.
- 406020 has tiny rotated lettering on a planet (looks Latin); 410700-410808 strip icons are too small to read.
