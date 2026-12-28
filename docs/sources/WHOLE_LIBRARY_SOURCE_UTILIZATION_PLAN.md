# Whole-Library Source Utilization Plan

**Status:** Proposal for user review (Round 15, 2026-12-27) — **NOT user-approved.**
**Scope:** Multi-book educational architecture for `PYTHON_LIVE` covering all ten uploaded books (`B1–B10`) plus official documentation (`D1–D7`).
**Hard restrictions honored:** No lesson files written, rewritten, or modified. Existing P1 pilot findings and validation corrections (`91bbd12`) are preserved untouched. No book is claimed to be L4-reviewed.

## 1. Honest Current Situation

Before proposing how to use the full library, we establish the exact current state from [`SOURCE_INVENTORY.md`](SOURCE_INVENTORY.md) and [`INSPECTION_STATUS.md`](../book-analysis/INSPECTION_STATUS.md):

- **P1 Pilot covered selected chapters of only 4 books:**
  - `B5` (*The Quick Python Book*, 4th ed.): L3 on Ch.2, Ch.4, §5.6–5.8.
  - `B2` (*Fluent Python*, 2nd ed. **Early Release**): L3 on Ch.6; L2 skim on Ch.1 and Ch.3 hashing passage.
  - `B7` (*Automate the Boring Stuff*, 2nd ed.): L3 on Ch.1; Ch.2 opening.
  - `B1` (*Python Crash Course*, **local 1st ed.** despite filename): L3 on Ch.1–2.
- **L1 PDF-outline inspection completed in this round (Round 15) for 5 remaining books:**
  - `B3` (*Effective Python*, **local 2nd ed.**): full 9-chapter outline (469 PDF pp.).
  - `B4` (*Python Cookbook*, 3rd ed., 2013): full 11-chapter outline (706 PDF pp.).
  - `B6` (*Learning Scientific Programming with Python*, 2nd ed.): full 10-chapter + Appendix A outline (571 PDF pp.).
  - `B8` (*Python Programming for the Absolute Beginner*, 3rd ed., 2010): full 12-chapter outline (480 PDF pp.).
  - `B10` (*Introduction to Scientific Computing in Python*, 2016 lecture notes): full 9-lecture outline (177 PDF pp.).
  - **Honesty boundary:** L1 confirms structure and chapter scope only — it is **not** chapter-level content analysis (L2/L3).
- **Blocked / restricted sources:**
  - `B9` (*Learning Python*, 5th ed., 2013): **provenance hold** (`www.it-ebooks.info` watermarks). Not inspected or relied upon in this plan.
  - `B10` (Johansson notes, 2016): licence text absent from local PDF; reference-only until licence verified from author repo.
  - `B1` (1st ed.), `B2` (Early Release), `B3` (2nd ed.): **edition mismatches** preserved explicitly; claims must carry edition caveats until legitimate approved editions are provided or local editions formally accepted.
  - `B4` (2013, Python 3.3) and `B8` (2010, Python 3.1): **age caveats**; every API/syntax claim requires verification against `D1–D7` (Python 3.13 target).

## 2. Core Principle: No Single Primary Textbook

`PYTHON_LIVE` will **not** treat one book as the master textbook and the rest as bibliography footnotes. Instead, each book holds **specialized educational roles** matched to what its actual chapters do best:

1. **Conceptual clarity & modern baseline (`B5`, 4th ed. 2025):** Primary backbone for accurate, Python 3.13-current explanations across language mechanics, stdlib, OOP, and modules.
2. **Beginner pedagogy & progressive confidence (`B1`, `B7`, `B8`):** Plain-language entry, step-reduction traces, deliberate-error walkthroughs (`B1`/`B7`), and game-driven motivation (`B8`).
3. **Practical programming, labs & automation (`B7`, `B4`, `B8`, `B1`):** Real task-oriented scripts, cookbook recipes, debugging scenarios, and project arcs — embedded into **guided labs, predict-the-output challenges, and debugging exercises**, never reduced to theory citations.
4. **Python data model & deep mechanisms (`B2`):** Under-the-hood semantics (mutability, identity, protocols, descriptors, iteration, concurrency) introduced at the right mastery layer.
5. **Professional engineering & idiomatic judgement (`B3`, `B4`, `B5`):** "What to do and why", failure-mode prevention, robustness, testing, and idiomatic refactoring.
6. **Scientific & numerical computing (`B6`, `B10`):** Floating-point stability, NumPy, SciPy, Matplotlib, pandas, SymPy, and numerical problem-solving (Core M02 float gap + post-Core applied scientific track).
7. **Verification authority (`D1–D7`):** Exact syntax, semantics, and version-pinned API truth — **never** a substitute for pedagogical explanation from books.

## 3. Document Set Produced in This Phase

All seven required planning and accountability artifacts live in `docs/sources/`:

| Document | Purpose |
|---|---|
| `WHOLE_LIBRARY_SOURCE_UTILIZATION_PLAN.md` | This master plan: honest baseline, principles, governance |
| `BOOK_SPECIALIZATION_MATRIX.md` | Independent profile & educational role(s) of each book (`B1–B10`) |
| `BOOK_TO_DOMAIN_CONTRIBUTION_MATRIX.md` | Domain-by-domain mapping across all Core + Applied domains |
| `CROSS_SOURCE_SYNTHESIS_STRATEGY.md` | Multi-book lesson-design rules & conflict-resolution protocol |
| `PRACTICAL_LEARNING_SOURCE_MAP.md` | How practical/project books drive labs, exercises, debugging & projects |
| `SOURCE_UTILIZATION_COVERAGE_MATRIX.md` | Accountability ledger: status, destinations, utilization, unused value |
| `SOURCE_RESEARCH_ROADMAP.md` | Phased L2/L3 research schedule before each module is built |

## 4. Governance & Approval Gate

- **No lesson development** begins under this plan until the user explicitly approves it.
- Curriculum architecture ([`CURRICULUM_ARCHITECTURE.md`](../CURRICULUM_ARCHITECTURE.md)) remains the proposed M01–M12 spine; recommended refinements triggered by this whole-library analysis are presented separately in `SOURCE_RESEARCH_ROADMAP.md` §4 for user approval.
- Module 01's three lessons remain the **quality-test / calibration slice**.
