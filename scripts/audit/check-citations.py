"""Check every page citation in a lesson set against the books themselves.

Method: each row of a lesson's claims table names a book code and a page (or range). The claim's
words are weighted by how distinctive they are in that book — a rare word like "packfile" counts
far more than "commit" — and the checker asks whether the cited page carries enough of that weight.
Rows that fail are re-searched across the whole book and reported with the page that does carry the
claim, so a wrong number can be corrected instead of trusted.

Usage (from the repo root):
    python3 scripts/audit/check-citations.py content/git
Exit code 0 when every citation is confirmed, 1 otherwise.
"""

from __future__ import annotations

import collections
import math
import pathlib
import re
import sys

import pymupdf

BOOKS = {"PG": "Git/progit.pdf", "LG": "Git/Learning Git.pdf"}
THRESHOLD = 0.50

STOP = set(
    """the a an and or of to in for with on by is are as at from into it its this that these those be been
    being not no you your we our they them their there where which who whom what when why how all any both
    each few more most other some such only own same so than too very can will just should now also does do
    did done has have had was were one two three per git""".split()
)


def tokens(text: str) -> list[str]:
    return [w for w in re.findall(r"[a-z][a-z0-9'+-]{2,}", text.lower()) if w not in STOP]


def load(path: str):
    doc = pymupdf.open(path)
    pages = {i + 1: re.sub(r"\s+", " ", doc[i].get_text()) for i in range(doc.page_count)}
    df = collections.Counter()
    for text in pages.values():
        for w in set(tokens(text)):
            df[w] += 1
    weight = {w: math.log((len(pages) + 1) / (c + 1)) + 0.3 for w, c in df.items()}
    return pages, weight


def score(claim: str, text: str, weight: dict[str, float]) -> float:
    ts = tokens(claim)
    if not ts:
        return 1.0
    total = sum(weight.get(t, 8.0) for t in ts)
    hit = sum(weight.get(t, 8.0) for t in ts if t in text.lower())
    return hit / total if total else 1.0


def rows(mdx: str):
    for line in mdx.splitlines():
        if not line.strip().startswith("|") or "---" in line:
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 2:
            continue
        for book, spec in re.findall(r"`?([A-Z]{2})`?\s+p{1,2}\.?\s*([\d–\-]+)", cells[1]):
            nums = re.findall(r"\d+", spec)
            if nums and book in BOOKS:
                a = int(nums[0])
                b = int(nums[1]) if len(nums) > 1 else a
                yield cells[0], book, a, b


def main(target: str) -> int:
    loaded = {code: load(path) for code, path in BOOKS.items()}
    total = confirmed = 0
    failures = []

    for mdx in sorted(pathlib.Path(target).glob("*.mdx")):
        for claim, book, a, b in rows(mdx.read_text()):
            pages, weight = loaded[book]
            cited = [p for p in range(a, b + 1) if p in pages]
            if not cited:
                failures.append(f"{mdx.name}: {book} p{a}–{b} is outside the book")
                continue
            union = " ".join(pages[p] for p in cited)
            total += 1
            s = score(claim, union, weight)
            if s >= THRESHOLD:
                confirmed += 1
                continue
            best = max(((score(claim, t, weight), p) for p, t in pages.items()), key=lambda x: x[0])
            failures.append(
                f"{mdx.name}: cited {book} p{a}–{b} ({s:.0%}) — best match {book} p{best[1]} "
                f"({best[0]:.0%})\n      claim: {claim[:100]}"
            )

    print(f"citations checked: {total}   confirmed: {confirmed}   suspect: {len(failures)}")
    for f in failures:
        print("  -", f)
    return 0 if not failures else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "content/git"))
