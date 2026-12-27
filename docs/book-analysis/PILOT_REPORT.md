# P1 Pilot Report — Source Analysis & Knowledge Engineering, Module 01 → 02 Boundary

**Date:** 2026-12-27 (Round 13) · **Status:** Presented for user review.
**Nothing in this report is marked approved.** Lesson development does not
begin until the user approves these artifacts.
**Lesson files modified during this pilot: none** (docs only; verifiable in git).

Authorisation: user approval of `EDUCATIONAL_STANDARDS.md` with three
adjustments (2026-12-27) — (1) permanent directive storage, (2) explicit
L0–L4 inspection status, (3) this pilot under a lessons-frozen rule.

## 1. What the pilot was required to demonstrate

- Meaningful chapter-level analysis of multiple relevant books ✔ (4 books)
- What each book contributes beyond the others ✔ (§3 below)
- A concept-level knowledge map ✔ [`../KNOWLEDGE_MAP.md`](../KNOWLEDGE_MAP.md) (K1–K29)
- Prerequisite & dependency relationships ✔ (knowledge map graph)
- A chapter-verified source-to-concept matrix ✔ [`../sources/SOURCE_TO_CONCEPT_MATRIX.md`](../sources/SOURCE_TO_CONCEPT_MATRIX.md)
- Knowledge gaps & missing concepts ✔ (knowledge map §Gaps G1–G8)
- Mastery & depth requirements ✔ (knowledge map inventory, per concept)
- A coherent proposed teaching sequence ✔ (knowledge map, final section)

## 2. Evidence — exactly what was inspected (no more, no less)

Registry: [`INSPECTION_STATUS.md`](INSPECTION_STATUS.md). Summary:

| Source (copy of record) | Inspected in pilot | Analyzed (L3) | Not claimed |
|---|---|---|---|
| B5 *Quick Python Book* 4th ed. ✔ matches approved | Contents; Ch.2; Ch.3 (skim); Ch.4 full; §5.6–5.8 | Ch.2 §2.3–2.4 · Ch.4 §4.3/4.5–4.9 · §5.6 | Ch.1, 5.1–5.5, 6–24 (incl. §1.3.2, Ch.9–10 scope, Ch.7 §7.4 — TOC-located only) |
| B2 *Fluent Python* 2nd **Early Release** ⚠️ pre-final | Front-matter scan; Ch.1 skim; Ch.3 hashing passage; **Ch.6 full** | Ch.6 complete | All other chapters; final-edition wording |
| B7 *Automate the Boring Stuff* 2nd ✔ matches | Contents; Ch.1 full; Ch.2 opening | Ch.1 | Ch.2–20, appendices |
| B1 *Python Crash Course* **1st ed. local** ⚠️ ≠ approved 3rd | Brief contents; Ch.1–2 | Ch.1–2 relevant sections | Ch.3–20, projects; **nothing here is evidence about the 3rd edition** |
| B9 *Learning Python* 5th ⛔ provenance hold | **Nothing relied upon** | — | Everything, pending legitimate copy / lawful-possession record |
| B3, B4, B6, B8, B10 | Inventory-level only (L0; B4/B10 contents noted pre-registry) | — | All chapter content |

Full-book review (L4): completed for **no** source. No book is described as
"analyzed" beyond the chapters listed.

## 3. Headline findings

1. **The pilot sources disagree on the central metaphor — and it is decidable.**
   B7 teaches variables as labeled boxes (Ch.1, printed pp.9–10). B5 §4.3
   ("Buckets or labels?") and B2 Ch.6 refute boxes with runnable aliasing
   experiments boxes cannot explain. Resolution by evidence: **labels**.
   Consequence recorded as a source-selection rule: B7's box language must
   never be adapted, while its evaluation traces and error pedagogy remain
   valuable. This is exactly the cross-source comparison the directive
   demands — search snippets alone would never have surfaced it.
2. **Module 01's model is now source-owned end to end.** Beginner narrative:
   B5 §4.3 (contrast-pair pedagogy: list aliasing vs immutable rebinding).
   Mechanism & precision: B2 Ch.6 (RHS-first *proved*, identity/equality
   defined, `is` discipline boxed, `+=` asymmetry, copy semantics).
   Evaluation/error technique: B7 reduction traces + B1 deliberate-error
   exercises. No concept in K1–K23 lacks an inspected owner or an explicit
   gap entry.
