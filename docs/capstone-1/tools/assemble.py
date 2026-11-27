"""Concatenate the package documents into one Markdown file for pandoc."""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ORDER = [
    "00-process/PROCESS.md",
    "00-process/TASKS.md",
    "01-requirements/SRS.md",
    "01-requirements/USE-CASES.md",
    "01-requirements/DATA-DICTIONARY.md",
    "01-requirements/TRACEABILITY.md",
    "02-design/DESIGN.md",
]


SEP = re.compile(r"^\|(\s*:?-+:?\s*\|)+\s*$")


def cells(line: str) -> list:
    return [c.strip() for c in line.strip().strip("|").split("|")]


def size_tables(text: str) -> str:
    """Give each pipe table column a width proportional to its content.

    pandoc sizes wide pipe tables by the dashes in the separator row.
    """
    lines = text.split("\n")
    out = []
    i = 0
    while i < len(lines):
        if i + 1 < len(lines) and lines[i].startswith("|") and SEP.match(lines[i + 1]):
            j = i + 2
            while j < len(lines) and lines[j].startswith("|"):
                j += 1
            rows = [cells(lines[i])] + [cells(l) for l in lines[i + 2:j]]
            n = len(rows[0])
            width = []
            for c in range(n):
                lens = sorted(len(r[c]) if c < len(r) else 0 for r in rows)
                typical = lens[int(len(lens) * 0.8)] if lens else 0
                # never split an identifier such as FR-RACE-01 across lines
                longest_word = max((len(w) for r in rows if c < len(r) for w in r[c].split()), default=0)
                width.append(max(4, min(typical, 70), min(longest_word, 12)))
            sep = "|" + "|".join("-" * w for w in width) + "|"
            # make sure pandoc treats the table as wide (a line > 72 chars)
            if len(sep) <= 72:
                sep = "|" + "|".join("-" * (w * 3) for w in width) + "|"
            out += [lines[i], sep] + lines[i + 2:j]
            i = j
        else:
            out.append(lines[i])
            i += 1
    return "\n".join(out)


def body(path: Path) -> str:
    text = path.read_text(encoding="utf-8")
    text = re.sub(r"\A---\n.*?\n---\n", "", text, flags=re.S)  # YAML front matter
    text = text.replace("](../diagrams/", "](diagrams/")
    return text.strip() + "\n"


def about() -> str:
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    keep = readme.split("## Building")[0]
    keep = keep.replace("# Capstone I Engineering Package: F163 Ground Station", "# About this package")
    keep = re.sub(r"\[([^\]]+)\]\([^)]+\.md\)", r"\1", keep)  # links to files do not survive in print
    return keep.strip() + "\n"


def main(out: str) -> None:
    parts = [about()] + [body(ROOT / p) for p in ORDER]
    Path(out).write_text(size_tables("\n\n".join(parts)), encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1])
