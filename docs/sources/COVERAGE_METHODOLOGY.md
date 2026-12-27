# Coverage & Verification Methodology

**Status:** Draft v1 for user review — 2026-12-27.
**Gate:** This methodology, the source inventory
([`SOURCE_INVENTORY.md`](SOURCE_INVENTORY.md)) and the preliminary matrix
([`SOURCE_TO_TOPIC_MATRIX.md`](SOURCE_TO_TOPIC_MATRIX.md)) must be reviewed
and approved before any lesson is generated. Until then: **no lessons, no
full-text ingestion.**

This document operationalises the user's source-management rules
(vision §6) so that every future lesson can show *where each claim came
from, how it was checked, and on which Python version*.

## 1. Governing principles

1. **Books inform teaching; documentation decides facts.** A book may be
   the clearest explanation, but exact behaviour and version-specific
   facts are taken from official documentation (D1–D7) and, where needed,
   executable checks.
2. **Original synthesis only.** Lessons are written from understanding,
   in our own words, with our own examples. Book text is never copied,
   “lightly paraphrased,” or recombined chapter-by-chapter. The
   curriculum is one unified concept sequence with prerequisites — not
   eight books stitched together.
3. **Nothing is cited that was not actually checked.** No fabricated
   quotations, page numbers, chapter claims, or “the book says…” unless
   the cited edition was verified against its publisher record and the
   passage/topic was located in the copy of record.
4. **Version is part of the fact.** Every version-dependent claim records
   the Python version(s) it was checked on and the docs version relied on.
5. **Uncertainty is labelled, not hidden.** Claims are classified (see §5)
   as verified fact, CPython implementation detail, style/advice, or
   uncertain/open — and lessons must preserve that distinction.

## 2. Source hierarchy (for resolving any question)

| Tier | Sources | Decides |
|------|---------|---------|
| 0 — Authority for facts | D2 Language Reference, D5 Data Model, D3 Builtins, D4 Standard Library, D1 Tutorial (in that rough order for exactness questions) | Exact semantics, API behaviour, version facts — incl. *What's New* per release where relevant |
| 0+ — Implementation truth | D7 CPython source / C-API docs, D6 Developer's Guide | Internals questions (“what does CPython actually do?”) — always labelled implementation-specific |
| 1 — Depth & pedagogy | B2 *Fluent Python* (data model, idiom depth), B5 *Quick Python Book* (current, compact depth), B6 *Hill* (scientific) | Explanations, mental models, “why” — after Tier-0 verification |
| 1 — Practice | B4 *Python Cookbook* (recipes), B3 *Effective Python* (production idiom), B7 *Automate* (applied tasks), B1 *Python Crash Course* (projects) | Worked examples, exercises, engineering judgement — recipes re-tested on current Python before use |
| 2 — Gentle on-ramp | B8 *Dawson* (Python 3.1 era), plus beginner parts of B1/B7 | Learner-friendly sequencing and exercise *patterns* only; never current-version facts |

Rules: a lower tier never overrides a higher tier on a factual question.
Disagreements are logged (§7) and resolved in favour of Tier 0, with the
lesson noting where a book's advice is dated rather than silently
repeating it.

## 3. Legality & licence procedure (applies before any ingestion)

1. **Register first.** No source is ingested until its inventory entry is
   complete: bibliographic identity, verified publisher/author/library
   record, licence posture, Python-version coverage (see inventory
   maintenance rules).
