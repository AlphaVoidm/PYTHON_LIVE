# Phase Plan & Gates

Companion to `PROJECT_VISION.md`. Development proceeds phase by phase.
**Each phase ends at a gate: no work on the next phase begins until the
user has reviewed and approved the current phase.** Major architectural
decisions are never made without approval.

## Current status

- ✅ Master vision received and recorded (`PROJECT_VISION.md`).
- ✅ Repository inspected (read-only): it currently contains only the
  reference book PDFs — 29 PDF files across 10 top-level items (≈89 MB).
  No application code exists yet.
- ⏸️ **Stopped here, awaiting the user's next instruction**, per the vision:
  *"Do not begin implementation."*
- Phase 1 has **not** been started.
- ✅ **2026-12-27 (user-directed, pulled forward ahead of Phases 1–3):**
  source strategy drafted for review — `docs/sources/SOURCE_INVENTORY.md`
  (verified editions; ⚠️ local copies of B1/B3 are *earlier* editions than
  approved, B2 is an Early Release — decisions required at this gate),
  `docs/sources/COVERAGE_METHODOLOGY.md`,
  `docs/sources/SOURCE_TO_TOPIC_MATRIX.md` (preliminary). **No lessons
  until the user approves the source strategy** (and, later, the
  curriculum map). Phases 1–3 remain pending.
- ✅ **2026-12-27:** user approved the two additional volumes (now
  B9/B10 in the inventory; local-file provenance/licence holds remain).
  **Phase 1 (environment/stack/skills preparation) executed** per user
  instruction — report in `docs/phase1/` (environment verified; stack
  dry-run, Pyodide and Vitest smoke-verified; GSAP skills installed in
  `.agents/skills/`; Playwright browsers blocked in sandbox). **No app
  scaffolded.** ⏸️ Awaiting user review + decisions (report §10) before
  Phase 2.
- ✅ **2026-12-27:** user approved the six extra resources + entered the
  development phase (incremental DESIGN → … → APPROVE cycle; strict
  §13 educational quality gate). Suitable skills installed
  (`docs/phase1/SKILL_INSTALL_ADDENDUM.md`). **Design direction +
  first-milestone (vertical slice) proposal drafted for approval:**
  `docs/design/DESIGN_DIRECTION.md`,
  `docs/design/FIRST_MILESTONE_PROPOSAL.md` (Module 01, Lessons
  1.1–1.3 with objectives/prerequisites/interactions; decisions D1–D6).
  ⏸️ **Stopped at the gate — no scaffold, no lessons written** until the
  user approves the lesson scope/design.
- ✅ **2026-12-27:** user approved recommendations D1–D6. **Module 01
  vertical slice implemented** (Next.js app, Pyodide 3.13.2 lab in a
  browser worker, Night Lab/Daylight Bench, three lessons with
  truth-model visualisations, labs and checks; localStorage progress).
  Verification: lesson-code execution 17/17 (`scripts/verify-lessons.py`),
  Vitest 9/9, strict typecheck clean, production build + HTTP smoke
  green; per-lesson §13 author/adversarial reviews in `docs/reviews/`
  (93/94/94). ⏸️ **Stopped at the gate — awaiting user testing and
  acceptance. Real-browser behaviour is unverified in-sandbox (no
  browser available). No expansion until accepted.**

## The phases

| # | Phase | Gate deliverable for user review |
|---|-------|-----------------------------------|
| 1 | Inspect and prepare the AI agent environment | Environment/tooling inventory and readiness report |
| 2 | Evaluate and configure the required skills and tools | Tool/skill selection with rationale |
| 3 | Establish the final technology stack | Proposed stack, alternatives considered, decision record |
| 4 | Curate and organise the educational reference collection | Source catalogue with quality hierarchy, licensing notes, traceability scheme |
| 5 | Design the curriculum and source-verification methodology | Curriculum map with prerequisites/relationships; verification rules (tested examples, version notes, verified vs. implementation-specific vs. uncertain claims) |
| 6 | Define the educational experience and content architecture | Lesson/exercise/lab content model, stored independently of presentation; lesson template; progressive-learning model |
| 7 | Establish the visual identity and UI/UX specifications | Pixel-art design direction, design system, accessibility/readability constraints |
| 8 | Design the software architecture | Architecture proposal incl. isolated code-execution security model — for approval |
| 9 | Implement the application incrementally | Working increments, each reviewed before the next |
| 10 | Test, validate, and improve the final experience | Test/validation results against the quality standards in the vision (§9) |

## Non-negotiable rules carried through every phase

1. Original, synthesised teaching content — never copied from books/sources.
2. Technical claims verified against authoritative references; examples
   tested where possible; version-dependent behaviour identified.
3. No fabricated citations; verified / implementation-specific / uncertain
   claims kept distinct.
4. Code execution isolated from the main application server.
5. Pixel art must never compromise readability or code-lab usability.
6. No phase-skipping and no unilateral major architectural decisions.
