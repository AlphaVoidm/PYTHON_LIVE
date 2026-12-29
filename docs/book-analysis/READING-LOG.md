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

## Enhancement sweep (Round 46–47)

Every one of the 36 lessons was re-written against freshly re-read pages, not from
memory: the earlier draft of a lesson was replaced, and each new lesson carries the
same five parts — a page-cited *Verified insights* table (`Where it is stated` with
book + PDF page), runnable examples, a `<CodeLab>` lab, a debugging challenge whose
exact exception is asserted by the verifier, and a *Sources & verification notes*
list that names the pages behind each claim.

| module | lessons | pages re-read for the rewrite |
|---|---|---|
| 01 the machine model | 01-1, 01-2, 01-3 | B9 pp. 82–84, 112, 228–236, 576–577; B2 pp. 330–338, 353; B5 pp. 157–158, 244; B7 pp. 556–557; B1 pp. 37, 44 |
| 02 values | 02-1, 02-2, 02-3 | B9 pp. 186–198, 214, 223, 243, 257–262, 290, 356–357, 433–436, 1222–1262; B6 p. 24; B5 pp. 178–179, 373; B2 pp. 35, 536; B7 pp. 67–68 |
| 03 collections | 03-1..03-3 | B9 pp. 298–333; B2 pp. 150, 420; B5 pp. 108, 157 |
| 04 control flow | 04-1..04-3 | B5 pp. 167–183; B9 pp. 400–651; B2 p. 325 |
| 05 functions | 05-1..05-3 | B3 pp. 116–122; B9 pp. 460–545; B4 p. 596; B5 p. 108 |
| 06 errors | 06-1..06-3 | B9 pp. 1138–1183; B5 p. 313; B4 pp. 596–604; B3 p. 406; B9 p. 136 |
| 07 files | 07-1..07-3 | B4 pp. 160–161, 343; B9 pp. 1254–1255; B7 p. 247; B5 pp. 264, 278 |
| 08 modules | 08-1..08-3 | B4 pp. 415–439; B5 pp. 437–438; B9 pp. 690–760 |
| 09 OOP | 09-1..09-3 | B2 Ch. 1/5; B9 pp. 700–760; B4 pp. 320–340 |
| 10 iteration | 10-1, 10-2, 10-3 | B2 Ch. 17 pp. 876–895; B3 Item 36 pp. 141–167, index p. 463; B4 Ch. 4, Ch. 9 |
| 11 quality | 11-1..11-3 | B3 Item 79 p. 398; B4 pp. 584, 604–614; B1 Ch. 11 p. 250; B2 pp. 392, 406, 447; B9 Ch. 21 pp. 690–720 |
| 12 capstone | 12-1..12-3 | B4 Recipes 13.2–13.4 pp. 559–562; B7 Ch. 6 p. 188, Ch. 7 pp. 207–224; B2 pp. 1032–1188; B3 Items 53, 61–64, 70; B10 p. 40; B6 p. 451; B5 pp. 373–379, 522 |

Verification state after the sweep: **406/406 executable blocks** pass on CPython
3.11.2 (`scripts/verify-lessons.py`), one block is skipped because pandas is not
installed in the sandbox (its standard-library twin runs), `tsc --noEmit` is clean,
vitest 9/9, and `npm run build` compiles all routes. Every lesson's challenge block
is asserted to raise the exception named in its `# expected-error` marker.

## Citation audit (machine-checked)

`scripts/audit-citations.py` re-checks every lesson against the scanned outlines:

* each `B<n> Ch. N … p. PAGE` citation must fall inside the chapter it names;
* each quoted chapter title (`Ch. 9 "Reading and Writing Files"`) must match the real
  title for that chapter number.

Both checks are derived from `content/atlas/books.json`, i.e. from the structure the
scanner measured, not from memory. The pass found and fixed **35 wrong chapter labels**
(mostly a one-chapter drift where printed chapter numbers differ from the PDF offsets
used for the page numbers — the pages were right, the chapter attribution was not),
plus two range citations that spanned several chapters (`B9 Ch. 22 pp. 730–760` and
`B9 Ch. 15 "Function Basics" pp. 500–560`). Current state: zero findings.

```console
$ python3 scripts/audit-citations.py
All chapter/page citations agree with the scanned outlines.
```

## Module 13 — data structures & algorithms (closing the roadmap gap)

The roadmap report (`/roadmap`, `lib/roadmap.ts`) counted 9 "planned" topic clusters.
Three of them were algorithms, so they became Module 13 rather than staying a promise:

