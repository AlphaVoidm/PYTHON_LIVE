# Curriculum Architecture — PYTHON_LIVE (Whole-Curriculum Design)

**Status:** Complete curriculum architecture finalized (Round 18, 2026-12-27).
**Testing release implemented:** **Modules 01, 02, and 03** (9 interactive lessons total: `foundations`, `values`, `collections`) are live in the website. **Modules 04–12 and Electives remain planned only — no fourth module has been implemented.**
**Instructional baseline:** Python 3.13 (website runtime: CPython 3.13.2 via `pyodide@0.29.5`; local CLI checks run CPython 3.11.2 — kept distinct).
**Companions:** [`KNOWLEDGE_MAP.md`](KNOWLEDGE_MAP.md) (boundary slice,
chapter-verified) · [`SOURCE_TO_CONCEPT_MATRIX.md`](sources/SOURCE_TO_CONCEPT_MATRIX.md) ·
[`SOURCE_INVENTORY.md`](sources/SOURCE_INVENTORY.md) · [Master Directive](standards/MASTER_EDUCATIONAL_CONTENT_DIRECTIVE.md) Part 5.

## How to read this document

- **Quality-test slice:** Module 01's three lessons. They are the calibration
  set for both quality rubrics (technical + editorial, ≥90 gates). The
  whole-curriculum design below exists so the slice is tested against a
  fixed, explicit target — deferral destinations, later-module promises,
  and coverage statuses all have real addresses here.
- **Source-readiness flags** (per module): 🟩 *chapter-verified* (pilot
  inspected in the copy of record) · 🟨 *inventory-level* (book roles known
  from `SOURCE_INVENTORY.md`; chapter analysis pending) · 🟥 *blocked*
  (provenance/edition decision outstanding). Full source basis per concept
  is built by Phase 1 book analyses **before** a module is built — this doc
  never upgrades inventory-level knowledge into chapter claims.
- **Mastery** = Directive Part 5.3 levels (1 Recognition … 6 Professional
  competence). **Depth** = standards §4 vocabulary. Nothing claims Level 6
  from lessons alone; professional competence is evidenced in capstone work.
- **Coverage status** per module cluster uses standards §3 taxonomy.
  "Planned" = designed here, source analysis + lessons not yet done.

## Track structure

- **Core track (this design):** general Python mastery — language, data,
  control flow, functions, errors, files, modules, OOP, iteration,
  testing, professional practice. Modules 01–12 below.
- **Applied tracks (future, after Core):** automation (files/regex/web),
  data analysis (NumPy/pandas), web (frameworks), scientific computing.
  Outlines only when Core is accepted; B6/B10/B7 are their inventory-level
  anchors. **Not designed in this round** (no scope expansion).

---

## Module 01 — How Python runs and remembers *(quality-test slice)*

- **Why:** the execution model and name–object model underneath everything.
- **Entry:** nothing assumed. **Exit:** predict execution & output; explain
  names/objects/identity; verdict mutation-vs-rebinding on any M01 code.
- **Lessons:** 1.1 Running programs (statements, expressions, output) ·
  1.2 Names refer to objects · 1.3 Mutable vs immutable. *(Built; audited.)*
- **Concepts:** K1–K18, K28 (see knowledge map); K19–K23 introduced.
- **Mastery peak:** 5 (analysis: aliasing diagnosis). **Depth:** intermediate practical.
- **Sources:** 🟩 B5 Ch.2/4, B2 Ch.6, B7 Ch.1, B1 Ch.1–2 (pilot-verified).
- **Status:** Implemented slice; P2 bounded revision proposed, **awaiting approval**.

## Module 02 — Values and types: numbers, strings, truth

- **Why:** M01 used values before formalising them; this module makes the
  type system explicit and discharges the float gap with evidence.
- **Entry:** M01. **Exit:** reason about int/float/str/bool/None values;
  predict arithmetic/conversion results; explain float representation.
