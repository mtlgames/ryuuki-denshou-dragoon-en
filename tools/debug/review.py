"""Run the review agent (docs/decisions.md D8) over translation batches or story chapters, several at a time.

    python -X utf8 tools/debug/review.py b050 b051 ...     work/review/<batch>.txt (pairs) -> work/review/<batch>.md
    python -X utf8 tools/debug/review.py --story [c01 ..]  work/qa/story/chapters/<chapter>.txt -> work/qa/story/<chapter>.md
    options: --jobs 5, --again (also those that have a report)

The agent reads no files: brief, glossary, voices, synopsis and the reader notes of the batch's files go into the prompt.
A report without its last section ("Assessment") is a failed run and is deleted, so the next call does it again.
"""
import argparse
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from skill import SKILL  # noqa: E402

AGENT = "antigravity:gemini-4-neon-high"


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


def notes(files):
    """The lines of the reader notes that name one of the script files."""
    out = []
    for path in sorted((ROOT / "docs/story").glob("p*.md")):
        out += [line for line in path.read_text(encoding="utf-8").splitlines() if any(f in line for f in files)]
    return "\n".join(line[:900] for line in out)


def prompt(source, brief):
    pairs = source.read_text(encoding="utf-8")
    files = sorted(set(re.findall(r"^(?:>>|  ) ?(\d{6}):", pairs, re.M)) | set(re.findall(r"^## (\d{6})", pairs, re.M)))
    synopsis = read("docs/synopsis.md") if "story" in brief else read("docs/synopsis.md").split("\n## ")[0]
    parts = [("Brief", read(brief)), ("Voices: docs/style-reference.md", read("docs/style-reference.md")),
             ("glossary.md", read("glossary.md")), ("docs/synopsis.md", synopsis),
             ("docs/decisions.md: settled, not findings", read("docs/decisions.md")),
             ("Reader notes that name these files (docs/story)", notes(files)), ("The lines to review", pairs)]
    head = ("Everything you need is in this message: open no files and run no commands. Read all of it, then answer with "
            "the report only, in the brief's format.\n\n")
    return head + "\n\n".join(f"===== {title} =====\n{body}" for title, body in parts)


def review(source, out, brief):
    run = subprocess.run([sys.executable, "-X", "utf8", str(Path(SKILL) / "scripts/review_agent.py"), AGENT, "--out", str(out)],
                         input=prompt(source, brief), encoding="utf-8", capture_output=True, cwd=ROOT)
    text = out.read_text(encoding="utf-8") if out.is_file() else ""
    if run.returncode or "Assessment" not in text:
        if text:
            out.rename(out.with_suffix(".failed.md"))
        return f"{source.stem}: FAILED {run.returncode} {(run.stderr or run.stdout)[-300:]}"
    return f"{source.stem}: " + text.split("Assessment")[-1].strip(" #*\n:").splitlines()[0][:160]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("names", nargs="*")
    p.add_argument("--story", action="store_true")
    p.add_argument("--jobs", type=int, default=5)
    p.add_argument("--again", action="store_true")
    a = p.parse_args()
    if a.story:
        folder, out, brief = ROOT / "work/qa/story/chapters", ROOT / "work/qa/story", "docs/story-reviewer-brief.md"
    else:
        folder, out, brief = ROOT / "work/review", ROOT / "work/review", "docs/reviewer-brief.md"
    names = a.names or sorted(f.stem for f in folder.glob("*.txt"))
    jobs = [(folder / f"{n}.txt", out / f"{n}.md", brief) for n in names]
    jobs = [j for j in jobs if a.again or not j[1].is_file()]
    failed = 0
    with ThreadPoolExecutor(a.jobs) as pool:
        for line in pool.map(lambda j: review(*j), jobs):
            print(line, flush=True)
            failed += ": FAILED" in line
    print(f"{len(jobs)} reviewed, {failed} failed")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
