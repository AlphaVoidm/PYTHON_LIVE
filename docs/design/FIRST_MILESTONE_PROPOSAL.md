# First Milestone Proposal — Vertical Slice & Initial Lessons

**Status:** Proposal awaiting user approval — 2026-12-27.
**Design direction:** [`DESIGN_DIRECTION.md`](DESIGN_DIRECTION.md)
(colour/typography/spacing/components/navigation/layouts/animation/
interaction/asset/a11y/theme systems, with skill rules applied).
**Nothing in this proposal is implemented yet.** Per the brief (§4,
§12): lesson scope is approved by the user *before* lessons are
written; per §9/§13 the user tests the slice and accepts or requests
changes before any expansion.

## 1. The vertical slice (one complete, testable experience)

**Module 01 — “How Python runs and remembers”** (3 lessons, beneath).

Deliverables in the slice:

- App shell: top bar (logo, theme + motion toggles, progress),
  world-path rail navigation (lessons linked in prerequisite order),
  breadcrumbs, prev/next on the path. Only working links ship.
- Home page: pixel-workshop hero (hand-authored SVG/CSS layered planes
  — §10 of the direction doc; Pixelcore living-scene upgrade is a
  later spike), “continue where you left off”, module preview.
- Curriculum page: Module 01 district with objectives, prerequisites,
  lesson states.
- Three complete lessons (below) in the standard lesson frame
  (objectives → concept → mechanism → worked examples → experiment →
  misconceptions → exercises → recap/relations), each with its own
  fit-for-concept visualisation and a working Pyodide Code Lab.
- Exercises with instant explanatory feedback (mixed types, §13 B11),
  progress/completion persisted in `localStorage` (single-device v1).
- Responsive layouts + reduced-motion system + both themes tokenised.

**Explicitly out of the slice:** accounts/backend/sync, standalone Lab
page, search, 3D/Three.js scenes, Pixelcore/NB3 asset production
(spikes after), all other modules/lessons, future AI/ML domains
(architecture stays domain-agnostic: content/frontmatter/viz registry
keyed by subject, so new domains slot in later).

## 2. Architecture sketch (separation per brief §7)

```
app/                  layouts, routes: /, /curriculum, /learn/[module]/[lesson]
components/ui/        shadcn primitives, pixel-restyled (buttons, panels, toggles)
components/lab/       CodeLab (Monaco lazy) + usePyodide worker client
components/viz/       StepperFrame (title/hint/readout) + lesson visualisations
components/lesson/    LessonShell, Objectives, Exercise primitives (Predict/…) 
content/lessons/      *.mdx (authored content only) + frontmatter schema
content/curriculum.ts module/lesson registry (order, prereqs, slugs) — data, not UI
lib/                  pyodide-worker, progress store (localStorage), theme tokens
scripts/              verify-lessons.py (executes every snippet), contrast checks
tests/                Vitest (schema, step-models, checkers, tokens)
docs/reviews/         per-lesson §13 review reports (rubric scores, evidence)
```

Content/presentation separation: lesson prose lives in MDX; visualisations
and labs are components the MDX composes; step-models (the *truth data*
behind each visualisation) are typed TS validated against real Python
execution (below). Execution: Pyodide inside a Web Worker — timeout +
output caps, virtual FS, terminate-on-hang; **nothing learner-written
runs on the server** (Phase 1 report §8). Monaco bundled locally,
lazy-loaded only on lab routes.

## 3. Proposed initial lessons

Prerequisite chain: **1.1 → 1.2 → 1.3** (each lesson names the previous
as its link). Source IDs refer to the Phase 1 inventory; mappings are
title-level until the chapter-verification pass (methodology §6.3),
after which claim-register entries cite verified homes. Every code
example will be executed on the target CPython (decision D1) before
the lesson passes review. Facts already spot-verified in this sandbox
(CPython 3.11.2): aliasing/mutation visibility, `list +=` in-place vs
`int`/`str` `+=` rebinding, `==` vs `is` on equal lists, `SyntaxWarning`
for `is` with a literal.

### Lesson 1.1 — Running programs: statements, expressions and output
- **Objectives (assessable):** given a 5-line script, (a) state the
  execution order Python uses and predict each line's effect;
  (b) distinguish an *expression* (produces a value) from a *statement*
  (performs an action); (c) use `print()` deliberately (multiple
  args/separators at awareness level); (d) read a simple traceback's
  last line and say what kind of mistake it reports.
- **Prerequisites:** none — defines REPL vs script, program, statement,
  expression, output from zero.