- **Lessons (proposed):** 2.1 Numbers I — integers without overflow;
  2.2 Numbers II — floats, representation surprise (docs + experiments,
  validation §4 plan), `/` vs `//`, rounding truths;
  2.3 Strings as immutable sequences — indexing/slicing previews,
  concatenation/replication as new-object creation;
  2.4 Booleans & None — truthiness foundations, singleton discipline;
  2.5 Conversions formalised — `int`/`float`/`str` construction semantics.
- **Concepts:** K19–K23 fully; feeds K21→K13 (first fully-worked immutable
  sequence); K20 representation discharge.
- **Mastery peak:** 4. **Depth:** intermediate practical.
- **Sources:** 🟨 B5 Ch.3–4/Ch.6, B7 Ch.1/Ch.6, B1 Ch.2 (1st-ed. caveat);
  float representation from D1/D3 + recorded experiments (no book owner —
  honest gap, G4). 🟥 B9 blocked (numbers chapters would deepen; not used).
- **Status:** Planned — source analysis for Ch.6-level string/numeric depth pending.

## Module 03 — Collections: lists, tuples, dictionaries, sets

- **Why:** the working data structures; discharges hashing (K17), deep
  copying (K16 completion), and tuple immutability in full (K28).
- **Entry:** M01 + M02. **Exit:** choose containers deliberately; predict
  aliasing/copying in nested structures; use dict keys/set members knowingly.
- **Lessons (proposed):** 3.1 Lists deep — mutation methods, slicing,
  `+=` slot cases (K15 completion); 3.2 Tuples & packing — relative
  immutability formalised; 3.3 Dictionaries — keys & hashability (K17
  discharge: "what can be a key", B5 §7.4 / B2 Ch.3 owners);
  3.4 Sets & frozensets — membership, uniqueness, algebra;
  3.5 Copying in depth — shallow vs deep, `copy` module (K16 completion);
  3.6 Nested structures — aliasing at depth, modelling with dict/list nests.
- **Mastery peak:** 5. **Depth:** intermediate→advanced conceptual.
- **Sources:** 🟩 B5 §5.6 (copying), 🟨 B5 Ch.5/Ch.7, B2 Ch.2–3 (hashing
  passage 🟩-skim), B7 Ch.4–5. Chapter analyses for B5 Ch.5/7, B2 Ch.2–3,
  B7 Ch.4–5 required before build.
- **Status:** Planned.

## Module 04 — Control flow: decisions and repetition

- **Why:** programs that branch and repeat; Booleans become expressions
  with real consequences (short-circuit, precedence in conditions).
- **Entry:** M02 (+M03 lists for iteration targets). **Exit:** write and
  trace conditionals/loops; choose `for` vs `while`; avoid infinite-loop
  and off-by-one classes.
- **Lessons (proposed):** 4.1 Boolean logic — comparisons, `and/or/not`,
  short-circuit evaluation; 4.2 Conditionals — if/elif/else, nested
  decisions, readability; 4.3 While loops — state, termination proofs by
  invariant intuition; 4.4 For loops over sequences — iteration protocol
  preview (full protocol in M10); 4.5 Comprehensions intro (reading
  fluency); 4.6 Loop hazards — break/continue, empty ranges, mutation
  during iteration.
- **Mastery peak:** 4. **Depth:** intermediate practical.
- **Sources:** 🟨 B5 Ch.8, B7 Ch.2 (opening 🟩), B1 Ch.5/Ch.7 (1st-ed.
  caveat), B8 (beginner patterns, 2010 caveat). Chapter analyses pending.
- **Status:** Planned.

## Module 05 — Functions: abstraction with scope

- **Why:** reusable behaviour; discharges scope (K24) and parameter
  semantics (K25) — the two deferrals M01 explicitly owes.
- **Entry:** M01–M04. **Exit:** design functions with honest contracts;
  predict binding inside calls; avoid mutable-default and aliasing traps.
