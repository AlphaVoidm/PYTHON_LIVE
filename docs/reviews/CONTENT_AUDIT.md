# Content Audit — Evidence-Based Review Against the Educational Content Directive

**Date:** 2026-12-27 · **Auditor:** agent self-audit (not independent) ·
**Scope:** Module 01 slice as implemented (Lessons 1.1–1.3, `content/lessons/`,
`lib/curriculum.ts`, docs under `docs/sources/`, `docs/phase1/`, `docs/reviews/`).
**Instruction followed:** Directive Part 16 — audit first, no lesson rewrites,
no scope expansion in this round. Lesson-access locking intentionally left
untouched per user instruction ("leave it for now… final fix later").

**Method — what was actually inspected for this audit:**

- All 3 lesson files read in full (1,034 lines / 7,814 words total).
- `docs/sources/SOURCE_INVENTORY.md` (298 lines), `SOURCE_TO_TOPIC_MATRIX.md`
  (104 lines), `COVERAGE_METHODOLOGY.md` (structure), `docs/reviews/01-1-REVIEW.md`,
  `lib/curriculum.ts`, `scripts/verify-lessons.py` (scope).
- Book PDFs on disk re-verified present: 10 titles / 29 files
  (PCC, Fluent Python ×10 chunks, Learning Python ×11 chunks, Quick Python
  Book 4th, Automate the Boring Stuff, Effective Python, Python Cookbook 3rd,
  Dawson Absolute Beginner 3rd, Hill Learning Scientific Programming,
  Johansson Scientific Computing).
- Machine checks re-run for this audit: `scripts/verify-lessons.py` →
  **18/18 PASS** (CPython 3.11.2); `npm run test` → **9/9 PASS**.

Not re-inspected in this audit: full text of the 10 books (prior-round spot
checks only — see Q2). Nothing below claims otherwise.

---

## Executive verdict

The project already implements the directive's *spirit* unusually well for a
slice — edition-verified sources, executed code, honest provenance holds,
reviews that admit they are self-reviews — but it does **not** yet satisfy the
directive's *letter*: per-book chapter/concept analysis artifacts don't exist,
traceability is uneven across lessons, deferrals are often implicit, and the
two directive rubrics (Part 9 technical, Part 17.18 editorial) have never been
applied. Classification per Part 8: **REVISE** (targeted, bounded revisions —
no lesson is BLOCKED, none is fully PASS under the directive's strict
thresholds). The site/design side is a separate matter and was at ~90% by
user assessment before this round's fixes.

## Answers to the Part 16 audit questions

### Q1. Which books have actually been inspected?

All 10 approved titles (B1–B10) + D1–D7 are inventoried in
`docs/sources/SOURCE_INVENTORY.md` with edition verification *from the local
files' own copyright pages* — a genuinely strong artifact. Three mismatches
are recorded, not hidden: **B1 local copy is the 1st edition** (approved: 3rd),
**B3 local copy is the 2nd edition** (approved: 3rd, ≤Python 3.8), **B2 local
copy is the Early Release** (approved: final 2nd). B9 carries an
unofficial-source watermark hold; B10's licence text is absent locally;
lawful-possession confirmation for the repo PDFs is still pending user
confirmation (inventory §Ingestion status).

### Q2. Which chapters have been analyzed?

Only at spot-check depth, and the documents say so. Evidenced chapter-level
use: **B9 ch. 1–2** (bytecode/PVM/`__pycache__`), **B5 §1.3/§1.3.1**
(strengths, bytecode vs native), **B7 Introduction** (definition of
programming) — all cited in Lesson 1.1's source list and used in its round-3
rewrite. No other chapter-level analysis is evidenced anywhere in the repo.
Title/contents-level knowledge comes from publisher pages + front matter.

### Q3. Are complete chapter structures represented?

**No.** There is no per-book table-of-contents map or chapter inventory
(Directive Part 2.2 / artifact `BOOK_ANALYSIS/`). `docs/phase1/` contains
stack/tooling preparation reports, not book analysis.

### Q4. Is there a unified knowledge map?

**Partial.** `SOURCE_TO_TOPIC_MATRIX.md` (Preliminary v0) maps 22 curriculum
topics to sources with gaps flagged — a topic-level unified model. Absent per
Part 3: a concept-level inventory with prerequisites per concept, a
dependency graph artifact, required depth/mastery level per concept
(Part 5.3), and a gap report against lesson content (the matrix is
source-vs-topic, not knowledge-vs-curriculum). `lib/curriculum.ts` encodes one
module / three lessons with summaries but no objectives, prerequisites, or
mastery fields per lesson.

### Q5. Is there a source-to-concept matrix?

Topic-level only (see Q4), self-declared *preliminary*: "Deepest/Practical"
marks are tentative from verified identity + publisher scope; no cell asserts
chapter/page (methodology §6.3 verification pass never ran). The
concept → source chapter → curriculum lesson → depth → assessment matrix
(Part 5.2) does not exist yet.

