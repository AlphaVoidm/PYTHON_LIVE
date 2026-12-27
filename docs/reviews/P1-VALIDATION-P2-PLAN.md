# P1 Validation Audit & Proposed P2 Change Plan — Lessons 1.1–1.3

**Date:** 2026-12-27 (Round 13, validation pass) · **Gate:** presented for
user review; **no lessons modified in this step** (verified in git — docs only).
Nothing here is marked approved. P2 starts only on explicit user approval.

**Method.** (1) Re-read all six pilot artifacts claim-by-claim against
`PILOT_REPORT.md`. (2) Re-read the three lesson files **first-hand** (the
pilot's coverage statuses had rested on the Round 10 audit; this pass
verifies them against the actual text). (3) Executed the load-bearing
experiments myself (system Python 3.11.2; the lessons' own pipeline targets
CPython 3.13 via Pyodide — every claim re-run here is version-stable language
semantics, recorded below). (4) Fetched and verified the float documentation
page named in §4.

## 1. Audit: PILOT_REPORT claims vs artifact contents

| # | Report claim | Evidence checked | Verdict |
|---|--------------|------------------|---------|
| 1 | Directive stored, 17 parts (Round 12) | File present; standards reference it | ✅ |
| 2 | Registry at evidenced L0–L4; no L4 anywhere | `INSPECTION_STATUS.md` vs pilot inspection record | ✅ |
| 3 | B5: Ch.2/4 + §5.6 analyzed; Ch.3 skim | B5 analysis inspection table + `/tmp/pilot` extracts | ✅ |
| 4 | B2 Ch.6 full; "What is Hashable" global PDF p.150 | B2 analysis; page verified by extraction marker | ✅ |
| 5 | B7 Ch.1 full; box model pp.9–10 | B7 analysis; extraction headers (printed pp.9–10) | ✅ |
| 6 | B1 Ch.1–2; association language | B1 analysis — one citation was opaque ("extraction lines"); printed page now verified (p.20) and analysis corrected (C4) | ✅ after C4 |
| 7 | Box-vs-label disagreement + resolution | B5 §4.3, B2 Ch.6, B7 Ch.1 all re-checked; experiments re-run (§3) | ✅ |
| 8 | "Three audit gaps… copying promised but not taught" | Re-read Lesson 1.3 first-hand: **copying IS taught** (see C1) | ❌ **Corrected** |
| 9 | K-statuses K15 "Introduced", K18 "Introduced", K28 "note-level", K6 "Introduced" | Lesson texts: all four are taught more fully than the map stated (C2) | ⚠️ **Corrected** |
| 10 | Matrix rows chapter-verified | Spot-checked every row's section/page against book analyses; B5 §1.3.2 & §7.4, B5 Ch.9/10 correctly marked *not inspected*; B9 correctly row-less | ✅ |
| 11 | "No lessons modified" (pilot) | Git history of Round 13 commit: docs only | ✅ |
| 12 | G4 float gap: no pilot beginner book teaches it | B5 §4.7, B7 Ch.1, B1 Ch.2 re-checked — qualitative only | ✅ (plan in §4) |

