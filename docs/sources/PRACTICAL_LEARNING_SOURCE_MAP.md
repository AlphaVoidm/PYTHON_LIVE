# Practical Learning Source Map

**Status:** Draft for user review (Round 15, 2026-12-27) — **NOT approved.**

## Principle

Practical and project-oriented books (`B7`, `B1`, `B8`, `B4`, `B6`) must **not** be reduced to theoretical footnotes. Their chapters directly power our seven hands-on learning formats.

| Learning Format | Primary Source Owners | Concrete Mapping to Curriculum Modules |
|---|---|---|
| **Guided Coding Laboratories** | `B5` (verified M01), `B7`, `B6` (worked listings) | M01 (`B5` aliasing/copy labs); M02 (`B6` numeric/float labs); M03 (`B7` collections); M07 (`B7` file/CSV/JSON automation); Applied Sci (`B6` NumPy/SciPy/pandas) |
| **Predict-the-Output Challenges** | `B7` (step-reduction traces), `B2` (mechanism proofs) | M01 (expression eval, aliasing, `+=` asymmetry); M04 (short-circuit Boolean traces); M05 (mutable-default & scope predictions); M10 (lazy generator exhaustion) |
| **Debugging Exercises** | `B1` (deliberate-error walkthroughs & valid typos), `B7` (Ch.11), `B3` (Ch.9) | M01 (NameError / traceback anatomy); M06 (try/except, validation, traceback workflow); M11 (systematic debugging, assertions) |
| **Progressive Programming Exercises** | `B6` (App. A solutions), `B5`, `B1` | M02–M10 end-of-lesson graduated drills (recognition → modification → creation) |
| **Small Independent Tasks** | `B4` (recipes reformulated as open problems), `B7` (automation micro-tasks) | M03 (data-structure transformations); M07 (parsing/encoding scripts); M08 (CLI tools with `argparse`) |
| **Integrated Projects** | `B8` (game-per-chapter arcs: Guess My Number, Hangman, Tic-Tac-Toe, Trivia, Critter, Blackjack), `B1` | M04 (number-guessing loop); M05 (Tic-Tac-Toe function decomposition); M09 (Critter/Blackjack OOP state modeling); M12 (Capstone) |
| **Realistic Problem-Solving Scenarios** | `B7` (Ch.8 validation, Ch.9–10 files), `B3` (Ch.8 robustness), `B4` (Ch.5–6 I/O) | M06 (malformed input handling); M07 (dirty CSV/JSON recovery); M11 (refactoring legacy code with test net) |

*Note: Only `B5` (Ch.2/4/§5.6), `B2` (Ch.6), `B7` (Ch.1), and `B1` (Ch.1–2) are L3-verified today. All `B3`, `B4`, `B6`, and `B8` mappings above are provisional L1 outline assignments pending chapter-level inspection before each module is built.*
