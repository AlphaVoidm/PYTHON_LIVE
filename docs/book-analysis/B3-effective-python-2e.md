# Book Analysis — B3: *Effective Python*, 2nd Edition (Local Copy)

**Edition verified:** Second Edition, "90 Specific Ways to Write Better Python", ISBN-13 `978-0-13-485398-7`, Python ≤3.8 (approved edition = 3rd ed., 125 items).
**Inspection level:** **L1 (complete 10-chapter, 90-item outline with exact PDF page numbers)** — Round 28 (2026-12-27).
**Correction recorded:** Earlier L1 scans only printed the top 25 outline nodes and missed **Chapter 10: Collaboration (Items 82–90)**. This analysis corrects that count.

## Educational Identity
- **Audience:** Intermediate → senior Python developers.
- **Style:** Prescriptive numbered Items ("do X, avoid Y, and why") with concise before/after code patterns.
- **Unique curriculum role:** Professional engineering judgement, API hygiene, robustness, performance profiling, testing, debugging, and collaboration — complements beginner books (`B1`/`B7`/`B8`) and deep data-model books (`B2`).

## Complete Chapter-by-Chapter Map (90 Items, Exact PDF Pages)

| Chapter | PDF Span | Items | Key Curriculum Destinations |
|---|---|---|---|
| **Ch. 1 Pythonic Thinking** | pp. 24–65 | Items 1–10 (version, PEP 8, `bytes` vs `str`, f-strings, helper functions, unpacking, `enumerate`, `zip`, avoid `else` after loops, `:=`) | M02, M04, M11 |
| **Ch. 2 Lists and Dictionaries** | pp. 66–99 | Items 11–18 (slicing, avoid stride+slice, catch-all unpacking, `sort(key=)`, dict ordering, `get`, `defaultdict`, `__missing__`) | M03 |
| **Ch. 3 Functions** | pp. 100–129 | Items 19–26 (max 3-var unpack, raise vs return `None`, closures & scope, `*args`, kwargs, `None` dynamic defaults, `/` & `*`, `functools.wraps`) | M05, M10 |
| **Ch. 4 Comprehensions & Generators** | pp. 130–167 | Items 27–36 (comprehensions vs `map`/`filter`, max 2 subexprs, `:=`, generators, defensive iteration, genexprs, `yield from`, avoid `send`/`throw`, `itertools`) | M04, M10 |
| **Ch. 5 Classes & Interfaces** | pp. 168–203 | Items 37–43 (compose classes over deep dicts, functions over simple classes, `@classmethod` polymorphism, `super()`, mix-ins, public attrs, `collections.abc`) | M09 |
| **Ch. 6 Metaclasses & Attributes** | pp. 204–247 | Items 44–51 (plain attrs, `@property`, descriptors, `__getattr__`/`__setattr__`, `__init_subclass__`, `__set_name__`, class decorators over metaclasses) | M09, Electives |
| **Ch. 7 Concurrency & Parallelism** | pp. 248–321 | Items 52–64 (`subprocess`, threads for I/O, `Lock`, `Queue`, `ThreadPoolExecutor`, `asyncio` coroutines, `concurrent.futures`) | Electives (Concurrency) |
| **Ch. 8 Robustness & Performance** | pp. 322–375 | Items 65–74 (`try/except/else/finally`, `contextlib`/`with`, `datetime`, `copyreg`, `decimal`, profile first, `deque`, `bisect`, `heapq`, `memoryview`/`bytearray`) | M06, M07, M02, DSA Elective |
| **Ch. 9 Testing & Debugging** | pp. 376–411 | Items 75–81 (`repr` debug output, `TestCase`, `setUp`/`tearDown`, mocks, encapsulate deps, `pdb`, `tracemalloc`) | M06, M11 |
| **Ch. 10 Collaboration** | pp. 412–457 | Items 82–90 (PyPI, virtualenvs, docstrings, packages, module-scoped config, root exceptions, circular imports, `warnings`, static typing via `typing`) | M08, M11 |

## Edition / Age Caveats
- Covers Python up to **3.8**: lacks Python 3.9–3.13 items (`match`/`case`, `zip(strict=True)`, modern `X | Y` union typing, `ExceptionGroup`, `tomllib`). Verify every recommendation against Python 3.13 official docs before lesson use.