- **Lessons (proposed):** 5.1 Defining & calling — parameters vs arguments,
  return values incl. implicit `None` (K22 completion); 5.2 Arguments in
  depth — positional/keyword/defaults, call by sharing (K25 discharge);
  5.3 Scope — local/enclosing/global/builtin, LEGB, reading order rules
  (K24 discharge); 5.4 Mutable defaults & defensive copying — the B2
  HauntedBus/TwilightBus canon; 5.5 Function design — small honest
  functions, docstrings, when to return vs mutate; 5.6 Recursion intro —
  base case/induction shape (depth: foundational; advanced recursion later).
- **Mastery peak:** 5. **Depth:** intermediate→professional (API contracts).
- **Sources:** 🟩 B2 Ch.6 §§parameters/defaults/defensive (L3);
  🟨 B5 Ch.9 (incl. §9.3–9.4 — TOC-located, inspection pending), B7 Ch.3,
  B1 Ch.8 (caveat). B5 Ch.9/10 L2 inspection is a build prerequisite.
- **Status:** Planned.

## Module 06 — Errors and robustness: exceptions done properly

- **Why:** K5 taught reading errors; this module teaches *designing* for
  failure — the professional half of the topic.
- **Entry:** M05. **Exit:** handle vs propagate deliberately; validate
  input; debug systematically (reproduce → isolate → locate → fix → prove).
- **Lessons (proposed):** 6.1 Exception anatomy — try/except/else/finally;
  6.2 Raising & custom exceptions; 6.3 Input validation patterns
  (B7 Ch.8 anchor); 6.4 Traceback-driven debugging workflow; 6.5 Errors
  as interface design — fail fast vs degrade gracefully, error messages
  humans can act on.
- **Mastery peak:** 5. **Depth:** professional engineering (habits).
- **Sources:** 🟨 B5 Ch.14, B7 Ch.8/Ch.11, B1 Ch.10 (caveat), D2 exceptions.
  Analyses pending.
- **Status:** Planned.

## Module 07 — Files and structured data

- **Why:** programs that persist and exchange data; text encodings and
  formats as real-world concerns.
- **Entry:** M03 + M06. **Exit:** read/write text & common formats safely
  (paths, encodings, context managers); parse CSV/JSON; explain failure modes.
- **Lessons (proposed):** 7.1 Opening files — modes, encodings, `with`;
  7.2 Paths with `pathlib`; 7.3 Text processing lines/chunks;
  7.4 CSV & JSON — structured round-trips; 7.5 File failure cases —
  missing files, permissions, partial writes.
- **Mastery peak:** 4→5. **Depth:** intermediate practical→professional.
- **Sources:** 🟨 B5 Ch.12–13/Ch.20–21, B7 Ch.9–10, B4 recipes (2013 —
  re-verify everything against current docs). Analyses pending.
- **Status:** Planned.

## Module 08 — Modules, packages, and program structure

- **Why:** organising real programs; completes namespaces/scope (K24
  module-level), imports, and the "Python programs" story M01 previewed.
- **Entry:** M05. **Exit:** structure multi-file programs; manage imports
  deliberately; run a program as a project (main guard, args, venv basics).
- **Lessons (proposed):** 8.1 Modules & namespaces — import mechanics,
  module state; 8.2 `__main__` & program entry, argv/`argparse`;
  8.3 Packages & the import system (search path honesty); 8.4 Environments
  — venv/pip concepts, dependency hygiene; 8.5 Script vs library design.
- **Mastery peak:** 4. **Depth:** intermediate practical.
- **Sources:** 🟨 B5 Ch.10–11/Ch.18, B7 App. A–B (running programs),
  D2/D4 import docs. Analyses pending.
- **Status:** Planned.

## Module 09 — Classes and objects: the data model in use

- **Why:** user-defined types; discharges operator dispatch/special
  methods (K27) as *usable* knowledge, immutability as a design choice.
