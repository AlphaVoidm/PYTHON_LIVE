"""Verify a lesson's page citations against its course's book PDFs.

A lesson ends with a claims table whose rows are:

    | Claim | PDA p. 12 | "verbatim quote from that page" |
    | Claim | PCB p. 305 | "verbatim quote from that page" |

Three checks, each fatal:

  1. every quote in the claims table really occurs on the page it names
     (compared after normalising case, punctuation and typography);
  2. every page the prose cites appears in the claims table, so a citation
     cannot slip in without evidence;
  3. every row in the table is cited in the prose (no orphan evidence).

Page conventions are read from each PDF's own page labels, so a book that
numbers front matter roman and body pages arabic resolves both without an
arithmetic offset. Both printed labels and "... PDF p. N" are accepted.

Which lessons belong to which course, and which book codes its citations may
use, live in scripts/data/courses.py.

Usage:  python3 scripts/data/verify-lesson-citations.py docs/level-04-data-analysis/lessons/L01-*.md
        python3 scripts/data/verify-lesson-citations.py --all
        python3 scripts/data/verify-lesson-citations.py --all --course level-05-data-structures
"""

from __future__ import annotations

import argparse
import pathlib
import re
import sys
import unicodedata

import pymupdf

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from courses import COURSES, MissingBook, book_path, course_ids  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2]

ROMAN = re.compile(r"^[ivxlc]+$")


def norm(text: str) -> str:
    """Casefold, fold typography (curly quotes, dashes, arrows) and keep alphanumerics."""
    text = unicodedata.normalize("NFKD", text)
    text = text.encode("ascii", "ignore").decode("ascii")
    return re.sub(r"[^a-z0-9]+", "", text.casefold())


def citation_pattern(codes: list[str]) -> re.Pattern[str]:
    """A citation token: book code, optional "PDF", then an arabic or roman page."""
    alternation = "|".join(re.escape(c) for c in sorted(codes, key=len, reverse=True))
    return re.compile(
        rf"({alternation}) (PDF )?p{{1,2}}\. ([ivxlc]+|\d+)(?:[–-]([ivxlc]+|\d+))?"
    )


class Book:
    """Printed-or-PDF page label -> PDF page index, built from the file itself."""

    def __init__(self, code: str, path: pathlib.Path) -> None:
        self.code = code
        self.doc = pymupdf.open(path)
        self.by_label: dict[str, int] = {}
        self.by_pdf: dict[int, int] = {}
        for p in range(self.doc.page_count):
            pdf = p + 1
            self.by_pdf[pdf] = pdf
            label = (self.doc[p].get_label() or "").strip().lower()
            if label and label not in self.by_label:
                self.by_label[label] = pdf
        self.cache: dict[int, str] = {}

    def resolve(self, page: str, pdf_flag: bool) -> int | None:
        if pdf_flag:
            return int(page) if not ROMAN.match(page) else None
        if ROMAN.match(page):
            return self.by_label.get(page)
        return self.by_label.get(page)

    def page_text(self, pdf_page: int) -> str:
        if pdf_page not in self.cache:
            self.cache[pdf_page] = norm(self.doc[pdf_page - 1].get_text("text"))
        return self.cache[pdf_page]


def cite_key(code: str, page: str) -> tuple[str, str]:
    """Canonical key for a cited page, so prose and table agree exactly."""
    return (code, page.lower())


def parse(
    path: pathlib.Path, source: re.Pattern[str], prose: re.Pattern[str]
) -> tuple[list[dict], set[tuple[str, str]]]:
    rows, prose_pages = [], set()
    for line in path.read_text().splitlines():
        if not line.startswith("|"):
            for m in prose.finditer(line):
                code, _pdf, a, b = m.group(1), m.group(2), m.group(3), m.group(4)
                prose_pages.add(cite_key(code, a))
                if b:
                    prose_pages.add(cite_key(code, b))
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 3:
            continue
        m = source.match(cells[1])
        if not m:
            continue
        code, _pdf, page = m.group(1), m.group(2), m.group(3)
        quote = cells[2].strip().strip('"“”')
        rows.append({"claim": cells[0], "book": code, "page": page, "quote": quote})
        prose_pages.add(cite_key(code, page))
    return rows, prose_pages


