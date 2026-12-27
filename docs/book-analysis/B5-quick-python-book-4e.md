# B5 — *The Quick Python Book*, Fourth Edition (Naomi Ceder)

**Pilot analysis (Round 13, Module 01→02 boundary).** Inspection levels:
L0 ✅ · L1 ✅ · L2 ✅ (chapters below) · L3 ✅ (chapters below) · L4 ❌.
See [`INSPECTION_STATUS.md`](INSPECTION_STATUS.md).

## Bibliographic identity (copy of record)

- Author: Naomi Ceder. Publisher: Manning Publications.
- Edition: **Fourth Edition (2025)**, ISBN-13 9781633436336 — **matches the
  approved edition** (verified against copyright page; `SOURCE_INVENTORY.md` B5).
  Foreword by Luciano Ramalho. Updated for Python 3.13 (publisher).
- Local copy: `the-quick-python-book-fourth-edition/the-quick-python-book-fourth-edition.pdf`,
  585 PDF pages. Most current source in the set.

## Inspection record (this analysis)

| Sections | Local-copy pages | Depth |
|---|---|---|
| Contents (complete) | PDF pp.8–19 | Read (L1) |
| Ch.2 "Getting started" §2.1–2.5 | PDF pp.43–55 (printed pp.11–23) | Inspected; §2.3–2.4 analyzed |
| Ch.3 "The quick Python overview" | PDF pp.56–74 (printed pp.24–42) | Headings + §3.2 skim; not written up as L3 |
| Ch.4 "The absolute basics" §4.1–4.11 | PDF pp.77–92 (printed pp.45–60) | Read in full; §4.3, §4.5–4.9 analyzed |
| Ch.5 §5.6–5.8 (nested lists/deep copies, tuples, sets) | PDF pp.107–115 (printed pp.75–83) | Read; §5.6 analyzed |

Everything else in the book (Ch.5 §5.1–5.5, Ch.6–24, appendices) is
**uninspected** for this pilot.

## Complete table of contents (chapter level, from contents pages)

Part 1 *Starting out* (printed p.1): 1 About Python · 2 Getting started ·
3 The quick Python overview —
Part 2 *The essentials* (printed p.43): 4 The absolute basics · 5 Lists,
tuples, and sets · 6 Strings · 7 Dictionaries · 8 Control flow · 9 Functions ·
10 Modules and scoping rules · 11 Python programs · 12 Using the filesystem ·
13 Reading and writing files · 14 Exceptions —
Part 3 *Advanced language features* (printed p.307): 15 Classes and OOP ·
16 Regular expressions · 17 Data types as objects · 18 Packages ·
19 Using Python libraries —
Part 4 *Working with data* (printed p.409): 20 Basic file wrangling ·
21 Processing data files · 22 Data over the network · 23 Saving data ·
24 Exploring data. (Appendices follow Ch.24; not enumerated here.)

## Chapter analyses (boundary-relevant)

### Ch.2 Getting started (§2.3–2.4 analyzed)

- **Concepts:** running code in an environment (here: Colab/Jupyter);
  cells vs scripts; reading error output (error location caret, exception
  name, explanation line); `help()` two modes and `help(x)` targeted mode;
  `dir()` exploration (§2.4, printed p.19).
- **Teaching strengths:** §2.3.2 "Dealing with errors in Jupyter" (printed
  p.18) walks a deliberate syntax error and names the three things to look
  for (where, what problem, exception name) — and adds a professional caution
  about auto-fix suggestions ("examine the suggested fix carefully").
  §2.4 turns help/dir into self-study tools — exactly the "know where to
  investigate" competency the curriculum targets.
- **Limitations for us:** environment-bound (Colab notebooks); Jupyter cell
  semantics differ from scripts (last-expression echo, `Out[]` prompts).
  Its model of "running" is tool-specific; script execution is covered
  later (Ch.11, uninspected).

### Ch.4 The absolute basics (§4.3, §4.5–4.9 analyzed) — core boundary chapter

- **§4.3 Variables and assignments (printed pp.47–49)** — the standout
  boundary treatment among the pilot books:
  - Opens by naming the misconception: "Variables in Python: Buckets or
    labels?" — container/bucket model declared *inaccurate* for Python
    (reasonable for C), replaced with **labels/tags referring to objects in
    a namespace**; any number of labels can refer to one object; changing
    the object shows through every label.
  - Minimal pair of experiments: list aliasing (`a=[1,2,3]; b=a; c=b;
    b[1]=5` → all show `[1,5,3]`) then the immutable contrast
    (`a=1; b=a; c=b; b=5` → `1 5 1`), with explicit explanation that
    rebinding `b` to the int object 5 leaves `a,c` on the old object —
    i.e. **mutation vs rebinding taught by contrast**, the exact 1.3
    distinction, from the names side.
  - Type belongs to the object: `x="Hello"` then `x=5` legal; abuse warning
    (confusing code) — professional judgement included.
  - `del` deletes the *variable/name*, "but not necessarily the object";
    printed-after-`del` produces **NameError**; the traceback is then
    dissected (arrow, exception name, last-line explanation; both Jupyter
    and plain-script formats shown) — error-reading taught in situ.
  - Assignment basics: no declaration, no semicolon, created-on-first-assignment,
    case-sensitive names, naming rules.
  - *Not present:* identity/`is`/`id()` vocabulary; hashing; copying.
