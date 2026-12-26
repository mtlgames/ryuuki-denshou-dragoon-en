# Graphics text survey

Method (phase 1): every TIM in every decompressed `RYUKI.BIN` file (2,888 unique, `tools/tim.py`), reviewed as
contact sheets; opening movie frames from a cold boot. Ids are `<file id>`, all in `RYUKI.BIN`.

## Redrawn (phase 6)
`tools/gfx.py` draws them at build time from `gfx/text.tsv` (one row a word: image, rectangle, font, colours, text);
`python -X utf8 tools/gfx.py` writes PNGs to `work/gfx/en`, `tools/debug/gfxdump.py` those of the original.

| Ids | What | Seen in game |
|---|---|---|
| 400000, 400001 | battle UI atlas (red and grey sets) | yes (shop, battle of `m1002_0`) |
| 407500-407543 | shop price lists; `gfx.shops()` takes the items of each from the scripts, names from `script/` | yes (`s94_0`) |
| 408000-408006 | narration cards, handwritten style | no script loads them: unused |
| 409852 | time-passed captions (392015) | yes (`m2015_10`) |
| 409853 | win/lose conditions | yes (battle of `m1002_0`) |
| 409854 | victory banner | yes (`e1000_0` with `CALL='@E0'`) |
| 409855 | item categories, shop signs, "Power", effect lines | yes (`s94_0`) |
| 409971-409977 | staff roll (names: Hepburn, some readings are guesses) | yes (`s1051_2`) |
| 409995 | radio call in brush lettering (392040) | yes (`s2040_0`) |

- **Packs:** files 35xxxx hold copies of the files one scene preloads, and the game reads the copy. `disc.replace`
  changes them too (400000 sits in 350000, 409995 in 352040). No script is in a pack.
- `gfx/sprites.tsv`: operands of the scripts' sprite op (`A7 obj x y w h slot u v ..`, x/y/w/h/u/v in half pixels) that
  had to change with a picture. `tools/debug/sprites.py` lists what each script draws.
- The shop's line about the item under the cursor is native code (`0x80020A04`): `asm/text.asm` sets its widths.

## Logo (D5: the logo already carries "DRAGOON"; kept unless an official English logo turns up)
409901, 409902, 409991, 409999 (竜機伝承 DRAGOON), and the same lettering burned into the opening movie.

## Already English
409900 title menu (GAME START / CONTINUE / CONFIG), 400002 GAME OVER, 400004 You Lose, battle stat labels,
409851/409990/409997 KSS logo, 430-439 battle effect frames (no lettering; 438501-438511 overlay labels are
pseudo-text). 407550, 407560, 407561 are shop backgrounds without text.

## Not yet checked
- The opening's audio by ear (assumed a theme song, no spoken lines). `RYUKI.STR` holds that one movie only (1800
  frames, one audio channel; contact sheet checked: no text but the logo), so there are no other movies.
- 406020 has tiny rotated lettering on a planet (looks Latin); 410700-410808 strip icons are too small to read.
