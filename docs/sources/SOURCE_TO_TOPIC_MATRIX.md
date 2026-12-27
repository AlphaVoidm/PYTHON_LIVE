# Source-to-Topic Coverage Matrix (Preliminary v0)

**Status:** Preliminary draft for user review — 2026-12-27. Built under
[`COVERAGE_METHODOLOGY.md`](COVERAGE_METHODOLOGY.md) from the verified
inventory ([`SOURCE_INVENTORY.md`](SOURCE_INVENTORY.md)).

**What this matrix is:** a topic-level map from the project's curriculum
scope (vision §4, decomposed into teachable topics with prerequisites —
*not* book chapter order) to the sources that cover, explain deeply,
provide practice for, and verify each topic.

**What it is not:** chapter/page-verified. “Deepest” and “Practical”
marks are **tentative**, based on each edition's verified identity,
publisher-stated scope, and front-matter/contents spot checks of the
local copies. No cell asserts a page number or chapter. The
chapter-verification pass (methodology §6.3) upgrades cells only after
the copies of record are checked, topic by topic.

## Legend

- **Books:** B1 *Python Crash Course* · B2 *Fluent Python* · B3 *Effective
  Python* · B4 *Python Cookbook* · B5 *The Quick Python Book* · B6
  *Learning Scientific Programming* · B7 *Automate the Boring Stuff* ·
  B8 *Absolute Beginner* · B9 *Learning Python* (Lutz, additional,
  approved 2026-12-27) · B10 Johansson scientific-computing lecture notes
  (additional, approved 2026-12-27). B9/B10 carry provenance/licence
  holds on their *local files* (see inventory) — coverage cells below
  are title-level and tentative like all others.
- **Docs:** D1 Tutorial · D2 Language Reference · D3 Builtins · D4
  Standard Library · D5 Data Model · D6 Developer's Guide · D7 CPython
  source/C-API.
- **† stale-version risk:** locally held coverage rests on editions whose
  tested Python predates current behaviour (B1-local = 2016 Py2/3-era;
  B3-local = ≤3.8; B2-local = Early Release; B4 = 3.3-tested; B8 = 3.1-era;
  B9 = 3.3-era; B10 = 2016 numpy-era).
- **GAP** = no adequate deep/practical/current source in the approved set;
  filler source must be proposed and approved (methodology §6.4).

## A. Foundations

| Topic | Books covering | Docs verifying | Deepest* | Practical* | Gaps / caveats |
|-------|----------------|----------------|----------|------------|----------------|
| 1. Philosophy, history, interpreter & execution model | B5 (Zen/intro), B1†, B2 (data-model view), B6 (intro), B9† (how Python runs programs) | D1, D2, D5; PEP 20 | B2, B5, B9† | B1†, B5 | **GAP (history):** no approved book source treats Python's history/authoritative evolution; propose official history/PEP sources. Execution-model depth beyond beginner level rests on D2/D5. |
| 2. Names, objects, references, identity vs equality, hashing, mutability | B2, B5, B3†, B1†, B8† | D5, D2, D3 | B2 | B5, B1† | Memory-management internals (refcounting/GC) thin in books → D6/D7 (see topic 22). |
| 3. Numbers, booleans, operators, expressions & evaluation | B4† (3.3-era recipes), B2, B5, B6 (floats), B1† | D2 (expressions), D4 (`numbers`, `Decimal`, `Fraction`) | B4†, B6 (floats) | B4†, B1†, B6 | Decimal/Fraction depth is docs-led. B4 recipes must be re-tested on current Python. |
| 4. Strings, text, Unicode, formatting; regular expressions | B2 (Unicode), B4† (strings/regex), B5 (regex), B7 (strings/regex), B1† | D4 (`str`, `re`, `string`), D2 | B2, B4† | B7, B4†, B5 | Regex depth good; Unicode normalisation docs-led (D4 `unicodedata`). |
| 5. Conditionals, loops, control flow | B1†, B7, B5, B8†, B6, B3† | D1, D2 (statements) | B5, B3† (control idioms) | B1†, B7, all | No gap; abundance of beginner treatments — choose one narrative thread, verify in D2. |
| 6. Core collections: list/tuple/set/dict/range, slicing, `collections` | B2, B4†, B3†, B5, B1†, B7 | D1, D4 (`collections`, sequence types), D2 | B2, B4† | B4†, B1†, B7 | `collections.abc` depth from B2/D4. No major gap. |

