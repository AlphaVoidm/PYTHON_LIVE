# B7 — *Automate the Boring Stuff with Python*, 2nd Edition (Al Sweigart)

**Pilot analysis (Round 13, Module 01→02 boundary).** Inspection levels:
L0 ✅ · L1 ✅ · L2 ✅ (Ch.1) · L3 ✅ (Ch.1) · L4 ❌.
See [`INSPECTION_STATUS.md`](INSPECTION_STATUS.md).

## Bibliographic identity (copy of record)

- Author: Al Sweigart. Publisher: No Starch Press, 2nd Edition (2020),
  print ISBN-13 9781593279929 — **matches the approved edition**; covers
  Python 3.x (`SOURCE_INVENTORY.md` B7). Licence text for this edition
  **unverified** (inventory) — used here as reference copy only, original
  synthesis only.
- Local copy: single PDF, 594 PDF pp. Page citations below are **printed
  pages** (visible in extraction headers) with PDF pages where useful.

## Inspection record (this analysis)

| Sections | Pages | Depth |
|---|---|---|
| Brief contents + Contents in Detail (start) | PDF pp.9–22 | Read (L1) |
| Ch.1 "Python Basics" (full) | printed pp.1–20 (PDF pp.45–64) | Read in full; **analyzed (L3)** |
| Ch.2 opening ("Program Execution" context) | printed pp.21–22 (PDF pp.63–64) | Inspected (skim) |

Ch.2–20 and appendices **uninspected** for this pilot.

## Complete TOC (chapter level, from brief contents PDF p.9–10)

Part I *Python Programming Basics*: 1 Python Basics · 2 Flow Control ·
3 Functions · 4 Lists · 5 Dictionaries and Structuring Data · 6 Manipulating
Strings — Part II *Automating Tasks*: 7 Pattern Matching with Regular
Expressions · 8 Input Validation · 9 Reading and Writing Files ·
10 Organizing Files · 11 Debugging · 12 Web Scraping · 13 Working with
Excel Spreadsheets · … · 19 Manipulating Images · 20 Controlling the
Keyboard and Mouse · Appendices A (installing modules) · B (Running
Programs) · C (practice answers). (Middle brief-contents entries elided in
extraction; chapter-level structure verified, not every subsection.)

## Chapter 1 analysis — "Python Basics" (printed pp.1–20)

