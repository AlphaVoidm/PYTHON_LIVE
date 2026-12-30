# ASCENT — the full-stack AI engineer trail

A personal, interactive platform for becoming an engineer who can build an AI
product end to end — idea, model, data, service, deployment, business. It is a
pixel-art **trail of 59 levels**; each level is one skill, and each level is
taught to textbook depth (not a summary), verified against the books it is built
from, and experienced through a hands-on code laboratory.

**Level 01 (Python Live) and level 02 (Git) are finished and live.** The other 57 levels are
planned on the map and get built one at a time, when their books arrive.

The trail grew to **55 levels across 6 regions** in round 55, to **58** in round 56 and
to **59** in round 57 after an outside curriculum audit was merged in — merges, one split, one
cut, six new levels, and a researched book set attached to every level that has
one. Levels are numbered in teaching order, so `SELECT` is not the first thing
you meet in SQL; a database is.

The name changed in round 54: the site is no longer "Python Live" (that is now
the name of level 01 only). `ASCENT` is the platform; the Python course keeps its
identity inside level 01.

## The trail

| Route | What it is |
| --- | --- |
| `/` | The trail map: 6 painted pixel-art regions, 59 nodes on a dotted path, a walking dino on the live node, and a spotlight panel for the node you point at |
| `/levels` | The same 59 levels as a plain list, grouped by region |
| `/levels/[num]` | One page per level: Chapter 0 orientation → Chapter 1 the ground → Chapter 2 the deep dive → the artefact that proves it is finished → the book, and what still has to happen before it opens |
| `/python` | Level 01 itself — the 48-lesson Python course described below |
| `/git` | Level 02 — the Git course: 38-lesson audited curriculum plus an optional appendix, rendered from Markdown; twelve provisional lessons still live |
| `/git/curriculum` | the lesson plan, with the source sections and pages behind each lesson |
| `/git/[module]/[lesson]` | One provisional Git lesson (temporary): claims table with book pages, command walkthroughs, a quiz and a practice set |
| `/linux` | Level 03 — the Linux / command-line course: 38-lesson audited curriculum plus an optional appendix, rendered from Markdown (L01 written so far) |
| `/linux/curriculum` | the lesson plan, with the source sections and page ranges behind each lesson |
| `/linux/lesson/[id]` | one Linux lesson, rendered from `docs/level-03-linux/lessons/` |

The trail's data lives in a single file, [`lib/world.ts`](lib/world.ts): 6
`PHASES` and 59 `LEVELS` (num, slug, title, phase, `what`, `topics`, `why`,
`project`, `books[]`, optional `rejectedBooks` / `noGoodBook`, `market`, `status`,
optional `href`/`lessons`). A level's `books[]` is the researched reading set —
each entry carries what the book *carries* inside the level, its weaknesses, and
whether its metadata was actually confirmed (`verified`) — so the UI can tell a
checked edition from a provisional one instead of pretending they are equal. Regions and order come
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

So level 07 (SQL) opens with *"What SQL is, and what a database is before it is
a query"*, then *what a database / DBMS / relational model are, schema design,
normalisation, how a table is stored, transactions* — and only then
`SELECT … EXPLAIN`. Level 01's missing "libraries used for data analysis" ground
is its own level (**04, Python for Data Analysis**), so the gap is not quietly
ignored. The same rule produced the two newest levels: 14 opens TypeScript at
"what the web platform is", 51 opens AI security at "what 'secure' means once a
model has tools".

### Why the list is 55 levels (2026 market review)

The original 44-skill roadmap was checked against current hiring data. What the
postings actually ask for, and what changed here:

| Evidence | Consequence on the trail |
| --- | --- |
| LLMs 63%, Python 59%, **evals 56%**, **agents 50%**, PyTorch 33%, RAG 26%, fine-tuning 26% of AI-engineer postings (390-posting analysis, July 2026) | evaluation, agents, retrieval and inference became first-class levels, not footnotes |
| LinkedIn Jobs on the Rise 2026 ranks AI engineer first; most common skills LangChain, RAG, PyTorch | RAG and agent work sit in a dedicated **LLM engineering** region |
| "Prompt engineering" has grown into **context engineering** — the whole payload per call | level 43 is Context Engineering & Structured Output, and it teaches budgets, memory and structured output |
| MCP (Model Context Protocol) named as the standard way to connect agents to tools | taught inside level 49 |
| Cost and latency named the top production failure modes; caching, batching, model routing asked by name | level 52, LLM Inference & Serving |
| Reviewing an agent-written PR is now its own interview round | level 23, Working with Coding Agents |
| The roadmap had no software-architecture or API-design skill, and both are everyday work | levels 11 and 15 |

