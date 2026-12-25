; Half-width English text (docs/re/font.md). A 2-byte code with lead A0..DF is two letters drawn in one glyph cell.
; Assembled over the EXE by tools/exe.py: SLPS, FONT_BIN (tools/font.py) and the FIG_* codes come from there.
; The code and the font sit on the glyphs of level-2 kanji that no string of the game uses (exe.lost_kanji checks it).
.psx
.open SLPS, 0x8000F800

FONT_ORG equ 0x80071D74     ; level-2 kanji glyph 2000 (14,960 bytes free up to glyph 2680)
ORIG_LOOKUP equ 0x80025948  ; (sjis) -> 22-byte 1bpp glyph
CURSOR_X equ 0x80131558
LINE_LEFT equ 0x8013155C

; --- hooks -------------------------------------------------------------------------------------------------------
.org 0x800235F4             ; glyph lookup
  jal lookup
.org 0x8001C1D0             ; advance = (12 + spacing) * scale
  j advance
  nop

; Numbers: 6 px digits and pads instead of full-width ones
.org 0x8001DF04
  addiu s1, a1, FIG_ZERO
.org 0x8001DF60
  addiu s1, v1, FIG_ZERO
.org 0x8001DFE4
  addiu s1, v1, FIG_ZERO
.org 0x8001E068
  addiu s1, v1, FIG_ZERO
.org 0x8001E0D8
  addiu s1, a0, FIG_ZERO
.org 0x8001E220
  ori a0, zero, FIG_ZERO & 0xFFFF
.org 0x8001E1AC
  ori a0, zero, FIG_SPACE & 0xFFFF
.org 0x8001E114
  ori a0, zero, FIG_SPACE & 0xFF
  ori v1, zero, (FIG_SPACE >> 8) & 0xFF

; The renderer drops the shadow pixel at x = 4, 8 and 12: draw it in the next halfword
.org 0x80025B60
  move t5, a3
  sll a3, a3, 0xC
.org 0x80025C3C
  lhu v0, (a1)
  nop
  or v0, t5, v0
  sh v0, (a1)
.org 0x80025CCC
  lhu v0, (t0)
  nop
  or v0, t5, v0
  sh v0, (t0)
.org 0x80025D5C
  lhu v0, (t1)
  nop
  or v0, t5, v0
  sh v0, (t1)
.org 0x80025DF4             ; x = 16 is outside the cell
  nop

; Shop, item under the cursor: category word of image 409855 (a3 = characters, once 12 px each), power, effect line.
; Width is now 8 * a3 + 24; the counts below are the ones whose English word or right-hand neighbour needs another
.org 0x80020AD4             ; Gun
  li a3, 1
.org 0x80020B48             ; Jewelry
  li a3, 2
.org 0x80020B64             ; Medicine
  li a3, 3
.org 0x80020B80             ; Medicine
  li a3, 3
.org 0x80020BE4             ; Medicine, Food
  li a3, 3
.org 0x80020C14             ; Knife, Mace, Robe, Jewelry, Clothes, Other
  li a3, 2
.org 0x80020C20
  andi v0, a3, 0xFFFF
  sll a3, v0, 3
  addiu a3, a3, 24
  nop
.org 0x80020D18             ; "Power", then its digits 12 px further right
  li a3, 32
.org 0x80020D68
  li a1, 0x74
.org 0x80020E44
  li a1, 0x80
.org 0x80020EB4             ; "Restores HP"
  li a3, 150
.org 0x80020F10             ; "Cures poison"
  li a3, 150
.org 0x80020F68             ; "Cures poison, paralysis"
  li a3, 150

; --- payload -----------------------------------------------------------------------------------------------------
.org FONT_ORG
font:                       ; 12 bytes a glyph: 11 rows (bit 7 = left pixel), advance
  .incbin FONT_BIN
  .align 4
glyph:                      ; the composed cell, in the format of the game's glyphs
  .fill 22
  .align 4
deficit:                    ; px the letter pairs of this line fell short of the 12 px grid
  .word 0

; a0 = code -> t1, t2 = font entries of its two letters, v1 = 0 when it is not English. Uses v0, t0, t9.
pair:
  srl v0, a0, 8
  addiu v0, v0, -0xA0
  sltiu v1, v0, 0x40
  andi t0, a0, 0xFF
  addiu t0, t0, -0x80
  la t9, font
  sll t1, v0, 3             ; * 12
  sll v0, v0, 2
  addu t1, t1, v0
  addu t1, t1, t9
  sll t2, t0, 3
  sll t0, t0, 2
  addu t2, t2, t0
  jr ra
  addu t2, t2, t9

; a0 = code; v0 = its glyph
lookup:
  move t8, ra
  jal pair
  nop
  bnez v1, @@english
  move ra, t8
  j ORIG_LOOKUP
  nop
@@english:
  lbu t3, 11(t1)            ; the second letter starts here
  la t4, glyph
  li t5, 11
@@row:
  lbu v0, (t1)
  lbu v1, (t2)
  sll v0, v0, 8
  sll v1, v1, 8
  srlv v1, v1, t3
  or v0, v0, v1
  srl v1, v0, 8
  sb v1, (t4)
  sb v0, 1(t4)
  addiu t1, t1, 1
  addiu t2, t2, 1
  addiu t5, t5, -1
  bnez t5, @@row
  addiu t4, t4, 2
  la v0, glyph
  jr ra
  nop

; Replaces the multiply in 0x8001C19C. a0 = code, v0 = scale, v1 = spacing; ends with lo = the advance.
; A full-width space moves to the next column of the 12 px grid, so columns line up as in the Japanese.
advance:
  move t8, ra
  move t3, v0
  move t4, v1
  lui t5, hi(CURSOR_X)
  lhu t6, lo(CURSOR_X)(t5)
  lhu t7, lo(LINE_LEFT)(t5)
  la t5, deficit
  bne t6, t7, @@same_line
  nop
  sw zero, (t5)
@@same_line:
  jal pair
  lw t6, (t5)
  bnez v1, @@english
  move ra, t8
  li v0, 12
  li t0, 0x8140
  bne a0, t0, @@done
  nop
  addu v0, v0, t6
  b @@done
  sw zero, (t5)
@@english:
  lbu v0, 11(t1)
  lbu t0, 11(t2)
  addiu t6, t6, 12
  addu v0, v0, t0
  subu t6, t6, v0
  sw t6, (t5)
@@done:
  addu v1, t4, v0
  mult v1, t3
  j 0x8001C1D8
  nop
payload_end:
.if payload_end > 0x80071D74 + 14960
  .error "text.asm: payload runs into kanji the game uses"
.endif
.close
