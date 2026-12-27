# §13 Review — Lesson 1.3 Mutable & immutable

Reviewer: author self-review + adversarial pass (not independent;
user acceptance is final). Date: 2026-12-27 · Target CPython 3.13.2;
machine verification on CPython 3.11.2.

## Checks performed

- [x] Objectives assessable; mutation-vs-rebinding verdicts exercised
      in figure, 3 labs and 3 checks.
- [x] All fenced blocks executed: opening aliasing bug (prints
      `['gym', 'shop']`), `is`-with-literal block runs with tolerated
      SyntaxWarning (labelled expected-warning).
- [x] Labs verified: 1.3a (`+=` verdicts), 1.3b starting (buggy) output
      asserted in verify script — the fixed output is the learner's
      edit target, checked in-browser; 1.3c tuple-of-list mutation.
- [x] Mutation truth model invariants + final state in
      `tests/viz-models.test.ts` (nums/alias same object L1; count≠shadow
      after int `+=`); final console executed in verify script.
- [x] EqualityPlayground pairs verified: distinct equal lists
      (`is` False), alias (`is` True), separately constructed ints
      (`is` False — interning explicitly framed as implementation
      detail, never relied on).
- [x] Exercises across levels: list `+=`, string `+=` (transfer),
      `is None` selection. Misconceptions (5), shallow-copy caveat,
      references (Data Model, Simple statements, Tutorial
      datastructures, Glossary).

## Adversarial pass

- "`list +=` rebinds like `int +=`" — falsified by Lab 1.3a/Check 1.3a;
  lesson contrasts with `x = x + [..]` explicitly.
- "Tuple is fully immutable" — falsified by Lab 1.3c.
- "`x is 10` is safe if it prints True" — lesson explains interning as
  CPython detail + SyntaxWarning; executed block confirms warning.
- `__iadd__` prose was tightened during drafting to avoid claiming ints
  define `__iadd__` (fallback-to-`__add__` wording).

## Rubric (§13F)

| Criterion | Score |
|---|---|
| Accuracy /25 | 23 |
| Depth /20 | 19 |
| Completeness /20 | 19 |
| Clarity /15 | 14 |
| Examples /10 | 10 |
| Exercises /5 | 5 |
| References /5 | 4 |
| **Total /100** | **94** |

Critical errors: 0. Verdict: **PASS (author) — pending user acceptance.**
Minor dock: Check 1.3c's illustrative `fetch_something()` snippet is
pseudo-context (labelled in prompt) rather than runnable code.
Limitation: Lab 1.3b's fixed output can only be confirmed in a real
browser (no browser in sandbox).
