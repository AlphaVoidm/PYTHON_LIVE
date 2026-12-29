#!/usr/bin/env python3
"""Audit every book citation in content/lessons/*.mdx against the scanned outlines.

Each lesson cites pages as ``B<n> ... Ch. N ... p. NNN`` (and sometimes with a quoted
chapter title). This script checks two things, using the chapter/section ranges that
``scripts/book-scan.py --structure`` recorded in ``content/atlas/books.json``:

1. **chapter/page agreement** — the cited page must fall inside the chapter it is
   attributed to (a page belongs to the last chapter that starts at or before it);
2. **quoted chapter titles** — when a citation names a chapter (``Ch. 9 "Reading and
   Writing Files"``), at least one significant word of the quote must appear in the real
   chapter title for that number.

It prints one line per problem and exits non-zero if anything is wrong, so it can be run
in CI next to ``scripts/verify-lessons.py``.

Usage::

    python3 scripts/audit-citations.py            # report problems
    python3 scripts/audit-citations.py --list     # also print a citation census
"""

from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
BOOKS = ROOT / "content" / "atlas" / "books.json"
LESSONS = ROOT / "content" / "lessons"

CITE = re.compile(
    r"(B(\d+))((?:(?!B\d)[^|\n]){0,60}?)Ch(?:apter)?\.? ?(\d+)[^|\n]{0,25}?p{1,2}\. ?(\d+)"
)
TITLED = re.compile(r"B(\d+) Ch(?:apter)?\.? ?(\d+) \"([^\"]{3,40})\"")
WORD = re.compile(r"[a-z]+")


def chapter_number(title: str) -> int | None:
    flat = title.replace("\xa0", " ")
    m = re.search(r"Chapter\s*(\d+)", flat) or re.match(r"(\d+)\.", flat)
    return int(m.group(1)) if m else None


def load_books() -> dict[str, dict]:
    data = json.loads(BOOKS.read_text(encoding="utf-8"))
    return {book["id"]: book for book in data["books"]}


def enclosing(book: dict, page: int) -> dict | None:
    found = None
    for ch in book["chapters"]:
        if ch["s"] <= page and (found is None or ch["s"] > found["s"]):
            found = ch
    return found


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--list", action="store_true", help="print a per-lesson citation census")
    args = parser.parse_args()

    books = load_books()
    titles: dict[str, dict[int, str]] = {bid: {} for bid in books}
    for bid, book in books.items():
        for ch in book["chapters"]:
            n = chapter_number(ch["t"])
            if n is not None:
                titles[bid].setdefault(n, ch["t"].replace("\xa0", " "))

    problems = 0
    for path in sorted(LESSONS.glob("*.mdx")):
        text = path.read_text(encoding="utf-8")
        cites = 0
        for m in CITE.finditer(text):
            bid, chapter, page = f"B{m.group(2)}", int(m.group(4)), int(m.group(5))
            if bid not in books:
                continue
            cites += 1
            ch = enclosing(books[bid], page)
            if ch is None:
                continue
            actual = chapter_number(ch["t"])
            if actual is not None and actual != chapter:
                problems += 1
                print(
                    f"{path.name}: cites {bid} Ch. {chapter} p. {page}, "
                    f"but that page is in {ch['t'].replace(chr(160), ' ')}"
                )
        for m in TITLED.finditer(text):
            bid, chapter, quote = f"B{m.group(1)}", int(m.group(2)), m.group(3)
            real = titles.get(bid, {}).get(chapter)
            if real is None:
                problems += 1
                print(f"{path.name}: cites {bid} Ch. {chapter} \"{quote}\" (no such chapter)")
                continue
            words = [w for w in WORD.findall(quote.lower()) if len(w) > 3]
            if words and not any(w in real.lower() for w in words):
                problems += 1
                print(f"{path.name}: quotes {bid} Ch. {chapter} as \"{quote}\" but it is \"{real}\"")
        if args.list:
            print(f"{path.name}: {cites} chapter+page citations")

    if problems:
        print(f"\n{problems} citation problem(s)")
        return 1
    print("All chapter/page citations agree with the scanned outlines.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
