# PYTHON_LIVE — Interactive Python Learning Codex

A personal, interactive platform for learning Python deeply: how it works,
why it behaves the way it does, and how to apply that knowledge in real
programs — taught to textbook depth, verified against official references,
and experienced through a hands-on code laboratory with a distinctive
pixel-art identity.

## Status

✅ **16 modules, 48 lessons, every roadmap node taught.** The curriculum covers the language
(Modules 01–12), then the algorithm/tooling/web/ecosystem layers (13–16). Reach is reported
honestly on `/roadmap`: **47 of 47 roadmap.sh nodes are taught end to end**, each row linked to the
lesson that teaches it.

Verification for every lesson: `npm run verify:lessons` executes every `python` block
(**541 blocks**, CPython 3.11.2, one pandas block skipped by design), `scripts/audit-citations.py`
re-checks every book citation against the scanned book structure (0 findings), `npm test` runs the
viz/curriculum suite, and `npm run typecheck` is clean. All 52 routes are prerendered (`● SSG`).

## Run locally

Requires Node 22 (see `.nvmrc`):

```bash
git checkout arena/2282eea6-python-live
npm run setup   # clean install: removes stale node_modules, runs npm ci,
                # copies the Pyodide runtime into public/pyodide/
npm run dev     # http://localhost:3000
```

**Troubleshooting — `ENOTEMPTY … rmdir '.../node_modules/@swc/helpers/esm'`:**
a previous install was interrupted and left a half-written `node_modules`
that npm cannot replace. Stop any running dev server, then run
`npm run setup` (or manually: `rm -rf node_modules && npm ci`). If a
file is still locked (common on Windows with editors/antivirus, or a
still-running `node` process), close those and retry; as a last resort
rename the folder (`mv node_modules node_modules-old`) and run
`npm ci`, or restart the Codespace/environment.

**Fastest testing:** use a production build — `npm run build && npm start`.

The dev server compiles each route the first time it is requested (the "Compiling…" badge), and in a
small container it can also hit Next's memory threshold and restart, which throws that cache away so
the next lesson compiles twice. A production build prerenders every route as static HTML instead, so
a lesson is served in **10–20 ms** at **~30 KB gzipped** instead of 1–2.5 s of compilation plus
~200 KB unzipped. Measured here:

```text
production  npm start            lesson TTFB 10-19 ms · 52 routes in 0.7 s · gzip on · ETag set
dev         npm run dev          lesson TTFB 1.2-2.5 s first hit (compile), ~0.2-0.4 s warm
dev + warm  npm run warm         precompiles all 52 routes once, so first visits are warm hits
```

If lessons feel slow, you are almost certainly on the dev server, or on a dev server that has just
restarted. Three habits keep it fast:

* **`npm run build && npm start`** for anything that is not active development.
* **`npm run warm`** after starting dev — it walks every route (lessons plus `/atlas`, `/roadmap`,
  `/curriculum`, `/`) with two concurrent requests and prints per-route timing.
* Keep the number of Node processes to one. This sandbox has ~4 GB of RAM; a dev server and a
  production server competing for it is what triggers the restart (and the recompile).

Two deliberate choices behind the numbers: `@monaco-editor/react` and Pyodide live in a lazy chunk
loaded only when a CodeLab approaches the viewport (`components/lab/CodeLabLazy.tsx`), and
`browserslist` targets evergreen browsers so first-load JS stays ~720 KB raw / ~200 KB gzipped. The
lab's first Python run still downloads the ~11 MB Pyodide engine once per session; after that runs
are warm. Dev mode stays on webpack because Turbopack in Next 16.5 rejects `@next/mdx`'s loader
options (function-valued `remarkPlugins`) as non-serializable — verified twice; enabling Turbopack
would require switching to the Rust MDX compiler, which does not support this repo's remark setup.

## Documents

- [`docs/PROJECT_VISION.md`](docs/PROJECT_VISION.md) — the master vision:
  educational philosophy, knowledge sources, curriculum scope, interactive
  experience, visual identity, proposed (unapproved) technical direction,
  AI educational system, and quality standards.
- [`docs/PHASE_PLAN.md`](docs/PHASE_PLAN.md) — the 10 gated development
  phases and the current status. Development waits for the user's go-ahead
  at each gate.
- [`docs/sources/`](docs/sources/) — source strategy (draft, awaiting
  approval): [`SOURCE_INVENTORY.md`](docs/sources/SOURCE_INVENTORY.md)
  (exact editions, publisher-verified, local-copy discrepancies logged),
  [`COVERAGE_METHODOLOGY.md`](docs/sources/COVERAGE_METHODOLOGY.md)
  (source hierarchy, legality, claim-verification workflow), and
  [`SOURCE_TO_TOPIC_MATRIX.md`](docs/sources/SOURCE_TO_TOPIC_MATRIX.md)
  (preliminary source-to-topic coverage matrix). **No lessons exist yet,
  and none will be generated until this strategy is approved.**
- [`docs/phase1/PHASE1_PREPARATION_REPORT.md`](docs/phase1/PHASE1_PREPARATION_REPORT.md)
  — Phase 1 preparation report (environment inspection, stack
  compatibility, skills/resource evaluation, installation evidence,
  security considerations, recommended stack, open decisions), with
  annexes [`STACK_COMPATIBILITY_MATRIX.md`](docs/phase1/STACK_COMPATIBILITY_MATRIX.md),
  [`SKILLS_AND_RESOURCES.md`](docs/phase1/SKILLS_AND_RESOURCES.md), and
  [`INSTALL_VERIFICATION_LOG.md`](docs/phase1/INSTALL_VERIFICATION_LOG.md).
  GSAP's official agent skills are installed under `.agents/skills/`.
- [`docs/design/DESIGN_DIRECTION.md`](docs/design/DESIGN_DIRECTION.md) +
  [`docs/design/FIRST_MILESTONE_PROPOSAL.md`](docs/design/FIRST_MILESTONE_PROPOSAL.md)
  — design-system direction (colour/type/spacing/components/theme,
  skill rules applied) and the proposed first vertical-slice milestone
  (Module 01, Lessons 1.1–1.3) with decisions D1–D6 — approved and
  implemented as the vertical slice (see Status above). Approved
  design skills installed under `.agents/skills/` (see
  [`docs/phase1/SKILL_INSTALL_ADDENDUM.md`](docs/phase1/SKILL_INSTALL_ADDENDUM.md)).

## Reference collection

The repository currently contains the reference book PDFs listed in the
vision (primary and supplementary references, incl. *Python Crash Course*,
*Fluent Python*, *Effective Python*, *Python Cookbook*, *The Quick Python
Book*, *Learning Scientific Programming with Python*, *Automate the Boring
Stuff with Python*, and *Python Programming for the Absolute Beginner*,
plus additional volumes present in the repo). These are held for research
and traceability only: lessons will be original synthesis, never reproduced
text.
