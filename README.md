# PYTHON_LIVE — Interactive Python Learning Codex

A personal, interactive platform for learning Python deeply: how it works,
why it behaves the way it does, and how to apply that knowledge in real
programs — taught to textbook depth, verified against official references,
and experienced through a hands-on code laboratory with a distinctive
pixel-art identity.

## Status

🚧 **Development phase — Module 01 vertical slice built, awaiting user
acceptance.** The Next.js app (`package.json` present) serves the home
workshop, curriculum path, and Lessons 1.1–1.3 with a real in-browser
Python 3.13 lab (Pyodide worker; nothing executes server-side).
Development remains gated: no expansion beyond the slice until the user
tests and accepts it. See `docs/reviews/MODULE_01_SLICE_REPORT.md` for
verification results and known limitations.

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
The dev server compiles routes on demand (that is the "Compiling…" badge
in the corner) and pays Monaco/Pyodide startup costs per page; production
serves prebuilt chunks, and the labs additionally boot lazily as you
scroll to them. The first Python run still downloads the ~11 MB Pyodide
engine once per browser session — after that, runs are warm. (Dev mode
stays on webpack: Turbopack currently rejects `@next/mdx`'s loader
options as non-serializable in Next 16.5 — verified twice; if you run
dev on Windows it will feel far slower than the production build.)
Measured on a lesson route: dev cold first hit ~30s vs production
~0.02s server response — compile-on-demand is the whole difference.
If lessons feel slow, you are almost certainly on the dev server.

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
