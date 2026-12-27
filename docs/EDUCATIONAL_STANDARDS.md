# Educational Standards — distilled from the MASTER EDUCATIONAL CONTENT
# ENGINEERING DIRECTIVE (user-provided, 2026-12-27)

This file is the project's operative summary of the directive. The full
directive text lives in the conversation record; where this summary and the
directive disagree, the directive wins. Companion audit:
[`docs/reviews/CONTENT_AUDIT.md`](reviews/CONTENT_AUDIT.md). Verification-side
methodology remains [`docs/sources/COVERAGE_METHODOLOGY.md`](sources/COVERAGE_METHODOLOGY.md).

## Non-negotiables

- Understand sources before teaching from them (Part 2). Searching ≠ analyzing.
- Synthesize across sources; never copy one book's order (Part 3).
- Every substantial claim traceable: source, edition, chapter/section.
  Never fabricate pages/quotes (Part 4.4).
- A generated explanation is not a lesson (Part 14). Depth is measured by
  teaching adequacy, not length (Part 7) — and not by brevity either.
- Never claim inspection/verification/execution that did not happen.
  Never mark work user-approved without explicit approval.
- Work module by module behind approval gates (Part 15). No uncontrolled
  batch generation of a whole curriculum.

## Lesson structure (Part 6, adapted — not a mechanical template)

Learning objectives (measurable) → conceptual foundation → prerequisites →
detailed explanation → underlying mechanisms → progressive examples →
practical experiments → correct visuals → misconceptions/failure cases →
connections → professional applications (where relevant) → consolidation.
Explanation order follows Part 17.3's progression (context → problem →
definition → intuition → principles → mechanism → demonstration →
variations → edge cases → application → connections → consolidation),
adapted when a concept needs a different order.

## Writing architecture (Part 17)

- Five-level order validated: curriculum → module → lesson → paragraph →
  sentence. Prerequisites established before use; no circular explanations;
  deferrals named with their destination lesson.
- Headings describe content; no skipped levels, no filler headings.
- Paragraphs = one reasoning step each; dense ≠ deep, fragmented ≠ clear.
- Terminology defined before use, consistent forever (name/binding/object/
  value/type/identity; parameter/argument; iterable/iterator…). Analogies
  never masquerade as definitions. Claims qualified (always/usually/
  implementation- or version-dependent).
- Examples placed when prerequisites exist; introduced, demonstrated,
  interpreted. Tables for comparisons, diagrams for mechanisms — always with
  purpose, placed beside their explanation, simplifications declared.
- Callouts restrained and categorized (Definition, Key idea, Distinction,
  Warning, Misconception, Under the hood, Practical insight, Version note,
  Observation, Further exploration). Critical knowledge stays in main flow.
- Repetition only when it reinforces; openings orient, closings consolidate
  without new concepts. Writing reads as a textbook chapter, not assembled answers.

## Quality gates ( Parts 9 + 17.18 — both must pass )

Technical rubric (100): accuracy 20 · conceptual depth 20 · completeness 20 ·
teaching quality 15 · examples/experiments 10 · assessment 5 · source
traceability 5 · professional relevance 5. Minimums: overall ≥90, accuracy
≥90%, depth ≥85%, completeness ≥90%, zero critical factual errors.

Editorial rubric (100): sequence 20 · coherence 15 · paragraph/sentence 15 ·
pacing 10 · headings 10 · terminology 10 · examples/visuals placement 10 ·
annotation/formatting 5 · opening/closing 5. Minimums: overall ≥90, sequence
≥90%, coherence ≥85%, no prerequisite-order violations.

Review loop per lesson/module (Part 8): research → design → draft →
independent technical review → educational review → adversarial review →
revision → re-evaluation → PASS/REVISE/BLOCKED. A PASS means the review
process passed — never that the learner approved.

## Assessment standards (Part 10)

Mix of: definitions, explain-why, predict, trace, identify-error, debug,
compare, apply, trade-offs, design — level-appropriate. Every item: clear
stem, verified key, explanation incl. why wrong options tempt, difficulty
tag, concept(s) tested. Items independently solved before publishing.

## Required artifacts (Part 13)

`SOURCE_CATALOG` (= `docs/sources/SOURCE_INVENTORY.md`) · `BOOK_ANALYSIS/`
per book · `KNOWLEDGE_MAP.md` (concept graph + mastery levels) ·
`SOURCE_TO_CONCEPT_MATRIX.md` · `CURRICULUM_ARCHITECTURE.md` ·
`CURRICULUM_COVERAGE_MATRIX.md` · this standards file ·
`LESSON_REVIEWS/` · `DEVELOPMENT_LOG.md`. Artifacts must reflect reality;
empty files are worse than absent ones.

## Workflow gates (Part 15)

Phase 1 source analysis → approval → Phase 2 knowledge engineering →
approval → Phase 3 curriculum architecture → approval → Phase 4 lesson
development (module by module, checkpoints) → Phase 5 module validation →
Phase 6 continuous improvement from learner feedback. Approved content is
not rewritten without demonstrated cause.