## B. Core construction

| Topic | Books covering | Docs verifying | Deepest* | Practical* | Gaps / caveats |
|-------|----------------|----------------|----------|------------|----------------|
| 7. Functions, arguments, scope/namespaces, closures, recursion | B2, B3†, B4†, B5, B1†, B7 (functions), B6, B8† | D2 (functions; execution model), D3 | B2, B3† | B4†, B6, B1† | Recursion/stack depth docs-led (D2). Closures: B2 strongest. |
| 8. Comprehensions, iteration protocol, iterators, generators | B2, B3† (dedicated ch. in 2nd ed.), B4† (iteration ch.), B5, B1† | D2, D4 (itertools), D5 | B2, B3† | B4†, B3† | No gap for generators; iterator-protocol internals via D5. |
| 9. Exceptions & debugging (introductory) | B4†, B3† (robustness/debugging), B7 (debugging ch.), B6, B8†, B1† | D2 (exceptions), D4 (`pdb`, `traceback`), D1 | B3†, B4† | B7, B4† | `pdb`/traceback depth docs-led (D4). |
| 10. Modules, packages, imports, environments | B5 (packages), B6 (modules/packages), B3† (collaboration), B4† (packages), B1† | D2 (import system), D1 (modules), D4 (`sys`, `importlib`) | B5, D-led | B5, B6 | **GAP (environments/tooling):** modern venv/pip/`pyproject`/packaging practice is thin/absent in approved books (B1-local pre-dates it). Propose official packaging guide (packaging.python.org) + D6. |
| 11. Filesystem & file I/O (`pathlib`, binary, encoding) | B7 (organising files), B4† (Files & I/O ch.), B5 (file wrangling), B6, B1† (3rd-ed. `pathlib` absent locally) | D4 (`pathlib`, `io`, `os`), D1 | B4†, B7 | B7, B4† | `pathlib`-first teaching needs B1-approved-3rd or D4-led treatment; B1-local uses pre-`pathlib` idioms †. |

## C. Object orientation & the data model

| Topic | Books covering | Docs verifying | Deepest* | Practical* | Gaps / caveats |
|-------|----------------|----------------|----------|------------|----------------|
| 12. Classes, inheritance, composition, properties, data classes | B2, B5, B3†, B4† (Classes ch.), B1†, B8†, B6 (intro OOP) | D2 (classes), D5, D4 (`dataclasses`, `abc`) | B2 | B4†, B1†, B5 | No gap; B2/D5 carry the deep end. |
| 13. Data model & special methods, descriptors, metaprogramming/metaclasses | B2 (core theme), B3† (metaclasses/attributes ch.), B4† | D5, D2 (descriptors; metaclasses) | B2 | B3† (advice), B2 | Metaclass *guidance* (when not to) from B3† — verify against D2/D5; B3-local ≤3.8. |
| 14. Decorators & context managers | B2 (class decorators, context managers), B4†, B3†, B7 (intro) | D2 (decorators; `with`), D4 (`contextlib`, `functools`) | B2 | B4†, B2 | No gap. `functools` depth docs-led. |

## D. Advanced language & system topics

