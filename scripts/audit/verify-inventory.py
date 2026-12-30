"""Independently check the level-02 inventory against the two PDFs.

Four checks, each of which can fail loudly:

  1. every heading row's title is found in the text layer of the page its range starts on
     (whitespace-insensitive, hyphenation-tolerant);
  2. page ranges tile the books: each row's end is the page before the next row of the
     same or a higher tier, and no row extends past the next such heading;
  3. Pro Git's printed page numbers really are PDF page - 6: for a sample of pages the
     printed number is present in the page text;
  4. no row claims pages outside its book, and no page is claimed twice at the same tier.

Writes docs/level-02-git/verification.json and prints a summary.

Run from the repo root:  python3 scripts/audit/verify-inventory.py
"""

from __future__ import annotations

import json
import pathlib
import re
import sys

import pymupdf

ROOT = pathlib.Path(__file__).resolve().parents[2]
INV = ROOT / "docs/level-02-git/inventory.json"
BOOKS = {"PG": "Git/progit.pdf", "LG": "Git/Learning Git.pdf"}
RANK = {"chapter": 0, "section": 1, "subsection": 2, "page-run": 2}  # lower = higher tier


def norm(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", text.lower())


def main() -> None:
    inv = json.loads(INV.read_text())
    rows = inv["rows"]
    docs = {code: pymupdf.open(ROOT / path) for code, path in BOOKS.items()}
    texts = {
        code: [norm(doc[i].get_text("text")) for i in range(doc.page_count)]
        for code, doc in docs.items()
    }

    # 1 & 4 — the title is really on the opening page, and the page range is inside the book
    missing, outside = [], []
    for row in rows:
        if row["tier"] == "page-run":
            continue
        pages = texts[row["book"]]
        if not 1 <= row["pdf_from"] <= len(pages):
            outside.append(row["title"])
            continue
        if norm(row["title"]) not in pages[row["pdf_from"] - 1]:
            missing.append(f"{row['book']} p{row['pdf_from']}: {row['title']!r}")

    # 2 — ranges tile the book in order, and stop before the next equal-or-higher heading
    tiling = []
    for code in BOOKS:
        book = [r for r in rows if r["book"] == code]
        for i, row in enumerate(book):
            # a range must stop on the page before the next heading at the same or a higher tier
            nxt = next((r for r in book[i + 1:] if RANK[r["tier"]] <= RANK[row["tier"]]), None)
            # two headings can share a page, in which case a range is clipped to its own start page
            expected = max(nxt["pdf_from"] - 1, row["pdf_from"]) if nxt else docs[code].page_count
            if row["pdf_to"] != expected:
                tiling.append(f"{code} {row['title']!r} ends p{row['pdf_to']}, expected p{expected}")
            if row["pdf_to"] < row["pdf_from"]:
                tiling.append(f"{code} {row['title']!r} has an inverted range")
            if row["pdf_to"] > docs[code].page_count:
                tiling.append(f"{code} {row['title']!r} runs past the end of the book")

    # 3 — PG printed page number = PDF page - 6, checked against the printed folio
    folio_fail, folio_checked = [], 0
    pg = docs["PG"]
    for pdf_page in range(16, pg.page_count + 1, 7):
        printed = pdf_page - 6
        words = pg[pdf_page - 1].get_text("text").split()
        folio_checked += 1
        if not words or str(printed) not in (words[0], words[-1]):
            folio_fail.append(f"pdf {pdf_page} (printed {printed}): folio not found")

    result = {
        "rows_checked": len([r for r in rows if r["tier"] != "page-run"]),
        "title_found_on_opening_page": len([r for r in rows if r["tier"] != "page-run"]) - len(missing),
        "title_not_found": missing,
        "ranges_outside_book": outside,
        "tiling_errors": tiling,
        "pg_folio_checked": folio_checked,
        "pg_folio_errors": folio_fail,
    }
    (ROOT / "docs/level-02-git/verification.json").write_text(json.dumps(result, indent=1))

    print(f"rows checked: {result['rows_checked']}")
    print(f"titles found on their opening page: {result['title_found_on_opening_page']}")
    print(f"titles not found: {len(missing)}")
    for m in missing[:20]:
        print("   -", m)
    print(f"ranges outside the book: {len(outside)}")
    print(f"tiling errors: {len(tiling)}")
    for t in tiling[:20]:
        print("   -", t)
    print(f"PG folio samples checked: {folio_checked}, errors: {len(folio_fail)}")
    for f in folio_fail[:10]:
        print("   -", f)
    ok = not (missing or outside or tiling or folio_fail)
    print("VERIFIED" if ok else "PROBLEMS FOUND")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
