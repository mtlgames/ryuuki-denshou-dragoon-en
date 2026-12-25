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


def entries():
    """[(file id, raw bytes)] of RYUKI.BIN, in archive order."""
    b = (unpack() / "RYUKI.BIN").read_bytes()
    return [(i, b[s * 2048:s * 2048 + n]) for i, s, n in records(b)]
