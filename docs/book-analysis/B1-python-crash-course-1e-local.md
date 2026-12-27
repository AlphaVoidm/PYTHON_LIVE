# B1 — *Python Crash Course* (Eric Matthes) — local copy is the 1ST edition

**Pilot analysis (Round 13, Module 01→02 boundary).** Inspection levels:
L0 ✅ (mismatch verified) · L1 ✅ (brief contents) · L2 ✅ (Ch.1–2) ·
L3 ✅ (Ch.1–2 relevant sections) · L4 ❌.
See [`INSPECTION_STATUS.md`](INSPECTION_STATUS.md).

## Bibliographic identity (copy of record) — read this first

- Author: Eric Matthes. **Approved edition:** 3rd edition (No Starch Press,
  Dec 2022, ISBN-13 9781718502703; VS Code, `pathlib`, pytest coverage).
- **Local copy:** `Python Crash Course (3rd Edition).pdf` — copyright page
  reads **©2016, ISBN-13 978-1-59327-603-4, "covers Python 2 and 3"** →
  this is the **first edition**, filename notwithstanding (verified in
  `SOURCE_INVENTORY.md` B1). 562 PDF pp.
- Consequence for this analysis: everything below describes the **1st
  edition's** treatment. It is evidence about *this copy*, part of the
  beginner-pedagogy record, and **not** evidence about the approved 3rd
  edition. User edition decision (B1) remains open; no claim below may be
  cited as "Python Crash Course (3rd ed.) teaches…".

## Inspection record (this analysis)

| Sections | Pages | Depth |
|---|---|---|
| Brief contents | PDF pp.10–11 (printed pp.viii–x) | Read (L1) |
| Ch.1 "Getting Started" | printed pp.1–18 (PDF pp.36–51) | Inspected; running/error sections analyzed |
| Ch.2 "Variables and Simple Data Types" | printed pp.19–36 (PDF pp.52–69) | Read; analyzed (L3) |

Ch.3–20, projects, appendices **uninspected** for this pilot.

## Complete TOC (chapter level, from brief contents)

Part I *Basics*: 1 Getting Started · 2 Variables and Simple Data Types ·
3 Introducing Lists · 4 Working with Lists · 5 if Statements ·
6 Dictionaries · 7 User Input and while Loops · 8 Functions ·
9 Classes · 10 Files and Exceptions · 11 Testing Your Code —
Part II *Projects*: Project 1 Alien Invasion (Ch.12–14) · Project 2 Data
Visualization (Ch.15–17) · Project 3 Web Applications/Django (Ch.18–20) ·
Afterword · Appendices A–D (installing, editors, getting help, git) · Index.

## Chapter analyses (boundary-relevant)

### Ch.1 Getting Started (printed pp.1–18)

- Environment-first chapter: Python 2 vs 3 (2016-era framing), installed
  interpreters per OS, editors (Sublime/Geany), terminal sessions,
  "Running Python Programs from a Terminal" (printed p.16).
- One curriculum-grade line (printed Ch.1, PDF p.47 region, extraction
  line 411): "When a program contains a significant error, Python displays
  a traceback…" — error output introduced as a *reading* task early.
- **Limitation:** the bulk of the chapter is 2016 installation logistics;
  concept density per page is the lowest of the pilot set. Its running
  model is "type it in an editor, run the file" with no evaluation model.

### Ch.2 Variables and Simple Data Types (printed pp.19–36) — analyzed

- **Variables as association (printed pp.20–21):** Matthes avoids both
  "box" and "label" terminology. Evidence lines: "…the information
  associated with that variable" and "it associates the text 'Hello Python
  world!' … associated with message" (extraction lines 571–576). The model
  is *name ↔ value association*, closer to binding than to boxes — but
  aliasing consequences are never drawn: no two-names-one-object example,
  no mutation-vs-rebinding contrast in the inspected chapter.
- **Naming rules (printed p.21 area):** letters/numbers/underscores only,
  cannot start with a number, spaces/hyphens cause errors; "greeting
  message will cause errors" (line 602); case advice ("won't cause errors
  if you use uppercase… but it's a good idea to avoid using them for now",
  line 617) — beginner-protective simplification.
- **Deliberate error as teaching (printed pp.22–23):** code generating an
  error "on purpose" (`mesage` typo); interpreter behaviour narrated
  ("the Python interpreter does its…" line 629), traceback output walked
  through: line number, offending line shown, error kind named (NameError:
  variable not defined, lines 639–643). Empathy framing: "Many experienced
  and talented programmers spend hours hunting down these kinds of tiny
  errors" (line 661).
- **Exercise design (printed p.23, "Try it yourself"):** "Can you make
  sense of the error message? Can you make a typo that doesn't generate
  an error? Why do you think it didn't make an error?" — the last is a
  genuine explain-why probe (a typo that is still valid Python), rare at
  this level.
- **Strings (printed pp.24–31):** case methods, concatenation, whitespace
  (`\t`, `\n`, strip family — "clean up user input before it's stored",
  real-world rationale given), string comparison, apostrophe SyntaxError
  worked example with caret (`'One of Python's…'` → "SyntaxError: invalid
  syntax", printed p.28). Syntax-error section usefully notes syntax
  errors are "the least specific kind of error" and points to Appendix C
  (Getting Help).
- **Numbers (printed pp.30–33):** integers, floats with decimal caution
  (floats "carefully designed to properly manage decimal numbers…"
  framing, extraction p.64), underscores in numerals, multiple assignment;
  Python-2 `print` compatibility note (printed p.29: "Printing in
  Python 2") — edition-age marker.

## Author's particular strengths

1. **Error-first empathy:** deliberate-error pedagogy + traceback
   walkthrough + "you're in good company" normalisation, at Ch.2 already.
2. **Explain-why exercises:** the valid-typo question (printed p.23) tests
   model, not recall.
3. **Association framing** (with an occasional storage verb, "holds a
   value") avoids the explicit box trap that B7 falls into — but develops
   no consequences from it.
4. **Syntax-vs-name error distinction** made concrete before flow control.

## Limitations / outdated material

- **Edition mismatch (primary limitation):** 1st edition (2016), Python
  2/3 bridging (`print` statement notes), pre-3.6 f-strings, Geany/Sublime
  editor guidance, install instructions for a decade-old ecosystem.
  Approved 3rd edition's modernisation (VS Code/pytest/pathlib) absent.
- No identity, aliasing, or mutability treatment in inspected chapters;
  variables section teaches association + naming only. Lists (Ch.3,
  uninspected) would be the first place aliasing could appear — unclaimed.
- Float caution is qualitative ("manage decimal numbers"); no
  representation surprise (0.1+0.2), no arbitrary-precision point.

## Contribution beyond the other pilot sources

B1 (1st ed. local) contributes the **deliberate-error + traceback-reading
exercise pattern** and the **valid-typo explain-why question** — assessment
ideas the other pilot books don't match at this level. Its association
language is a useful third position in the names debate (between B7's
boxes and B5/B2's labels) but develops no consequences. Everything B1
offers is beginner *framing*; all mechanism must come from B5/B2/docs.
Because of the edition mismatch, B1's unique value here is exercise
design, pending the user's B1 decision.

## Prerequisites / relationships (as the author presents them)

Ch.1 (environment) → Ch.2 (variables, strings, numbers) → Ch.3 lists →
Ch.5 conditionals → Ch.8 functions. B1's sequencing is operations-led
like B7's: values and string/number *use* come immediately; the
names/objects *model* is never made an explicit topic in inspected
chapters (association assumed, not taught).
