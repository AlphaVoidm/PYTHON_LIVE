# Source Inventory — Books & Authoritative Documentation

**Status:** Draft v1 for user review — 2026-12-27.
**Gate:** Curriculum and source strategy must be reviewed and approved
before any lessons are generated. This inventory authorises *no* lesson
writing and *no* full-text ingestion of any book.

Companion documents: [`COVERAGE_METHODOLOGY.md`](COVERAGE_METHODOLOGY.md) ·
[`SOURCE_TO_TOPIC_MATRIX.md`](SOURCE_TO_TOPIC_MATRIX.md)

## How to read this inventory

- **B1–B8** — the eight books in the approved primary/supplementary list
  (user instruction, 2026-12-27, refining §3/§6 of the project vision).
- **B9–B10** — two additional volumes the user approved for use later on
  2026-12-27 (“use the two additional volumes too”). Their *title-level*
  approval is recorded here; **local-file provenance caveats still apply**
  (see their entries) — approval of a title does not retroactively
  licence an unofficially-sourced file.
- **D1–D7** — authoritative documentation sources.
- **“Approved edition”** = the exact edition named by the user.
  **“Local copy”** = the PDF actually present in this repository, verified
  against its own copyright/title pages on 2026-12-27 (edition statement,
  ISBN, copyright year read from the file itself — see “Local-copy
  verification”). PDF page counts below were counted from the files; they
  are **not** printed-book pagination and must never be cited as pages.
- Bibliographic details for approved editions were verified against
  publisher or library-catalogue records (URLs given per entry). Where
  only a secondary record was available, it is labelled as such.
  **No quotations, page citations, or publication facts have been guessed.**

## ⚠ Decisions required at this gate (read first)

Three local copies do **not** match the approved editions. Nothing in this
inventory pretends otherwise:

