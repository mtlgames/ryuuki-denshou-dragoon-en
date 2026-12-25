"""Extract the game's text into script/*.json. Keeps English already there; docs/re/text.md has the format.

    python -X utf8 tools/extract.py
"""
import json
import re

import codec
import disc
import lzik
import vm

SCRIPT = disc.ROOT / "script"
GROUPS = (311, 390, 391, 392, 393, 394, 395, 396, 398)  # file id // 1000
DEBUG_FILES = (390000, 390096)  # developer menus
PLATE = re.compile(r"\[!0\]\[#50\][^　\[][^！。…\[]{0,11}(\[|$)")  # a speaker's name line (choices and notices share the colour)
TITLE_OP, TITLE_FIELD = 0xA1, 24  # place and chapter names, copied to a 28-byte slot (u16 id, text, FF)
NAME_FIELD = 20  # bytes of a name in the EXE's tables (the readers at 0x8001C968.. loop 10 times)
NEWLINE_OP = 0x8B  # ends a line of the dialogue box

# EXE record tables: (box, start, end, stride, offset of the name in the record)
EXE_RECORDS = (
    ("party", 0x6AF3D, 0x6B600, 76, 0),
    ("enemy", 0x6BC4C, 0x74200, 76, 1),  # byte 0 is a letter flag
    ("terrain", 0x78D88, 0x79240, 38, 0),
)
# EXE areas where every NUL-terminated string with Japanese in it is text
EXE_AREAS = (
    ("debug", 0x800, 0x91C),  # the engine's assert messages ("invalid TALK command")
    ("debug", 0x1488, 0x1510),
    ("save-title", 0x69E98, 0x69EC0),
    ("class-item", 0x74210, 0x77CF8),
    ("spell", 0x77CF8, 0x78D88),
    ("debug", 0x92750, 0x92810),
)
SJIS_RUN = re.compile(rb"(?:[\x20-\x7e\n]|[\x81-\x9f\xe0-\xea][\x40-\x7e\x80-\xfc])+\x00")
JAPANESE = re.compile(r"[぀-ヿ一-鿿！-～]")


def scripts():
    """{file id: decompressed script} of every script file."""
    return {fid: lzik.decompress(d) if d.startswith(lzik.MAGIC) else d
            for fid, d in disc.entries() if fid // 1000 in GROUPS}


def lines(d):
    """[(text offset, bytes, breaks)]: every string in file order; breaks = line breaks since the previous string, None
    when anything else (a window, a wait, a jump) is in between."""
    code = vm.walk(d)
    targets = {vm.u16(d, r) for i in code.values() if not i.text for r in i.refs}
    targets |= {vm.u16(d, r) for r in vm.entries(d)}
    out, between, prev_end = [], None, None  # between: ops since the last string; None = chain broken
    for at in sorted(code):
        ins = code[at]
        if at != prev_end or at in targets:
            between = None
        prev_end = ins.end
        if ins.text:
            a, b = ins.text
            out.append((a, bytes(d[a:b]), len(between) if between is not None and set(between) <= {NEWLINE_OP} else None))
            between = []
        elif between is not None:
            between.append(ins.op)
    return out


def is_codes(text):
    return not codec.TOKEN.sub("", text)


def script_entries(fid, d):
    """A box of dialogue is one entry: its lines joined by [n]. `at` and `styles` (the code-only string drawn before
    each line, or "") are per line."""
    entries, style, joins, speaker = [], "", False, ""
    titles = {i.text[0] for i in vm.walk(d).values() if i.op == TITLE_OP}
    for off, raw, breaks in lines(d):
        text = codec.decode(raw)
        joins = joins and breaks is not None if style else breaks == 1  # one break before the line's first string
        if is_codes(text):
            style += text
            continue
        if off in titles:
            entries.append({"id": f"{fid}:{off:04X}", "speaker": "", "box": "title", "jp": text, "en": "",
                            "max": TITLE_FIELD, "at": [f"{off:04X}"]})
            continue
        plate = bool(PLATE.match(text))
        if plate:
            speaker = codec.TOKEN.sub("", text)
        if joins and not plate and entries and entries[-1]["box"] == "dialogue":
            e = entries[-1]
            e["jp"] += "[n]" + text
            e["at"].append(f"{off:04X}")
            e["styles"].append(style)
        else:
            box = "debug" if fid in DEBUG_FILES else "plate" if plate else "dialogue"
            entries.append({"id": f"{fid}:{off:04X}", "speaker": "" if plate else speaker, "box": box, "jp": text,
                            "en": "", "at": [f"{off:04X}"], "styles": [style]})
        style = ""
    return entries


def exe_entry(exe, box, off):
    """The NUL-terminated name at off; max = bytes it can use. Name readers take 20 bytes; a debug message only has
    its own 4-byte slot: the zeros after 0x92750 are live variables (gp+0), and filling them hung the boot."""
    end = exe.index(0, off)
    room = {"debug": (end | 3) - off, "save-title": 63, "terrain": 16}.get(box, NAME_FIELD)  # terrain: its box
    return {"id": f"exe:{off:06X}", "speaker": "", "box": box, "jp": codec.decode(exe[off:end]), "en": "",
            "max": room, "at": [f"{off:06X}"]}


def exe_entries(exe):
    out = []
    for box, start, end, stride, at in EXE_RECORDS:
        for off in range(start + at, end, stride):
            if 0x81 <= exe[off] <= 0x9F or 0xE0 <= exe[off] <= 0xEA:
                out.append(exe_entry(exe, box, off))
    for box, start, end in EXE_AREAS:
        for m in SJIS_RUN.finditer(exe, start, end):
            raw = m.group()[:-1]
            skip = len(raw) - len(raw.lstrip(bytes(range(0x20, 0x7F)) + b"\n"))  # record flags before the name
            text = raw[skip:].decode("cp932", "replace")
            if JAPANESE.search(text):
                out.append(exe_entry(exe, box, m.start() + skip))
    return sorted(out, key=lambda e: e["id"])


def extract():
    """{script/ file name: entries}. A later entry with the same speaker and text gets "same": the first's id."""
    files = {f"{fid}.json": script_entries(fid, d) for fid, d in sorted(scripts().items())}
    files["exe.json"] = exe_entries((disc.unpack() / "SLPS_010.35").read_bytes())
    first = {}
    for entries in files.values():
        for e in entries:
            key = (e["box"], e["speaker"], e["jp"])
            if key in first:
                e["same"] = first[key]
            else:
                first[key] = e["id"]
    return {name: entries for name, entries in files.items() if entries}


def main():
    SCRIPT.mkdir(exist_ok=True)
    total = unique = 0
    for name, entries in extract().items():
        path = SCRIPT / name
        if path.is_file():  # never clobber English
            old = {e["id"]: e for e in json.loads(path.read_text(encoding="utf-8"))["entries"]}
            lost = [i for i, e in old.items() if e["en"] and i not in {n["id"] for n in entries}]
            if lost:
                raise SystemExit(f"{name}: translated entries would be dropped: {lost[:5]}")
            for e in entries:
                if e["id"] in old and old[e["id"]]["en"]:
                    if old[e["id"]]["jp"] != e["jp"]:
                        raise SystemExit(f"{name}: Japanese of translated {e['id']} changed")
                    e["en"] = old[e["id"]]["en"]
        path.write_text(json.dumps({"entries": entries}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8",
                        newline="\n")
        total += len(entries)
        unique += sum("same" not in e for e in entries)
    print(f"{total} entries ({unique} distinct) in {SCRIPT}")


if __name__ == "__main__":
    main()