| Lesson | File | Book loci verified by page grep |
|---|---|---|
| 13.1 Arrays, deques, stacks & queues | `content/lessons/13-1-arrays-deques-and-queues.mdx` | `B4` Recipes 1.2–1.4, PDF pp. 25–31 (`deque`, `heapq.nlargest`, `OrderedDict`'s doubly linked list); `B9` Ch. 8, p. 308 (keys kept in a linked list); `B2` p. 117 (`array` has no in-place sort, `memoryview`); `B3` Items 72–73, pp. 357–363 (heap priority queue) |
| 13.2 Hash tables, trees & recursion | `content/lessons/13-2-hash-tables-trees-and-recursion.mdx` | `B2` Ch. 3, pp. 141–173 (hash internals, `Practical Consequences of How dict Works`); `B5` Ch. 7, p. 158 (immutable/hashable/key table); `B3` Item 72, pp. 357–359 (`bisect_left`); `B4` p. 23 (`RecursionError`), Recipe 8.22 p. 329 (recursion-free traversal); `B6` §2.7 p. 94 (base case); `B9` p. 607 (`Recursive Functions`) |
| 13.3 Sorting, searching & complexity | `content/lessons/13-3-sorting-and-complexity.mdx` | `B2` Ch. 2, pp. 105–107 (`sorted` vs `list.sort`, `key`), p. 138 (key called once), p. 117 (`bisect.insort`); `B3` Item 14 p. 53 (`TypeError: '<' not supported`), Items 72–73 pp. 357–363; `B4` Recipe 1.4 p. 25 (`nlargest`); `B6` §6.1 p. 232 (NumPy quicksort) |

Scan wiring: `scripts/book-index.py` gained the `m13-l1`/`m13-l2`/`m13-l3` topics, the
whole 7,128-page corpus was re-scored (6,668 pages tagged, 93.5%), `scripts/atlas-build.py`
regenerated `content/atlas/lesson-sources.json` (**42 topics, none empty**), and the three
lessons render their "From the books" rail from that data.

Verification state after Module 13: **446/446 executable blocks** pass on CPython 3.11.2
(the pandas block in 12.3 still skips), citation audit zero findings, `tsc --noEmit`
clean, vitest 9/9 (the registry test now expects 13 modules / 39 lessons).

Roadmap status after Module 13: **35 covered / 6 partial / 6 planned (47 nodes)** — the
remaining planned clusters are formatters+docs tooling (Module 14) and web frameworks
(Module 15).

## Module 14 — tooling and delivery

| Lesson | File | Book loci verified by page grep |
|---|---|---|
| 14.1 Linters & static checks | `content/lessons/14-1-style-and-static-checks.mdx` | `B3` Item 3, p. 28 (PEP 8 import rules, Pylint); `B2` pp. 397–398 (annotation spacing, `color=str` + mypy message, flake8/blue, `black -S`, doctest/`repr()` quotes); `B2` p. 442 (runtime annotation consumers); `B9` p. 499 (`__doc__`) |
| 14.2 Docs, doctest & Sphinx | `content/lessons/14-2-docs-doctest-and-sphinx.mdx` | `B9` Table 15-1 p. 496, `__doc__` p. 499, pydoc all-browser mode pp. 504–506, HTML-to-file p. 512, Sphinx p. 513; `B2` pp. 12–13 (doctest as the book's own verifier, `python3 -m doctest`), p. 26 (`+ELLIPSIS`) |
| 14.3 Packaging, environments & CI | `content/lessons/14-3-packaging-environments-and-ci.mdx` | `B3` Item 83, pp. 414–417 (one global version, Sphinx/Flask Jinja2 conflict, `pip freeze`, `deactivate`); `B5` §19.5 pp. 437–439 (venv, pyenv, "more choices"); `B4` Recipes 10.13–10.15 pp. 450–453 (`--user`, `pyvenv`, package layout, `MANIFEST.in`, `sdist`, subpackage gotcha); `B1` p. 431 (venv as step one) |

`pyproject.toml`, build backends, entry points, tox `env_list`, GitHub Actions and the
poetry/uv/pipenv/conda comparison are **not** in the ten books; every lesson says so explicitly and
presents those as parsed/executed configuration rather than quotations.

Scan wiring: topics `m14-l1`/`m14-l2`/`m14-l3` added, corpus re-scored (7,128 pages, 6,669 tagged),
atlas regenerated (**45 topics, none empty**). Verification: **479/479** blocks pass, citation audit
zero findings, `tsc` clean, vitest 9/9 (registry now 14 modules / 42 lessons).

Roadmap status after Module 14: **40 covered / 4 partial / 3 planned (47 nodes)** — remaining planned
clusters are the three framework rows of Module 15; the DevOps row moved to partial.

## Module 15 — web frameworks

| Lesson | File | Book loci verified by page grep |
|---|---|---|
| 15.1 HTTP from first principles | `content/lessons/15-1-http-from-first-principles.mdx` | `B2` §20 p. 1061 (WSGI API, application servers), pp. 1061–1063 (mod_wsgi/uWSGI/gunicorn/NGINX Unit), p. 1081 (`http.server` threaded since 3.7), p. 221 (Django encodes str→bytes); `B7` Ch. 12 p. 313 (`status_code == requests.codes.ok`); `B1` Ch. 17 p. 412 (JSON API payloads); `B4` Recipe 11.5 pp. 467–468 (framework-free REST) |
| 15.2 WSGI & sync frameworks | `content/lessons/15-2-wsgi-and-sync-frameworks.mdx` | `B2` §20 pp. 1061–1063; `B4` Recipe 11.5 pp. 467–468 (`start_response`, `PathDispatcher`, `wsgiref`, `urllib` test); `B1` Ch. 18 pp. 433–437 (`urls.py`, `wsgi.py`, `startproject`/`migrate`/`startapp`); `B3` p. 414 (Flask's dependency set) |
| 15.3 ASGI & async frameworks | `content/lessons/15-3-asgi-and-async-frameworks.mdx` | `B2` §20 p. 1064 (ASGI as WSGI's successor, WebSockets/long polling limitation); Example 22-12 p. 1165 (`asyncio.start_server`); p. 1160 (`uvicorn pkg:app --reload`); p. 1162 (422, `response_model`, Starlette layer, plain-function views, proxy/CDN for static); p. 442 (runtime annotations) |

Every server block binds `127.0.0.1:0`, so the suite opens ephemeral ports and nothing leaves the
machine. The sync-vs-async timing block prints a measurement instead of asserting one (≈ N:1 for N
concurrent 0.15 s waits), which keeps it honest on a slow CI box.

Scan wiring: topics `m15-l1`/`m15-l2`/`m15-l3` added, corpus re-scored (7,128 pages, 6,685 tagged),
atlas regenerated (**48 topics, none empty**). Verification: **505/505** blocks pass, citation audit
zero findings after fixing one label (`B7` p. 313 is Chapter 12 "Web Scraping", not Chapter 14), `tsc`
clean, vitest 9/9 (registry now 15 modules / 45 lessons).

Roadmap status after Module 15: **42 covered / 5 partial / 0 planned (47 nodes)** — the five partial
rows are listed explicitly on `/roadmap` with what is missing from each.

## Module 16 — ecosystem and design (closing the last roadmap rows)

| Lesson | File | Book loci verified by page grep |
|---|---|---|
| 16.1 Paradigms | `content/lessons/16-1-paradigms-procedural-functional-oop.mdx` | `B2` Ch. 7 p. 364 (first-class functions, higher-order definition, lazy `map`), Ch. 6 p. 357 ("Python is not a functional language"), Ch. 10 p. 506 (Norvig: rethink Strategy/Command/Template Method/Visitor), p. 509 (Strategy definition + discount rules), p. 200 note (bound method as first-class function) |
| 16.2 The wider ecosystem | `content/lessons/16-2-requests-httpx-click-and-rich.mdx` | `B7` Ch. 12 p. 313 (`status_code == requests.codes.ok`, `res.text`); `B1` p. 412 (JSON API fields); `B4` Recipe 13.3 p. 559 (argparse `nargs`/`action='append'`/`metavar`); `B5` Ch. 11 p. 13 (CLI/argparse anatomy); `B2` p. 1104 (`tqdm`); `B3` Items 82–83 pp. 413–414 (licences, one global version) |
| 16.3 Dashboards | `content/lessons/16-3-dashboards-from-data-to-page.mdx` | `B6` §7.1 p. 307 ("top-level object… is called Figure"); `B1` Ch. 17 p. 421 (`plot_dicts` → `chart.add` → `render_to_file`) and p. 412 (API as the data source); `B2` pp. 1160–1162 (page + JSON endpoint in one app, proxy/CDN for static) and p. 221 (str→bytes boundary) |

Also extended: **11.2** now compares mypy/pyright/pyre and builds a pydantic-shaped runtime
validator over `get_type_hints` (citations: `B2` p. 397 mypy output, pp. 442 and 1162 for runtime
annotation consumers); **13.1** now builds a sentinel-based doubly linked list with O(1)
delete-by-node and drives an LRU cache with it (`B4` p. 31, `B9` p. 308); **14.3** now parses a
multi-stage Dockerfile, matches `.dockerignore` rules, simulates layer-cache order and builds
env-driven 12-factor config (`B2` p. 1063 for the container link, p. 1061 for the server/proxy split).

Scan wiring: topics `m16-l1`/`m16-l2`/`m16-l3` added; corpus re-scored (7,128 pages, 6,733 tagged,
94.5%); atlas regenerated (**51 topics, none empty**).

Final verification: **541/541** executable blocks on CPython 3.11.2 (1 pandas skip), citation audit
0 findings after fixing one chapter label (`B2` p. 357 is Ch. 6, not Ch. 7), `tsc` clean, vitest 9/9
(registry: 16 modules / 48 lessons), `next build` succeeds with all 52 routes prerendered.

Roadmap: **47 covered / 0 partial / 0 planned** — every node of the supplied roadmap.sh map now has
a lesson that teaches it and code that runs.
