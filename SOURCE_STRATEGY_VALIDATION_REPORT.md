# SOURCE_STRATEGY_VALIDATION_REPORT

**Date:** 2026-12-27 (Round 16 — Final Validation & Consolidation)
**Status:** Validation report presented for explicit user approval — **NOT approved.**
**Scope:** Single consolidated validation, correction, and accountability report covering all ten parts of the `PYTHON_LIVE` Combined Source Strategy Documentation.
**Hard restrictions honored:** Zero lessons generated, rewritten, or modified. Zero P2 lesson development started. Existing `CURRICULUM_ARCHITECTURE.md` left unmodified. No separate Markdown reports or supplementary files created. All source restrictions preserved intact.

---

## 1. Executive Summary

- **Overall verdict:** The multi-book source strategy architecture is **directionally sound and ready for approval *after* the explicit corrections and user decisions recorded in this report.**
- **What is strong:** Clear separation of roles across the library (no single-textbook monopoly); honest L0–L4 inspection registry; preserved P1 pilot findings (B5, B2, B7, B1) and Round 13 validation corrections (`91bbd12`); full L1 PDF-outline inspection of B3, B4, B6, B8, and B10 (`d0aae6c`); strict provenance hold on B9; clear five-role cross-source synthesis framework.
- **Most important corrections consolidated here:**
  1. **Evidence-status precision:** Reinforced strict boundary between **L0** (blocked/not inspected), **L1** (PDF outline/TOC only), **L2** (chapter inspected), **L3** (detailed written analysis), and **L4** (full book — **none achieved**). No L0/L1 material is described as chapter-verified.
  2. **Technical precision audit:** Corrected oversimplifications in key concepts — notably `//` (floor division returns `float` if either operand is `float`, not always `int`), `bool` (subclass of `int` for historical compatibility, **not** semantically interchangeable with integers), and explicit separation of **language guarantees** vs **CPython implementation details** vs **version-dependent behavior** vs **conventions**.
  3. **True utilization accountability:** Separated **Research Utilization** from **Curriculum Utilization** (Implemented vs Planned vs Deferred vs Excluded) for all ten books (`B1–B10`). Only 4 books (`B5`, `B2`, `B7`, `B1`) are currently active in M01; 5 books (`B3`, `B4`, `B6`, `B8`, `B10`) are at **0% implemented curriculum utilization**; `B9` is **0% (blocked)**.
  4. **Python version reconciliation:** Documented the real three-environment mismatch found in the repo: local sandbox CPython is **3.11.2**, website runtime (`pyodide@0.29.5` in `lib/pyodide.worker.ts`) is **CPython 3.13.2**, and strategy docs refer to **Python 3.13**.
  5. **Practical books & advanced material:** Confirmed concrete pathways for `B7`, `B1`, `B8`, `B4`, and `B6` across all seven hands-on formats, and preserved advanced material across five placement tiers.

---

## 2. Audit of Existing Documentation

