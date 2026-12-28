# Cross-Source Synthesis Strategy

**Status:** Draft for user review (Round 15, 2026-12-27) — **NOT approved.**

## 1. Objective

Combine the complementary strengths of the whole library into **one original, coherent curriculum** — never concatenating book chapters, never copying textbook structure, and never forcing learners to jump between disconnected metaphors.

## 2. Five-Role Lesson Synthesis Pattern

For every major concept, a lesson draws from up to five distinct functional roles (only where each genuinely adds value — never forcing every book into every lesson):

1. **Clear Entry & Mental Model** — beginner-accessible framing (`B5` modern baseline, `B1`/`B7` plain language, `B8` motivation where helpful).
2. **Underlying Mechanism** — exact object/data-model behavior (`B2` Ch.6/data model, `B5` §4.3/§5.6; `B6` for numerical stability).
3. **Practical Lab & Exercises** — runnable labs, step-reduction traces, debugging, and progressive tasks (`B7`, `B4`, `B8`, `B1`, `B6` App. A).
4. **Professional Engineering & Idioms** — "what to do and why", failure prevention, type hints, tests (`B3`, `B5`, `B4`).
5. **Version-Pinned Verification (`D1–D7`)** — confirms Python 3.13 syntax, builtins, stdlib APIs, and exact edge cases. **Official docs verify facts; books supply pedagogy.**

## 3. Conflict-Resolution Protocol

When two sources disagree (e.g., variable-as-box in `B7` vs variable-as-label in `B5`/`B2`, or 2010–2016 idioms in `B8`/`B4`/`B10` vs Python 3.13 in `B5`):

1. **Check Python version** against `D1–D7` (Python 3.13 target). Newer accurate semantics win over stale edition phrasing.
2. **Run a live experiment** on Python 3.13 / Pyodide to prove runtime behavior before writing a single claim.
3. **Preserve pedagogical accuracy over simplification** — if a beginner metaphor breaks on aliasing, mutation, or copying (like `B7`'s labeled-box model), **reject the metaphor** while keeping that book's valid strengths (e.g., `B7`'s eval traces and error tone).
4. **Document the resolution** in the concept's matrix entry and lesson source-contribution note.

## 4. Layering Advanced Knowledge Honestly

Advanced material from `B2`, `B3`, `B4`, `B6`, and `B10` is **never discarded** just because Core starts at beginner level. Each advanced concept is explicitly placed in one of five tiers:

- **Core lesson** — when the mechanism prevents a real beginner misconception (e.g., RHS-before-binding and aliasing from `B2` Ch.6).
- **Advanced section** — optional collapsible/marked depth inside a core lesson (e.g., tuple slot `+=` nuance).
- **Professional application** — idiomatic trade-offs & engineering habits (e.g., `B3` items, `B5` §4.4 type hints).
- **Dedicated advanced lesson** — later core modules (e.g., M09 OOP protocols, M10 generators).
- **Optional exploration / Electives** — post-Core (e.g., metaclasses, C/Fortran interfacing, weakrefs/GC).
