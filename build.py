"""build.py: checks the dump, puts the English in, writes build/dragoon_en.cue + .bin tracks.

    python -X utf8 build.py            the translation in script/ (untranslated lines stay Japanese)
    python -X utf8 build.py --marker   build/marker.cue: every text shows its id and fills its box (tools/marker.py)
"""
import argparse
import json
import re
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "tools"))
import boxtext  # noqa: E402
import check_rom  # noqa: E402
import codec  # noqa: E402
import disc  # noqa: E402
import exe  # noqa: E402
import extract  # noqa: E402
import gfx  # noqa: E402
import insert  # noqa: E402
import lzik  # noqa: E402

NAME = "Ryuuki Denshou - Dragoon (Japan)"


def repack(out, layout=disc.WORK / "layout.xml", name="dragoon_en"):
    """Pack the tree in layout into out/, split back into the dump's two tracks."""
    disc.unpack()
    out.mkdir(parents=True, exist_ok=True)
    image, image_cue = out / f"{name}.image.bin", out / f"{name}.image.cue"
    subprocess.run([disc.tool("mkpsxiso"), "-q", "-y", "-o", str(image), "-c", str(image_cue), str(layout)],
                   check=True, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL)  # harness stdin is invalid
    # mkpsxiso writes one .bin; the audio track starts at its INDEX 00
    m, s, f = map(int, re.search(r"INDEX 00 (\d+):(\d+):(\d+)", image_cue.read_text()).groups())
    split = (m * 60 * 75 + s * 75 + f) * 2352
    cue = disc.CUE.read_text(encoding="utf-8")
    with open(image, "rb") as src:
        for n, size in ((1, split), (2, -1)):
            old, new = f"{NAME} (Track {n}).bin", f"{name} (Track {n}).bin"
            assert old in cue, f"{old} not named in the cue"
            (out / new).write_bytes(src.read(size))
            cue = cue.replace(old, new)
    (out / f"{name}.cue").write_text(cue, encoding="utf-8")
    image.unlink()
    image_cue.unlink()


def committed():
    """{file stem: entries} of script/."""
    return {p.stem: json.loads(p.read_text(encoding="utf-8"))["entries"] for p in sorted(extract.SCRIPT.glob("*.json"))}


# Narration boxes whose Japanese first row fills the window (px). The newline after a row flags its last queued letter
# and is lost when that is already drawn, so the game's own wrap has to move the second row down.
FILL = {"394011:2EE7": 240, "395014:6C47": 228, "395014:82EB": 228, "396013:01C7": 144}


def fill(i, english):
    """The English with its first row padded to the window's edge, for the ids in FILL."""
    if i not in FILL:
        return english
    row, rest = english.split("[n]", 1)
    while boxtext.fits(row + " ", FILL[i]):
        row += " "
    return f"{row}[n]{rest}"


def translated(entries_by_file):
    """{file stem: [(entry, English)]}; an entry with `same` takes the English of the one it repeats."""
    english = {e["id"]: e["en"] for es in entries_by_file.values() for e in es}
    return {name: [(e, en) for e in es if (en := e["en"] or english.get(e.get("same"), ""))]
            for name, es in entries_by_file.items()}


def packed_script(job):
    fid, raw, texts = job
    try:
        return fid, lzik.compress(insert.rebuild(gfx.patch(fid, lzik.decompress(raw)), texts))
    except (ValueError, AssertionError) as e:
        raise ValueError(f"script {fid}: {e}") from None


def write_exe(path, texts):
    exe.patch(path)
    data = bytearray(path.read_bytes())
    for e, english in texts:
        at, raw = int(e["at"][0], 16), exe.field(e, english)
        if len(raw) > e["max"]:
            raise ValueError(f"{e['id']}: {len(raw)} bytes, the field takes {e['max']}: {english}")
        size = max(len(raw), len(codec.encode(e["jp"])))
        data[at:at + size] = raw.ljust(size, b"\0")
    path.write_bytes(data)


def write_tree(texts, tree):
    """Write the changed files to tree."""
    disc.unpack()
    tree.mkdir(parents=True, exist_ok=True)
    slps = tree / "SLPS_010.35"
    slps.write_bytes((disc.TREE / slps.name).read_bytes())
    write_exe(slps, texts.get("exe", []))
    archive = (disc.TREE / "RYUKI.BIN").read_bytes()
    raw = dict(disc.entries(archive))
    jobs = [(int(name), raw[int(name)], [(e, fill(e["id"], en)) for e, en in t])
            for name, t in texts.items() if name != "exe" and t]
    with ProcessPoolExecutor(6) as pool:
        changed = dict(pool.map(packed_script, jobs, chunksize=4))
        changed |= zip(pictures := gfx.pictures(), pool.map(gfx.Picture.raw, pictures.values()))
    (tree / "RYUKI.BIN").write_bytes(disc.replace(archive, changed))


def english_layout(texts, tree):
    """write_tree, plus a layout.xml that packs those files instead of the originals."""
    write_tree(texts, tree)
    layout = (disc.WORK / "layout.xml").read_text(encoding="utf-8")
    for name in ("SLPS_010.35", "RYUKI.BIN"):
        assert f'<file name="{name}"' in layout
        layout = layout.replace(f'<file name="{name}"', f'<file name="{name}" source="{tree.name}/{name}"')
    out = disc.WORK / f"layout_{tree.name}.xml"  # beside layout.xml: its paths are relative
    out.write_text(layout, encoding="utf-8")
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--marker", action="store_true")
    a = p.parse_args()
    check_rom.check()
    entries = committed()
    if a.marker:
        import marker
        texts, name = marker.texts(entries), "marker"
    else:
        texts, name = translated(entries), "dragoon_en"
    lost = exe.lost_kanji("".join(e["jp"] for es in entries.values() for e in es)
                          + "".join(t for es in texts.values() for _, t in es))
    assert not lost, f"kanji overwritten by the English font: {lost}"
    repack(ROOT / "build", english_layout(texts, disc.WORK / f"tree_{name}"), name)
    if a.marker:  # boxreport.py maps a tour's offsets back with the texts of this very disc
        (ROOT / "build" / "marker.json").write_text(json.dumps(
            {n: [(e["id"], t) for e, t in rows] for n, rows in texts.items()}, ensure_ascii=False), encoding="utf-8")
    print(f"built build/{name}.cue: {sum(map(len, texts.values()))} texts in English")


if __name__ == "__main__":
    main()