| # | Document Audited | What Is Correct | What Is Incomplete / Inconsistent | Required Correction / Action |
|---|---|---|---|---|
| 1 | `docs/sources/SOURCE_INVENTORY.md` | Accurate bibliographic IDs, edition mismatches (B1/B2/B3), age caveats (B4/B8), B9 provenance hold, B10 licence gap, D1–D7 authority | Pre-dates L1 outline inspections of B3/B4/B6/B8/B10 | Cross-reference `INSPECTION_STATUS.md` as live inspection record |
| 2 | `docs/sources/SOURCE_TO_CONCEPT_MATRIX.md` | Strong boundary concept coverage for M01; honest citations for B5/B2/B7/B1 | Mixed terminology around evidence strength; several technical descriptions risk over-simplifying (`//`, `bool`, CPython vs language guarantees) | Apply §4 technical & evidence-classification corrections |
| 3 | `docs/sources/BOOK_SPECIALIZATION_MATRIX.md` | Balanced role definitions; avoids single-textbook bias | Must explicitly separate **Verified (L2/L3)** from **Provisional (L1)** vs **Blocked (L0)** roles | Consolidated in §5 with explicit evidence tiers |
| 4 | `docs/sources/BOOK_TO_DOMAIN_CONTRIBUTION_MATRIX.md` | Good separation of conceptual, practical, technical, professional columns | Several provisional L1 domains need clearer separation from verified L3 entries | Consolidated in §6 with strict status tags |
| 5 | `docs/sources/WHOLE_LIBRARY_SOURCE_UTILIZATION_PLAN.md` | Clear multi-book mission and governance gate | Python 3.13 referenced as target without distinguishing local 3.11.2 vs Pyodide 3.13.2 | Reconciled in §10 |
| 6 | `docs/sources/SOURCE_UTILIZATION_COVERAGE_MATRIX.md` | Honest 0% utilization reporting for B3/B4/B6/B8/B9/B10 | Needs finer split between Researched, Identified, Planned, Implemented, Deferred, Excluded | Upgraded in §7 |
| 7 | `docs/sources/PRACTICAL_LEARNING_SOURCE_MAP.md` | Covers all 7 hands-on formats; protects practical books from footnote status | Needs explicit Planned-vs-Implemented column and original-adaptation rule | Upgraded in §8 |
| 8 | `docs/sources/CROSS_SOURCE_SYNTHESIS_STRATEGY.md` | Sound 5-role synthesis & 5-tier advanced placement | Needs explicit conflict-resolution step separating language guarantee from impl detail | Strengthened in §9 |
| 9 | `docs/sources/SOURCE_RESEARCH_ROADMAP.md` | Logical R1–R8 phased gate before lesson drafting | Needs explicit gate preventing drafting while owner sources remain uninspected | Reinforced in §11 |
| 10 | `docs/sources/COVERAGE_METHODOLOGY.md` | Solid Tier-0 verification principle | Needs explicit link to the three-environment Python version strategy | Documented in §10 & §12 |

---

## 3. Corrected Source Inventory and Restriction Status

| ID | Work | Local Copy Status | Inspection Level | Educational Use Eligibility | Mandatory Restriction / Treatment |
|---|---|---|---|---|---|
| **B1** | *Python Crash Course* (approved: 3rd ed.) | **Local 1st ed.** (2016, Py 2/3) | **L3** (Ch.1–2); L1 full | Eligible (caveated) | Preserve edition mismatch warning; do not cite for 3rd-ed. VS Code/`pathlib`/pytest features; avoid mixed "holds a value" phrasing |
| **B2** | *Fluent Python* (approved: final 2nd ed.) | **Early Release** (pre-final, 2021) | **L3** (Ch.6); **L2 skim** (Ch.1, Ch.3 hashing); L1 partial | Eligible (caveated) | Preserve Early Release warning; verify against final 2nd ed. or Python 3.13 docs before relying on specifics |
| **B3** | *Effective Python* (approved: 3rd ed., 125 items) | **Local 2nd ed.** (90 items, Py ≤3.8) | **L1** (full 9-ch. PDF outline) | Eligible after L2 (caveated) | Preserve edition mismatch warning; lacks Python 3.9–3.13 items (`match`, modern typing) |
| **B4** | *Python Cookbook*, 3rd ed. (2013) | Exact match (**old**, Py 3.3-era) | **L1** (full 11-ch. PDF outline) | Eligible after L2 + D-check | Verify every recipe/API against Python 3.13 (`D1–D7`) before use |
| **B5** | *The Quick Python Book*, 4th ed. (2025) | **Exact match** (Py 3.13) | **L3** (Ch.2, Ch.4, §5.6–5.8); L1 full | **Eligible (modern baseline)** | Primary modern baseline where chapter-verified |
| **B6** | *Learning Scientific Programming with Python*, 2nd ed. (2020) | Exact match (Py 3.7-era) | **L1** (full 10-ch. + App. A outline) | Eligible after L2 + API check | Verify NumPy/SciPy/pandas/Matplotlib APIs against current upstream docs |
| **B7** | *Automate the Boring Stuff*, 2nd ed. (2020) | Exact match | **L3** (Ch.1); **L2** (Ch.2 opening); L1 full | Eligible (selective) | **Reject labeled-box variable metaphor**; keep eval traces, error-normal tone, and practical automation tasks |
| **B8** | *Python Programming for the Absolute Beginner*, 3rd ed. (2010) | Exact match (**very old**, Py 3.1-era) | **L1** (full 12-ch. PDF outline) | Eligible after L2 (patterns only) | Use game-project/scaffolding patterns only; verify every syntax/API claim vs Python 3.13 |
| **B9** | *Learning Python*, 5th ed. (2013) | **Provenance hold** (`it-ebooks.info` watermark) | **L0** (blocked) | **BLOCKED** | Do **not** inspect, cite, or use as an educational source until lawful copy or rights confirmed |
| **B10** | *Introduction to Scientific Computing in Python* (2016) | Lecture notes; **licence absent from PDF** | **L1** (full 9-lecture outline) | **RESTRICTED (reference-only)** | Verify CC BY licence text from author repository before any use beyond reference reading |