| ID | Approved edition | Local copy actually in repo | Consequence |
|----|------------------|-----------------------------|-------------|
| B1 | *Python Crash Course*, **3rd ed.** | **1st ed.** (©2016, ISBN 978-1-59327-603-4, “covers Python 2 and 3”) despite the filename claiming 3rd edition | The 3rd edition's modern coverage (VS Code, `pathlib`, pytest, current Matplotlib/Plotly/Django — per publisher) is **absent** locally |
| B3 | *Effective Python*, **3rd ed.** (125 items) | **2nd ed.** (90 items, ISBN 978-0-13-485398-7, Python ≤ 3.8) | Advice on Python 3.9–3.13 (`match`, modern typing, etc.) is absent locally |
| B2 | *Fluent Python*, **2nd ed. final** (O'Reilly, Apr 2022) | Front matter identifies an **Early Release** (©2021, errata ISBN 9781491946008, preface explicitly “not updated from the First Edition”, Python 3.4 testing statement in the old preface) | Pre-final text; must not be treated as the final 2nd edition without comparison |

**Decision needed from the user for each:** obtain a legitimate copy of
the approved edition, or formally accept the local edition as the
reference of record (with its age/version caveats carried into every
coverage claim). Until decided, the coverage matrix marks affected topics
as version-stale/uncovered.

Other flags: B8 (2010, Python 3.1 era) and B4 (2013, tested with
Python 3.3) match their approved editions but are old — every claim drawn
from them must be re-verified against current documentation. The two
additional volumes (B9 *Learning Python* 5th and B10 Johansson lecture
notes) were approved by the user on 2026-12-27; B9's local file carries
unofficial-source watermarks and B10's licence text is absent from the
local PDF, so both carry provenance/licence holds despite title approval
(see entries). There are now **ten** approved book/lecture sources in
total (B1–B10: the original eight plus B9/B10).

## Summary table

| ID | Approved work | Publisher (approved ed.) | Year | Print ISBN-13 | Local copy in repo | Match? |
|----|---------------|--------------------------|------|---------------|--------------------|--------|
| B1 | *Python Crash Course*, 3rd ed. — Eric Matthes | No Starch Press | 2022/2023 | 9781718502703 | 1st ed. PDF, 562 PDF pp. | ❌ **Mismatch** |
| B2 | *Fluent Python*, 2nd ed. — Luciano Ramalho | O'Reilly Media | 2022 | 9781492056355 (see note) | Early Release PDF, 1,390 PDF pp. (10 chunks × 139) | ⚠️ **Pre-final** |
| B3 | *Effective Python*, 3rd ed. — Brett Slatkin | Addison-Wesley Professional (Pearson) | 2024/2025 | 9780138172183 | 2nd ed. PDF, 469 PDF pp. | ❌ **Mismatch** |
| B4 | *Python Cookbook*, 3rd ed. — David Beazley & Brian K. Jones | O'Reilly Media | 2013 | 9781449340377 | 3rd ed. PDF, 706 PDF pp. | ✅ Match (old) |
| B5 | *The Quick Python Book*, 4th ed. — Naomi Ceder | Manning Publications | 2025 | 9781633436336 | 4th ed. PDF, 585 PDF pp. | ✅ Match |
| B6 | *Learning Scientific Programming with Python*, 2nd ed. — Christian Hill | Cambridge University Press | 2020 | 9781108745918 (paperback); 9781108778039 (ePub) | 2nd ed. PDF, 571 PDF pp. | ✅ Match |
| B7 | *Automate the Boring Stuff with Python*, 2nd ed. — Al Sweigart | No Starch Press | 2019/2020 | 9781593279929 | 2nd ed. PDF, 594 PDF pp. | ✅ Match |
| B8 | *Python Programming for the Absolute Beginner*, 3rd ed. — Michael Dawson | Course Technology PTR (Cengage Learning) | 2010 | 9781435455009 | 3rd ed. PDF, 480 PDF pp. | ✅ Match (very old) |
| B9 | *Learning Python*, 5th ed. — Mark Lutz *(additional, approved 2026-12-27)* | O'Reilly Media | 2013 | 9781449355739 (print) | 5th ed. PDF, 1,594 PDF pp. (11 chunks) | ⚠️ Title approved; **local file provenance unresolved** |
| B10 | *Introduction to Scientific Computing in Python* — Robert Johansson *(additional, approved 2026-12-27)* | none — lecture notes (IPython notebooks), 2016-04-16 | 2016 | none (n/a) | Lecture-notes PDF, 177 PDF pp. | ⚠️ Title approved; **licence text to verify** |

Total local PDFs inventoried: 29 files, 7,128 PDF pages (file-page count,
not book pagination).

## Detailed entries — approved books

### B1 · *Python Crash Course*, 3rd Edition — Eric Matthes  *(primary)*
- **Approved edition (verified):** No Starch Press; listed by the publisher
  as “December 2022, 552 pp.”, ISBN-13 9781718502703; retail records date
  the paperback 10 Jan 2023, covers Python 3.x. Publisher page:
  https://nostarch.com/python-crash-course-3rd-edition
- **3rd-edition changes (publisher):** fully revised; new/updated coverage
  of VS Code, `pathlib`, pytest, and current Matplotlib/Plotly/Django.
- **Local-copy verification:** file `Python Crash Course (3rd Edition).pdf`
  — its copyright page reads ©2016, ISBN-13 978-1-59327-603-4, “covers
  Python 2 and 3” → **first edition**, filename notwithstanding.
- **Role in project:** beginner-friendly project-based pedagogy, plain
  explanations, exercises/projects. Beginner facts must still be verified
  against D-sources before use.
- **Legitimate access:** publisher direct / authorised retailers / library.
  No other online copy is assumed legitimate.

### B2 · *Fluent Python*, 2nd Edition — Luciano Ramalho  *(primary)*
- **Approved edition (verified):** O'Reilly Media, released April 2022;
  the O'Reilly learning-platform page lists ISBN 9781492056355. Other
  format ISBNs appear in catalogue records (e.g. 9781492056348) — record
  ISBN **per format** at acquisition; do not conflate them. Publisher
  page: https://www.oreilly.com/library/view/fluent-python-2nd/9781492056348/
- **Local-copy verification:** `Fluent.Python.2nd.Edition/` (10 chunk PDFs,
  139 pp. each) — front matter says **Early Release**, ©2021, errata
  reference ISBN 9781491946008, and warns the preface “has not been updated
  from the First Edition.” → **pre-final text**, not the April 2022 final.
- **Role:** deepest treatment of the data model, sequences, functions as
  objects, OOP idioms, generators/coroutines, metaprogramming — per
  publisher description (data structures; functions as objects; OO idioms;
  control flow; metaprogramming).
- **Legitimate access:** publisher direct / O'Reilly learning platform /
  authorised retailers / library.

### B3 · *Effective Python*, 3rd Edition — Brett Slatkin  *(primary)*
- **Approved edition (verified):** Addison-Wesley Professional (Pearson);
  publisher page lists ©2025 (published 4 Dec 2024), 125 specific ways,
  Python features up to 3.13 (bookseller record); print ISBN-13
  9780138172183 (publisher page also lists other format ISBNs, incl.
  9780138172275). Publisher page:
  https://www.pearson.com/en-us/subject-catalog/p/effective-python-125-specific-ways-to-write-better-python/P200000010820/9780138172275
- **Local-copy verification:** `Effective-Python/Effective-Python.pdf` —
  title pages read **Second Edition**, “90 Specific Ways…”, ISBN-13
  978-0-13-485398-7; preface states coverage “up to and including version
  3.8.” → **2nd edition**, not the approved 3rd.
- **Role:** idiomatic, production-grade practice (“what to do and why”),
  robustness, testing/debugging, concurrency, performance — stable advice
  in the 2nd-edition copy remains valuable but is version-capped at 3.8.
- **Legitimate access:** publisher direct / authorised retailers / library.

### B4 · *Python Cookbook*, 3rd Edition — David Beazley & Brian K. Jones  *(primary)*
- **Approved edition (verified):** O'Reilly Media, May 2013, ISBN-13
  9781449340377, 706 pages (author's page). Author page (errata & code
  samples): https://www.dabeaz.com/cookbook.html · O'Reilly platform:
  https://www.oreilly.com/library/view/python-cookbook-3rd/9781449357337/copyright.html
- **Local-copy verification:** copyright page ©2013 O'Reilly, third edition
  statement matches. Recipes “written and tested with Python 3.3” (preface)
  → correct edition, but **2013/Python-3.3-era**: verify every recipe
  against current docs before any modern use.
- **Role:** practical recipes & worked solutions across data structures,
  strings/regex, numbers, iteration, files/IO, classes, concurrency,
  networking, etc. (chapter scope from its table of contents).
- **Legitimate access:** publisher / O'Reilly platform / library. Author's
  errata/code pages are public supplements — licence terms to be recorded
  before any reuse of code.

### B5 · *The Quick Python Book*, 4th Edition — Naomi Ceder  *(primary)*
- **Approved edition (verified):** Manning Publications, 29 Apr 2025,
  584 pages, ISBN-13 9781633436336; “fully updated for Python 3.13”
  (publisher/distributor). Foreword by Luciano Ramalho. Publisher page:
  https://www.simonandschuster.com/books/The-Quick-Python-Book-Fourth-Edition/Naomi-Ceder/9781633436336
  (Manning distributor listing).
- **Local-copy verification:** copyright page ©2025 Manning, ISBN
  9781633436336 — **matches** the approved edition. Most current book in
  the set.
- **Role:** concise-but-deep language + standard-library tour, OOP,
  packages, file wrangling, data over network; modern best practices.
- **Legitimate access:** publisher / authorised retailers / library.

### B6 · *Learning Scientific Programming with Python*, 2nd Edition — Christian Hill  *(primary)*
- **Approved edition (verified):** Cambridge University Press, 22 Oct 2020,
  568 pages; paperback ISBN 9781108745918, ePub ISBN 9781108778039, DOI
  10.1017/9781108778039. Publisher page:
  https://www.cambridge.org/core/books/learning-scientific-programming-with-python/DEFE574792AE43C8B9AD23C8C39AB87F
- **Local-copy verification:** title/copyright pages read Second Edition,
  © Christian Hill 2015, 2020, Cambridge, and give 9781108745918 →
  **matches**. Worked examples are Python-3.7-era (author's system note).
- **Role:** core Python taught through science/engineering: NumPy, SciPy,
  Matplotlib, Jupyter, pandas chapter (new in 2nd ed.), floating-point &
  stability. The set's only scientific-computing source.
- **Legitimate access:** publisher / authorised retailers / library.

### B7 · *Automate the Boring Stuff with Python*, 2nd Edition — Al Sweigart  *(supplementary)*
- **Approved edition (verified):** No Starch Press; print ISBN-13
  9781593279929 (library-catalogue record: San Francisco, No Starch Press,
  2020; publisher errata hosted at nostarch.com). Covers Python 3.x.
- **Local-copy verification:** copyright page ©2020, ISBN-13
  978-1-59327-992-9 → **matches**. (The No Starch product-page URL was not
  recorded from a verified listing during this inventory — it will be
  captured from the publisher site at acquisition rather than guessed.)
- **Role:** beginner-accessible, task-driven practical Python: files,
  regex, spreadsheets/PDFs, web scraping, GUI automation, input
  validation, debugging. Rich source of *applied* examples/exercises.
- **Licence note:** the book's author bio states the author's other books
  are freely available under a Creative Commons licence on his website.
  **Status: unverified for this title/edition** — the exact licence text
  must be recorded before any ingestion or redistribution decision; until
  then, treat as a normal all-rights-reserved reference copy.
- **Legitimate access:** publisher / authorised retailers / library; plus
  the author's site *only once* its licence for this edition is verified.

### B8 · *Python Programming for the Absolute Beginner*, 3rd Edition — Michael Dawson  *(supplementary)*
- **Approved edition (verified):** Course Technology PTR (Cengage
  Learning), ©2010 (Cengage lists ©2011; library catalogue: 2010,
  xxiii + 455 pp.), print ISBN-13 9781435455009; eBook ISBN-13
  9781133774426. Publisher page:
  https://www.cengage.com/c/python-programming-for-the-absolute-beginner-3e-dawson/9781435455009
- **Local-copy verification:** title/copyright pages read Third Edition,
  ©2010 Course Technology → **matches**. Instruction installs Python 3.1
  (2010) → **oldest source in the set**; game-based pedagogy only, never
  for current-version facts without re-verification.
- **Role:** gentle on-ramp, game-per-chapter exercises (beginner motivation
  and exercise patterns), basic types/loops/functions/files/exceptions/OOP.
- **Legitimate access:** publisher / authorised retailers / library.

## Additional volumes approved by the user (2026-12-27)

### B9 · *Learning Python*, 5th Edition — Mark Lutz  *(additional primary)*
- **Approved edition (verified):** O'Reilly Media, June/July 2013; print
  ISBN-13 9781449355739 (catalogue records: 1,643–1,648 pp. by format;
  ebook ISBN-13 9781449355685 appears in secondary records — record per
  format at acquisition). O'Reilly platform:
  https://www.oreilly.com/library/view/learning-python-5th/9781449355722/copyright-page01.html
  (URL as resolved; platform ISBN variant in URL differs by format).
- **Local-copy verification:** `Learning Python, 5th Edition/` (11 chunk
  PDFs, 1,594 PDF pp.); copyright page ©2013 Mark Lutz, O'Reilly, ISBN
  978-1-449-35573-9 → edition/ISBN **match** the approved edition. The
  2013 text is Python-3.3-era (with Python 2 comparisons) — deep and
  durable on execution model, numbers/strings/sequences, functions and
  scope, modules, classes/OOP, exceptions, iteration/generators, but
  pre-dates f-strings (3.6), dataclasses (3.7), `:=` (3.8), `match`
  (3.10) and everything after; every current-version claim still goes
  through Tier 0.
- **Provenance hold (important):** the local file's pages carry
  “www.it-ebooks.info” watermarks — an unofficial distribution source.
  Per methodology §3, **this file must not be ingested or reproduced**;
  chapter-level verification for B9 must use a legitimate O'Reilly/
  publisher/library copy. Title approval ≠ licence for this file. If the
  user holds lawful rights to this copy, recording that fact removes the
  hold.

### B10 · *Introduction to Scientific Computing in Python* — Robert Johansson  *(additional supplementary)*
- **Identity (verified):** a set of IPython-notebook lecture notes, title
  page dated 2016-04-16, J.R. Johansson (RIKEN); no publisher, no ISBN —
  not a commercial book and not a mere draft: catalogue listings record
  “Lecture Notes”, 177 pages, publication 16 Apr 2016, with the source
  notebooks published by the author (github.com/jrjohansson/
  scientific-python-lectures). Chapters (from its contents): intro to
  scientific computing & Python environments, NumPy, SciPy, Matplotlib,
  SymPy, Fortran/C interfacing, HPC tools, revision control (git).
- **Local-copy verification:** single PDF (177 pp.); PDF metadata creator
  “LaTeX with hyperref”, creation 2016-04-16 → consistent with the
  catalogued lecture-notes release.
- **Licence posture — verify before ingestion:** secondary catalogues
  list this work under Creative Commons Attribution 3.0 Unported, but
  **no licence text is present in the local PDF**. Record the licence
  from the author's own repository/publication page before any use
  beyond reference reading; until then treat as reference-only. (CC BY,
  if verified, permits reuse with attribution — it does not permit
  claiming the text as our own, and our original-synthesis rule still
  applies.)
- **Role:** second scientific-computing source alongside B6 (NumPy/SciPy/
  Matplotlib depth, SymPy, environment/version-control chapters), but
  2016-numpy-era — all library claims re-verified against current
  upstream docs.

## Authoritative documentation (D1–D7)

Official documentation outranks every book for exact language behaviour
and version-specific facts (see methodology §2). Record the docs version
(e.g. “Python 3.13 docs”) with every claim; unversioned “the docs say”
is not an acceptable citation in this project.

| ID | Source | Canonical location | Project use |
|----|--------|--------------------|-------------|
| D1 | Python Tutorial | https://docs.python.org/3/tutorial/ | Beginner narrative baseline; intro topics |
| D2 | Python Language Reference | https://docs.python.org/3/reference/ | Exact syntax/semantics: expressions, statements, functions, classes, imports, exceptions… |
| D3 | Built-in Functions & Types | https://docs.python.org/3/library/builtins.html | Builtins reference for fact-checking |
| D4 | Standard Library | https://docs.python.org/3/library/ | Module behaviour (incl. `typing`, `asyncio`, `pathlib`, `pytest`-adjacent stdlib testing…) |
| D5 | Python Data Model | https://docs.python.org/3/reference/datamodel.html | Objects, special methods, execution model |
| D6 | Python Developer's Guide | https://devguide.python.org/ | CPython development, internals orientation, release/version info |
| D7 | CPython source & C-API docs | https://github.com/python/cpython · https://docs.python.org/3/c-api/ | Implementation-level questions; C API; alternative implementations context |

Licence posture: CPython and its documentation are distributed under the
PSF licence — record the applicable licence notice/version in the source
register at ingestion time; do not assume redistribution terms for any
other source.

## Ingestion status (as of this inventory)

| Activity | Status |
|----------|--------|
| Bibliographic metadata recorded (this file) | ✅ Done (v1, for review) |
| Local-copy edition verification (copyright/title pages) | ✅ Done for B1–B10 |
| PDF page counts (file mechanics only) | ✅ Done |
| Chapter-level coverage verification | ❌ Not done — matrix is preliminary (see matrix doc) |
| Full-text extraction / ingestion into any corpus | ❌ **Not done; not authorised** |
| Licence texts recorded per source | ❌ Pending (acquisition step) |
| Lawful-possession confirmation for repo PDFs | ❌ **Pending user confirmation** — presence in this repo is not, by itself, evidence of a licence |

## Maintenance rules for this inventory

1. Any new source enters here **only** with: full bibliographic identity
   (title/author/edition/publisher/year/ISBN per format), a verified
   publisher/author/library record URL, licence posture, Python-version
   coverage, and user approval recorded with date.
2. Edition corrections (like B1/B3 above) are logged, never silently
   overwritten.
3. Provenance of every file in the repo is recorded; unknown provenance
   is stated as unknown.