| Topic | Books covering | Docs verifying | Deepest* | Practical* | Gaps / caveats |
|-------|----------------|----------------|----------|------------|----------------|
| 15. Functional style, first-class functions | B2 (functions as objects), B4†, B3†, B5 | D4 (`functools`, `itertools`, `operator`), D2 | B2 | B4†, B3† | No standalone “functional programming” book in set — topic assembled from B2/B4 + D4; acceptable, flagged. |
| 16. Type annotations & static type checking | B2 (hints, protocols, static typing), B5 (partial), B3† (limited in 2nd ed.) | D4 (`typing`, `types`), D2 (annotations) | B2, D-led | sparse in books | **GAP (tooling & modern typing):** mypy/pyright practice, PEP 695-era syntax (3.12+) absent from locally held editions †. Propose official `typing` docs + type-checker docs for approval. |
| 17. Concurrency: threads, processes, `asyncio` | B2 (coroutines, async/await, pools), B3† (concurrency ch.), B4† (threading recipes) | D4 (`threading`, `multiprocessing`, `asyncio`, `concurrent.futures`) | B2, B3† | B4†, B3† | **Version drift risk:** `asyncio` evolved after B4 (3.3-era) and B2's writing; all concurrency claims need current-D4 verification + tests (methodology §5). |
| 18. Performance, profiling, memory management | B3† (robustness/performance ch.), B2 (memory-aware design), B4† (partial) | D4 (`cProfile`, `gc`, `sys`, `profile`), D6 | B3†, D-led | B3† | **GAP (profiling/GC depth):** no approved book teaches profilers/GC internals properly → D4/D6-led topic. |

## E. Professional & applied practice

| Topic | Books covering | Docs verifying | Deepest* | Practical* | Gaps / caveats |
|-------|----------------|----------------|----------|------------|----------------|
| 19. Testing, logging, code quality, project architecture, packaging | B3† (testing/debugging; collaboration chs.), B1 (pytest **only in approved 3rd ed. — absent locally †**), B7 (debugging) | D4 (`unittest`, `logging`, `doctest`), D6 | B3†, D-led | B3† | **GAP (modern workflow):** pytest, `pyproject.toml`/build backends, lint/type tooling, repo layout — propose official sources (pytest docs, Packaging Guide) for approval; stdlib `unittest`/`logging` fully docs-covered meanwhile. |
| 20. Networking, APIs, databases & data over the network | B7 (web scraping, email), B4† (network/data chs.), B5 (data over network), B1 (APIs/Django **3rd-ed. only †**), B6 (data) | D4 (`urllib`, `http`, `sqlite3`, `json`, `csv`) | B4†, B7 | B7, B4† | Fast-moving third-party APIs (Django/web frameworks) — books age quickly; teach stdlib-first, verify against D4, treat framework material as dated examples. |
| 21. Scientific-computing track: NumPy/SciPy/Matplotlib/pandas/Jupyter | B6 (2020 book; pandas), B10† (2016 lecture notes; NumPy/SciPy/Matplotlib/SymPy) | upstream library docs (outside approved set) | B6, B10† | B6, B10† | Coverage rests on two dated sources (B6 3.7-era examples; B10 2016 numpy-era) †; library versions move fast. If this track is in scope, propose current upstream-docs policy for approval. Scope decision for user at curriculum gate. |
| 22. CPython internals, C API, alternative implementations | B2 (sparse), B3-approved-3rd (C extensions — **absent locally †**); no other book | D7 (CPython source, C-API docs), D6 (dev guide), D5 | D-led | — | **BIGGEST GAP:** books cannot carry this; topic is documentation/source-led (D6/D7 → `dis`/`sys` modules in D4 for bytecode-level exploration). Requires explicit user approval of D-led treatment. |

## Cross-cutting observations

1. **Verification is docs-heavy everywhere** — by design (methodology §2):
   D1–D5 verify all 22 topics; books supply explanation and practice.
2. **Version staleness concentrates in B1†/B3†/B4†/B8†.** Topics 10, 11,
   16, 19, 20, 22 are where the B1/B3 approved-edition decisions bite
   hardest.
3. **Thin topics:** 21 rests on B6+B10 (both dated); 22 on D6/D7 alone.
   Both need explicit scope decisions at the curriculum gate. B9†
   (Lutz, 2013) adds classic depth to topics 1–2, 6–8, 12–13 but is
   Python-3.3-era and its local file carries a provenance hold.
4. **No topic lacks a Tier-0 verifier.** Every row has a D-home — meaning
   no lesson *needs* to ship unverified; gaps above are about depth,
   practice material, and tooling currency, not about permission to
   guess.
5. **Next step after approval:** chapter-verification pass for the first
   curriculum block (methodology §6.3), then the prerequisite-ordered
   curriculum map — still no lessons before that map is approved.