### Q6. Are lessons based on multiple sources?

Lesson 1.1: **yes, demonstrably** — B5, B7, B9 chapters + D1/D2/D3/D5, cited
with chapter/section precision. Lessons 1.2 and 1.3: reference sections cite
**documentation only** (D5/D2/D1/glossary). Their prose clearly synthesizes
the same mental models the books teach, but the synthesis is undocumented —
traceability is inconsistent (Part 4.4 gap).

### Q7. Do books contribute beyond official documentation?

Yes where it matters most: the *definitions and mechanisms* of 1.1
(program/language/machine; compile-then-execute; PVM loop) are book-sourced
(Lutz/Ceder/Sweigart) and labelled CPython-implementation vs guarantee —
exactly the directive's Part 4 model. In 1.2/1.3 the books' contribution is
not recorded (docs carry the citations), so the contribution can't be audited.

### Q8. Which concepts are missing (Module 01 scope)?

Against the matrix's own Topic 2 promise and Part 6 structure:

- **Hashing** — named in matrix Topic 2; absent from all three lessons, and
  the deferral destination is never stated (Part 9 report item 4).
- **Scope depth** — namespace introduced in 1.2 ("current scope"), but
  local/global/enclosing scope is neither taught nor explicitly deferred.
- **Copying** — shallow/deep copy reduced to a one-line forward pointer in
  1.2 ("Lesson 1.3 shows how to make an actual copy"); 1.3 then never actually
  teaches copying. The pointer promises what the next lesson doesn't deliver.
- **Professional applications (Part 6K)** — no section in any lesson.
- **Comparison tables (Part 17.10)** — none anywhere; mutate-vs-rebind and
  `is`-vs-`==` are taught entirely in prose (well, but a table would serve).
- **Assessment variety (Part 10)** — no explain-in-your-own-words items, no
  difficulty classification, no design/trade-off items (largely level-
  appropriate for foundations, but unrecorded as deliberate).

### Q9. Which explanations are superficial?

No factual superficiality found in spot reads — claims are precise and
qualified (e.g. `id()` reuse warning in 1.2, CPython-vs-language labelling in
1.1/1.3). The depth issue is **asymmetry**: 1.1 = 3,755 words with full
foundations-first treatment; 1.2 = 1,843 words — namespace/scope and the
GC/refcount story are sketched in a paragraph each. Brief is sometimes
correct pedagogy, but the directive requires the deferral to be *deliberate
and recorded*; here it is silent.

### Q10. Which lessons are incomplete?

Structurally, all three follow the same deliberate architecture
(Why → model → mechanism → Watch/Try it → checks → Misconceptions →
How this connects → Review → Sources) mapping well onto Part 6 B–F, H–J, L.
Incomplete against the directive: **Part 6A objectives** live only in the
lesson-rail UI (`LessonShell` ObjectiveList; not in `curriculum.ts`, not in
lesson body text, not measurably worded in content); **Part 6K** absent;
**1.2** thinnest (see Q9). None is a stub; all three are teachable units.

### Q11. Are modules structured by actual knowledge dependencies?

For the one module that exists: **yes**. Execution choreography (1.1) →
binding/aliasing (1.2) → mutability/identity (1.3) is a true dependency chain,
each lesson ends with an explicit "How this connects" bridge, and forward
references are specific ("Lesson 1.3 is devoted to this pair"). No dependency
graph artifact exists beyond this prose (Part 3.2 gap), and no later modules
exist yet (scope gate).

### Q12. Does assessment establish genuine understanding?

Substantially, for this level: every `CheckExercise` is predict-the-output
with the correct answer *and* explanations of why each wrong option tempts
(Part 10-compliant feedback); CodeLabs are run-and-observe with hints;
1.1 includes error *classification* (SyntaxError/RuntimeError/semantic);
1.3 includes a worked debugging narrative; all code executed by
`verify-lessons.py` (18/18) and mirrored in Vitest (9/9). Missing per Part 10:
explain-why items, difficulty tags, independent-solve records per item.

---

## Rubric scoring (author audit estimates — not independent; per Part 9 honesty rule)

### Part 9 technical/educational rubric (100)

| Lesson | Tech /20 | Concept /20 | Complete /20 | Teach /15 | Examp /10 | Assess /5 | Source /5 | Prof /5 | Total | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| 1.1 Running programs | 19 | 19 | 17 | 14 | 9 | 4 | 4 | 2 | **88** | REVISE (minor) |
| 1.2 Names & objects | 19 | 18 | 15 | 13 | 8 | 4 | 3 | 2 | **82** | REVISE |
| 1.3 Mutable/immutable | 19 | 18 | 16 | 14 | 9 | 4 | 3 | 2 | **85** | REVISE |

Completeness <90% and Professional 2/5 keep all three below the directive's
PASS bar despite zero factual errors found and fully executed code. The
existing `01-x-REVIEW.md` scores (93/94/94) used the older §13F rubric and
are honestly labelled author self-reviews; they should not be quoted against
the directive rubric.