- **Subtopic checklist (§13C):** interpreter executes source top-to-bottom;
  expression evaluation (innermost/left-to-right at this level);
  `print` is a function call returning `None` (seed for 1.2's “every
  expression yields an object”); comments (`#`) as non-execution;
  reading errors (name/type/message) without fear; edge: statement
  with no effect (`1 + 2` alone); misconception: “the computer displays
  every expression” / “print shows the variable, not its value”.
- **Interactive experiences:** (i) *Execution-flow stepper* — line
  highlight + console panel filling as you step (linear flow viz);
  (ii) Predict→Run in the lab (predict each print before running);
  (iii) “break it” experiment: provoke and read two error kinds.
- **Exercises:** predict-output (3), trace-ordering, spot-the-error
  (debugging), mini-write (produce given output exactly).
- **Sources (preliminary):** D1 Tutorial (first steps), D2 (statements/
  expressions) for verification; B5/B7/B1 teaching order inspiration,
  B9 for REPL/script framing. All verified per-read before writing.

### Lesson 1.2 — Names refer to objects (variables are not boxes)
*The flagship lesson (brief §13A's example, taught to full depth).*
- **Objectives:** given aliasing/rebinding snippets, (a) draw the
  name→object state after each line; (b) explain assignment as binding
  a name to an existing object (evaluation order: RHS evaluated first);
  (c) predict whether mutation through one name is visible through
  another, and why; (d) distinguish rebinding a name from mutating an
  object; (e) state that every value — including `type` objects and
  functions — is an object with a type.
- **Prerequisites:** 1.1 (statements, print, expressions). Defines
  *object, name/binding, reference (as the name→object link), identity*
  before use.
- **Subtopic checklist:** mental model (names are labels/tags, objects
  live in the runtime heap model); assignment doesn't copy; multiple
  names → one object (`a=[1,2]; b=a`); rebinding (`b=[9]` breaks the
  link, `a` unaffected) vs mutation (`b.append` — both see it);
  names are resolved at runtime (undefined name → `NameError`);
  `type(x)` reveals the object's type; `id()` as identity witness
  (implementation note: a CPython memory-address-flavoured number —
  identity, not the address itself, is the lesson);
  misconceptions: “variable = box containing value”, “assignment copies
  the value”, “`b=a` makes two equal lists” (it makes one list, two
  names); relation forward: lists/objects chapter, function arguments.
- **Interactive experiences:** (i) *Name↔Object memory visualisation*
  (the signature viz): names panel ⇄ objects panel with connecting
  links; step assignment/mutation/rebinding and watch links rewire
  while object cards stay put or change in place — model-driven
  (Anatomy truth-first: one state model drives diagram + readout +
  code highlight); (ii) predict-then-run lab (aliasing predictions);
  (iii) identity explorer: toggle between “same object” and “equal but
  distinct” constructions and watch `is`/`==` verdicts (teaser →
  full treatment 1.3).
- **Exercises:** state-drawing (choose-the-diagram), predict-output,
  explain-why (short choice + reasoning), fix-the-mental-model
  debugging (why did `a` change?), write-the-binding (construct code
  so both names see one change).
- **Sources (preliminary):** D5 Data Model (objects/names), D2
  (assignment semantics), D1; B9 (how Python runs/names depth — from a
  *legitimate* copy per inventory hold), B2 (data-model depth), B5
  (current, “data types as objects”), B1-approved-3rd beginner path.

### Lesson 1.3 — Mutable and immutable objects: when changes stick
- **Objectives:** given mixed snippets, (a) classify common built-in
  types as mutable/immutable and justify from behaviour; (b) predict
  results of `+=` on list/int/str and explain in-place vs
  rebind semantics precisely; (c) distinguish `==` (value equality)
  from `is` (identity) and choose correctly; (d) diagnose a classic
  aliasing bug and fix it two ways (rebind vs copy — copy methods
  introduced only as needed, deepened in the collections module);
  (e) explain why immutable “change” appears to work (new object).
- **Prerequisites:** 1.2 (binding/objects). Defines *mutable/immutable,
  identity, equality* formally here (1.2 previews identity).
- **Subtopic checklist:** mutability as property of the object's type
  API (`list` offers in-place ops; `int`/`str`/`tuple` don't);
  mutation operations (`append`, item assignment) vs rebinding;
  augmented assignment = in-place-or-rebind depending on type
  (verified in sandbox); equality contracts (`==` compares values,
  `is` compares identity; `is` with literals → `SyntaxWarning`,
  small-int/string interning labelled **CPython implementation detail,
  never to rely on**); nested mutation through aliases (dict-of-list
  teaser); misconceptions: “`= ` copies”, “strings change in place”,
  “`is` is the fast `==`”, “equal objects are the same object”;
  relations: collections module next, hashing preview (mutable =
  unhashable *because* contents can change — one paragraph + link,
  full treatment later); version note: none of 1.1–1.3 semantics are
  version-varying across 3.11–3.14 (checked); interning details are.
- **Interactive experiences:** (i) *Mutation stepper* — one object card
  edited in place across steps, all bound names highlighted, with a
  before/after “who can see this?” readout; paired contrast stepper
  (int `+=` creates a new object, old card remains); (ii) aliasing-bug
  debugging challenge in the lab (two names, one surprise, fix it);
  (iii) identity-vs-equality sorting playground (pair cards → predict
  `is`/`==`, then verify).
- **Exercises:** predict-output (incl. `+=` traps), classify-and-justify,
  debug-the-alias, choose-`is`-or-`==`, write-code-so-that (both names
  see / don't see a change).
- **Sources (preliminary):** D5/D3 (types, identity), D4 (list/str/int
  behaviours), D2 (augmented assignment); B2 (mutability depth), B9,
  B3-approved (idiom: `is` discipline), B4 recipes for later exercises —
  all re-verified on target CPython.

## 4. Quality gate (how each lesson earns “complete”)

Per brief §13, before any lesson is presented as ready:
1. **Topic checklist** (§13C) drafted from sources; lesson written to it.
2. **Execution verification:** every snippet run on target CPython
   (Pyodide pin + local CPython); step-models asserted by automated
   tests against real runs; claim-register entries per methodology §5
   (Tier-0 verifier, docs version, `verified/implementation/advice`
   class — incl. the interning `CPython-implementation` label).
3. **Independent adversarial review (§13 D/E):** a separate review pass
   (checklist of the brief's 10 rejection questions) recorded in
   `docs/reviews/L1.x.md` — what was criticised, what changed.
4. **Rubric (§13F):** technical accuracy ≥90%, depth ≥85%, completeness
   ≥85%, overall ≥90%, zero critical errors — scores justified by
   evidence in the review report, never asserted.
5. **Presentation ≠ acceptance (§13I):** passing the AI gate only
   makes the lesson *ready for the user's testing*. The user's verdict
   approves the standard for future batches (§13J).
Rejected lessons stay rejected (brief §13G) until revised and re-reviewed.

## 5. Testing plan for the slice (brief §8, honestly scoped)

- **Automated here:** TypeScript strict build (`next build`),
  Vitest suites (frontmatter/schema, step-model↔Python assertions in
  `scripts/verify-lessons.py`, exercise checkers, token contrast
  computations), Pyodide lab smoke (run snippet, capture output,
  enforce timeout).
- **Authored here, executed on user machine/CI:** Playwright scenarios
  (nav, stepper keyboard flow, predict-gate, theme/motion toggles,
  360 px layout) — browsers can't download in this sandbox (Phase 1).
- **Manual QA checklist** (visual/educational/functional/technical per
  brief §8) run before presenting; known limitations listed with the
  milestone, never hidden.
- The user tests via the Arena live preview and requests changes;
  refinements loop until acceptance (§9 of the brief).

## 6. Decisions requested with approval of this proposal

| # | Decision | Recommendation | Alternative |
|---|---|---|---|
| D1 | Course Python target version → Pyodide pin | **3.13.x** (matches B5/B3-approved coverage; mature) | 3.14.x (matches latest Pyodide bundle here) |
| D2 | Themes in slice | **Night default; Daylight tokenised & toggleable in slice** | Night only in slice, light later |
| D3 | Hero scene route | **Hand-authored SVG/CSS pixel planes in slice** (deterministic, no Chrome needed); Pixelcore living scene as follow-up spike | Pixelcore first (needs Chrome-capable machine now) |
| D4 | Lesson scope | **Module 01 as §3 (1.1–1.3)** titles/objectives/viz as proposed | Swap 1.3 for another foundational topic |
| D5 | Progress storage | **`localStorage` in slice** (no backend) | Defer progress to a later milestone |
| D6 | Unslop identity | **heydamir/unslop (UI) installed** this phase on contextual assumption | You meant a writing-style Unslop → swap before use |

On your approval I will: scaffold the app (only then), build the
design system primitives, write Lesson 1.1 first and run it through
the §13 gate for your early look before 1.2/1.3 (incremental within
the milestone if you prefer), then present the slice for testing.
Without approval, nothing gets scaffolded.
