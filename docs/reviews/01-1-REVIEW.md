# §13 Review — Lesson 1.1 Running programs

Reviewer: author self-review + adversarial pass (not an independent
reviewer; user acceptance remains the final authority — this report
claims only the checks that were actually performed).
Date: 2026-12-27 · Python target 3.13.x (Pyodide 0.29.5 / CPython 3.13.2);
machine verification run on CPython 3.11.2 (semantics identical here).

## Checks performed

- [x] Objectives assessable and each exercised (predict-order, None,
      error-timing checks map 1:1 onto the four objectives).
- [x] Every ```python block executed: blocks 1 clean; block 2
      (NameError demo) and block 3 (SyntaxError demo) fail as labelled
      (`scripts/verify-lessons.py`, 17/17 overall).
- [x] Lab 1.1a/1.1b starter outputs match `expectedOutput` exactly
      (LAB_CASES in verify script).
- [x] Visualisation truth model: final console asserted in
      `tests/viz-models.test.ts` and executed in verify script
      (`execution-1-1`).
- [x] Exercises: 2 prediction + 1 function-semantics + 1
      error-classification (transfer). Feedback explains, never bare.
- [x] Misconceptions section present (5 entries); concept-relationship
      links to 1.2 stated; review summary present.
- [x] References: official Tutorial, `print` builtin docs, Glossary —
      no fabricated page/section numbers used.

## Adversarial pass (attempts to falsify)

- "Syntax error on last line still prints line 1" — tested: CPython
  compiles the whole module first; block 3 exits non-zero with no
  stdout. Claim stands.
- "print(print()) nested is an error" — tested: prints value then
  `None`. Claim stands; used as Check 1.2.
- REPL-vs-script nuance: prose explicitly scopes expression echo to the
  REPL so the script model isn't overgeneralised.

## Rubric (§13F)

| Criterion | Score |
|---|---|
| Accuracy /25 | 24 |
| Depth /20 | 18 |
| Completeness /20 | 19 |
| Clarity /15 | 14 |
| Examples /10 | 9 |
| Exercises /5 | 5 |
| References /5 | 4 |
| **Total /100** | **93** |

Critical errors: 0. Verdict: **PASS (author) — pending user acceptance.**
Known limitation: browser execution (Pyodide) not yet exercised in a real
browser in-sandbox (no browser available); user testing is the check.