---

## 4. Corrected Source-to-Concept Findings

### 4.1 Evidence Classification Legend
- **[LG]** Language guarantee (official Python Language Reference / Data Model / Built-ins).
- **[CP]** CPython implementation detail (never generalize as universal Python).
- **[VD]** Version-dependent behavior (must pin Python version).
- **[CV]** Programming convention / best-practice advice.
- **[UR]** Unresolved / requires further inspection or verification.

### 4.2 Technical Corrections & Audit of Key Concepts

| Concept | Corrected Technical Statement | Evidence Class | Inspection Status Note |
|---|---|---|---|
| **Expressions & evaluation** | Expressions evaluate to objects; operands follow defined evaluation order (e.g., RHS evaluated before binding in assignment). | **[LG]** | L3 verified (B5/B2/B7) |
| **Statements & assignment** | Assignment (`=`) binds a name (or target) to the object produced by evaluating the RHS; it **never copies** the object. | **[LG]** | L3 verified (B5 §4.3, B2 Ch.6) |
| **Names, binding, rebinding** | Names are labels bound in namespaces; rebinding moves a label to a different object without mutating the old object. | **[LG]** | L3 verified (B5/B2) — **rejects B7 box metaphor** |
| **Aliasing** | Multiple names bound to the same object (`a is b`). Mutation through one alias is visible through all aliases. | **[LG]** | L3 verified (B5 §4.3, B2 Ch.6) |
| **Identity (`is`) vs equality (`==`)** | `is` compares object identity; `==` compares value equality via `__eq__`. Use `is` for singletons (`None`); **never** rely on `is` for general numbers/strings. | **[LG]** + **[CP]** (small-int/string interning) | L3 verified (B2 Ch.6, Python warning re-run) |
| **Mutability & immutability** | Mutable objects (e.g., `list`, `dict`, `set`) allow in-place state change; immutable objects (e.g., `int`, `str`, `tuple`) cannot change their value/slots. **Tuple relative immutability:** a tuple's references cannot change, though a referenced mutable element (like a `list`) can still mutate. | **[LG]** | L3 verified (B2 Ch.6, Lesson 1.3) |
| **Shallow vs deep copying** | Shallow copy (`list(x)`, `x.copy()`) creates a new outer container referencing the same inner objects; `copy.deepcopy()` recursively copies nested objects. | **[LG]** | Shallow: L3 verified (B5 §5.6, Lesson 1.3); Deep: deferred to M03 |
| **Augmented assignment (`+=`)** | Delegates to `__iadd__` if implemented (in-place mutation for `list`, returning `self`), else falls back to `__add__` + rebinding (creating a new object for `int`/`str`/`tuple`). | **[LG]** | L3 verified (B2 Ex.6-6, Lesson 1.3) |
| **Hashability** | Hashable objects have a hash value that never changes during their lifetime and support equality comparison. Required for dict keys and set members. | **[LG]** | L2 skim (B2 Ch.3); **Missing in M01** — deferred to M03 |
| **Scope (LEGB)** | Name resolution checks Local, Enclosing, Global, Built-in namespaces. | **[LG]** | **[UR]** Full owner chapter (B5 Ch.9) pending L2 — deferred to M05 |
| **Floor division (`//`)** | **Correction:** `//` does **not** always return an `int`. If **both** operands are `int`, the result is `int`; if **either** operand is `float`, the result is `float` (e.g., `7.0 // 2 == 3.0`). | **[LG]** | Verified; formal lesson coverage in M02 |
| **Boolean / integer relationship** | **Correction:** `bool` is a subclass of `int` (`isinstance(True, int)` is `True`), but they are **not semantically interchangeable**. Treat `bool` as truth values; do not write arithmetic on booleans in ordinary code. | **[LG]** + **[CV]** | Formal coverage in M02 |
| **Floating-point representation** | Base-2 IEEE 754 binary floats cannot represent most decimal fractions (e.g., `0.1`) exactly; `0.1 + 0.2 == 0.3` is `False`. Use `math.isclose()`, `decimal.Decimal`, or `fractions.Fraction` when exactness matters. | **[LG]** / IEEE 754 | Verified via official docs ch.15 + Round 13 E1–E8 experiments; M02 |
| **Strings & conversions** | `str` is immutable; `int()`/`float()`/`str()` construct objects or raise `ValueError`/`TypeError`. | **[LG]** | L3 intro (B5/B1/B7); deep in M02 |
| **`None`** | Singleton representing absence of value; test with `is None` / `is not None`. | **[LG]** + **[CV]** | L3 verified (B5/B2) |
| **Object lifetime & GC** | Language guarantees objects are destroyed when unreachable (timing is **not** guaranteed). Reference counting with immediate deallocation is a **[CP]** detail. | **[LG]** vs **[CP]** | L2/L3 (B2 Ch.6 optional advanced); full GC in Electives |
| **Execution / compile-then-run** | CPython compiles source to bytecode before executing on the PVM. Exact bytecode details are **[CP]** / **[VD]**. | **[CP]** + **[VD]** | Mental model taught in M01; deep internals blocked on B9 hold |

