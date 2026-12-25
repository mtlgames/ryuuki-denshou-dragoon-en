# Disc, archive, compression, free space

Read with `tools/disc.py`; re-checked by `python -X utf8 tools/recon_check.py`.

## Files (verified: dumpsxiso)
`SLPS_010.35` (EXE, load 0x80010000, size 0x92800, file offset = addr - 0x8000F800), `RYUKI.BIN` (all other data),
`RYUKI.STR` (movies, Mode 2 XA), audio track 2.

## RYUKI.BIN (verified: 7,325 files, sectors contiguous)
u32 at 4 = record count 7,326. Records at 0x0C, 12 bytes: `id u32, sector u32 (x2048), size u32`. Last is all zero.
Groups by `id // 1000`: 300/301 small strips, 311/390-398 event scripts (text), 320s-380s battle/map data,
400-413 2D art, 430-439 320x240 effect frames, 45x-46x VAB sound, 47x VAG voice, 1xx maps/models.

## Compression (verified: all 4,101 blocks decode, each using exactly its bytes and giving the header's size)
Magic `9D 89 69 6B 65 00`, u16 body length (file size - 13), u16 unknown (the decoder ignores it), u8 size
bits 16+ (<<2), u16 size bits 0-15, then an LZ stream with 16-bit LSB-first flag words. Game decoder: 0x8002996C
(caller 0x800223A4 checks the magic). `tools/lzik.py` decodes and recompresses (round trip tested; output is
about the original's size, not byte-identical). Keep untouched blocks as their original bytes.

## Free space
- `RYUKI.BIN`: files can grow; repack the archive and rewrite the table (verified format; rebuild not yet tried).
- Disc: mkpsxiso can grow files. Files may move: with 100 dummy sectors before `RYUKI.BIN` the opening movie and
  a warp to `m1001_0` both worked (phase 3; CD audio and other movies not checked on a shifted disc).
- EXE: zero runs at 0x80088E08 (6,720 B), 0x800A0314 (4,200 B), 0x80079894 (3,600 B) are **candidates only**
  (they may be live buffers or font tables' neighbours). Trap-fill and tour before use.