Sources: [AI Engineer Roadmap 2026 — 390 job postings](https://dev.to/ali_82f3409ed625e8ba8515b/ai-engineer-roadmap-2026-what-390-job-postings-actually-require-3jdo),
[AI Engineer Roadmap and Skills for 2026](https://unicoconnect.com/blogs/ai-engineer-skills-2026),
[AI Engineer Skills to Look for When Hiring](https://unicoconnect.com/blogs/ai-engineer-skills-when-hiring),
[LLM Engineer Job Reqs in 2026](https://joshpros.com/insights/llm-engineer-skills-2026-real-job-requirements).
Book research for the new levels:
[Best LLM and AI Engineering Books 2027](https://wetheflywheel.com/en/ai/education/books/llm-engineering-books/).

Renumbering note: the trail is numbered in teaching order, so numbers moved
(round 57: foundation 01–10, software engineering 11–24, data engineering 25–34,
ML 35–42, LLM engineering 43–53, scale & ship 54–59). Level 01 is unchanged and
still lives at `/python`.

### Round 56 — the outside audit, and what was actually taken

A curriculum audit was run outside this repo (a general prompt covering all 55
levels, with a book-research phase per level). It came back with ~20 structural
changes, 6 new levels, 4 cuts and book sets for the first 20 levels. It was not
applied wholesale. What happened to it:

| Audit claim | Verdict |
| --- | --- |
| Split *LLM Evaluation, Safety & Guardrails* into evaluation and **AI Security & Red-Teaming** | **accepted** — 46 and 51. They are different jobs: one is measurement, one is adversarial threat modelling |
| Move `git` and the shell **before** Python | **accepted** — 02 and 03. You cannot install, run or version the Python book's exercises without them |
| Data structures and algorithms before SQL | **accepted** — 05–06, SQL at 07 |
| Testing first in the software region | **accepted** — 10 |
| Merge *Design Patterns & SOLID* into architecture | **accepted** — 11, with the pattern catalogue kept as topics and Head First Design Patterns kept as a book |
| Move all Kubernetes out of *Docker & Kubernetes* into the advanced cluster level | **accepted** — 16 is Docker & Compose only; 54 owns pods, services, ingress, Helm |
| Merge *Experiment Tracking* into MLOps | **accepted** — 41 |
| Merge *HuggingFace* into *Transformers & NLP* | **accepted** — 38. It is one toolchain, taught once |
| Rename CV → **Computer Vision & Multimodal Foundations**; Context & Prompt → **Context Engineering & Structured Output**; Web Frameworks → **Web Backends with FastAPI** | **accepted** — 37, 43, 13 |
| `async` before the web framework; cloud after Docker; observability after CI/CD; distributed systems before system design; dimensional modelling after warehouses; lakehouse after dbt | **accepted** — 12, 17, 19, 21, 25, 33 |
| Cut *Distributed Training* | **accepted** — removed. It is a research-team skill; the shipping path does not reach it |
| Add **TypeScript & the Web Platform** (14), **Document AI & Multimodal Ingestion** (48), **Realtime Voice Agents** (50), **Recommender Systems** (45), **AI Governance, Privacy & Licensing** (57), **Online Experimentation & Causal Inference** (58) | **accepted, all six** — the trail had a full-stack UI level with no language under it, RAG over clean text with no way to get clean text, and product questions with no causal method |
| "Level 03 should already assume pandas" | **rejected** — pandas is level 04, and it is a level, not an aside. The library is deeper than one chapter of another skill |
| Watchlist: generative recommendation, full-duplex speech, OWASP Agent Control Standard | **held** — not levels yet. Named inside 45, 50 and 51 so the trail can absorb them when they settle |
| Scout book metadata (ISBNs, page counts, "verified") | **treated as unverified** — shown as *metadata checked* / *unconfirmed* per book, and ISBNs are only rendered for the checked ones. Two titles looked mis-dated in the scout's list ("Pandas Cookbook 3rd ed 2024", "API Design Patterns 2nd ed 2025") and were kept without dates |

What the audit did **not** change: the three-chapter design of every level, the
books-only rule, the no-videos and no-time-estimates rules, and level 01. New
levels were written *into* that shape rather than around it — every one of the six
arrived with its Chapter 0, its prerequisites and its deep dive in the same change,
because `lib/world.ts` throws if a seed has no arc.

### Round 57 — the maths gap

The audit's list had linear algebra and probability but **no calculus**, which is
the one omission that would break every level above it: backpropagation is the
chain rule, and every training failure (divergence, plateau, exploding gradient,
a learning rate one order of magnitude too large) is a statement about a loss
surface. So **09 · Calculus & Optimisation** now sits between linear algebra (08)
and probability (10), and the foundation band is 10 levels:

- limits, derivatives, the chain rule, partial derivatives, the gradient, Jacobian
  and Hessian, Taylor expansion, convexity, Lagrange multipliers;
- gradient descent, SGD and minibatches, momentum, Adam, schedules, clipping,
  numerical stability, forward and reverse-mode autodiff;
- the project is a hand-written reverse-mode autodiff plus both optimisers, with
  the loss curves of a working and a deliberately broken learning rate.

**Information theory** was the second quiet omission: cross-entropy is the loss a
language model trains on, and KL divergence is what fine-tuning and distillation
are regulated with. It does not need its own level — it belongs to probability —
so entropy, cross-entropy, KL divergence and perplexity are now taught inside
**10 · Probability & Statistics**.

Books for 09: *Calculus: Early Transcendentals* (Stewart) as the ground,
*Mathematics for Machine Learning* (Deisenroth, Faisal, Ong — free PDF) as the
applied half, *Convex Optimization* (Boyd & Vandenberghe — free PDF) as the
reference.

Metadata is no longer shown as a warning on the site: you verify the books, the
site states them.

**How a level gets built** (and why most are still locked): a level needs its
book(s) first. 20 of the 59 levels now have a researched book set; the rest show their
candidate and wait. Every page is read start to finish, the corpus is indexed, the
usual way the topic is taught is researched, the three chapters are designed to
cover everything beginner→advanced, and every claim stays traceable to the
uploaded books. One book is rarely enough for a level this size — a database book
sits beside a SQL book exactly as ten Python books sit behind level 01 — so
several are combined. Video and course resources are deliberately excluded, and
there are no study-time estimates anywhere.

## Status

### Level 02 — Git & Version Control

🚧 **A 38-lesson course plus one optional appendix, written lesson by lesson from two books.**
Twelve provisional lessons are live while it is written.

The level is no longer "twelve short lessons". It is a curriculum audited against the actual page text
of both books, then written one lesson at a time at textbook depth. The audit is checked, not asserted:

| Artefact | What it is |
| --- | --- |
| [`docs/level-02-git/AUDIT.md`](docs/level-02-git/AUDIT.md) | the audit: both books' structure, the combined inventory, the curriculum, every exclusion with its reason, and an honest account of what has actually been read |
| `docs/level-02-git/inventory.json` | every heading of both books with its page range and the lesson it belongs to (or the reason it is excluded) |
| `docs/level-02-git/curriculum.json` | site-facing curriculum: units, lessons, sources, status (generated) |
| `docs/level-02-git/LEDGER.json` | per-lesson status in the agreed vocabulary, plus the nine-point gate |
| `docs/level-02-git/lessons/*.md` | **the authoritative lesson content** — the site renders these files |
| `docs/level-02-git/provisional/` | the twelve temporary lessons, removed as their replacements are verified |

Numbers behind it: 1,134 pages across the two books, 555 heading rows re-verified, **931 pages assigned
to a lesson, 203 excluded with a stated reason, 0 unassigned**. Pro Git's printed page numbers are
verified (printed = PDF − 6); Learning Git has none, so it is cited by PDF page and says so.

Scripts, all runnable:

- `python3 scripts/audit/build-inventory.py` — extracts both outlines by font tier and assigns every
  section to a lesson; fails loudly on any unassigned section.
- `python3 scripts/audit/verify-inventory.py` — independent re-check: every heading found on its own
  opening page, ranges tile both books, folio offsets verified.
- `python3 scripts/audit/build-audit-doc.py` — renders `AUDIT.md` and `LEDGER.json` from the JSON.
- `python3 scripts/git/build-curriculum.py` (`npm run build:curriculum`) — regenerates `curriculum.json`
  and the MDX import map the site uses.
- `python3 scripts/audit/check-citations.py docs/level-02-git/provisional` — every claims-table row in the
  provisional lessons is tested against the page it cites.

The provisional twelve lessons remain at `/git/*` and are labelled as such on the hub. They are removed
once their replacements exist and pass the same checks; the retirement checklist and the
provisional-to-new lesson mapping are in
[`docs/level-02-git/PROVISIONAL-RETIREMENT.md`](docs/level-02-git/PROVISIONAL-RETIREMENT.md).

Sources: `PG` = *Pro Git* 2nd ed (Chacon & Straub, Apress 2014, 501 PDF pages) and `LG` = *Learning Git*
(Skoulikari, O'Reilly 2023, 633 PDF pages), both in the repository.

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