---

## 5. Final Book Specialization Matrix

| ID | Verified Specialization (L2/L3) | Provisional Specialization (L1 Only) | Unavailable / Restricted | Unique Strengths | Key Limitations |
|---|---|---|---|---|---|
| **B1** | Beginner entry, deliberate-error & traceback pedagogy (Ch.1–2) | Collections, loops, functions, OOP, testing intro (Ch.3–11) | 3rd-ed. updates (`pathlib`, `pytest`, VS Code) | Valid-typo explain-why exercises, gentle ramp | Local 1st ed. (2016); mixed "holds a value" wording |
| **B2** | Data model, RHS-first, aliasing, `+=`, identity, hashing skim (Ch.6, Ch.1/3) | Sequences, OOP idioms, iteration, concurrency (remaining chunks) | Final 2nd-ed. revisions | Runnable mechanism proofs (`Gizmo`, `HauntedBus`) | Early Release (2021); dense for absolute beginners |
| **B3** | *(None yet)* | Pythonic idioms, functions, generators, OOP, robustness, testing (Ch.1–9) | 3rd-ed. items (Py 3.9–3.13) | Concise "do X not Y and why" engineering rules | Local 2nd ed. (≤Py 3.8); L2/L3 pending |
| **B4** | *(None yet)* | Recipes: data structures, text, numbers, iterators, I/O, OOP, meta, net (Ch.1–11) | — | Problem–Solution–Discussion practical depth | Py 3.3-era (2013); must re-verify vs 3.13 |
| **B5** | Modern conceptual backbone, names/objects, `del`/NameError, copying §5.6, type hints §4.4 | Collections, functions, files, modules, OOP (Ch.5–18, 20–21) | — | Most current book (2025, Py 3.13) | Less game/project-heavy than B7/B8 |
| **B6** | *(None yet)* | Core Py, plotting, Jupyter, NumPy, SciPy, pandas, sci-computing (Ch.1–10, App. A) | — | Only modern scientific textbook + worked solutions | Py 3.7-era (2020); math-heavy |
| **B7** | Step-reduction eval traces, error-normal tone (Ch.1) | Control flow, dicts, regex, files, validation, debugging (Ch.2–11) | **Box variable metaphor rejected** | Applied automation tasks & friendly tone | No deep OOP/data model |
| **B8** | *(None yet)* | Game-per-chapter arcs: Guess Number, Hangman, Tic-Tac-Toe, Critter, Blackjack (Ch.1–12) | — | Motivational beginner project scaffolding | Py 3.1-era (2010); oldest source |
| **B9** | *(None — blocked)* | *(None — blocked)* | **Provenance hold** | *(Potentially encyclopedic)* | Watermarked local copy; do not use |
| **B10** | *(None yet)* | NumPy, SciPy, Matplotlib, SymPy, Fortran/C, HPC, git (9 lectures) | **Licence unverified** | SymPy + HPC + C/Fortran interfacing | 2016 era; reference-only until licence verified |

