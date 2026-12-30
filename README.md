# ASCENT — the full-stack AI engineer trail

A personal, interactive platform for becoming an engineer who can build an AI
product end to end — idea, model, data, service, deployment, business. It is a
pixel-art **trail of 44 levels**; each level is one skill, and each level is
taught to textbook depth (not a summary), verified against the books it is built
from, and experienced through a hands-on code laboratory.

**Level 01 — Python Live — is finished and live.** The other 54 levels are
planned on the map and get built one at a time, when their books arrive.

The trail grew to **55 levels across 6 regions** in round 55, after checking the
list against what AI-engineer roles actually ask for in 2026 (sources below).
LLM engineering became its own region, and levels were renumbered into teaching
order — `SELECT` is no longer the first thing you meet in SQL; a database is.

The name changed in round 54: the site is no longer "Python Live" (that is now
the name of level 01 only). `ASCENT` is the platform; the Python course keeps its
identity inside level 01.

## The trail

| Route | What it is |
| --- | --- |
| `/` | The trail map: 6 painted pixel-art regions, 55 nodes on a dotted path, a walking dino on the live node, and a spotlight panel for the node you point at |
| `/levels` | The same 55 levels as a plain list, grouped by region |
| `/levels/[num]` | One page per level: Chapter 0 orientation → Chapter 1 the ground → Chapter 2 the deep dive → the artefact that proves it is finished → the book, and what still has to happen before it opens |
| `/python` | Level 01 itself — the 48-lesson Python course described below |

The trail's data lives in a single file, [`lib/world.ts`](lib/world.ts): 6
`PHASES` and 55 `LEVELS` (num, slug, title, phase, `what`, `topics`, `why`,
`project`, `book`, `status`, optional `href`/`lessons`). Regions and order come
from the user's 44-skill roadmap; the "What you learn" paragraph is carried over
verbatim so it doubles as a per-level checklist; `why` and `project` are written
per level here, because a level is only "done" when you can build its artefact.

### How a level is designed (round 54 rule)

The roadmap's topic list is a **wishlist, not a syllabus**. It starts SQL at
`SELECT` and never says what SQL is, what a database is, or why a table has keys —
so every level is now designed in three chapters, in this order, and the level
page renders exactly that order:

| Chapter | What it answers | Where it comes from |
| --- | --- | --- |
| **0 · Orientation** | What is this thing, why does it exist, what is it used for, where does it sit in the product I am building? | authored in [`lib/world-arc.ts`](lib/world-arc.ts) |
| **1 · The ground** | The prerequisites and neighbours the roadmap skips: databases and schema design before `SELECT`, memory and cost before data structures, metrics before models | authored in [`lib/world-arc.ts`](lib/world-arc.ts) |
| **2 · The deep dive** | The roadmap's topics — expanded, ordered, and surrounded by everything else the books cover | roadmap text, per level |

So level 03 (SQL) opens with *"What SQL is, and what a database is before it is
a query"*, then *what a database / DBMS / relational model are, schema design,
normalisation, how a table is stored, transactions* — and only then
`SELECT … EXPLAIN`. Level 01's missing "libraries used for data analysis" ground
became **level 02, Python for Data Analysis**, so the gap is not quietly ignored:
it is the next thing to build.

### Why the list is 55 levels (2026 market review)

The original 44-skill roadmap was checked against current hiring data. What the
postings actually ask for, and what changed here:

| Evidence | Consequence on the trail |
| --- | --- |
| LLMs 63%, Python 59%, **evals 56%**, **agents 50%**, PyTorch 33%, RAG 26%, fine-tuning 26% of AI-engineer postings (390-posting analysis, July 2026) | evaluation, agents, retrieval and inference became first-class levels, not footnotes |
| LinkedIn Jobs on the Rise 2026 ranks AI engineer first; most common skills LangChain, RAG, PyTorch | RAG and agent work sit in a dedicated **LLM engineering** region |
| "Prompt engineering" has grown into **context engineering** — the whole payload per call | level 42 is Context & Prompt Engineering, and it teaches budgets, memory and structured output |
| MCP (Model Context Protocol) named as the standard way to connect agents to tools | taught inside level 44 |
| Cost and latency named the top production failure modes; caching, batching, model routing asked by name | level 47, LLM Inference & Serving |
| Reviewing an agent-written PR is now its own interview round | level 20, Working with Coding Agents |
| The roadmap had no software-architecture or API-design skill, and both are everyday work | levels 10 and 13 |