2. **Lawful access only.** Legitimate routes are publisher-direct sales,
   authorised retailers/platforms (e.g. O'Reilly learning platform),
   library lending, and author pages that the author themselves operate.
   An online copy found anywhere else is **presumed not legally
   available** until a licence says otherwise. Never bypass DRM,
   paywalls, or technical restrictions; never use shadow libraries
   (cf. inventory note on B9's watermarked local file).
3. **Presence ≠ permission.** A PDF sitting in this repository proves
   possession of a file, not a licence. Lawful-possession/licence
   confirmation for each repo PDF is a gate item for the user (see
   inventory “Ingestion status”). Until confirmed, repo PDFs are treated
   as *reference copies for metadata/TOC-level orientation only* — not
   ingested, not reproduced, not redistributed.
4. **What may be stored from a book** (once lawfully held and registered):
   bibliographic metadata; table-of-contents headings used for coverage
   mapping; short factual notes in our own words (e.g. “B4 ch. on
   iteration covers X — verified against Tier 0 as follows…”). **Never
   stored:** extracted full text as a retrieval corpus, reproduced
   passages, or reproduced example code presented as the book's.
5. **Exceptions need paperwork.** Free/CC-licensed material (e.g. if B7's
   licence is verified, PSF-licensed CPython/docs material) records the
   exact licence text/URL and attribution requirements in the inventory
   before any use beyond reading.
6. **Attribution & traceability are internal, not decorative.** Source
   IDs (B1…, D1…) let any lesson claim be traced; they do not license
   copying. Public-facing lessons credit sources by ID/title/edition in
   their reference lists, in our own phrasing.

## 4. Bibliographic verification procedure

Exactly as performed for inventory v1, and repeated for any future source:

1. Identify the **approved edition** precisely (title, author, edition,
   publisher, year, ISBN per format).
2. Verify against a **publisher page first**; fall back to a national/
   university library catalogue, then a bookseller record — labelling
   which kind of record each fact came from. Record the URL.
3. Verify the **local copy** against its own title/copyright pages
   (edition statement, ISBN, © year). Log mismatches visibly (inventory
   “Decisions required” table) — never silently relabel.
4. Record **Python-version coverage** from the edition itself (preface/
   “tested with…” statements, publisher copy), e.g. B4 = Python 3.3-era,
   B5 = Python 3.13, B3-local = ≤3.8.
5. Note **legitimate-access routes**; a URL is recorded only if actually
   resolved — guessed publisher URLs are forbidden (inventory B7 note).

## 5. Claim-verification workflow (used for every lesson, later)

For each substantive claim in a draft lesson, a traceability record is
created with these fields:

| Field | Meaning |
|-------|---------|
| Claim ID | Stable ID (e.g. `C-0017`) cited by the lesson |
| Claim (our words) | The assertion as taught — paraphrased, never quoted from a book |
| Claim type | `verified-fact` · `cpython-implementation` · `advice/style` · `uncertain` |
| Tier-0 verifier | D-source + page/section + **docs version** actually consulted |
| Book support | B-ID(s) whose verified scope covers the topic (chapter only if located in the copy of record) |
| Executable check | Script/repl session ID, Python version, environment, result |
| Version scope | Python versions the claim is asserted for; “changed in 3.x” notes |
| Status | `unverified` → `verified` → `superseded` (with successor claim) |

Workflow per claim: (a) draft from Tier-1 understanding → (b) verify
exact behaviour in Tier 0 → (c) run an executable check on the project's
pinned Python version(s) → (d) classify & record → (e) only `verified`
claims may appear as fact in lessons; `advice/style` is phrased as
guidance; `uncertain` is either resolved or explicitly flagged to the
learner. Version-dependent behaviour is always taught *as*
version-dependent (e.g. “≤3.8 …; changed in 3.9 …” with the release-note
reference), never frozen at a book's publication year.

PEP/legal-reference rule: where behaviour originates in a PEP, the PEP
is cited by number after verifying it exists and its status/version.

## 6. Building the source-to-topic coverage matrix

1. **Topic decomposition** comes from the vision's curriculum scope
   (§4), broken into teachable topics with prerequisites — the matrix
   rows. Book chapters do **not** dictate row structure.
2. **Mapping pass (preliminary, current v0):** each topic is mapped to
   B-IDs by *verified publisher scope + edition identity + local-copy
   front-matter/TOC spot checks*, to D-IDs by canonical doc home, with
   “deepest” (conceptual depth) and “practical” (examples/tasks) marked
   **tentatively**. This pass claims no chapter/page citations.
3. **Chapter-verification pass (after inventory approval):** for the
   copies of record, TOCs are checked topic-by-topic; only then may a
   cell be upgraded to “verified coverage” with chapter references
   recorded in the claim register (not invented in the matrix).
4. **Gap rule:** a topic with no deep source, no practical source, or
   only stale-version sources (e.g. packaging, CPython internals — see
   matrix) is recorded as a **gap**. Gaps are filled by proposing
   additional authoritative sources (official guides, PEPs, stdlib docs)
   for user approval — never by quietly lowering the verification bar
   to blogs/forums, and never by generating a lesson around the gap.
5. **Staleness rule:** coverage by an edition whose Python-version scope
   predates the behaviour in question counts as *partial*, with the
   caveat written in the row (e.g. B4 recipes tested on 3.3; B8 on 3.1).
6. **Contradiction rule:** if sources disagree, the matrix cell records
   the disagreement; the claim register resolves it via §2 hierarchy.

## 7. Contradictions, outdated material, change control

- A **discrepancy log** (in the claim register) records: sources in
  conflict, Tier-0 resolution, Python versions involved, and any lesson
  text that must warn about the older behaviour.
- When a new Python release changes taught behaviour, affected claims
  move to `superseded`, lessons are updated, and the version note is
  added — the register keeps the history; nothing is silently edited.
- Inventory/matrix changes are dated and gated like other phases:
  **source strategy → user approval → curriculum design → user approval
  → lessons.** No stage consumes the next stage's approval.

## 8. Originality safeguards for future lesson generation

- Examples are authored for this project and **tested by execution**,
  not transcribed from books (text or code). If a canonical snippet is
  pedagogically unavoidable, it is rewritten independently and the debt
  is recorded in the claim register with its sources.
- Exercises are designed from the topic's concept/prerequisite graph,
  using books only as inspiration for *types* of tasks (tracing,
  prediction, debugging, building) — checked for overlap so no exercise
  is a copy of a book's.
- The unified curriculum's sequence is justified by prerequisites
  (vision §4–5), explicitly not by any single book's chapter order.

## 9. Gate checklist (all must pass before lesson generation)

- [ ] User approves this methodology + inventory + matrix.
- [ ] User decides B1/B2/B3 edition mismatches (obtain approved editions
      or accept local editions with caveats).
- [x] User approved the two additional volumes (2026-12-27) — now
      B9/B10. **Still open:** B9 local-file provenance (watermarked copy —
      use a legitimate O'Reilly copy for chapter work) and B10 licence
      verification from the author's repository.
- [ ] Lawful-possession/licence posture confirmed for every source to be
      used; licence texts recorded where ingestion is intended.
- [ ] Project Python version(s) pinned (which 3.x the course targets and
      tests against) — prerequisite for §5 executable checks.
- [ ] Chapter-verification pass (§6.3) completed for topics scheduled
      first; gaps (§6.4) have approved filler sources or deferred topics.
- [ ] Curriculum map (topics + prerequisite graph) reviewed — the phase
      after this one; lessons still wait for *its* approval too.