---

## 6. Final Book-to-Domain Contribution Matrix

*(Legend: 🟩 Verified L2/L3 · 🟨 Provisional L1 · 🟥 Blocked/Restricted)*

| Domain | Conceptual | Practical / Labs | Technical / Mechanism | Professional Practice | Complementary | Gaps |
|---|---|---|---|---|---|---|
| **M01 Execution, Names, Mutability** | 🟩 B5 | 🟩 B7, B1 | 🟩 B2 | 🟩 B5 | 🟨 B8 | Compile/bytecode depth (B9 hold) |
| **M02 Numbers, Strings, Truth** | 🟩 B5; 🟨 B6 | 🟩 B7; 🟨 B6, B8 | 🟨 B4 (Ch.2–3) | 🟨 B3 (Ch.1–2) | 🟩 B1 (Ch.2) | Float surprise (D1/D3 + E1–E8) |
| **M03 Collections & Copying** | 🟩 B5 (§5.6); 🟨 B5 Ch.5/7 | 🟨 B7, B8, B1 | 🟩 B2 (Ch.3/6); 🟨 B2 Ch.2–3 | 🟨 B3 (Ch.2), B4 (Ch.1) | 🟨 B6 | B3 2nd ed. misses 3.9–3.13 dict/typing |
| **M04 Control Flow** | 🟨 B5 (Ch.8), B7 (Ch.2 🟩 opening) | 🟨 B8 (Ch.3–4), B7, B1 | 🟨 B2, B3 | 🟨 B3 (Ch.1) | 🟨 B6 | `match` (3.10+) absent in B8/B3 |
| **M05 Functions & Scope** | 🟨 B5 (Ch.9); 🟩 B2 (Ch.6) | 🟨 B7 (Ch.3), B8 (Ch.6), B1 | 🟩 B2 (Ch.6) | 🟨 B3 (Ch.3), B4 (Ch.7) | 🟨 B6 | K24 LEGB pending B5 Ch.9 L2 |
| **M06 Errors & Debugging** | 🟨 B5 (Ch.14); 🟩 B1 (Ch.1–2) | 🟨 B7 (Ch.8/11), B8 (Ch.7) | 🟨 B3 (Ch.8–9) | 🟨 B3 (Ch.8–9) | 🟨 B1 (Ch.10) | Needs L2 reads |
| **M07 Files & Structured Data** | 🟨 B5 (Ch.12–13, 20–21) | 🟨 B7 (Ch.9–10), B8 (Ch.7) | 🟨 B4 (Ch.5–6) | 🟨 B5 (`pathlib`) | 🟨 B1 (Ch.10) | B1 1st ed. predates modern `pathlib` |
| **M08 Modules & Packaging** | 🟨 B5 (Ch.10–11, 18) | 🟨 B7 (App. A–B) | 🟨 B4 (Ch.10) | 🟨 B5 (venv) | 🟨 B6 | Modern `pyproject.toml`/uv via D4 |
| **M09 Classes & Data Model** | 🟨 B5 (Ch.15/17), B2 (Ch.1 🟩 skim) | 🟨 B8 (Ch.8–9), B1 (Ch.9) | 🟨 B2 (OOP), B4 (Ch.8) | 🟨 B3 (Ch.5) | 🟨 B6 | Dataclasses/typing tweaks vs 3.13 |
| **M10 Iteration & Generators** | 🟨 B5 (Ch.8–9), B2 | 🟨 B6 (Ch.4) | 🟨 B4 (Ch.4), B2 | 🟨 B3 (Ch.4) | — | Needs L2 reads |
| **M11 Testing & Quality** | 🟨 B5 (§4.4 🟩), B3 (Ch.9) | 🟨 B7 (Ch.11), B1 (Ch.11) | 🟨 B3 (Ch.8–9) | 🟨 B3 (Ch.9), B5 | — | `pytest` via D4 (B1 is 1st ed.) |
| **Applied Scientific** | 🟨 B6 (Ch.6–10) | 🟨 B6 (App. A), 🟥 B10 | 🟥 B10 (SymPy/HPC) | 🟨 B6 (Ch.10) | — | B6 2020 APIs; B10 licence |

