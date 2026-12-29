# Educational Standards — operational summary of the Master Directive

**Status:** Revised 2026-12-27 (Round 12) incorporating the user's required
amendments — **presented for approval; not yet approved.**
**Permanent directive (authoritative full text):**
[`docs/standards/MASTER_EDUCATIONAL_CONTENT_DIRECTIVE.md`](standards/MASTER_EDUCATIONAL_CONTENT_DIRECTIVE.md)
— this summary must be read as subordinate to it; where they disagree, the
directive wins. Companion audit:
[`docs/reviews/CONTENT_AUDIT.md`](reviews/CONTENT_AUDIT.md). Verification-side
methodology: [`docs/sources/COVERAGE_METHODOLOGY.md`](sources/COVERAGE_METHODOLOGY.md).

Chosen workstream (user decision, Round 12; pilot authorised Round 13):
**P1 — per-book chapter analyses and the knowledge map for the Module 01 →
02 boundary.** The Round 13 pilot changed **no lesson files**; lesson
development remains gated on user approval of the pilot artifacts.

## Non-negotiables (Directive Parts 1, 14)

- Understand sources before teaching from them (Part 2). Searching ≠ analyzing;
  reading a paragraph ≠ understanding a chapter.
- Never claim inspection/verification/execution that did not happen; never
  invent page numbers, quotations, or references.
- Never mark work user-approved without explicit approval. Never silently
  omit difficult concepts (see coverage statuses below).
- A generated explanation is not a lesson; depth is measured by teaching
  adequacy, not length in either direction (Parts 7, 14).

## 1. Chapter-level book analysis standard (Amendment 1)

One analysis file per book under `docs/book-analysis/` (planned — see status
table). Each file is based on **actual inspection of the book's content**, not
its table of contents, search snippets, or chapter titles alone, and records:

- Bibliographic identity and edition (verified against the copy of record).
- Complete table of contents (extracted from the inspected copy).
- Per-relevant-chapter analysis: concepts, subtopics, mechanisms, examples,
  exercises, advanced details.
- Prerequisites and relationships between concepts, as the author presents them.
- The author's particular teaching strengths.
- Limitations, outdated material, missing explanations.
- **Exactly which sections were actually inspected, and which remain
  inaccessible or unanalyzed.** A book is never marked "analyzed" when only
  selected chapters were inspected; chapter-level status is recorded per chapter.

## 2. Cross-source synthesis & the source-to-concept matrix (Amendment 2)

`docs/sources/SOURCE_TO_CONCEPT_MATRIX.md` (planned successor to the topic-level
`SOURCE_TO_TOPIC_MATRIX.md`) carries one row per concept×source contribution:

| Field |
|---|
| Concept |
| Source and edition |
| Chapter and section |
| Relevant contribution (what this source adds) |
| Explanation depth |
| Practical examples available |
| Advanced details available |
| Source limitations |
| Verification source (docs/tests) |
| Planned use in the curriculum |

Sources are compared, disagreements investigated, complementary explanations
combined into an original teaching structure. The first search hit is never
selected by default, and documentation is never prioritized merely for being
retrievable: docs are authoritative for language/API behaviour; books
contribute conceptual development, pedagogy, examples, and depth (Part 4).

## 3. Knowledge coverage & omission prevention (Amendment 3)

Every module/lesson is audited against the knowledge map and matrix. Every
relevant concept carries exactly one explicit status in the coverage matrix:

- **Fully taught** — explanation + learning outcome present (mentioning ≠ teaching).
- **Introduced; further treatment required** — named follow-up destination.
- **Deferred** — named destination lesson/module, recorded before writing.
- **Optional advanced material** — clearly marked as such to the learner.
- **Not applicable** — justification recorded.
- **Missing; investigation required** — blocks lesson PASS.

A lesson cannot PASS with a significant required concept Missing or silently
omitted. Statuses live in `CURRICULUM_COVERAGE_MATRIX.md` (planned).

## 4. Professional knowledge depth (Amendment 4)

Each concept gets a declared target depth: foundational understanding ·
intermediate practical proficiency · advanced conceptual understanding ·
professional engineering knowledge · specialized implementation knowledge
(aligns with Directive Part 5.3 mastery levels 1–6). Depth is selected by
concept and learner outcome — not maximal by default. Where professionally
relevant, lessons include engineering applications, design trade-offs,
performance, reliability/maintainability, production mistakes, limitations
and failure cases, and when a technique should/should not be used. Professional
depth ≠ implementation trivia.

## 5. Source-to-lesson traceability (Amendment 5)

Every lesson ships an internal source contribution report (in its review file):

- Which sources informed each major section.
- What knowledge each source contributed.
- Which claims require authoritative verification (and by what: docs, execution).
- Which explanations were independently synthesized.
- Which source material was inaccessible.
- Which claims remain uncertain.

No invented chapter references, quotations, page numbers, or verification
results — ever. Original synthesis, never reproduced passages (Parts 4.4, 13).

## 6. Lesson structure & writing architecture (Parts 6, 17 — condensed)

Structure: measurable objectives → conceptual foundation → prerequisites →
detailed explanation → mechanisms → progressive examples → experiments →
correct visuals → misconceptions → connections → professional applications
(where relevant) → consolidation. Explanation order follows Part 17.3's
progression, adapted per concept. Five-level information order validated
(curriculum/module/lesson/paragraph/sentence); prerequisites before use; no
circular explanations; deferrals named. Headings describe content; terminology
defined before use and consistent (name/binding/object/value/type/identity;
parameter/argument; iterable/iterator…); analogies never masquerade as
definitions; claims qualified (always/usually/implementation-/version-dependent).
Examples introduced→demonstrated→interpreted; tables for comparisons, diagrams
for mechanisms, placed beside their explanation, simplifications declared.
Callouts restrained and categorized; critical knowledge stays in main flow.
Openings orient, closings consolidate without new concepts. Writing reads as a
textbook chapter, not assembled answers (full guards: Directive Part 17).