Structure: REPL-first ("type into the interactive shell… you'll remember
the things you do"), expressions → operators/precedence → data types →
string operators → variables → first program → line-by-line dissection →
summary → practice questions.

- **Expressions (printed pp.4–6):** "Expressions consist of values and
  operators, and they can always evaluate (that is, reduce) down to a
  single value"; a lone value is an expression evaluating to itself.
  Evaluation shown as **step-by-step reduction traces** (printed p.6 and
  p.18) — repeated small-step rewriting of nested expressions until one
  value remains. Precedence table (Table 1-1) with left-to-right rules.
  Grammar analogy (English sentence vs scrambled sentence) motivates
  SyntaxError; `5 +` and `42 + 5 + * 2` shown with caret location.
  "ERRORS ARE OKAY!" callout (printed p.4): errors framed as safe and
  normal; error text searchable online (nostarch.com list pointer).
- **Data types (printed p.7):** "A data type is a category for values, and
  every value belongs to exactly one data type"; int/float/str table;
  `42` vs `42.0` distinction. String-literal error shown as
  `SyntaxError: EOL while scanning string literal` — **pre-3.10 wording**
  (current Python: "unterminated string literal").
- **Operator meaning depends on types (printed pp.7–8):** `+` addition vs
  concatenation; `*` multiplication vs replication; TypeErrors for mixed
  operands quoted in full (`'Alice' + 42`, `'Alice' * 'Bob'`,
  `'Alice' * 5.0`) with "ungrammatical" framing. Chapter's best boundary
  idea: *the same symbol, different behaviour, decided by the values*.
- **Variables (printed pp.9–11):** ⚠️ **Box model taught explicitly:**
  "A variable is like a box in the computer's memory where you can store a
  single value"; "labeled box" figure (Fig. 1-1); assignment = "store";
  re-assignment "overwrites", "old value is forgotten" (Fig. 1-2). Naming
  rules + case sensitivity + valid/invalid table (Table 1-3, printed p.11).
  Author openly prefers camelCase over PEP 8 underscores (quoted PEP 8
  "foolish consistency" line in self-defence).
- **First program + dissection (printed pp.11–18):** `hello.py` (print/
  input/len/str/int/float tour); shell-vs-editor distinction by `>>>`;
  "When there are no more lines of code to execute, the Python program
  terminates" (printed p.13) — sequential top-to-bottom model;
  Python Tutor pointer for step-through visualisation. Dissection explains
  each line's *role*; conversion chain `str(int(myAge) + 1)` traced stage
  by stage (printed p.18). **Identity/equality seed:** "TEXT AND NUMBER
  EQUIVALENCE" (printed p.17): `42 == '42'` False, `42 == 42.0` True —
  equality across int/float stated without identity vocabulary.
- **Assessment (printed pp.19–20):** 10 practice questions mixing
  recall ("Name three data types"), discrimination ("expression vs
  statement", Q5), prediction after code (`bacon + 1` leaves `bacon`
  unchanged, Q6), error diagnosis+fix (Q10). Q6 is a genuine
  evaluate-vs-assign probe.

## Author's particular strengths

1. **Evaluation made visible:** repeated reduction traces teach *how
   expressions compute* better than any pilot source; directly reusable
   as a visualisation pattern for Lesson 1.1.
2. **Error normalisation + reading:** full TypeError tracebacks quoted
   and paraphrased in plain language; "print() isn't causing that error —
   the expression is" (printed p.15) locates faults precisely.
3. **Type-dependent operator semantics** introduced by experiment, not
   table-first (printed pp.7–8).
4. **Practice questions that probe the model** (Q5 statement/expression,
   Q6 no-assignment-no-change), not only recall.

## Limitations / outdated material

- **Box model is wrong for Python** (printed pp.9–10) and directly
  contradicts B5 §4.3 and B2 Ch.6. If B7 examples are ever adapted, the
  box language must be removed/replaced (our anti-box lesson stance).
  The "old value is forgotten" phrasing also misleads for aliasing cases
  the book doesn't treat until lists (Ch.4, uninspected).
- No identity/`is`, no aliasing, no mutability in Ch.1 — variables are
  single-value boxes; reassignment is the only dynamics.
- Version staleness: screenshot shows **Python 3.7.0b4 (2018)** (printed
  p.12); Mu editor workflow; `EOL while scanning string literal` message
  superseded in 3.10; camelCase house style contra PEP 8 (acknowledged).

## Contribution beyond the other pilot sources

B7 contributes the **evaluation-trace technique** and the
**errors-are-normal error-reading pedagogy** at beginner level, plus the
int/float equality seed (`42 == 42.0`). It is the weakest pilot source on
the names/objects model itself (box metaphor) — its value to M01 is in
*how code runs and fails*, not in *what a variable is*. Cross-source
disagreement (box vs label) is resolved by execution evidence: B5's and
B2's aliasing experiments are inexplicable under boxes; B7 offers no
counter-experiment, only the analogy.

## Prerequisites / relationships (as the author presents them)

Ch.1 assumes nothing (REPL from zero) → Ch.2 flow control (Boolean values,
"Program Execution" section, printed p.28 per contents — skimmed opening
only) → Ch.3 functions → Ch.4 lists (first mutation/aliasing exposure,
uninspected). For our map: B7 sequencing front-loads *operations* and
defers *objects* — the inverse of B5/B2, where names/objects precede
extended operations.