**Corrections applied this pass (docs only, listed so the record is honest):**
- **C1 — K16/copying.** Lesson 1.3 teaches shallow copying explicitly:
  "break the alias at binding time with a real copy: `finished =
  list(today)` (or `today.copy()`)… equal, not identical", shallow-limits
  warning, Lab 1.3b, misconception + review sentence. The Round 10 audit's
  "the pointer promises what the next lesson doesn't deliver" is
  **superseded**; `KNOWLEDGE_MAP.md` (K16 row, G2, disagreement #2) and
  `PILOT_REPORT.md` (§3.3, §6) corrected. Residual gap: `copy.deepcopy`
  never named (destination is named — "the collections module will treat
  [nested behaviour] properly").
- **C2 — K15/K18/K28/K6/K4 statuses & mastery** raised to match first-hand
  lesson evidence (map edits: K15 core **Fully taught**; K18 **Fully
  taught**; K28 phenomenon **taught**; K6 **Fully taught at mental-model
  depth**, mastery 2→3; K4 mastery 2→3). K5 annotated (anatomy dissection
  absent).
- **C3 — Graph rationale paragraph** in the map rewritten (the claim that
  1.2's copying pointer "cannot be kept" was wrong; the pointer is
  fulfilled in 1.3 after K11/K13).
- **C4 — B1 analysis citation** precision: "(extraction lines 571–576)" →
  printed p.20 (verified); "association language quietly avoids the box
  trap" qualified — the passage also says "Every variable **holds** a
  value", i.e. mixed association/storage verbs (strengths bullet corrected).
- **C5 — PILOT_REPORT §6** P2 scope updated to the corrected picture.

No other pilot claim failed verification. In particular the load-bearing
claims (inspection table, disagreement resolution, matrix rows, B9 blockade)
all hold.

## 2. K1–K29 verification (status · prerequisites · mastery · evidence)

All 29 IDs present exactly once in the inventory (machine-checked);
no duplicate rows. "Prereq ✓" = every prerequisite named exists as a K
concept earlier in the graph (one flagged forward reference: K15's
"sequences module" is a future topic, not a K — acceptable as a named
destination). Mastery checked against Directive Part 5.3 using what the
lessons actually demand (labs/checks), not aspirations.

| ID | Validated status | Prereq | Mastery verdict | Evidence |
|----|------------------|--------|-----------------|----------|
| K1 sequential execution | Fully taught | ✓ (K6 supports) | 3 ✓ (walk-and-predict labs) | 1.1 "three things happen" + ExecutionViz |
| K2 evaluation | Fully taught; precedence-as-rules thin, trace technique absent | ✓ | 4 ✓ | 1.1 core idea; B7 traces = P2 enhancement |
| K3 statement/expression | Fully taught | ✓ K2 | 4 ✓ | 1.1 + Check 1.4 |
| K4 REPL vs script | Fully taught | ✓ | 3 ✓ (raised from 2) | 1.1 transcript + labs |
| K5 errors/tracebacks | Fully taught (moments/diagnosis); anatomy dissection absent | ✓ | 4 ✓ | 1.1 failures section; B5 §2.3.2/B1 Ch.2 = P2 pattern |
| K6 compile-then-run | Fully taught (mental model, CPython-scoped); extension blocked (G5) | ✓ | 3 ✓ (raised from 2) | 1.1 hybrid section; cites B9 ch.2 + B5 §1.3.1 — **B9 cite carries provenance caveat (see §6)** |
| K7 objects/types | Fully taught | ✓ K19-light | 3 ✓ | 1.2 model section |
| K8 binding/RHS-first | Fully taught | ✓ K7 | 4 ✓ | 1.2 "Assignment, precisely"; B2 Ex.6-2 pattern |
| K9 labels-not-boxes | Fully taught | ✓ K8 | 4 ✓ | 1.2 title/model/misconceptions |
| K10 aliasing | Fully taught | ✓ K9 | 5 ✓ (bug diagnosis) | 1.2 + 1.3 debugging procedure |
| K11 identity/equality | Fully taught (1.2 intro → 1.3 rules) | ✓ K7/K10 | 5 ✓ | Check 1.2b; 1.3 is/== section |
| K12 dynamic typing | Fully taught | ✓ K8 | 3 ✓ | 1.2 + Check 1.2c |
| K13 mutable/immutable | Fully taught | ✓ K7 | 4 ✓ | 1.3 two camps |
| K14 mutation vs rebinding | Fully taught | ✓ K10/K13 | 5 ✓ | 1.3 BigIdea + verdicts viz |
| K15 `+=` asymmetry | Fully taught (core); slot case Optional | ✓ K13/K14 | 4 ✓ | 1.3 trap section + Lab 1.3a + Checks 1.3a/b |
| K16 copying | Fully taught (shallow); deep deferred-named | ✓ K10/K11/K13 | 4 ✓ | 1.3 debugging procedure + Lab 1.3b (C1) |
| K17 hashability | **Missing; deferral unstated** | ✓ K13 | 3 (target, collections) | Absent from 1.1–1.3 (verified); B2 Ch.3 owner |
| K18 `is` discipline | Fully taught | ✓ K11/K22 | 4 ✓ | 1.3 rules + SyntaxWarning + Check 1.3c |
| K19 taxonomy | Introduced (formalised in M02) | ✓ | 3 ✓ | Used throughout M01; B7 Table 1-2 pattern |
| K20 numbers | Introduced; representation surprise **Missing** | ✓ K19/K23 | 4 (target M02) | 1.1 division facts; gap plan §4 |
| K21 strings-as-sequences | Introduced | ✓ K13 | 3 ✓ | B7-style concat/replication observable in 1.1 labs |
| K22 `None` | Introduced (uses) + singleton rule taught via K18 | ✓ | 3 ✓ | 1.1 print-returns-None; 1.3 `is None` |
| K23 conversions | Introduced | ✓ K19 | 4 ✓ | B7 pattern; formalise M02 |
| K24 scope depth | **Deferral unstated** (word "scope" appears in 1.2/1.3 without destination) | ✓ K8/K9 | — (functions) | 1.2 namespace sentence; 1.3 "new scope" |
| K25 parameters/defaults | Deferred → functions (named in map; lessons don't claim it) | ✓ K8/K10 | — | B2 Ch.6 owner (L3) |
| K26 lifetime/GC | Introduced-light (del + reclaim caveat in 1.2); mechanism Optional | ✓ K10 | — | 1.2 del section |
| K27 special methods | Deferred → OOP/data-model | ✓ K2 | — | B2 Ch.1 (skim) |
| K28 tuple relative immutability | Taught (phenomenon); hash consequence → K17 | ✓ K13 | 3 ✓ | 1.3 warning + Lab 1.3c |
| K29 mechanism extension | **Blocked** (B9 hold) | ✓ K6 | — | G5 |

Net change from pilot map: **5 status corrections (K6, K15, K16, K18, K28 —
all upgrades to "taught", i.e. the lessons are better than the map said)**,
2 mastery raises (K4, K6), 1 annotation (K5). Two genuine Missing items
remain: K17 (with unnamed deferral) and K20's representation surprise —
plus one unstated deferral (K24). Everything else traces to inspected
evidence or a named destination.

## 3. Labels-vs-boxes decision — confirmation (your item 3)

**Decision stands, on re-verified evidence:**

- *Source side:* B5 §4.3 refutes boxes with the aliasing experiment
  (`a=[1,2,3]; b=a; c=b; b[1]=5` → all `[1,5,3]`; immutable contrast →
  `1 5 1`) — **re-run this pass: outputs identical**. B2 Ch.6 proves
  RHS-first binding (Ex. 6-2 pattern re-run: object created, TypeError,
  name absent from `dir()`). B7's box is an assertion with no experiment.
- *Lesson side (first-hand):* 1.2 teaches exactly this model — title
  stance, "label tied to an object… already exists", namespace table,
  RHS-first two-step assignment, "Assignment never copies", del-removes-
  binding, mutation-vs-rebinding verbs. 1.3 builds mutation/rebinding/
  `+=`/`is` rules on it, including Lab 1.3c (tuple shell) — **re-run:
  outputs match the lesson**. The conceptual explanation the curriculum
  will keep is accurate for names, objects, references, and mutation.
- *Residual watch-items (for P2, not defects):* (a) any future B7-derived
  wording must pass a no-box-language check; (b) 1.1's instruction list
  ("store this value") is a generic program description, not a variable
  model claim — no change needed, noted so nobody "fixes" it blindly;
  (c) B1's mixed verbs ("holds a value") make B1 a words-to-avoid example
  if ever quoted.

## 4. Floating-point gap (K20/G4) — concrete research plan

**Verified documentation target (fetched 2026-12-27):** Python Tutorial
ch. 15, *Floating-Point Arithmetic: Issues and Limitations*,
https://docs.python.org/3/tutorial/floatingpoint.html — confirms binary
representation (53-bit significand), `0.1+0.1+0.1 == 0.3 → False`,
`math.isclose()` remedy, `decimal`/`fractions` escape hatches,
`float.as_integer_ratio()`. Secondary: stdtypes float limitations section
(D3) + `float.hex()`/`Fraction` experiments below. Docs version must be
pinned in the lesson's source report at derivation time.

**Experiment set (executed this pass, Python 3.11.2 — outputs to be
re-recorded on the course's 3.13/Pyodide at derivation):**

| # | Experiment | Recorded output | Teaches |
|---|-----------|-----------------|---------|
| E1 | `0.1+0.2` | `0.30000000000000004` | drift is real, visible |
| E2 | `(0.1+0.2)==0.3` | `False` | why `==` on floats misleads |
| E3 | `float.hex(0.1)` | `0x1.999999999999ap-4` | stored binary value is exact-readable |
| E4 | `Fraction(0.1)` | `3602879701896397/36028797018963968` | the stored value ≠ 1/10 exactly |
| E5 | `round(2.675,2)` | `2.67` | rounding surprises (binary + banker's) |
| E6 | accumulate `0.1` ×10 | `0.9999999999999999`, `==1.0` False | accumulation error in loops |
| E7 | `math.isclose(0.1+0.1+0.1, 0.3)` | `True` (per docs) | the professional remedy |
| E8 | `Decimal(0.1)` vs `Decimal('0.1')` (preview only) | to record at derivation | exact-decimal escape hatch |

**Plan:** (1) pin docs version + re-verify anchors; (2) re-run E1–E8 on
course Python, recording verbatim outputs as the evidence base; (3)
inspect B6's floating-point material at L2 as a candidate depth source
(scientific book; era caveat — claims still verified against docs);
(4) draft the M02 numbers section *from recorded outputs + docs only* —
no book citation for representation unless step 3 verifies one;
(5) run the project's lesson verification (all code executed) before
anything is shown. **Acceptance:** every float claim in the drafted
section traces to a recorded execution or a pinned docs passage.

## 5. Proposed P2 change plan (for approval — nothing implemented)

Principle (your item 5): **all changes are additive insertions or
source-block extensions.** No existing paragraph, lab, check, or viz is
deleted, rewritten, or simplified. Each change names its reason and owner.

### Lesson 1.1 — Running programs
- **Remain (strengths, untouched):** foundations-first opening
  (program/language/machine before code); predict→run→compare method;
  print-is-a-function discovery (Lab 1.1a, Check 1.2); syntax/runtime/
  semantic trio + "did anything print?" diagnostic; ExecutionViz;
  misconceptions; six-sentence review; book-citing Sources section.
- **Deficient:** no measurable objectives in body; no traceback-anatomy
  dissection (format never shown whole); precedence stated only as
  "innermost first"; no Part 6K professional section; K6's B9 citations
  carry the provenance caveat (existing text — no change, no new B9 claims).
- **Change (additive):** ① objectives block after the opening questions;
  ② short "reading a traceback" panel: one real, fully-worked traceback
  (caret → line → exception → plain-language meaning) from an executed
  error; ③ precedence mini-table + one B7-style 3-step reduction-trace
  micro-lab (preserves ExecutionViz; adds the hand-simulation skill);
  ④ comparison micro-table (syntax vs runtime vs semantic) beside the
  existing prose; ⑤ brief Part 6K closing (errors as professional
  interface: logs, bug reports; reproduce→isolate→read workflow).
- **Why:** Directive Parts 6A/6I/6K + Part 17 guards; audit completeness
  & teaching-quality marks; K2/K5 mastery evidence (hand-tracing).
- **Sources:** B5 §2.3.2 + §4.3 (anatomy), B1 Ch.2 (deliberate-error
  pattern, 1st-ed. caveat), B7 Table 1-1 + traces (pp.5–6), D2.

### Lesson 1.2 — Names & objects
- **Remain:** anti-box framing & opening mystery; label/binding model;
  RHS-first assignment; aliasing↔rebinding contrast; MemoryViz; `del`
  experiment + id() caveat; labs/checks; misconceptions; review.
- **Deficient:** no objectives; docs-only citations (audit's weakest
  traceability: 15/20); "current scope" used with no named destination
  (K24); no comparison table; no 6K.
- **Change (additive):** ① objectives block; ② Sources extended with
  verified rows: B5 §4.3 (primary narrative), B2 Ch.6 (mechanism
  reference, Early-Release caveat stated in the report), docs remain
  verification authority; ③ one-sentence scope deferral at the namespace
  definition ("local/global/enclosing scope → functions module");
  ④ mutate-vs-rebind comparison table after the aliasing section;
  ⑤ short 6K preview (shared mutable state as a professional bug class —
  config/caches — forward-pointing, 3–4 sentences).
- **Why:** audit traceability + deferral-explicitness findings; Directive
  Part 5 traceability, Part 6K; K24's unstated deferral closed.
- **Sources:** B5 §4.3, B2 Ch.6, D5 (data model), matrix rows K7–K12.

### Lesson 1.3 — Mutable vs immutable
- **Remain:** two-camps with tuple-shell warning; the `+=` trap section
  (validation: accurate, matches B2 mechanism); `is`/`==` rules with
  SyntaxWarning demo; aliasing debugging procedure; Labs 1.3a/b/c;
  MutationViz + EqualityPlayground; misconceptions; review.
- **Deficient:** no objectives; docs-only citations; hashability (K17)
  never named — immutability's main consequence floats unexplained;
  deep copy unnamed (`deepcopy` never appears); tuple-slot `+=` case
  absent; no verdict table; no 6K.
- **Change (additive):** ① objectives block; ② Sources extended (B2 Ch.6
  rows: `+=` asymmetry, `is` discipline, copying; B5 §5.6 for copying
  pedagogy; ER caveat noted); ③ one explicit K17 deferral sentence in
  the two-camps section (hashability → collections module, named);
  ④ "same object edited, or new object bound?" verdict table after
  MutationViz; ⑤ one line naming `copy.deepcopy` + collections
  destination; ⑥ optional-advanced callout: tuple-slot `+=` (B2 Ex. 6-6
  pattern, executed before use); ⑦ brief 6K (immutable-by-default design
  guidance; shared-state hazard preview).
- **Why:** closes the last unnamed deferral in M01; formalises the
  lesson's own decision procedure; Directive 6K/17.10 (tables for
  comparisons); B2/B5 owners already verified.
- **Sources:** B2 Ch.6 (K13–K18, K28 rows), B5 §5.6 (K16), D2/D5.

### Global P2 constraints (all lessons)
- Additive-first; any deletion/rewrite of existing text needs separate
  explicit approval (none proposed).
- Every new code example executed on course Python + `verify-lessons`
  green before review; no claim from memory.
- B2-derived claims: cite Early-Release status or re-verify against docs/
  execution (final-edition re-verification if/when a legitimate copy is
  available); B1: patterns only, never "3rd edition" claims; **no new
  B9-dependent claims until the provenance hold is resolved** (existing
  1.1 B9 citations stay as recorded in Round 10, caveated in the lesson
  source report if P2 touches that block — it currently doesn't need to).
- New/changed sections get source-contribution report entries (§5 of the
  standards) in the lesson review files.

## 6. What was NOT done in this validation

- No lesson files modified (git-verified: docs only).
- No new book inspections (B6 float chapter, B5 §1.3.2/Ch.9–10/Ch.7 §7.4,
  B2 final edition remain uninspected — listed as P2/future steps, not
  silently assumed).
- The Round 10 audit document is **not** rewritten; its copying line is
  superseded by §1/C1 above (historical record preserved).
- Lesson 1.1's existing B9 citations were not re-verified (hold) and are
  flagged, not endorsed, by this pass.

**Decision requested:** approve / approve-with-changes / redirect this
validation + P2 plan. On approval, P2 proceeds lesson-by-lesson (1.1 → 1.2
→ 1.3) with the additive changes above, each presented for review before
the next.