---

## 7. Whole-Library Utilization Accountability

| Book | Research Utilization | Contribution Identified | Planned | Implemented | Deferred / Unused High-Value Material | Excluded (with Justification) |
|---|---|---|---|---|---|---|
| **B1** | L3 (Ch.1–2); L1 full | Error/traceback pedagogy, typo drills | M01–M05, M07, M09, M11 | **M01 (active)** | Ch.3–11 (projects, classes, tests) | 1st-ed. Python 2/3 & stale tooling notes |
| **B2** | L3 (Ch.6); L2 (Ch.1/3); L1 partial | RHS-first, aliasing, `+=`, identity, hashing | M01, M03, M05, M09–M10, Electives | **M01 (active)** | Sequences, OOP protocols, async, metaprogramming | Pre-final text unverified claims |
| **B3** | L1 full outline | 90 engineering items | M02–M06, M09–M11, Electives | **0% (not yet L2)** | All 9 chapters (robustness, testing, perf) | 2nd-ed. cap at Py 3.8 |
| **B4** | L1 full outline | 11 recipe chapters | M02–M03, M05, M07–M10, Electives | **0% (not yet L2)** | Iterators, I/O, encoding, metaprogramming, net | Obsolete Py 3.3 idioms |
| **B5** | L3 (Ch.2/4/§5.6–5.8); L1 full | Modern baseline, `del`, copying, type hints | M01–M11 | **M01 (active)** | Ch.5–18, 20–21 (stdlib, OOP, packaging) | None |
| **B6** | L1 full outline | Core Py, floats, scientific stack, App. A | M02, M04–M05, M10, Applied Sci | **0% (not yet L2)** | NumPy, SciPy, Matplotlib, pandas, App. A | None (verify 2020 APIs) |
| **B7** | L3 (Ch.1); L2 (Ch.2 opening); L1 full | Eval traces, error tone, automation | M01–M08, M11, Applied Auto | **M01 (active)** | Regex, files, spreadsheets, validation, debug | **Labeled-box variable metaphor** |
| **B8** | L1 full outline | Game-per-chapter beginner projects | M02–M09 (labs/projects) | **0% (not yet L2)** | Guess Number, Hangman, Tic-Tac-Toe, Blackjack | Py 3.1-era syntax/API details |
| **B9** | L0 (blocked) | — | Potential M01/M05/M08/M09 | **0% (blocked)** | Entire book | **Provenance hold** |
| **B10** | L1 full outline | SymPy, HPC, Fortran/C, git | Applied Sci / Electives | **0% (restricted)** | Entire lecture set | **Licence unverified** |

---

## 8. Practical Learning Integration

All activities below are **original adaptations** informed by the books' pedagogy — no copied exercises or code.

| Learning Format | Relevant Books | Supporting Chapters / Status | Planned Original Activities | Implementation Status |
|---|---|---|---|---|
| **Guided Coding Laboratories** | B5, B7, B6 | B5 Ch.2/4/§5.6 (**L3**); B7 Ch.1 (**L3**); B6 Ch.2/6 (**L1**) | Aliasing & copy labs (M01), float-precision lab (M02), file automation lab (M07), NumPy lab (Sci) | M01 implemented; M02+ planned |
| **Predict-the-Output Challenges** | B7, B2 | B7 Ch.1 (**L3**); B2 Ch.6 (**L3**) | Eval traces, `+=` asymmetry, mutable-default & lazy-generator predictions | M01 implemented; M04+ planned |
| **Debugging Exercises** | B1, B7, B3 | B1 Ch.1–2 (**L3**); B7 Ch.11 (**L1**); B3 Ch.9 (**L1**) | NameError/traceback anatomy, valid-typo bugs, malformed-input debugging | M01 partial (traceback panel in P2); M06+ planned |
| **Progressive Programming Exercises** | B6, B5, B1 | B6 App. A (**L1**); B5/B1 (**L3** M01) | Graduated recognition → modification → creation drills | M01 partial; M02+ planned |
| **Small Independent Tasks** | B4, B7 | B4 Ch.1–6 (**L1**); B7 Ch.9–10 (**L1**) | Cookbook-style transformations reformulated as open problem briefs | Planned (post-L2) |
| **Integrated Projects** | B8, B1 | B8 Ch.3–9 (**L1**); B1 Ch.3–11 (**L1**) | Number-guessing loop (M04), Tic-Tac-Toe decomposition (M05), Critter/Blackjack OOP (M09), Capstone (M12) | Planned (post-L2) |
| **Realistic Problem-Solving Scenarios** | B7, B3, B4 | B7 Ch.8–10 (**L1**); B3 Ch.8 (**L1**); B4 Ch.5–6 (**L1**) | Dirty CSV/JSON recovery, validation under bad input, refactoring with tests | Planned (post-L2) |