def check(
    path: pathlib.Path,
    books: dict[str, Book],
    source: re.Pattern[str],
    prose: re.Pattern[str],
) -> list[str]:
    problems: list[str] = []
    rows, prose_pages = parse(path, source, prose)
    if not rows:
        return [f"{path.name}: no claims table found"]
    verified: set[tuple[str, str]] = set()
    for row in rows:
        book = books[row["book"]]
        key = cite_key(row["book"], row["page"])
        verified.add(key)
        pdf_page = book.resolve(row["page"], pdf_flag=False)
        if pdf_page is None:
            problems.append(f'{path.name}: unknown {row["book"]} page label "{row["page"]}"')
            continue
        if norm(row["quote"]) not in book.page_text(pdf_page):
            problems.append(
                f'{path.name}: quote not on {row["book"]} p. {row["page"]} '
                f'(PDF {pdf_page}): "{row["quote"]}"'
            )
    for code, page in sorted(prose_pages - verified):
        problems.append(f"{path.name}: prose cites {code} p. {page} with no evidence row")
    for code, page in sorted(verified - prose_pages):
        problems.append(f"{path.name}: evidence row for {code} p. {page} is never cited in prose")
    return problems


def lessons_for(course_id: str) -> list[pathlib.Path]:
    """Every lesson file in a course, in curriculum order (L01, L02, ... A1, A2)."""
    folder = COURSES[course_id].lessons_dir
    found = [p for p in folder.glob("*.md") if re.match(r"^[LA]\d+-", p.name)]
    return sorted(found, key=lambda p: (p.name[0] == "A", int(re.match(r"^[LA](\d+)", p.name)[1])))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("lesson", nargs="*", type=pathlib.Path)
    ap.add_argument("--all", action="store_true", help="check every lesson that exists")
    ap.add_argument("--course", help="restrict to one course id from scripts/data/courses.py")
    args = ap.parse_args()

    available = course_ids()
    if args.course:
        if args.course not in available:
            print(f"unknown or empty course: {args.course} (have: {', '.join(available)})")
            sys.exit(2)
        selected = [args.course]
    else:
        selected = available

    targets = [p for c in selected for p in (lessons_for(c) if args.all else [])]
    if not args.all:
        # Explicit paths: keep only those inside a selected course.
        for path in args.lesson:
            resolved = path.resolve()
            for c in selected:
                if COURSES[c].lessons_dir.resolve() in resolved.parents:
                    targets.append(path)
                    break
            else:
                print(f"skipping {path}: not inside any known course's lessons directory")
    if not targets:
        print("no lesson files given")
        sys.exit(2)

    failures: list[str] = []
    total = 0
    for course_id in selected:
        course = COURSES[course_id]
        mine = [p for p in targets if course.lessons_dir.resolve() in p.resolve().parents]
        if not mine:
            continue
        try:
            books = {code: Book(code, book_path(code, spec)) for code, spec in course.books.items()}
        except MissingBook as exc:
            print(f"SKIP {course_id}: {exc}")
            failures.append(f"{course_id}: {exc}")
            continue
        source = citation_pattern(list(books))
        prose = source
        print(f"== {course_id}")
        for path in mine:
            problems = check(path, books, source, prose)
            rows, _ = parse(path, source, prose)
            total += len(rows)
            if problems:
                failures += problems
                print(f"FAIL {path.name} ({len(rows)} citations)")
                for p in problems:
                    print("   ", p)
            else:
                print(f"OK   {path.name}: {len(rows)} citations verified")

    print(f"\n{len(targets)} lesson(s), {total} citations, {len(failures)} problem(s)")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