- **Entry:** M05 + M03. **Exit:** model entities with classes; implement
  core special methods (`__init__`, `__repr__`, `__eq__`, operators);
  choose composition over inheritance knowingly; value objects vs entities.
- **Lessons (proposed):** 9.1 Classes & instances — attributes, methods,
  `self` as binding; 9.2 Special methods I — repr/str/eq/hash contract
  (K17 echoes); 9.3 Operators as methods — data-model protocol (K27
  discharge, B2 Ch.1 owner); 9.4 Immutability by design — frozen
  dataclasses intro, hashable value objects; 9.5 Inheritance &
  composition — when each earns its complexity; 9.6 Class design lab.
- **Mastery peak:** 5. **Depth:** advanced conceptual→professional.
- **Sources:** 🟨 B2 Ch.1 (skim 🟩-partial) + later B2 OOP parts (uninspected),
  B5 Ch.15/Ch.17, B7 (no OOP core — task-driven), B1 Ch.9 (caveat).
  B2 OOP chapter analyses are a build prerequisite.
- **Status:** Planned.

## Module 10 — Iteration, generators, and functional tools

- **Why:** Python's iteration protocol as a unifying mechanism; lazy
  evaluation as a professional tool.
- **Entry:** M04–M05. **Exit:** distinguish iterable/iterator/generator;
  write comprehensions fluently; choose eager vs lazy deliberately.
- **Lessons (proposed):** 10.1 Iterables & iterators — protocol honestly;
  10.2 Generators — yield, laziness, memory consequences; 10.3
  Comprehensions deep — list/dict/set/generator expressions;
  10.4 Built-in iteration tools — `enumerate`, `zip`, `map`/`filter`
  judgement; 10.5 Higher-order functions — functions as values (B5 §9.5
  anchor), `lambda` discipline; 10.6 Functional patterns tastefully —
  purity preview, when mutation is the right tool.
- **Mastery peak:** 5. **Depth:** advanced conceptual.
- **Sources:** 🟨 B2 Ch.2 + functions-as-objects parts (uninspected),
  B5 Ch.8 §8.9/Ch.9 §9.6–9.7. Analyses pending.
- **Status:** Planned.

## Module 11 — Testing, quality, and maintainable code

- **Why:** professional reliability: proving code works and keeping it
  provable. Type hints (B5 §4.4 🟩-inspected) find their honest home here.
- **Entry:** M06+. **Exit:** write unit tests (assert → unittest/pytest);
  refactor safely; apply style/type-hint judgement proportionally.
- **Lessons (proposed):** 11.1 Assertions & test thinking; 11.2
  unittest/pytest — fixtures, discovery, coverage honesty; 11.3 Debugging
  tools beyond print (breakpoints/pdb concepts); 11.4 Readability &
  PEP 8 in practice (B3 items anchor — 🟥 local is 2nd ed., verify);
  11.5 Type hints — gradual, tool-checked, never runtime-magic (B5 §4.4);
  11.6 Refactoring lab — behaviour-preserving change with tests as net.
- **Mastery peak:** 5→6-evidence (capstone). **Depth:** professional engineering.
- **Sources:** 🟨 B5 §4.4 (🟩), B3 (🟥 edition), B1 Ch.11 (caveat), B7 Ch.11.
  Analyses pending.
- **Status:** Planned.

## Module 12 — Capstone & professional practice

- **Why:** integration under realistic constraints; the only place
  Level-6 *evidence* is collected (Directive Part 5.3 honesty rule).
- **Entry:** M01–M11. **Exit:** independently design, build, test, and
  explain a non-trivial program; evaluate trade-offs in writing.
- **Lessons (proposed):** 12.1 Project scoping & design doc;
  12.2 Build milestones with tests (M11 methods); 12.3 Data-handling
  integration (M07) + robustness review (M06); 12.4 Code review &
  refactoring pass; 12.5 Final walkthrough — learner explains the system
  (explain-why assessment at project scale).
