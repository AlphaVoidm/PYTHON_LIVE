"""Verify a lesson's page citations against the two PDFs.

A lesson ends with a claims table whose rows are:

    | Claim | PG p. 12 | "verbatim quote from that page" |

This script checks three things and fails loudly on any of them:

  1. every quote in the claims table really occurs on the page it names
     (compared after normalising case, punctuation and typography);
  2. every page the lesson's prose cites appears in the claims table, so a
     citation cannot slip in without evidence;
  3. every source in the table is cited in the prose (no orphan evidence).

Printed pages are Pro Git's own numbering (printed = PDF - 6, verified in the
audit); Learning Git is cited by PDF page because it has none.

Usage:  python3 scripts/git/verify-lesson-citations.py docs/level-02-git/lessons/L01-*.md
        python3 scripts/git/verify-lesson-citations.py --all
"""

from __future__ import annotations

import argparse
import pathlib
import re
import sys
import unicodedata

import pymupdf

ROOT = pathlib.Path(__file__).resolve().parents[2]
LESSONS = ROOT / "docs/level-02-git/lessons"
BOOKS = {"PG": (ROOT / "Git/progit.pdf", 6), "LG": (ROOT / "Git/Learning Git.pdf", 0)}

SOURCE = re.compile(r"^(PG|LG) (?:PDF )?p\. (\d+)$")
PROSE_CITE = re.compile(r"(PG|LG) (?:PDF )?pp?\. (\d+)(?:[–-](\d+))?")


def norm(text: str) -> str:
    """Casefold, fold typography (curly quotes, dashes, arrows) and keep alphanumerics."""
    text = unicodedata.normalize("NFKD", text)
    text = text.encode("ascii", "ignore").decode("ascii")
    return re.sub(r"[^a-z0-9]+", "", text.casefold())


class Book:
    def __init__(self, code: str) -> None:
        path, offset = BOOKS[code]
        self.doc = pymupdf.open(path)
        self.offset = offset
        self.cache: dict[int, str] = {}

    def page_text(self, page: int) -> str:
        if page not in self.cache:
            pdf_page = page + self.offset
            self.cache[page] = norm(self.doc[pdf_page - 1].get_text("text"))
        return self.cache[page]


def parse(path: pathlib.Path) -> tuple[list[dict], set[tuple[str, int]]]:
    rows, prose_pages = [], set()
    lines = path.read_text().splitlines()
    for line in lines:
        if not line.startswith("|"):
            for m in PROSE_CITE.finditer(line):
                code, a, b = m.group(1), int(m.group(2)), m.group(3)
                for page in range(a, (int(b) if b else a) + 1):
                    prose_pages.add((code, page))
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 3:
            continue
        m = SOURCE.match(cells[1])
        if not m:
            continue
        code, page = m.group(1), int(m.group(2))
        quote = cells[2].strip().strip('"“”')
        rows.append({"claim": cells[0], "book": code, "page": page, "quote": quote})
        prose_pages.add((code, page))
    return rows, prose_pages


def check(path: pathlib.Path, books: dict[str, Book]) -> list[str]:
    problems: list[str] = []
    rows, prose_pages = parse(path)
    if not rows:
        return [f"{path.name}: no claims table found"]
    verified: set[tuple[str, int]] = set()
    for row in rows:
        key = (row["book"], row["page"])
        verified.add(key)
        text = books[row["book"]].page_text(row["page"])
        if norm(row["quote"]) not in text:
            problems.append(
                f'{path.name}: quote not on {row["book"]} page {row["page"]}: "{row["quote"]}"'
            )
    orphan = prose_pages - verified
    for code, page in sorted(orphan):
        problems.append(f"{path.name}: prose cites {code} page {page} with no evidence row")
    unused = verified - prose_pages
    for code, page in sorted(unused):
        problems.append(f"{path.name}: evidence row for {code} page {page} is never cited in prose")
    return problems


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("lesson", nargs="*", type=pathlib.Path)
    ap.add_argument("--all", action="store_true", help="check every lesson that exists")
    args = ap.parse_args()

    targets = (sorted(p for p in LESSONS.glob("*.md") if re.match(r"^[LA]\d+-", p.name))
               if args.all else args.lesson)
    if not targets:
        print("no lesson files given")
        sys.exit(2)

    books = {code: Book(code) for code in BOOKS}
    failures: list[str] = []
    for path in targets:
        problems = check(path, books)
        rows, _ = parse(path)
        if problems:
            failures += problems
            print(f"FAIL {path.name} — {len(problems)} problem(s), {len(rows)} rows")
            for p in problems[:20]:
                print("   -", p)
        else:
            print(f"ok   {path.name} — {len(rows)} citations verified against the PDFs")

    if failures:
        print(f"\n{len(failures)} problem(s).")
        sys.exit(1)
    print("\nAll lesson citations verified.")


if __name__ == "__main__":
    main()
