# §13 Review — Lesson 1.2 Names & objects

Reviewer: author self-review + adversarial pass (not independent;
user acceptance is final). Date: 2026-12-27 · Target CPython 3.13.2;
machine verification on CPython 3.11.2.

## Checks performed

- [x] Objectives assessable; each covered by a check or lab.
- [x] Opening aliasing example, `del` example (labelled
      expected-error — final print must raise NameError), and both code
      blocks executed by `scripts/verify-lessons.py`.
- [x] Labs 1.2a/1.2b outputs verified exactly (LAB_CASES), including
      `a is b` True/False positions.
- [x] Memory visualisation truth model: structural invariants in
      `tests/viz-models.test.ts` (every name resolves to a modelled
      object; final state: `a`→o1 `[1, 2, 3, 4]`, `b`→o2 `[9, 9]`,
      distinct objects); final console executed in verify script.
- [x] Exercises: alias-tracing prediction, `==` vs `is` discrimination,
      type-belongs-to-object reasoning.
- [x] Misconceptions (5), concept links 1.1→1.2→1.3, review summary,
      official references (Data Model, Tutorial, Glossary) without
      fabricated locators.

## Adversarial pass

- "Assignment copies" — falsified by Lab 1.2a (`a is b` → True after
  `b = a`); lesson anticipates and refutes it explicitly.
- "Rebinding b alters a" — falsified by Lab 1.2b and Check 1.2a.
- `del` semantics: prose claims binding removal only; executed block
  confirms `a` prints normally after `del b` and `b` raises NameError.
- `id()` reuse warning included so the microscope isn't misread as API.

## Rubric (§13F)

| Criterion | Score |
|---|---|
| Accuracy /25 | 24 |
| Depth /20 | 19 |
| Completeness /20 | 19 |
| Clarity /15 | 14 |
| Examples /10 | 9 |
| Exercises /5 | 5 |
| References /5 | 4 |
| **Total /100** | **94** |

Critical errors: 0. Verdict: **PASS (author) — pending user acceptance.**
Limitation: browser-side lab execution unexercised in-sandbox (no
browser); warmup/queue behaviour needs the user's first real Run.