Sources: [AI Engineer Roadmap 2026 — 390 job postings](https://dev.to/ali_82f3409ed625e8ba8515b/ai-engineer-roadmap-2026-what-390-job-postings-actually-require-3jdo),
[AI Engineer Roadmap and Skills for 2026](https://unicoconnect.com/blogs/ai-engineer-skills-2026),
[AI Engineer Skills to Look for When Hiring](https://unicoconnect.com/blogs/ai-engineer-skills-when-hiring),
[LLM Engineer Job Reqs in 2026](https://joshpros.com/insights/llm-engineer-skills-2026-real-job-requirements).
Book research for the new levels:
[Best LLM and AI Engineering Books 2027](https://wetheflywheel.com/en/ai/education/books/llm-engineering-books/).

Renumbering note: the trail is numbered in teaching order, so numbers moved
(SQL is now level 03, the ML block 31–40, LLM engineering 41–47, scale & ship
48–55). Level 01 is unchanged and still lives at `/python`.

**How a level gets built** (and why most are still locked): a level needs its
book(s) first. Every page is read start to finish, the corpus is indexed, the
usual way the topic is taught is researched, the three chapters are designed to
cover everything beginner→advanced, and every claim stays traceable to the
uploaded books. One book is rarely enough for a level this size — a database book
sits beside a SQL book exactly as ten Python books sit behind level 01 — so
several are combined. Video and course resources are deliberately excluded, and
there are no study-time estimates anywhere.

## Status

### Level 01 — Python

✅ **16 modules, 48 lessons, every roadmap node taught.** The curriculum covers the language
(Modules 01–12), then the algorithm/tooling/web/ecosystem layers (13–16). Reach is reported
honestly on `/roadmap`: **47 of 47 roadmap.sh nodes are taught end to end**, each row linked to the
lesson that teaches it.

Verification for every lesson: `npm run verify:lessons` executes every `python` block
(**541 blocks**, CPython 3.11.2, one pandas block skipped by design), `scripts/audit-citations.py`
re-checks every book citation against the scanned book structure (0 findings), `npm test` runs the
viz/curriculum suite, and `npm run typecheck` is clean. All 100 routes are prerendered (`● SSG`).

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
production  npm start            lesson TTFB 10-19 ms · 100 routes prerendered · gzip on · ETag set
dev         npm run dev          lesson TTFB 1.2-2.5 s first hit (compile), ~0.2-0.4 s warm
dev + warm  npm run warm         precompiles every route once, so first visits are warm hits
```

If lessons feel slow, you are almost certainly on the dev server, or on a dev server that has just
restarted. Three habits keep it fast:

* **`npm run build && npm start`** for anything that is not active development.
* **`npm run warm`** after starting dev — it walks every route (lessons plus `/atlas`, `/roadmap`,
  `/curriculum`, `/`) with two concurrent requests and prints per-route timing.
* Keep the number of Node processes to one. This sandbox has ~4 GB of RAM; a dev server and a
  production server competing for it is what triggers the restart (and the recompile).

Payload after the round-53 pass (measured with `curl` against `npm start`, modern browser, i.e.
the `noModule` polyfill chunk excluded):

```text
route              HTML (gzip)   JS raw     JS gzip    CSS (gzip)
/                   16.8 KB      544 KB     164 KB     11.8 KB
/python                            536 KB     161 KB     11.8 KB
/levels/2           7.7 KB        536 KB     161 KB     11.8 KB
lesson page         30.0 KB       852 KB     266 KB     11.8 KB
images              all 37 sprites/plates 1.26 MB -> 0.40 MB (-68%), served as WebP
```

Three deliberate choices behind the numbers: `@monaco-editor/react` and Pyodide live in a lazy chunk
loaded only when a CodeLab approaches the viewport (`components/lab/CodeLabLazy.tsx`), GSAP +
ScrollTrigger are `import()`ed inside the effect that uses them (`components/home/HomeReveal.tsx`)
so the reveal animation never blocks first paint, and `browserslist` targets evergreen browsers.
Roughly 132 KB gzipped of the remaining JS is the Next 16 router + React DOM, which the app does not
control. The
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