- **§4.5 Expressions (printed p.52):** precedence, `/` always float in
  Python 3, `//` for integer division; "Try this" precedence experiments.
  Brief but correct; numbers-as-objects treatment is in §4.7.
- **§4.7 Numbers (printed pp.53–57):** four numeric kinds (int, float,
  complex, bool); **arbitrary-precision integers** ("unlimited range,
  restricted only by resources") with big-int multiplication examples;
  `/`→float vs `//`→floor-int rules; float contagion; explicit
  conversions `int()`/`float()` incl. truncation; bool "behave identically
  to 1 and 0 except for their string representations" (printed p.54) —
  the seed of `bool` as int subclass, discontinued there.
- **§4.8 The None value (printed p.57):** singleton ("only one instance…
  all references to None point to the same object"), placeholder use,
  implicit `None` return. Identity language used correctly here ("all
  references point to the same object") without naming `is`.
- **§4.4 Type hints (printed pp.50–52):** optional, static checkers only,
  progressive typing, explicit *why-not* list incl. "leave working code
  alone" — good professional framing; deferred-topic material for us.
- **§4.6 Strings (printed pp.52–53):** quoting/escapes/triple-quotes;
  detail deferred to Ch.6 by the author herself — a clean deferral model.

### Ch.5 §5.6 Nested lists and deep copies (printed pp.75–76) — analyzed

- Nested-list aliasing worked example: `nested=[0]; original=[nested,1]`;
  mutation visible through both names; rebinding `nested=[2]` breaks the
  connection — the name/object lesson re-applied one level deep.
- **Copying taught here, in place:** `original[:]` shallow copy
  ("probably what you want most of the time") vs `copy.deepcopy` for
  nested mutables, including the surprise case (shallow copy shares the
  inner list). This is the earliest complete copying treatment in B5's
  sequence — but note B5 places it in Ch.5 (lists), *after* Ch.4's
  variables, i.e. copying is a lists-chapter topic, not a names-chapter one.

### Ch.3 synopsis (skimmed, not L3)

§3.2 gives one-to-three-page type synopses (numbers with big-int/float
examples §3.2.1; lists/tuples/strings/dicts/sets/files). Function: a
reference map, not first teaching. Useful to us as a *consolidation*
pattern, not a source of first explanations.

## Author's particular strengths

1. **Misconception-first naming:** §4.3 is titled against the bucket model
   and refutes it experimentally before building the label model.
2. **Contrast-pair pedagogy:** mutable aliasing vs immutable rebinding in
   adjacent mini-experiments (the 1.2→1.3 bridge in six lines).
3. **Errors as curriculum:** tracebacks dissected inside the variables
   section (§4.3) and the running-code section (§2.3.2), with scepticism
   toward auto-fixes.
4. **Honest deferral signalling:** strings deferred to Ch.6 *in the text*;
   type hints argued both ways with a leave-working-code-alone rule.

## Limitations / outdated material

- No identity/`is`/`id()` treatment anywhere in inspected sections —
  equality vs identity must come from B2 (Ch.6) or docs.
- Float *representation* surprise (0.1+0.2) not addressed in §4.7;
  precision "governed by the underlying machine… double (64-bit)" only.
- `from math import *` used in §4.7.2 examples before the book itself
  warns against star-imports later in the same section — a modelled
  habit we would not copy.
- Colab/Jupyter framing in Ch.2 does not transfer directly to script
  execution (Ch.11 uninspected).

## Contribution beyond the other pilot sources

B5 is the **only** pilot book that (a) names and refutes the bucket model
for beginners, (b) teaches mutation-vs-rebinding as an explicit contrast
pair at the names stage, and (c) connects `del` → NameError → traceback
reading in one continuous thread. Its §5.6 is the pilot's clearest
beginner-level statement that a shallow copy shares inner lists. What B5
lacks (identity vocabulary, hashing, deep mechanism) is precisely B2's
contribution — the two are complementary, not competing.

## Prerequisites / relationships (as the author presents them)

Ch.4 (variables) → Ch.5 (lists, copying) → Ch.6 (strings) → Ch.7
(dictionaries; §7.4 "What can be used as a key?" — hashing destination,
uninspected). Ch.9 §9.3–9.4 (mutable args, scope) and Ch.10 §10.7
(namespaces/scoping) are B5's deferred destinations for parameter/scope
concepts — recorded from TOC/headings only, **not inspected**.
