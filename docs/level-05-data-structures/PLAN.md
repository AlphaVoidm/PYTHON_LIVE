# Level 05 — Data Structures · plan and gates

Sources, both now in the repo:

| Code | Book | Edition | PDF pages | Printed offset |
| --- | --- | --- | --- | --- |
| GTG | *Data Structures and Algorithms in Python* — Goodrich, Tamassia, Goldwasser | Wiley 2013, 1st, 748 pp | 770 | +22, front matter roman |
| TADM | *The Algorithm Design Manual* — Skiena | Springer 2020, 3rd, 793 pp | 800 | +18, front matter roman |

Editions were read from the files themselves (copyright pages), not assumed: TADM's
copyright page carries ISBN 978-3-030-54255-9, CLRS's carries 9780262046305.

## The seam with level 06

Data structures and algorithms overlap, so the split is by *what a lesson proves*:

- **Level 05 (here) — representation and cost.** What a structure is, what it costs,
  and how to measure that cost in Python. Every complexity claim is paired with a
  measurement or a growth fit.
- **Level 06 — paradigm and correctness.** Which algorithm to choose, why it is
  correct, and what cannot be done faster. Every lesson pairs an implementation with
  a slow brute-force oracle it must match on random small inputs.

The inventory encodes the boundary rather than describing it. Pages this level
deliberately leaves to level 06:

| | Pages taught here | Pages deferred to L06 |
| --- | --- | --- |
| GTG | 675 | 45 — sorting (ch. 12), digitised text, pattern matching, DP, greedy compression, graph traversals / closure / DAGs / shortest paths / MSTs, graph exercises |
| TADM | 127 | 576 — correctness and modelling, sorting, divide and conquer, most of hashing, the whole graph, search, DP and NP-completeness sequence, and catalogues 16–22 |

Both books keep their role: GTG is the Python implementation spine, TADM supplies
engineering judgement, the war stories, and the data-structure catalogue.

## Curriculum

31 lessons in 8 units, `scripts/data/build-inventory-l5.py` → `inventory.json`:

1. Ground (L01–L04): the book's Python read for cost, objects and the container
   protocol, algorithm analysis by measurement, recursion and the call frame.
2. Contiguous storage (L05–L09): sequences vs low-level arrays, amortised append,
   what `list` really costs, multidimensional data, stacks/queues/deques.
3. Linked storage (L10–L12): singly and doubly linked lists, the positional ADT,
   link-based vs array-based decided by measurement.
4. Trees and heaps (L13–L17): trees, traversals, expression trees, priority queues,
   heaps in use.
5. Maps and hashing (L18–L21): the dict contract, chaining vs open addressing, hash
   functions and Bloom filters, sorted maps and skip lists.
6. Search trees (L22–L25): BSTs, AVL, splay, (2,4) and red-black.
7. Text, graphs, memory (L26–L29): tries and suffix structures, graph
   representation, reference counting and fragmentation, memory hierarchies and
   B-trees.
8. Decide and measure (L30–L31): the decision map, then the benchmark project.

Every outline entry is taught, deferred or excluded — an unassigned row is a hard
failure, same rule as level 04.

## Gates

```sh
python3 scripts/data/build-inventory-l5.py          # 674 rows, 0 unassigned
python3 scripts/data/verify-lesson-citations.py --all --course level-05-data-structures
python3 scripts/data/build-audit-doc-l5.py          # AUDIT.md + LEDGER.json, 31/31, 331 citations
```

Expected coverage after the inventory build: GTG 675 + 45 + 39 + 11 = 770 pages,
TADM 127 + 576 + 68 + 29 = 800 pages — every page of both books accounted for.

## Built alongside the lessons

- `curriculum.json` (`build-curriculum-l5.py`) — joins the inventory to the lesson
  files; `units[].lessons` are plain id strings.
- `lesson-status.json` — the nine-key gate, same shape as level 04's, one entry per
  lesson for all 31.
- `AUDIT.md` and `LEDGER.json` (`build-audit-doc-l5.py`) — generated, never edited
  by hand. The script fails if a lesson file and a status entry disagree, if a gate
  key is unsatisfied (a false `second_book_checked` is allowed only when a
  `second_book_note` says why), if a status citation count disagrees with the
  claims table in the file, or if any section of either book is unaccounted for.
  It also writes `docs/book-coverage/level-05-data-structures.md`.

## Not yet built

- The site rail and level page for a second course (level 04's `lib/data-course*`
  modules are still level-specific).