- **Mastery peak:** 6 (evidenced, not asserted). **Depth:** professional engineering.
- **Sources:** synthesis of all prior modules; project briefs original.
- **Status:** Planned.

## Electives / advanced (marked optional, post-Core)

Async & concurrency awareness · performance measurement literacy ·
packaging/distribution deep · typing deep-dive · C-API/extension
awareness (D6/D7) · weak references & GC mechanism (K26 full) ·
metaprogramming taste. Each: Optional advanced status; none required for
Core completion claims.

## Coverage & dependency summary

**Module order rationale (prerequisite spine):** M01 (model) → M02 (values)
→ M03 (containers) ∥ M04 (control flow) → M05 (functions+scope) →
M06 (failure) → M07 (persistence) → M08 (structure) → M09 (types of our own)
→ M10 (iteration) → M11 (proof) → M12 (integration). M03/M04 may swap
without violating prerequisites; all other adjacencies are load-bearing.

**Deferred-concept discharge map (from knowledge map §E):** K16-deep → M03;
K17 → M03; K24 → M05 (+M08 module level); K25 → M05; K27 → M09; K26-full →
Electives; K29 → Electives (blocked on B9 decision); K15-slot → M03;
K20-representation → M02; K28-full → M03.

**Quality-test protocol (unchanged):** Modules are built one at a time;
each module's lessons must pass both rubrics (≥90 overall with category
minimums) *as calibrated on the Module 01 slice* before the next module
begins. The slice passing is necessary, not sufficient, for later modules —
each gets its own gate. Source analysis (Phase 1) for a module's chapters
must reach L2/L3 for its owner sources before its lessons are drafted.

**Honest bottom line:** 🟩 chapter-verified source basis exists today only
for the M01 boundary (and fragments noted inline). Everything from M02 on
is a *design with named source candidates*, to be earned chapter-by-chapter
before build. That sequencing — whole map first, proof slice second,
module gates always — is the change this round makes permanent.

---

## Alignment with `roadmap.sh` Python Roadmap (User Reference, Round 23)

| roadmap.sh Area | Topics | Mapped PYTHON_LIVE Module |
|---|---|---|
| **Learn the Basics** | Basic syntax, variables & data types, type casting | M01, M02 *(implemented)* |
| **Learn the Basics** | Lists, tuples, sets, dictionaries, hash tables | M03 *(implemented)* |
| **Learn the Basics** | Conditionals, loops | M04 (Control Flow) |
| **Learn the Basics** | Functions, builtin functions, recursion | M05 (Functions & Scope) |
| **Learn the Basics** | Exceptions | M06 (Errors & Robustness) |
| **Advanced Core** | Modules, package managers (`pip`, `uv`, `Poetry`, `Conda`, `pyproject.toml`), environments (`venv`, `pyenv`, `Pipenv`) | M08 (Modules & Packaging) |
| **OOP & Data Model** | Classes, inheritance, methods, dunder/special methods | M09 (Classes & Data Model) |
| **Paradigms & Idioms** | Iterators, comprehensions, generator expressions, lambdas, decorators, context managers | M10 (Iteration, Generators & Functional) + M07 (`with` context managers) |
| **Quality & Tooling** | Static typing (`typing`, `mypy`, `pyright`, `Pydantic`), formatting (`ruff`, `black`), testing (`unittest`, `pytest`, `doctest`, `tox`), docs (`Sphinx`) | M11 (Testing, Quality & Maintainability) |
| **Data Structures & Algorithms** | Arrays/linked lists, heaps/stacks/queues, BST, sorting algorithms | Applied / Electives (post-Core) |
| **Text / Automation** | Regular expressions (`re`) | Applied Automation Track |
| **Concurrency** | GIL, threading, multiprocessing, `asyncio` | Electives (Concurrency) |
| **Web Frameworks** | FastAPI, Django, Flask, Dash | Applied Web Track (post-Core) |