---

## 9. Cross-Source Synthesis and Conflict Resolution

- **Five-role synthesis framework (flexible, never forced):** (1) Clear Entry & Mental Model · (2) Underlying Mechanism · (3) Practical Lab & Exercises · (4) Professional Engineering & Idioms · (5) Version-Pinned Verification (`D1–D7`).
- **Conflict-resolution protocol:** (1) Identify disagreement → (2) Check Python version → (3) Consult official documentation (`D1–D7`) → (4) Run executable experiment → (5) Separate **[LG]** from **[CP]**/**[VD]** → (6) Record resolution. Official spec outranks newer book prose.
- **Advanced material preservation (5 tiers):**
  1. **Core lesson** — prevents beginner misconceptions (e.g., RHS-before-binding from B2 Ch.6).
  2. **Advanced section** — optional collapsible depth (e.g., tuple slot `+=` nuance).
  3. **Professional application** — engineering judgement (e.g., B3 items, B5 §4.4 type hints).
  4. **Dedicated advanced lesson** — later core modules (e.g., M09 OOP protocols, M10 generators).
  5. **Optional exploration / Electives** — post-Core (e.g., metaclasses, weakrefs/GC, SymPy/HPC).

---

## 10. Python Version and Runtime Strategy

Reconciling the inconsistency found in the repository:

| Environment | Observed Version | Role | Implications |
|---|---|---|---|
| **Instructional baseline (recommended)** | **Python 3.13** | Curriculum target, modern syntax (`match`, modern type hints, `pathlib`) | Matches `B5` 4th ed. and website runtime |
| **Website execution environment** | **CPython 3.13.2 via `pyodide@0.29.5`** (`lib/pyodide.worker.ts`) | Interactive browser labs | No real OS filesystem or raw sockets; WebAssembly sandbox nuances |
| **Current sandbox CLI verification** | **Python 3.11.2** (`python3 --version`) | Current shell experiments | **Mismatch:** version-dependent features (3.12/3.13 syntax, error messages, typing) **cannot** be finalized solely on 3.11.2; must re-verify on 3.13 / Pyodide |

**Recommendation for approval:** Officially pin **Python 3.13** as both the instructional baseline and verification target, note **Pyodide 0.29.5 (CPython 3.13.2)** as the browser runtime (with its no-network/in-memory-FS limits documented for M07–M08), and upgrade or add a Python 3.13 check for future verification runs.

---

## 11. Updated Research Roadmap

No module enters lesson drafting while its owner chapters remain uninspected (below L2/L3).

| Phase | Target | Required L2/L3 Inspections | Dependencies / Gates |
|---|---|---|---|
| **R1** | M01 (P2 calibration) | None (P1 pilot complete) | Re-run Round 13 experiments on Python 3.13 / Pyodide |
| **R2** | M02 (Values & types) | `B6` Ch.2 (floats) · `B5` Ch.3/6 · `B4` Ch.3 · `B3` Ch.1 | Verify `B4` 3.3 recipes vs 3.13 |
| **R3** | M03 (Collections) | `B5` Ch.5/7 (§7.4) · `B2` Ch.2–3 · `B3` Ch.2 · `B4` Ch.1 · `B7` Ch.4–5 | Close K17 hashing, K16 deep copy, K15 `+=` slots |
| **R4** | M04 (Control flow) | `B5` Ch.8 · `B7` Ch.2 · `B8` Ch.3–4 · `B3` Ch.1/4 | Check 3.10+ `match` absent in B8/B3 |
| **R5** | M05 (Functions & scope) | `B5` Ch.9 · `B3` Ch.3 · `B4` Ch.7 · `B7` Ch.3 · `B8` Ch.6 | Close K24 LEGB + K25 parameter semantics |
| **R6** | M06–M08 | `B5` Ch.10–14 · `B7` Ch.8–11 · `B3` Ch.8–9 · `B4` Ch.5–6/10 · `B8` Ch.7 | Modern `pathlib` & packaging via D4 |
| **R7** | M09–M11 | `B2` OOP/iter · `B5` Ch.15/17 · `B3` Ch.4–5/9 · `B4` Ch.4/8 · `B8` Ch.8–9 | `pytest` via D4 (B1 is 1st ed.) |
| **R8** | Applied Sci / Electives | `B6` Ch.5–10 & App. A · `B10` (post-licence) · `B3` Ch.6–7 · `B4` Ch.9/11 | Current NumPy/SciPy/pandas APIs |

---

## 12. Corrections and Change Log

| Original Issue | Correction Made | Reason | Affected Section / Source |
|---|---|---|---|
| Mixed L0/L1/L3 evidence phrasing | Strict L0–L4 tags applied to every book & domain | Prevent overstating outline reads as chapter verification | §3, §4, §5, §6 (`INSPECTION_STATUS.md`) |
| Oversimplified `//` & `bool` claims | Clarified `//` operand-dependent return type & `bool` semantic distinction | Technical accuracy per Python Language Reference | §4.2 |
| No LG vs CP vs VD vs CV tagging | Added 5-class evidence legend (`[LG]`, `[CP]`, `[VD]`, `[CV]`, `[UR]`) | Stop generalizing CPython details as language guarantees | §4.1–4.2 |
| Planned vs Implemented conflated | Split into Research vs Identified vs Planned vs Implemented vs Deferred vs Excluded | True whole-library utilization accountability | §7 |
| Unpinned Python version mismatch | Documented CLI 3.11.2 vs Pyodide 3.13.2 vs docs 3.13 target | Prevent silent version drift in verification | §10 |
| Round 10 audit falsely flagged K16 copying | Preserved Round 13 C1 correction (1.3 teaches shallow copy) | Accuracy from first-hand lesson read | §4.2 (`91bbd12`) |

---

## 13. Remaining Decisions Requiring User Approval

1. **Edition mismatches (`B1`, `B2`, `B3`):** Supply approved editions (B1 3rd, B2 final 2nd, B3 3rd) **or** formally accept local copies with permanent version caveats.
2. **`B9` provenance hold:** Supply a lawful copy, confirm rights to the local copy, **or** leave `B9` permanently excluded.
3. **`B10` licence verification:** Approve verifying the CC BY licence from the author's repo before using beyond reference reading.
4. **Python version pin:** Approve **Python 3.13** as instructional/verification baseline aligned with `pyodide@0.29.5` (CPython 3.13.2).
5. **Next action gate:** Approve this consolidated source strategy, then authorize either **M01 P2 additive calibration** or **R2 (M02) L2/L3 chapter research**.

---

## 14. Final Readiness Assessment

- **Established (ready):** Multi-book architecture, L0–L4 inspection registry, M01 P1 pilot (`B5`/`B2`/`B7`/`B1` L3), labels-vs-boxes resolution, technical/evidence corrections, three-environment Python version diagnosis, zero-lesson-modification discipline.
- **Provisional (pending L2/L3):** All `B3`, `B4`, `B6`, `B8`, and `B10` chapter-level roles and M02–M11 source mappings.
- **Blocked / Restricted:** `B9` (provenance hold), `B10` (licence unverified), `B1`/`B2`/`B3` (edition mismatches).
- **Before curriculum approval:** User reviews and resolves §13 items 1–4.
- **Before lesson generation (per module):** Owner chapters for that module reach L2/L3 per §11 (`R1–R8`), verified against pinned Python 3.13 docs (`D1–D7`).