## 7. Quality gates (Directive Parts 9 + 17.18 — both must pass)

Technical rubric (100): accuracy 20 · conceptual depth 20 · completeness 20 ·
teaching quality 15 · examples/experiments 10 · assessment 5 · traceability 5 ·
professional relevance 5. Minimums: overall ≥90, accuracy ≥90%, depth ≥85%,
completeness ≥90%, zero critical errors.

Editorial rubric (100): sequence 20 · coherence 15 · paragraph/sentence 15 ·
pacing 10 · headings 10 · terminology 10 · examples/visuals placement 10 ·
annotation/formatting 5 · opening/closing 5. Minimums: overall ≥90, sequence
≥90%, coherence ≥85%, no prerequisite-order violations.

Review loop per lesson (Part 8): research → design → draft → independent
technical review → educational review → adversarial review → revision →
re-evaluation → PASS/REVISE/BLOCKED. Separate editorial review (Part 17.16)
and adversarial writing review (17.17) — never merged into the technical
review. A PASS means the review passed, never that the learner approved.

## 8. Assessment standards (Directive Part 10 — condensed)

Level-appropriate mix: definitions, explain-why, predict, trace, identify-error,
debug, compare, apply, trade-offs, design. Every item: clear stem, verified
key, explanation incl. why wrong options tempt, difficulty tag, concept(s)
tested; independently solved before publishing. No memorization-only sets.

## 9. Operational source-analysis workflow (Approval condition 3)

1. **Inventory & edition verification** → `SOURCE_INVENTORY.md` (done v1;
   open decisions tracked there).
2. **TOC extraction per book** from the copy of record → seed of `BOOK_ANALYSIS/`.
3. **Chapter inspection** (relevant chapters in full context) → per-book
   analysis file with per-chapter status (inspected / inaccessible / unanalyzed).
4. **Concept extraction** per book (definition, prerequisites, mechanisms,
   examples, depth, exact location) → analysis files.
5. **Contribution mapping** (which source teaches what best; disagreements
   resolved against docs/execution) → `SOURCE_TO_CONCEPT_MATRIX.md`.
6. **Unified knowledge model** (concept inventory + dependency graph +
   mastery/depth targets + gap report) → `KNOWLEDGE_MAP.md`.
7. **Coverage audit** (every concept gets a §3 status; deferrals named) →
   `CURRICULUM_COVERAGE_MATRIX.md`; module scope frozen by §3 statuses.
8. **Lesson traceability** (per-lesson contribution report, §5 above) →
   `LESSON_REVIEWS/`; only then drafting under §6–§8 gates.

Each step writes its artifact before the next begins; no step claims work
beyond its evidence.

## 10. Artifact status (Approval conditions 2 + 4 — honest state)

| Artifact | Status | Path / note |
|---|---|---|
| Master Directive (permanent) | ✅ Implemented (Round 12) | `docs/standards/MASTER_EDUCATIONAL_CONTENT_DIRECTIVE.md` |
| Educational Standards (this file) | ✅ Implemented; **approved by user 2026-12-27** with 3 adjustments | `docs/EDUCATIONAL_STANDARDS.md` |
| Source catalog | ✅ Implemented v1; P0 decisions open | `docs/sources/SOURCE_INVENTORY.md` |
| Topic-level source matrix (preliminary) | ⚠️ Implemented (preliminary) | `docs/sources/SOURCE_TO_TOPIC_MATRIX.md` |
| Verification methodology | ✅ Implemented | `docs/sources/COVERAGE_METHODOLOGY.md` |
| Book analyses (`BOOK_ANALYSIS/`) | ❌ Planned (P1, starts after approval) | Per-book TOC + chapter files |
| Knowledge map + dependency graph | ❌ Planned (P1) | `KNOWLEDGE_MAP.md` |
| Source-to-concept matrix | ❌ Planned (P1) | `docs/sources/SOURCE_TO_CONCEPT_MATRIX.md` |
| Curriculum architecture doc | ✅ Implemented (design-level, Round 14; whole curriculum M01–M12 + electives, presented for review) | `docs/CURRICULUM_ARCHITECTURE.md` |
| Coverage matrix (concept statuses) | ❌ Planned (P1) | `CURRICULUM_COVERAGE_MATRIX.md` |
| Lesson reviews | ⚠️ Implemented (old rubric, self-review labelled) | `docs/reviews/01-{1,2,3}-REVIEW.md` |
| Development log | ❌ Planned | `DEVELOPMENT_LOG.md` |
| Content audit (Part 16) | ✅ Implemented (Round 10) | `docs/reviews/CONTENT_AUDIT.md` |
| Edition/provenance decisions (B1/B2/B3, B9 hold, B10 licence, lawful possession) | ⛔ Blocked on user decisions | Tracked in `SOURCE_INVENTORY.md` |

## 11. Approval gates (Directive Part 15)

Phase 1 source analysis → approval → Phase 2 knowledge engineering →
approval → Phase 3 curriculum architecture → approval → Phase 4 lessons
(module by module, checkpoints) → Phase 5 module validation → Phase 6
continuous improvement. Current position: **standards approved by user
(Round 13); P1 pilot executed (Round 13) — chapter analyses for B5/B2/B7/B1,
inspection registry, boundary knowledge map, source-to-concept matrix,
presented in `docs/book-analysis/PILOT_REPORT.md` for user review; no lessons
modified during the pilot; lesson development waits for pilot approval.**
Approved content is not rewritten without demonstrated cause.
