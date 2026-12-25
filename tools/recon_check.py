"""Phase-1 proof: re-derives the facts in docs/re/ from the disc. Exit 1 if any no longer holds."""
import struct
import sys

import disc
import lzik

SCRIPT_GROUPS = (311, 390, 391, 392, 393, 394, 395, 396, 398)  # file id // 1000


def segments(d):
    """(offset of 0x95, end, text) of every inline script string `95 <u16 end> <cp932>`."""
    for i in range(len(d) - 3):
        if d[i] != 0x95:
            continue
        end = d[i + 1] | d[i + 2] << 8
        s = d[i + 3:end]
        if i + 3 <= end <= len(d) and len(s) < 300 and all(c >= 0x20 for c in s):
            try:
                yield i, end, s.decode("cp932")
            except UnicodeDecodeError:
                pass


def is_jp(text):
    return any("\u3040" <= c <= "\u30ff" or "\u4e00" <= c <= "\u9fff" for c in text)


def main():
    items = disc.entries()
    assert len(items) == 7325, len(items)
    blocks = strings = 0
    for fid, d in items:
        if d.startswith(lzik.MAGIC):
            size = len(d)
            d, end = lzik.decompress(d, True)  # also checks the header's output size
            assert end == size, (fid, end, size)
            blocks += 1
        if fid // 1000 in SCRIPT_GROUPS:
            strings += sum(is_jp(s) for _, _, s in segments(d))
    assert blocks == 4101, blocks
    assert strings > 29000, strings
    exe = (disc.TREE / "SLPS_010.35").read_bytes()
    at = lambda a: a - 0x80010000 + 0x800  # noqa: E731
    # font: 524 symbols, 2965 level-1 and 3390 level-2 kanji, 22 bytes each, back to back
    assert at(0x800545BC) + 22 * 524 <= at(0x800572C4) < at(0x80067194)
    assert at(0x800572C4) + 22 * 2965 <= at(0x80067194) and at(0x80067194) + 22 * 3390 <= at(0x800794E8)
    assert struct.unpack_from("<HH", exe, at(0x800794E8)) == (0x8140, 0)
    assert exe[0x6AF3D:].startswith("セディ".encode("cp932"))
    print(f"recon ok: {len(items)} files, {blocks} compressed blocks, {strings} Japanese script strings")


if __name__ == "__main__":
    sys.exit(main())
