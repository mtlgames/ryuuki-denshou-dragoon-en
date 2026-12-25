"""Read the game's files. unpack() fills work/tree from the original disc with dumpsxiso when it is missing."""
import struct
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "work"
TREE = WORK / "tree"
CUE = ROOT / "rom" / "Ryuuki Denshou - Dragoon (Japan).cue"
TABLE = 0x0C  # RYUKI.BIN: u32 count at 4, then (id, sector, size) records from 0x0C; the last record is all zero


def tool(name):
    return str(next(p for p in (ROOT / "tools" / "mkpsxiso").rglob(f"{name}*") if p.is_file() and p.stem == name))


def unpack():
    if not (TREE / "RYUKI.BIN").is_file():
        WORK.mkdir(exist_ok=True)
        subprocess.run([tool("dumpsxiso"), "-x", "tree", "-s", "layout.xml", str(CUE)], cwd=WORK, check=True,
                       stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL)
    return TREE


def records(archive):
    count = struct.unpack_from("<I", archive, 4)[0]
    return [struct.unpack_from("<III", archive, TABLE + 12 * i) for i in range(count - 1)]


def entries(archive=None):
    """[(file id, raw bytes)] of RYUKI.BIN, in archive order."""
    b = archive or (unpack() / "RYUKI.BIN").read_bytes()
    return [(i, b[s * 2048:s * 2048 + n]) for i, s, n in records(b)]


def parts(pack):
    """[(file id, its bytes with padding)] of a 35xxxx file (one scene's files, preloaded: u32 0, u32 files + 1,
    (id, offset) pairs, the files)."""
    count = struct.unpack_from("<I", pack, 4)[0] - 1
    heads = [struct.unpack_from("<II", pack, 8 + 8 * k) for k in range(count)]
    ends = [at for _, at in heads[1:]] + [len(pack)]
    return [(fid, pack[at:end]) for (fid, at), end in zip(heads, ends)]


def repack(pack, changed):
    """The pack with new files."""
    files = parts(pack)
    out = bytearray(pack[:struct.unpack_from("<I", pack, 12)[0]])
    for k, (fid, old) in enumerate(files):
        struct.pack_into("<II", out, 8 + 8 * k, fid, len(out))
        data = changed.get(fid, old)
        out += data.ljust(-(-len(data) // 4) * 4, b"\0") if fid in changed else data
    return bytes(out)


def packs(archive, changed):
    """{pack id: bytes} of the packs that hold a copy of a changed file."""
    out = {}
    for fid, raw in entries(archive):
        if 350000 <= fid < 360000 and (new := repack(raw, changed)) != raw:
            out[fid] = new
    return out


def replace(archive, changed):
    """The archive with the files in changed {file id: bytes}, the table's sectors and sizes updated."""
    changed = changed | packs(archive, changed)
    table = records(archive)
    first = min(s for _, s, _ in table)
    out, body = bytearray(archive[:first * 2048]), []
    sector = first
    assert [s for _, s, _ in table] == sorted(s for _, s, _ in table), "files are not in table order"
    for k, (fid, old, size) in enumerate(table):
        data = changed.get(fid, archive[old * 2048:old * 2048 + size])
        struct.pack_into("<III", out, TABLE + 12 * k, fid, sector, len(data))
        count = -(-len(data) // 2048)
        body.append(data.ljust(count * 2048, b"\0") if fid in changed else archive[old * 2048:(old + count) * 2048])
        sector += count
    return bytes(out) + b"".join(body)