### Part 17.18 editorial rubric (100) — first application

| Lesson | Sequence /20 | Coherence /15 | Para/Sent /15 | Pacing /10 | Headings /10 | Terminology /10 | placement /10 | Annot/Form /5 | Open/Close /5 | Total |
|---|---|---|---|---|---|---|---|---|---|---|
| 1.1 | 18 | 14 | 14 | 9 | 9 | 10 | 9 | 5 | 5 | **93** |
| 1.2 | 18 | 13 | 13 | 8 | 9 | 10 | 8 | 5 | 5 | **89** |
| 1.3 | 18 | 14 | 14 | 9 | 9 | 10 | 9 | 5 | 5 | **93** |

Editorial quality is the strongest dimension: terminology is defined before
use and used consistently (name/binding/object/value/type/identity), headings
describe their sections, one restrained callout per lesson, openings orient
and closings consolidate without new concepts. The writing reads as a designed
sequence, not assembled blocks — Part 17's core demand is largely met already.

---

## Artifact map (Directive Part 13)

| Required artifact | Current equivalent | Gap |
|---|---|---|
| `SOURCE_CATALOG.md` | `docs/sources/SOURCE_INVENTORY.md` ✅ (strong) | Rename/alias optional; decisions in it still open |
| `BOOK_ANALYSIS/` | — | **Missing entirely** |
| `KNOWLEDGE_MAP.md` | Matrix-fields only inside `SOURCE_TO_TOPIC_MATRIX.md` | Concept graph + mastery levels missing |
| `SOURCE_TO_CONCEPT_MATRIX.md` | `SOURCE_TO_TOPIC_MATRIX.md` (topic-level, preliminary) | Concept-level + chapter-verified pass missing |
| `CURRICULUM_ARCHITECTURE.md` | `docs/PHASE_PLAN.md` + `lib/curriculum.ts` (partial) | No module rationale/prerequisite/mastery doc |
| `CURRICULUM_COVERAGE_MATRIX.md` | Implicit in matrix + lesson sources | No concept→taught-where verification |
| `EDUCATIONAL_STANDARDS.md` | `COVERAGE_METHODOLOGY.md` (verification side) | Writing/editorial standards not yet distilled — created this round |
| `LESSON_REVIEWS/` | `docs/reviews/01-{1,2,3}-REVIEW.md` ✅ | Old rubric; no editorial/adversarial separate reports |
| `DEVELOPMENT_LOG.md` | Round logs inside `REFERENCE_DESIGN_SPEC.md` (design side) | Content-side log missing |

## Verified strengths (keep)

1. **Edition/provenance rigor** — mismatches and holds recorded, never
   papered over (inventory). Most projects never do this.
2. **Executed-code verification** — every python fence, lab, and viz final is
   machine-checked (18/18 today); claims about 3.13 behaviour are labelled
   CPython-vs-language where relevant.
3. **Mental-model-first teaching** — 1.1 foundations before code; misconceptions
   sections in every lesson; wrong-option rationales in every check.
4. **Dependency-honest sequencing** with explicit bridges between lessons.
5. **Honest review labelling** — self-reviews say so; limitations stated.
6. **Terminology discipline** (Part 17.8) — exemplary for a slice.

## Prioritized remediation plan (awaits user approval per directive gates)

**P0 — user decisions blocking Phase 1 approval (pre-existing, re-raised):**
B1/B2/B3 edition decisions (acquire approved editions or formally accept
local copies of record); B9 provenance resolution; B10 licence verification;
lawful-possession confirmation for repo PDFs.

**P1 — Phase 1/2 artifacts:** `BOOK_ANALYSIS/` chapter+concept maps for the
Module 01–02-relevant books (B2 data-model/functions chs., B5 ch. 1–3, B9
ch. 1–2/4/6, B7 intro+ch. 1, B1-local ch. 1–2 with †); `KNOWLEDGE_MAP.md`
(concept graph, prerequisites, mastery levels for Module 01 + boundary to 02);
upgrade matrix to concept level for the first curriculum block (methodology
§6.3 — already the project's own plan); `CURRICULUM_ARCHITECTURE.md`;
`DEVELOPMENT_LOG.md` inception.

**P2 — bounded lesson revisions (no rewrites):** measurable objectives in
lesson body; explicit deferral notes with destinations (hashing, scope,
copying — and fix 1.2's copy pointer or teach copying in 1.3's home);
book-chapter citations in 1.2/1.3 sources; short Part 6K section per lesson;
one explain-why assessment + difficulty tags per lesson; one comparison table
(mutability) per Part 17.10.

**P3 — process:** replace §13F with Part 9 + Part 17.18 rubrics in reviews;
separate editorial review pass per lesson; re-audit after P2 and only then
present lessons for learner acceptance.

**Explicitly not done this round (per instruction):** no lesson text changed;
no content beyond Module 01; lesson access/locking behaviour unchanged
(final fix after user's final confirmation).
