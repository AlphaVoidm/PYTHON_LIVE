# Level 06 — Algorithms and Big-O · plan and gates

Sources, both in the repo:

| Code | Book | Edition | PDF pages | Printed offset |
| --- | --- | --- | --- | --- |
| TADM | *The Algorithm Design Manual* — Skiena | Springer 2020, 3rd, 793 pp | 800 | +18, front matter roman |
| CLRS | *Introduction to Algorithms* — Cormen, Leiserson, Rivest, Stein | MIT Press 2022, 4th, 1312 pp | 1312 | +22, front matter roman |

Editions were read from the files themselves (copyright pages), not assumed: TADM's
copyright page carries ISBN 978-3-030-54255-9, CLRS's carries 9780262046305. CLRS is
the 4th edition, so its chapter numbers are the modern ones — dynamic programming is
chapter 14, greedy chapter 15, amortised analysis chapter 16, disjoint sets chapter 19,
NP-completeness chapter 34. An older edition's chapter 15 is *greedy*, not DP, and a
citation read off the wrong edition fails loudly in the verifier, which is the point.

## The seam with level 05

Data structures and algorithms overlap, so the split is by *what a lesson proves*:

- **Level 05 — representation and cost.** What a structure is, what it costs, and how
  to measure that cost in Python. Every complexity claim is paired with a measurement
  or a growth fit.
- **Level 06 (here) — paradigm and correctness.** Which algorithm to choose, why it is
  correct, and what cannot be done faster. Every lesson pairs an implementation with a
  slow brute-force oracle it must match on random small inputs, or with a proof sketch
  it must not contradict.

The inventory encodes the boundary rather than describing it. Pages this level
deliberately leaves elsewhere:

| | Pages taught here | Deferred | Excluded or unowned |
| --- | --- | --- | --- |
| TADM | 540 | 163 | 68 excluded, 29 unowned |
| CLRS | 620 | 521 | 126 excluded, 45 unowned |

TADM's deferred pages are its data-structure chapter and catalogue (level 05's, or
reference), plus parallel work and convolution, which this level cannot measure
honestly under CPython's GIL. CLRS's deferred pages are Part III and V (level 05's
structures, including B-trees and amortised analysis) and Part VII's selected topics —
parallel, online, matrix operations, linear programming, FFT, number theory, string
matching, machine learning — which belong to later levels.

## Curriculum

31 lessons in 8 units, `scripts/data/build-inventory-l6.py` → `inventory.json`:

1. Ground (L01–L04): how the two books argue, the RAM model and Big-O, summations and
   the arithmetic of growth, correctness by induction and invariant.
2. Recurrence and divide (L05–L08): solving recurrences, mergesort and binary search,
   fast multiplication, largest subrange and the two-pointer scan.
3. Sorting (L09–L13): why sort, quicksort and randomisation, heapsort, linear-time
   sorts, selection and medians.
4. Graphs (L14–L18): traversal, topological order and SCCs, MSTs with union-find,
   single-source shortest paths, all-pairs paths and flow.
5. Dynamic programming (L19–L22): caching versus computation, edit distance, LIS and
   subsets, parsing and the limits of the method.
6. Greedy (L23–L25): the exchange argument, Huffman and scheduling, and where greedy
   provably fails.
7. Search and heuristics (L26–L28): backtracking and pruning, best-first and A*,
   approximation and local search.
8. Hardness and measure (L29–L31): NP-completeness, coping with it, and the project.

Every outline entry is taught, deferred with the level that owns it, or excluded with
a reason — an unassigned row is a hard failure, same rule as levels 04 and 05.

## Gates

```sh
python3 scripts/data/build-inventory-l6.py            # 644 rows, 0 unassigned
python3 scripts/data/build-curriculum-l6.py           # curriculum.json + site modules
python3 scripts/data/verify-lesson-citations.py --all --course level-06-algorithms
node scripts/check-lesson-mdx.mjs docs/level-06-algorithms/lessons
```

Expected page coverage from the inventory build: TADM 540 + 163 + 68 + 29 = 800 pages,
CLRS 620 + 521 + 126 + 45 = 1312 pages — every page of both books accounted for.

The citation verifier checks four things per lesson: every evidence row's quote is on
the page it names, every prose citation has an evidence row, every evidence row is
cited in prose, and the counts agree. A quote is matched after NFKD folding, so
ligatures in the PDFs do not cause false failures — but CLRS's 4th-edition extraction
mangles `fi` into `û`, so a quote containing "fi" often cannot be verified at all and
must be chosen around.

## Progress

- Lessons written: **1 of 31** (L01).
- Inventory: 644 rows — 318 taught, 205 deferred, 121 excluded.
- Site course: not started; `lib/algorithms-course-{rail,content}.generated.ts` are
  already emitted by the curriculum builder, but nothing imports them yet.

## Not yet built

- Lessons L02–L31.
- `lesson-status.json` entries beyond L01, and `build-audit-doc-l6.py` (AUDIT.md +
  LEDGER.json), following level 05's generator.
- The site course for this level: `lib/algorithms-course.ts`, `app/algorithms/*`
  routes and a rail, following `/structures` for level 05.