3. **Audit gaps re-examined against sources and given named homes:**
   hashing (K17 — B2 "What is Hashable" → collections module deferral) and
   scope depth (K24 — B5 Ch.9/10 destinations located, inspection pending)
   were previously *silent* in the lessons; the map makes them explicit
   deferrals. Copying (K16) was listed from the Round 10 audit as
   "promised but not taught" — **corrected by the Round 13 validation's
   first-hand re-read**: Lesson 1.3 does teach shallow copying
   (`list(x)`/`x.copy()`, Lab 1.3b), so the residual P2 item is only
   naming the deep-copy destination. See
   [`P1-VALIDATION-P2-PLAN.md`](../reviews/P1-VALIDATION-P2-PLAN.md).
4. **One genuine source-side gap:** the float *representation* surprise
   (0.1+0.2) is taught by **none** of the pilot beginner books (B5/B7/B1
   are qualitative). The matrix records this honestly (G4): M02 must build
   it from documentation + executable experiment, with no invented book
   citation. The standards working as intended looks like this.
5. **Edition/provenance limits are now load-bearing, not footnotes:** B2
   evidence is Early Release (re-verify Ch.6 against final before lesson
   use); B1 is the 1st edition (exercise patterns only); B9 — the natural
   owner of compile-then-run mechanism depth (K6/K29) — is blocked by its
   provenance hold, so K6 stays at simplified-model depth until the user
   resolves B9. No pilot claim exceeds what these copies support.

## 4. Artifacts delivered (this round)

| Artifact | Path | State |
|---|---|---|
| Permanent directive (adjustment 1) | `docs/standards/MASTER_EDUCATIONAL_CONTENT_DIRECTIVE.md` | Verified in place (Round 12); standards reference it |
| Standards revisions (adjustments 1–3) | `docs/EDUCATIONAL_STANDARDS.md` | Approved status + L0–L4 standard + pilot gate recorded |
| Inspection registry (adjustment 2) | `docs/book-analysis/INSPECTION_STATUS.md` | B1–B10 at evidenced levels |
| Book analyses ×4 | `docs/book-analysis/B5-…md`, `B2-…md`, `B7-…md`, `B1-…md` | Chapter-level, pilot scope |
| Knowledge map (K1–K29, graph, gaps, sequence) | `docs/KNOWLEDGE_MAP.md` | Boundary slice |
| Source-to-concept matrix | `docs/sources/SOURCE_TO_CONCEPT_MATRIX.md` | Chapter-verified rows + explicit non-rows |
| This report | `docs/book-analysis/PILOT_REPORT.md` | For review |

## 5. Decisions the pilot hands back to the user

These are **user decisions**; the pilot records them, it does not settle them:

1. **B1 edition** — local 1st ed. vs approved 3rd: obtain legitimate 3rd,
   or formally accept 1st as copy of record (exercise-patterns-only use
   until then is the pilot's working assumption).
2. **B2 edition** — Early Release vs final 2nd: Ch.6 passages to be
   re-verified against final before any lesson derivation relies on them.
3. **B3 edition** — local 2nd vs approved 3rd (no pilot impact; recorded).
4. **B9 provenance** — legitimate copy, or a lawful-possession record
   removing the hold; until resolved, K6/K29 mechanism depth stays capped.
5. **B10 licence** — text to verify before any use beyond reference.
6. **Pilot approval itself** — approve / approve-with-changes / redirect
   before any P2 lesson revision (objectives, deferral notes, citations,
   Part 6K sections, comparison tables, `+=`/copying/`is`-rule repairs)
   is drafted. As instructed, nothing here is pre-approved.

## 6. Proposed next step *if* the pilot is approved

P2 (bounded, per the Round 10 audit remediation plan as corrected by the
Round 13 validation): revise Lessons 1.1–1.3 without breaking their audited
strengths — measurable objectives in the lesson bodies; explicit deferral
notes with destinations (K17 hashing, K24 scope; deep-copy naming);
traceback-anatomy and evaluation-trace additions; book citations for
1.2/1.3 from the verified matrix rows; Part 6K professional-application
sections; comparison tables (identity/equality, mutation/rebinding);
explain-why assessments (B1 valid-typo pattern); B2-final re-verification
pass for every Ch.6-derived claim. Scoped concretely in
[`P1-VALIDATION-P2-PLAN.md`](../reviews/P1-VALIDATION-P2-PLAN.md); not
started here.
