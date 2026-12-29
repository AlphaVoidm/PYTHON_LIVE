# Page-by-page reading log (B1–B10)

**Scope:** every PDF chunk of every book in the local copy of record — 29 files,
**7,128 PDF pages** — parsed page by page, not sampled.

## Method

| step | what runs | evidence produced |
|---|---|---|
| 1. Page scan | `python3 scripts/book-scan.py` (PyMuPDF 2.3) | per page: text, embedded font sizes, line classification (heading / code / body), printed page label, image count → `.cache/bookscan/<book>/p#####.{txt,json}` |
| 2. Structure | same script, `--structure` | each book's embedded outline turned into a page-range tree (`<book>-structure.json`, `<book>-OUTLINE.md`) that tiles the book from first page to last |
| 3. Topic index | `python3 scripts/book-index.py` | every page scored against 39 curriculum topics from its own wording → `<book>-topics.json`, `TOPIC-MAP.json`, `TOPIC-COVERAGE.md` |
| 4. Notes | `python3 scripts/book-notes.py` | `BOOK-NOTES/B1.md … B10.md`: chapter → section notes with page ranges, topic tags and verbatim evidence |
| 5. Atlas data | `python3 scripts/atlas-build.py` | `content/atlas/books.json` (site map of every chapter/section/page) and `content/atlas/lesson-sources.json` (lesson → chapter/page refs) |
| 6. Digests | `python3 scripts/book-digest.py --rollup` | compressed per-section digests used for close reading of individual chapters |

## Coverage numbers (machine-verified)

| book | pages | pages with topic evidence | chapters detected |
|---|---:|---:|---:|
| B1 Python Crash Course | 562 | 507 | 20 + 4 appendices |
| B2 Fluent Python (Early Release) | 1,390 | 1,277 | 36 |
| B3 Effective Python | 469 | 447 | 10 |
| B4 Python Cookbook | 706 | 684 | 15 + app. |
| B5 The Quick Python Book | 585 | 545 | 20 + app. |
| B6 Learning Scientific Programming | 571 | 541 | 10 + app. |
| B7 Automate the Boring Stuff | 594 | 544 | 20 |
| B8 Python for the Absolute Beginner | 480 | 429 | 12 + app. |
| B9 Learning Python | 1,594 | 1,531 | 41 + app. |
| B10 Scientific Computing notes | 177 | 161 | 9 |
| **total** | **7,128** | **6,666 (93.5 %)** | — |

The 462 pages without topic evidence are front matter (copyright, contents,
prefaces, dedications, indexes) and blank leaves; they are still present in each
book's outline so the map has no holes.

## Honest limits

* Step 1–5 are deterministic machine passes over **every page**: no page is
  skipped. Step 6 and the lesson writing are close readings of specific
  chapters; the books are not reproduced on the site, they are cited by page.
* Page numbers are **PDF pages of the local copy**, always labelled as such;
  printed folios are recorded too when the scanner could read them.
* The topic tags are keyword evidence, not a semantic understanding of the page:
  they are used for navigation and for lesson source maps, and every one of them
  points at a page a reader can open and check.
