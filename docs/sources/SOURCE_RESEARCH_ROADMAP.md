# Source Research Roadmap & Architecture Refinements

**Status:** Draft for user review (Round 15, 2026-12-27) — **NOT approved.**

## 1. Phased L2/L3 Research Schedule (Before Each Module Build)

No module may enter lesson drafting until its owner chapters reach L2/L3 and its edition/age caveats are verified against `D1–D7` (Python 3.13):

| Phase | Target Modules | Priority Chapter Inspections (L2 → L3) | Key Verification Goals |
|---|---|---|---|
| **R1 (Next)** | M01 (P2 calibration) | None required beyond existing P1 pilot (`B5`, `B2`, `B7`, `B1`) | Re-run Round 13 validation experiments on Python 3.13 / Pyodide |
| **R2** | M02 (Values & types) | `B6` Ch.2 (floating-point treatment) · `B5` Ch.3/Ch.6 · `B4` Ch.3 (numbers) · `B3` Ch.1 (Pythonic types) | Close G4 float gap with book+docs+experiments; confirm `B4` 3.3 recipes |
| **R3** | M03 (Collections) | `B5` Ch.5 & Ch.7 (§7.4 hashing) · `B2` Ch.2–3 · `B3` Ch.2 · `B4` Ch.1 · `B7` Ch.4–5 | Close K17 hashing, K16 deep copy, K15 `+=` slots |
| **R4** | M04 (Control flow) | `B5` Ch.8 · `B7` Ch.2 · `B8` Ch.3–4 (game loops) · `B3` Ch.1/Ch.4 | Check `match`/3.10+ updates absent in `B8`/`B3` |
| **R5** | M05 (Functions & scope) | `B5` Ch.9 (§9.3–9.4) · `B3` Ch.3 · `B4` Ch.7 · `B7` Ch.3 · `B8` Ch.6 (Tic-Tac-Toe) | Formalize K24 scope/LEGB + K25 parameter semantics |
| **R6** | M06–M08 | `B5` Ch.10–14 · `B7` Ch.8–11 · `B3` Ch.8–9 · `B4` Ch.5–6 & Ch.10 · `B8` Ch.7 | Modern `pathlib`, `pyproject.toml`, error-handling idioms |
| **R7** | M09–M11 | `B2` OOP & iteration chapters · `B5` Ch.15/17 · `B3` Ch.4–5 & Ch.9 · `B4` Ch.4 & Ch.8 · `B8` Ch.8–9 | Protocols, generators, testing (`pytest` via `D4` since `B1` is 1st ed.) |
| **R8** | Applied Sci / Electives | `B6` Ch.5–10 & App. A · `B10` (only after licence check) · `B3` Ch.6–7 · `B4` Ch.9 & Ch.11 | Verify 2020/2016 scientific APIs against current NumPy/SciPy/pandas |

## 2. Legitimate Resolution Needed for Restricted Sources

- **`B9` (*Learning Python*, 5th ed.):** User either provides a lawful copy or confirms rights to the local copy; until then, remains L0-blocked.
- **`B1` (3rd ed.), `B2` (final 2nd ed.), `B3` (3rd ed.):** User decides whether to supply the approved editions or formally accept local editions with version caveats recorded permanently.
- **`B10` (Johansson notes):** Verify CC BY licence text from the author's repository before any use beyond reference reading.

## 3. Recommended Refinements to `CURRICULUM_ARCHITECTURE.md`

*(Presented separately — not applied yet, awaiting user approval.)*

1. **Add `B8` game-project arcs explicitly** as optional/core practical labs in M04 (Guess My Number), M05 (Tic-Tac-Toe), and M09 (Critter/Blackjack) once L2-verified.
2. **Add `B6` Appendix A + Ch.2** to M02's source list so scientific floating-point and worked numeric drills are integrated early.
3. **Add `B3` Ch.8–9** (robustness/performance/testing) to M06 and M11 source lists alongside `B5`/`B7`.
4. **Add `B4` Ch.5–6 & Ch.10** to M07 and M08 for deeper encoding/I/O/packaging recipes (with 3.13 verification).
