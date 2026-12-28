# Whole-Library Source Strategy — Canonical Document

**Status: DRAFT — AWAITING EXPLICIT USER APPROVAL.**

---

## Table of Contents

1. [Document Control and Approval Status](#1-document-control-and-approval-status)
2. [Executive Summary](#2-executive-summary)
3. [Scope and Source Strategy Principles](#3-scope-and-source-strategy-principles)
4. [Complete Source Inventory and Restrictions](#4-complete-source-inventory-and-restrictions)
5. [Inspection-Level Registry and Evidence Audit](#5-inspection-level-registry-and-evidence-audit)
6. [Book Specialization Matrix](#6-book-specialization-matrix)
7. [Book-to-Domain Contribution Matrix](#7-book-to-domain-contribution-matrix)
8. [Whole-Library Utilization Architecture](#8-whole-library-utilization-architecture)
9. [Practical Learning Source Map](#9-practical-learning-source-map)
10. [Cross-Source Synthesis and Conflict Resolution](#10-cross-source-synthesis-and-conflict-resolution)
11. [Technical Claim Verification Framework](#11-technical-claim-verification-framework)
12. [Python Version and Runtime Strategy](#12-python-version-and-runtime-strategy)
13. [Source Utilization and Accountability Matrix](#13-source-utilization-and-accountability-matrix)
14. [Research Roadmap](#14-research-roadmap)
15. [Coverage Methodology and Governance](#15-coverage-methodology-and-governance)
16. [Outstanding Decisions Requiring User Input](#16-outstanding-decisions-requiring-user-input)
17. [Approval Gates and Next Actions](#17-approval-gates-and-next-actions)
18. [Change Log and Historical Corrections](#18-change-log-and-historical-corrections)
19. [Appendices: Detailed Evidence and Coverage Tables](#19-appendices-detailed-evidence-and-coverage-tables)

---

## 1. Document Control and Approval Status

| Field | Value |
|---|---|
| **Canonical path** | `docs/sources/WHOLE_LIBRARY_SOURCE_STRATEGY.md` |
| **Date** | 2026-12-27 (Round 17 consolidation) |
| **Branch** | `arena/2282eea6-python-live` |
| **Approval status** | **DRAFT — AWAITING EXPLICIT USER APPROVAL** |
| **Predecessor commits** | `91bbd12` (Round 13 validation) · `9be5ec5` (Round 14 curriculum architecture) · `d0aae6c` (Round 15 whole-library plan + L1 outlines) · `a2e0f41` (Round 16 validation report) |
| **Original docs preserved** | All prior docs under `docs/sources/`, `docs/book-analysis/`, `docs/reviews/`, `docs/CURRICULUM_ARCHITECTURE.md`, and `SOURCE_STRATEGY_VALIDATION_REPORT.md` remain untouched for audit traceability. |
| **Development boundary** | Zero lessons generated/modified, zero M02/P2 development started, zero `CURRICULUM_ARCHITECTURE.md` edits, zero website code edits, zero full-text ingestion. |

**Stage separation:** (1) Source strategy validation (complete) ≠ (2) Source strategy approval (**pending**) ≠ (3) Curriculum architecture approval (**pending**) ≠ (4) Module-level research completion (M01 only; M02+ pending) ≠ (5) Lesson-development authorization (**not granted**).

---

## 2. Executive Summary

This document is the **single canonical, self-contained source strategy** for `PYTHON_LIVE`. It consolidates and reconciles all ten books (`B1–B10`), seven official documentation authorities (`D1–D7`), the L0–L4 inspection registry, the Round 13 P1 pilot and validation corrections (`91bbd12`), the Round 15 whole-library plan (`d0aae6c`), and the Round 16 validation report (`a2e0f41`).

**Key verified findings:**
- **No single primary textbook:** Each eligible book serves specialized, complementary roles matched to its actual inspected chapters — never forcing every book into every lesson.
- **Current inspection reality:** **Four books** (`B5`, `B2`, `B7`, `B1`) have **L3** chapter-level analysis covering the Module 01 boundary. **Five books** (`B3`, `B4`, `B6`, `B8`, `B10`) have **L1** full PDF-outline inspection only (0% chapter-read, 0% implemented in lessons). **One book** (`B9`) is **L0-blocked** under a provenance hold. **No book** has reached L4 full-book review.
- **Restrictions preserved:** Edition mismatches (`B1` 1st vs 3rd, `B2` Early Release vs final 2nd, `B3` 2nd vs 3rd), age caveats (`B4` 2013/Py 3.3, `B8` 2010/Py 3.1, `B6` 2020/Py 3.7), provenance hold (`B9`), and unverified licence (`B10`) remain strictly enforced.
- **Three-environment Python reality:** Local CLI sandbox runs **CPython 3.11.2**; the website executes **CPython 3.13.2 via `pyodide@0.29.5`** (`lib/pyodide.worker.ts`); the proposed instructional baseline is **Python 3.13** (pending user approval).
- **Technical accuracy enforced:** Language guarantees (`[LG]`), CPython details (`[CP]`), version-dependent behavior (`[VD]`), conventions (`[CV]`), and unresolved items (`[UR]`) are strictly separated.

---

## 3. Scope and Source Strategy Principles

1. **Whole-library intelligence over bibliography padding:** Every eligible book must contribute real educational value matched to its verified strengths — not merely appear in a reading list.
2. **Evidence before claims:** Only L2/L3-inspected chapters count as chapter-verified. L1 outlines confirm scope and candidate ownership only.
3. **Pedagogy vs verification:** Books teach mental models, debugging habits, practical problem-solving, and engineering judgement. Official documentation (`D1–D7`) verifies exact syntax, semantics, and version-pinned APIs — never replacing book pedagogy.
4. **Original synthesis:** Every explanation, lab, exercise, and project is independently authored. No book passages, structure, or exercises are copied.
5. **Honest restrictions & provenance:** A local PDF does not establish usage rights. Blocked/restricted sources remain blocked/restricted until legitimately resolved.

---

## 4. Complete Source Inventory and Restrictions

### 4.1 Books (`B1–B10`)

| ID | Approved Work | Local Copy in Repo | Match / Caveat | Eligibility |
|---|---|---|---|---|
| **B1** | *Python Crash Course*, 3rd ed. (No Starch, 2022/2023) | **1st ed.** (©2016, Py 2/3, 562 PDF pp.) | ❌ **Mismatch** | Eligible (caveated; no 3rd-ed. `pathlib`/`pytest`/VS Code claims) |
| **B2** | *Fluent Python*, 2nd ed. final (O'Reilly, 2022) | **Early Release** (©2021, 10×139 PDF pp.) | ⚠️ **Pre-final** | Eligible (caveated; verify vs final 2nd ed. or 3.13 docs) |
| **B3** | *Effective Python*, 3rd ed. (Addison-Wesley, 2024/2025, 125 items) | **2nd ed.** (90 items, Py ≤3.8, 469 PDF pp.) | ❌ **Mismatch** | Eligible after L2 (caveated; lacks Py 3.9–3.13 items) |
| **B4** | *Python Cookbook*, 3rd ed. (O'Reilly, 2013) | 3rd ed. (Py 3.3-era, 706 PDF pp.) | ✅ Match (**old**) | Eligible after L2 + D-check vs Py 3.13 |
| **B5** | *The Quick Python Book*, 4th ed. (Manning, 2025) | 4th ed. (Py 3.13, 585 PDF pp.) | ✅ **Exact match** | **Eligible — modern baseline** |
| **B6** | *Learning Scientific Programming with Python*, 2nd ed. (Cambridge, 2020) | 2nd ed. (Py 3.7-era, 571 PDF pp.) | ✅ Match (older APIs) | Eligible after L2 + upstream API check |
| **B7** | *Automate the Boring Stuff with Python*, 2nd ed. (No Starch, 2020) | 2nd ed. (594 PDF pp.) | ✅ Match | Eligible (**reject labeled-box metaphor**) |
| **B8** | *Python Programming for the Absolute Beginner*, 3rd ed. (Cengage, 2010) | 3rd ed. (Py 3.1-era, 480 PDF pp.) | ✅ Match (**very old**) | Eligible after L2 (teaching patterns only; D-check syntax) |
| **B9** | *Learning Python*, 5th ed. (O'Reilly, 2013) | 5th ed. (1,594 PDF pp., `it-ebooks.info` watermark) | ⚠️ **Provenance hold** | **BLOCKED** — do not inspect, cite, ingest, or use |
| **B10** | *Introduction to Scientific Computing in Python* (Johansson, 2016) | Lecture notes PDF (177 PDF pp., **no licence text**) | ⚠️ **Licence pending** | **RESTRICTED (reference-only)** until licence verified from author repo |

### 4.2 Authoritative Official Documentation (`D1–D7`)

| ID | Source | Canonical URL | Role |
|---|---|---|---|
| **D1** | Python Tutorial | `https://docs.python.org/3/tutorial/` | Beginner narrative baseline (e.g., ch.15 floating-point verified) |
| **D2** | Python Language Reference | `https://docs.python.org/3/reference/` | Exact syntax and language guarantees (`[LG]`) |
| **D3** | Built-in Functions & Types | `https://docs.python.org/3/library/builtins.html` | Builtin semantics verification |
| **D4** | Standard Library | `https://docs.python.org/3/library/` | Module/API verification (`pathlib`, `decimal`, `fractions`, `math`, `unittest`) |
| **D5** | Python Data Model | `https://docs.python.org/3/reference/datamodel.html` | Objects, identity, mutability, special methods (`__iadd__`, `__eq__`, `__hash__`) |
| **D6** | Python Developer's Guide | `https://devguide.python.org/` | CPython development, releases, version policy |
| **D7** | CPython Source & C-API Docs | `https://github.com/python/cpython` · `https://docs.python.org/3/c-api/` | Implementation-specific details (`[CP]`) |

---

## 5. Inspection-Level Registry and Evidence Audit

Exact definitions from `docs/book-analysis/INSPECTION_STATUS.md`:
- **L0:** Identity and edition verified against the copy of record (or blocked from further inspection).
- **L1:** Table of contents / PDF outline / structural outline inspected in the copy of record. **Does not mean chapters were read.**
- **L2:** Individual chapters inspected — read in context in the copy of record (exact chapters/sections listed).
- **L3:** Individual chapters analyzed in sufficient depth — concept-level written analysis exists. **Does not mean the entire book was read.**
- **L4:** Full book reviewed — complete read of the copy of record. **Achieved for NO book.**

| Book | Book-Level Max | Chapters / Sections Inspected | Evidence Available | Uninspected | Eligible? | Restrictions |
|---|---|---|---|---|---|---|
| **B1** | L3 (Ch.1–2) | Ch.1 (pp.1–18), Ch.2 (pp.19–36); L1 full | `B1-python-crash-course-1e-local.md` | Ch.3–11+ | Yes (caveated) | 1st ed. mismatch |
| **B2** | L3 (Ch.6) | Ch.6 (global PDF 324–359); L2 skim Ch.1 & Ch.3 hashing (PDF 150) | `B2-fluent-python-2e-ER.md` | Remaining chunks | Yes (caveated) | Early Release |
| **B3** | L1 | Full 9-ch. PDF outline (469 PDF pp.) | `/tmp/pilot/outlines_B3_B4_B6_B8_B10.txt` | All 9 chapters (text) | Pending L2 | 2nd ed. mismatch |
| **B4** | L1 | Full 11-ch. PDF outline (706 PDF pp.) | `/tmp/pilot/outlines_B3_B4_B6_B8_B10.txt` | All 11 chapters (text) | Pending L2 | Py 3.3 era |
| **B5** | L3 (Ch.2, 4, §5.6–5.8) | Ch.2, Ch.3 skim, Ch.4 full, §5.6–5.8; L1 full | `B5-quick-python-book-4e.md` | Ch.5 (rest), Ch.6–21 | Yes (baseline) | None |
| **B6** | L1 | Full 10-ch. + App. A outline (571 PDF pp.) | `/tmp/pilot/outlines_B3_B4_B6_B8_B10.txt` | All chapters (text) | Pending L2 | Py 3.7 APIs |
| **B7** | L3 (Ch.1) | Ch.1 full (pp.1–20); Ch.2 opening (pp.21–22); L1 full | `B7-automate-the-boring-stuff-2e.md` | Ch.2–20 | Yes (selective) | Reject box metaphor |
| **B8** | L1 | Full 12-ch. PDF outline (480 PDF pp.) | `/tmp/pilot/outlines_B3_B4_B6_B8_B10.txt` | All 12 chapters (text) | Pending L2 | Py 3.1 era |
| **B9** | **L0 (blocked)** | None (not relied on) | `SOURCE_INVENTORY.md` | Entire book | **No** | Provenance hold |
| **B10** | L1 (restricted) | Full 9-lecture outline (177 PDF pp.) | `/tmp/pilot/outlines_B3_B4_B6_B8_B10.txt` | All lectures (text) | **Reference-only** | Licence pending |

---

## 6. Book Specialization Matrix

| ID | Verified Specialization (L2/L3) | Provisional Specialization (L1 Only) | Blocked / Restricted | Unique Strengths | Edition / Version Risks |
|---|---|---|---|---|---|
| **B1** | Beginner entry, deliberate-error & traceback pedagogy, valid-typo drills | Collections, loops, functions, OOP, testing intro (Ch.3–11) | 3rd-ed. `pathlib`/`pytest`/VS Code | Approachable error-first teaching | 1st ed. (2016, Py 2/3) |
| **B2** | Data model, RHS-first, aliasing, `+=`, identity, hashing skim | Sequences, OOP idioms, iteration, concurrency | Final 2nd-ed. revisions | Runnable mechanism proofs | Early Release (2021) |
| **B3** | *(None yet)* | Pythonic idioms, functions, generators, OOP, robustness, testing | 3rd-ed. items (Py 3.9–3.13) | Prescriptive "do X, not Y, why" | 2nd ed. (≤Py 3.8) |
| **B4** | *(None yet)* | Data structures, text, numbers, iterators, I/O, OOP, meta, net | — | Problem–Solution–Discussion recipes | Py 3.3 era (2013) |
| **B5** | Modern conceptual backbone, names/objects, `del`/NameError, copying §5.6, type hints §4.4 | Collections, functions, files, modules, OOP (Ch.5–18, 20–21) | — | Most current book (2025, Py 3.13) | None |
| **B6** | *(None yet)* | Core Py, floats, plotting, Jupyter, NumPy, SciPy, pandas, App. A | — | Modern scientific text + worked solutions | Py 3.7 era (2020) |
| **B7** | Step-reduction eval traces, error-normal tone | Control flow, dicts, regex, files, validation, debugging | Box variable metaphor rejected | Task-driven automation pedagogy | Minor 2020 tool shifts |
| **B8** | *(None yet)* | Game-per-chapter arcs (Guess Number → Blackjack) | — | Motivational beginner project scaffolding | Py 3.1 era (2010) |
| **B9** | *(Blocked)* | *(Blocked)* | **Provenance hold** | *(Unassigned until hold resolved)* | Watermarked copy |
| **B10** | *(None yet)* | NumPy, SciPy, Matplotlib, SymPy, Fortran/C, HPC, git | **Licence unverified** | SymPy + HPC + C/Fortran interfacing | 2016 lecture notes |

---

## 7. Book-to-Domain Contribution Matrix

*(Tags: **V** = Verified L2/L3 · **P** = Provisional L1 · **R** = Restricted · **B** = Blocked · **N/A** = Not applicable)*

| Domain | Conceptual | Practical / Labs | Technical Mechanism | Professional Practice | Complementary | Status / Gaps |
|---|---|---|---|---|---|---|
| **M01 Execution, Names, Mutability** | B5 (**V**) | B7, B1 (**V**) | B2 (**V**) | B5 (**V**) | B8 (**P**) | Bytecode depth blocked (B9 **B**) |
| **M02 Numbers, Strings, Truth** | B5 (**V**); B6 (**P**) | B7 (**V**); B6, B8 (**P**) | B4 (**P**) | B3 (**P**) | B1 (**V**) | Float surprise: D1/D3 + E1–E8 |
| **M03 Collections & Copying** | B5 §5.6 (**V**), Ch.5/7 (**P**) | B7, B8, B1 (**P**) | B2 Ch.3/6 (**V**), Ch.2–3 (**P**) | B3, B4 (**P**) | B6 (**P**) | B3 misses 3.9–3.13 dict/typing |
| **M04 Control Flow** | B5 (**P**), B7 Ch.2 opening (**V**) | B8, B7, B1 (**P**) | B2, B3 (**P**) | B3 (**P**) | B6 (**P**) | `match` absent in B8/B3 |
| **M05 Functions & Scope** | B5 (**P**), B2 (**V**) | B7, B8, B1 (**P**) | B2 Ch.6 (**V**) | B3, B4 (**P**) | B6 (**P**) | K24 LEGB pending B5 Ch.9 L2 |
| **M06 Errors & Debugging** | B5 (**P**), B1 Ch.1–2 (**V**) | B7, B8 (**P**) | B3 (**P**) | B3 (**P**) | B1 (**P**) | Needs L2 reads |
| **M07 Files & Structured Data** | B5 (**P**) | B7, B8 (**P**) | B4 (**P**) | B5 (`pathlib`, **P**) | B1 (**P**) | B1 1st ed. predates `pathlib` |
| **M08 Modules & Packaging** | B5 (**P**) | B7 App. A–B (**P**) | B4 (**P**) | B5 (venv, **P**) | B6 (**P**) | Modern `pyproject.toml`/uv via D4 |
| **M09 Classes & Data Model** | B5 (**P**), B2 Ch.1 (**V** skim) | B8, B1 (**P**) | B2, B4 (**P**) | B3 (**P**) | B6 (**P**) | Verify dataclasses/typing vs 3.13 |
| **M10 Iteration & Generators** | B5, B2 (**P**) | B6 (**P**) | B4, B2 (**P**) | B3 (**P**) | N/A | Needs L2 reads |
| **M11 Testing & Quality** | B5 §4.4 (**V**), B3 (**P**) | B7, B1 (**P**) | B3 (**P**) | B3, B5 (**P**) | N/A | `pytest` via D4 (B1 is 1st ed.) |
| **Applied Scientific Python** | B6 (**P**) | B6 App. A (**P**), B10 (**R**) | B10 (**R**) | B6 (**P**) | N/A | B6 2020 APIs; B10 licence |
| **Advanced Electives** | B2, B3 (**P**) | B4 (**P**) | B2, B4 (**P**) | B3 (**P**) | B10 (**R**) | Py 3.13 free-threading/async via D4 |

---

## 8. Whole-Library Utilization Architecture

Each eligible book contributes where it is strongest under the flexible **five-role synthesis pattern**:

1. **Clear Entry & Mental Model:** `B5` (modern baseline), `B1`/`B7` (plain language), `B8` (motivational framing).
2. **Underlying Mechanism:** `B2` (data model, mutability, protocols), `B5` (§4.3, §5.6), `B6` (numerical stability).
3. **Practical Labs & Exercises:** `B7` (automation), `B4` (recipes), `B8` (game arcs), `B1` (deliberate errors), `B6` (worked solutions).
4. **Professional Engineering & Idioms:** `B3` (prescriptive items), `B5` (3.13 stdlib & type hints), `B4` (idiomatic recipes).
5. **Version-Pinned Verification:** `D1–D7` (Python 3.13 semantics and APIs).

Not every lesson uses all five roles or every book. Sources complement one another rather than competing as a single textbook.

---

## 9. Practical Learning Source Map

| Format | Books | Chapters / Level | Original Activity Type | Destination | Status |
|---|---|---|---|---|---|
| **Guided Coding Labs** | B5, B7, B6 | B5 Ch.2/4/§5.6 (L3), B7 Ch.1 (L3), B6 Ch.2/6 (L1) | Aliasing/copy labs, float labs, automation, NumPy | M01, M02, M07, Sci | M01 implemented; M02+ planned |
| **Predict-the-Output** | B7, B2 | B7 Ch.1 (L3), B2 Ch.6 (L3) | Eval traces, `+=` asymmetry, mutable defaults | M01, M04, M05, M10 | M01 implemented; M04+ planned |
| **Debugging Exercises** | B1, B7, B3 | B1 Ch.1–2 (L3), B7 Ch.11 (L1), B3 Ch.9 (L1) | Traceback anatomy, valid-typo bugs, bad-input | M01, M06, M11 | M01 partial; M06+ planned |
| **Progressive Drills** | B6, B5, B1 | B6 App. A (L1), B5/B1 (L3 M01) | Recognition → modification → creation | M02–M10 | M01 partial; M02+ planned |
| **Small Independent Tasks** | B4, B7 | B4 Ch.1–6 (L1), B7 Ch.9–10 (L1) | Recipe-inspired open problem briefs | M03, M07, M08 | Planned (post-L2) |
| **Integrated Projects** | B8, B1 | B8 Ch.3–9 (L1), B1 Ch.3–11 (L1) | Guess Number, Tic-Tac-Toe, Critter/Blackjack, Capstone | M04, M05, M09, M12 | Planned (post-L2) |
| **Realistic Scenarios** | B7, B3, B4 | B7 Ch.8–10 (L1), B3 Ch.8 (L1), B4 Ch.5–6 (L1) | Dirty CSV/JSON recovery, validation, refactoring | M06, M07, M11 | Planned (post-L2) |

---

## 10. Cross-Source Synthesis and Conflict Resolution

**Eight-step conflict-resolution protocol:** (1) Identify disagreement → (2) Check Python version → (3) Consult `D1–D7` → (4) Run executable experiment → (5) Separate `[LG]` from `[CP]` → (6) Flag `[VD]` → (7) Separate fact from `[CV]` → (8) Record resolution & evidence.

**Evidence labels:** **[LG]** Language guarantee · **[CP]** CPython implementation detail · **[VD]** Version-dependent behavior · **[CV]** Convention / best practice · **[UR]** Unresolved.

**Five advanced-content placement tiers:** (1) Core lesson · (2) Advanced section · (3) Professional application · (4) Dedicated advanced lesson · (5) Optional exploration / elective.

---

## 11. Technical Claim Verification Framework

Key verified/corrected claims reconciled from Round 13 & Round 16:

- **`//` (floor division) `[LG]`:** Does **not** always return `int`; returns `float` if either operand is `float` (e.g., `7.0 // 2 == 3.0`).
- **`bool` vs `int` `[LG]` + `[CV]`:** `bool` is a subclass of `int` (`isinstance(True, int) is True`), **not** semantically interchangeable in ordinary code.
- **Assignment `[LG]`:** Binds names; **never copies** objects (RHS evaluated first).
- **Aliasing & mutation `[LG]`:** Shared object mutations are visible through all aliases; rebinding only moves a label.
- **`is` vs `==` `[LG]` + `[CP]`:** `is` compares identity (use for `None`); `==` compares equality. Small-int/string interning is `[CP]`.
- **Tuple relative immutability `[LG]`:** Tuple references cannot change; referenced mutable elements inside a tuple can mutate.
- **`+=` `[LG]`:** Uses `__iadd__` if implemented (in-place on `list`), else `__add__` + rebinding (`int`/`str`/`tuple`).
- **Hashability `[LG]`:** Lifetime-stable hash + equality; required for dict keys/set members (M03).
- **Object lifetime & GC `[LG]` vs `[CP]`:** Unreachable objects may be collected; refcounting with immediate deallocation is `[CP]`.
- **Bytecode / execution `[CP]` + `[VD]`:** CPython compiles to bytecode for the PVM; exact bytecode is implementation- and version-specific.
- **Float representation `[LG]` / IEEE 754:** Base-2 floats cannot represent `0.1` exactly; verified via `D1` ch.15 + Round 13 E1–E8 experiments (M02).

---

## 12. Python Version and Runtime Strategy

Verified directly from the repository and sandbox:

| Environment | Verified Version | Role | Key Constraints |
|---|---|---|---|
| **Instructional baseline (proposed)** | **Python 3.13** | Curriculum target (pending user approval) | Matches `B5` 4th ed. & modern typing/`match` |
| **Website runtime** | **CPython 3.13.2 via `pyodide@0.29.5`** (`lib/pyodide.worker.ts`) | Browser execution worker | In-memory FS only, no raw OS network/sockets, WebAssembly sandbox |
| **Local CLI sandbox** | **CPython 3.11.2** (`python3 --version`) | Current shell checks | **Not equivalent to 3.13.2**; cannot independently validate 3.12/3.13 syntax, typing, or error messages |

Future verification of version-dependent claims must run on **Python 3.13 / Pyodide**, never solely on 3.11.2.

---

## 13. Source Utilization and Accountability Matrix

| Book | Research Utilization | Contribution Identified | Planned | Implemented | Deferred | Excluded |
|---|---|---|---|---|---|---|
| **B1** | Researched (L3 Ch.1–2; L1 full) | Error/traceback & typo pedagogy | M01–M05, M07, M09, M11 | **M01 (active)** | Ch.3–11 | 1st-ed. Py 2/3 & stale tools |
| **B2** | Researched (L3 Ch.6; L2 Ch.1/3) | RHS-first, aliasing, `+=`, identity, hashing | M01, M03, M05, M09–M10, Electives | **M01 (active)** | Sequences, OOP, async, meta | Pre-final unverified text |
| **B3** | L1 outline only | 90 engineering items | M02–M06, M09–M11, Electives | **0% (not implemented)** | All 9 chapters | 2nd-ed. cap at Py 3.8 |
| **B4** | L1 outline only | 11 recipe chapters | M02–M03, M05, M07–M10, Electives | **0% (not implemented)** | All 11 chapters | Obsolete Py 3.3 idioms |
| **B5** | Researched (L3 Ch.2/4/§5.6–5.8; L1 full) | Modern baseline, `del`, copying, type hints | M01–M11 | **M01 (active)** | Ch.5–18, 20–21 | None |
| **B6** | L1 outline only | Scientific stack + App. A | M02, M04–M05, M10, Applied Sci | **0% (not implemented)** | All chapters | None (verify 2020 APIs) |
| **B7** | Researched (L3 Ch.1; L2 Ch.2 open; L1 full) | Eval traces, error tone, automation | M01–M08, M11, Applied Auto | **M01 (active)** | Ch.2–20 | Labeled-box metaphor |
| **B8** | L1 outline only | Game-per-chapter arcs | M02–M09 | **0% (not implemented)** | Ch.1–12 | Py 3.1 syntax/API |
| **B9** | **Blocked (L0)** | None | Potential M01/M05/M08/M09 | **0% (blocked)** | Entire book | Provenance hold |
| **B10** | L1 outline only (**Restricted**) | SymPy, HPC, Fortran/C, git | Applied Sci / Electives | **0% (restricted)** | Entire set | Licence unverified |

---

## 14. Research Roadmap

No module enters lesson drafting until its owner chapters reach L2/L3 and are verified against `D1–D7`:

| Phase | Target | Required Chapters & Level | Docs & Technical Questions | Completion Criteria |
|---|---|---|---|---|
| **R1** | M01 P2 calibration | None beyond P1 pilot | Re-run Round 13 checks on Py 3.13/Pyodide | Experiments match 3.13.2 |
| **R2** | M02 numbers & types | B6 Ch.2, B5 Ch.3/6, B4 Ch.3, B3 Ch.1 (L2/L3) | D1 ch.15, D3; float surprise, `//`, `bool` | G4 closed with book+docs+experiments |
| **R3** | M03 collections | B5 Ch.5/7, B2 Ch.2–3, B3 Ch.2, B4 Ch.1, B7 Ch.4–5 (L2/L3) | D5 hashing, `copy.deepcopy`, `+=` slots | K15/K16/K17 verified |
| **R4** | M04 control flow | B5 Ch.8, B7 Ch.2, B8 Ch.3–4, B3 Ch.1/4 (L2/L3) | D2 `match` (3.10+), short-circuit | Modern syntax verified |
| **R5** | M05 functions & scope | B5 Ch.9, B3 Ch.3, B4 Ch.7, B7 Ch.3, B8 Ch.6 (L2/L3) | D2 LEGB, call-by-sharing, defaults | K24/K25 verified |
| **R6** | M06–M08 | B5 Ch.10–14, B7 Ch.8–11, B3 Ch.8–9, B4 Ch.5–6/10, B8 Ch.7 (L2/L3) | D4 `pathlib`, exceptions, `pyproject.toml` | Browser-FS caveats documented |
| **R7** | M09–M11 | B2 OOP/iter, B5 Ch.15/17, B3 Ch.4–5/9, B4 Ch.4/8, B8 Ch.8–9 (L2/L3) | D5 protocols, D4 `unittest`/`pytest` | Protocols & testing verified |
| **R8** | Applied Sci & Electives | B6 Ch.5–10/App. A, B10 (post-licence), B3 Ch.6–7, B4 Ch.9/11 (L2/L3) | Current NumPy/SciPy/pandas, asyncio | API freshness confirmed |

---

## 15. Coverage Methodology and Governance

- **Source hierarchy:** Official docs (`D1–D7`) for exact facts → Books (`B1–B10`) for pedagogy/examples/judgement → Executable experiments for runtime verification → CPython source/docs for `[CP]` internals.
- **Claim verification:** Record claim ID, original wording, `[LG]/[CP]/[VD]/[CV]/[UR]` tag, official doc ref, verified book chapter, executable experiment + Python version, result, and remaining uncertainty.
- **Legality & provenance:** Lawful access required; local presence ≠ usage rights; no DRM/paywall bypass; B9 hold and B10 licence check strictly enforced.
- **Originality:** Independent authoring of all explanations, examples, exercises, and projects.
- **Change control:** Preserve superseded conclusions explicitly (never silently overwrite).

---

## 16. Outstanding Decisions Requiring User Input

1. **Edition mismatches (`B1`, `B2`, `B3`):** Supply approved editions (B1 3rd, B2 final 2nd, B3 3rd) **or** formally accept local copies with permanent version caveats?
2. **`B9` provenance hold:** Supply a lawful copy, confirm rights to the local copy, **or** leave `B9` excluded?
3. **`B10` licence verification:** Authorize checking the CC BY licence text from the author's repository before using beyond reference reading?
4. **Python version baseline:** Formally approve **Python 3.13** as the instructional and verification baseline aligned with `pyodide@0.29.5` (CPython 3.13.2)?
5. **Next research stage:** After approving this strategy, proceed with **M01 P2 calibration** or **R2 (M02) L2/L3 chapter research**?

---

## 17. Approval Gates and Next Actions

**Current gate:** User review of `docs/sources/WHOLE_LIBRARY_SOURCE_STRATEGY.md` (**DRAFT — AWAITING EXPLICIT USER APPROVAL**).
No lesson generation, P2 edits, M02 development, or `CURRICULUM_ARCHITECTURE.md` changes begin until explicit approval is granted.

---

## 18. Change Log and Historical Corrections

| Round / Commit | Change / Correction | Reason |
|---|---|---|
| Round 13 (`91bbd12`) | Corrected K16 copying status (Lesson 1.3 teaches shallow copy), K6/K15/K18/K28 statuses, B1 citation precision | First-hand lesson audit superseded Round 10 claim |
| Round 14 (`9be5ec5`) | Created `CURRICULUM_ARCHITECTURE.md` (M01–M12 + electives) | Whole-curriculum target with M01 as quality-test slice |
| Round 15 (`d0aae6c`) | Completed L1 PDF-outline inspection of B3, B4, B6, B8, B10; created 7 planning docs | Establish honest library baseline |
| Round 16 (`a2e0f41`) | Consolidated validation report; added `[LG]/[CP]/[VD]/[CV]/[UR]`, corrected `//` & `bool`, documented CLI `3.11.2` vs Pyodide `3.13.2` | Technical accuracy & version honesty |
| Round 17 (this file) | Unified all strategy, inventory, matrices, accountability, roadmap, and validation into **one canonical file** | Single independently understandable source of truth |

---

## 19. Appendices: Detailed Evidence and Coverage Tables

- **Verified L3 pilot analysis files (preserved intact):** `docs/book-analysis/B5-quick-python-book-4e.md`, `docs/book-analysis/B2-fluent-python-2e-ER.md`, `docs/book-analysis/B7-automate-the-boring-stuff-2e.md`, `docs/book-analysis/B1-python-crash-course-1e-local.md`.
- **Verified L1 outline dump:** `/tmp/pilot/outlines_B3_B4_B6_B8_B10.txt` (2,165 lines).
- **Authoritative registry:** `docs/book-analysis/INSPECTION_STATUS.md`.
- **Round 13 validation & float plan (E1–E8):** `docs/reviews/P1-VALIDATION-P2-PLAN.md` and `docs/KNOWLEDGE_MAP.md`.
- **Verified external reference:** Python Tutorial ch.15 (`https://docs.python.org/3/tutorial/floatingpoint.html`, fetched 2026-12-27).
