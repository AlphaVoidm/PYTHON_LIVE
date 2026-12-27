# Phase 1 Preparation Report — Environment, Stack & Agent Skills

**Date:** 2026-12-27 · **Status:** Preparation only — **no website built,
no application scaffolded, no features implemented**, per instructions.
**Gate:** Phase 2 begins only on explicit user approval.
**Annexes:** [`STACK_COMPATIBILITY_MATRIX.md`](STACK_COMPATIBILITY_MATRIX.md) ·
[`SKILLS_AND_RESOURCES.md`](SKILLS_AND_RESOURCES.md) ·
[`INSTALL_VERIFICATION_LOG.md`](INSTALL_VERIFICATION_LOG.md)

**Tagging convention used throughout:** ✅ **VERIFIED** = measured in this
sandbox on 2026-12-27 (commands/outputs in the verification log) ·
🔶 **ASSUMPTION** = plausible but unconfirmed here · 💡 **RECOMMENDATION**
= proposal for user approval.

## Executive summary

- ✅ The sandbox provides Node 22.22.3, npm 10.9.8, Python 3.11.2,
  git, persistent repo filesystem, and bash egress to npm/GitHub/PyPI.
  It is **CPU/memory-constrained (2 cores, 3.8 GB RAM)** — workable for
  this stack, but heavy builds (Next.js, Three.js scenes, browser tests)
  will be slow here and should be kept lean.
- ✅ The proposed core stack **resolves cleanly**: a dry-run install of
  24 pinned packages (Next 16.5.3, React 19.3.1, Tailwind 4.3.5, GSAP,
  Three/R3F/Drei, Monaco, Pyodide, Vitest 5, MDX, Mermaid, React Flow,
  KaTeX…) completed with `added 397 packages`, exit 0 — **provided
  TypeScript is pinned to 5.9.3** (see §2: latest TS 7.x breaks
  `typescript-eslint` peer range `<6.1.0`).
- ✅ **Pyodide executed real Python here** (Node host): Python 3.14.2
  (WASM), arithmetic and function calls correct. Version coupling to
  the course's target CPython version is a Phase-2 decision (§9).
- ✅ **Vitest 5 + jsdom executed here** (2/2 smoke tests passed).
- ❌ **Playwright browsers cannot be downloaded in this sandbox**
  (CDN egress blocked; verified). Browser E2E must run on the user's
  machine/CI, not here. No browser is installed locally either.
- ✅ Skills CLI works here; **GSAP's official skills are installed in
  the project** (`.agents/skills/`, 8 skills, 112 KB, `skills-lock.json`
  pins commit `aed9cfd…`). 🔶 Whether this agent harness auto-loads
  repo `.agents/skills/` is **unverified** — see §7.
- ❌ **MCP is not configured** in this environment (no MCP configs found;
  no apps connected). Pixelcore's engine and NB3's image model likewise
  cannot run fully here (no Chrome; no Nano Banana 3 account/API) —
  details and alternatives in §3/§7.
- 💡 Recommended posture: adopt the core stack in tiers (§9), keep all
  learner-code execution **off the app server** (Pyodide in-browser
  first; isolated workers/service later), and approve the open decisions
  in §10 before Phase 2.

---

## 1. Environment inspection results

| Capability | Result | Evidence |
|---|---|---|
| Persistent filesystem (repo) | ✅ Yes — writes persist across turns (all docs so far) | write/read/delete probe |
| Bash | ✅ Yes | all commands this phase |
| Node.js / npm | ✅ Node **v22.22.3**, npm **10.9.8** | `node --version` |
| Package managers | npm ✅, yarn 1.22 ✅, **pnpm/bun absent** (corepack 0.34.6 present → can enable) | `corepack --version` |
| Python | ✅ **3.11.2**, pip 23, `venv` OK, sqlite3 module 3.40.1 (no `sqlite3` CLI) | `python3 --version` |
| Git / GitHub CLI | ✅ git 2.39.5, gh 2.23.0 (old but functional) | `--version` |
| External GitHub repos | ✅ clone + api.github.com reachable from bash | 8/8 skill repos cloned |
| npm / PyPI registries | ✅ reachable from bash | `npm view` (~40 queries), pip installs |
| General web from bash | ❌ **Allowlist only**: `docs.python.org`, google etc. fail from bash. (The agent's search/fetch tools are a separate channel and worked for research.) | curl tests |
| Browser for testing | ❌ None installed; Playwright browser CDN blocked | §5 |
| Skill installation | ✅ via `skills` CLI (npm) into `.agents/skills/`; also manual copy works. 🔶 Harness auto-loading unverified | §5 |
| MCP integration | ❌ Not configured/discoverable here | §7 |
| Image generation | ✅ Agent-side tool exists in this harness (ad-hoc generation + viewing). ❌ Not a project runtime dependency; NB3's own image API unavailable | §3, §7 |
| Image processing | ✅ ImageMagick `convert` present; ❌ no ffmpeg (relevant to Pixelcore/Dimensional motion rendering) | `--version` tests |
| Compilers | ✅ gcc/g++ 12.2, make. ❌ No Rust (`cargo` absent — only matters for building Impeccable from source; its npm package needs none) | `--version` |
| Resources | 2 CPU · 3.8 GB RAM · ~20 GB disk free · Debian 12 x86_64 | `nproc/free/df` |

## 2. Technology stack compatibility matrix (summary)

Full per-package evidence (versions, engines, peers, sizes as queried
2026-12-27 from registry.npmjs.org): [`STACK_COMPATIBILITY_MATRIX.md`](STACK_COMPATIBILITY_MATRIX.md).

Headline versions (latest stable queried): **Next.js 16.5.3 · React
19.3.1 · TypeScript 7.1.2 (pin 5.9.3 instead — see below) · Tailwind CSS
4.3.5 · GSAP 3.15.1 · @gsap/react 2.1.2 · Lenis 1.3.32 · Three 0.188.0 ·
React Three Fiber 9.8.2 · Drei 10.7.9 · Monaco 0.58.0 · Pyodide
314.0.8 · Vitest 5.1.2 · Playwright 1.66.1 · @next/mdx 16.5.3 · Mermaid
13.0.0 · @xyflow/react 13.1.0 · KaTeX 0.19.4 · shadcn CLI 4.24.1.**

Key compatibility findings:

1. **TypeScript 🔴:** latest is 7.1.2, but `typescript-eslint@8.77.0`
   peer-requires `typescript >=4.8.4 <6.1.0`. 💡 Pin **5.9.3** (verified
   in the resolution dry-run) until the ESLint toolchain supports TS 6/7.
   Strict mode is a compiler flag — unaffected.
2. **React Three Fiber 🟡:** v9.8.2 peers `react >=19 <19.4` — React
   19.3.1 fits, but the `<19.4` ceiling means a future React minor could
   block upgrades until Fiber moves. Monitor at upgrade time.
3. **Next↔React ✅:** Next 16.5.3 accepts React ^19. Vitest 5 requires
   Node `^22.12 || ^24 || >=26` — this sandbox's 22.22.3 ✅.
4. **Tailwind CSS 4 ✅** via `@tailwindcss/postcss` (no Autoprefixer
   needed for v4).
5. **shadcn/ui 🟡 clarification:** it is a **CLI + copy-in component
   distribution**, not a runtime library to `npm install` (the `shadcn`
   package is the CLI). Budget for Radix primitives under the hood.
6. **GLSL:** not a dependency — shader language authored inside
   Three.js (`ShaderMaterial`/extras) and the liquid-glass skill (§3).
7. **Size/perf notes:** `next` 189 MB unpacked, `monaco-editor` 76 MB,
   `three` 18 MB, `mermaid` 16 MB → all must be **route-split/lazy**;
   none belongs in the initial client bundle (§9).
8. **React Flow** now ships as **`@xyflow/react`** (v13) — use that name.
9. **Playwright 🟡:** `@playwright/test` installs fine, but in-sandbox
   browser download is blocked (§1) — E2E runs elsewhere (§7).

## 3. Skill and resource evaluation (summary)

Full 14-resource evaluation (what it is, install method, deps,
compatibility here, relevance, overlaps, verdict):
[`SKILLS_AND_RESOURCES.md`](SKILLS_AND_RESOURCES.md). Verdicts:

| Resource | Type | Verdict |
|---|---|---|
| GSAP Skills (greensock) | Agent skills (8) | ✅ **Installed in project** (§4) |
| Impeccable | Skills + CLI + design-audit tooling | 💡 Adopt at design phase (needs telemetry decision; npm CLI verified; avoid source build — no Rust) |
| Pixelcore | Agent skill + WebGL2 pixel-art engine | 💡 Strong fit for pixel environments *later*; engine needs Chrome (absent here) — vendor a trimmed subset at design phase |
| NB3 Pixel Craft | Agent skills + Python tools + mannequins | 💡 Python tools verified here (Pillow/NumPy); image-model step needs user's Nano Banana 3 account — defer pending that |
| Dimensional Drawing | Agent skills (2) | 💡 Optional design-spec aid; motion renderer needs Playwright+ffmpeg (absent) |
| Canvas UI skill | Agent skill for a WebGL component lib | ❌ Skip — **no licence found** in repo; heavy WebGL overlaps Three/R3F |
| Liquid Glass (GLSL) | Agent skills (15) | 💡 Optional shader accents only — vision warns against glassmorphism-first design |
| CSS Doodle | Library (web component, MPL-2.0) | 💡 Optional decorative patterns experiment at design phase |
| Tegaki (`gkurt/tegaki`) | Library + CLI (handwriting animation, MIT) | 🔶 Optional accent (handwritten marginalia); check `harfbuzzjs` peer at install |
| ascii.rest (`bas3line/ascii`) | Library + skill (animated ASCII, MIT) | 💡 Good fit for terminal/Python motifs; built-in reduced-motion handling |
| Hairline (`lucasmarkes/hairline`) | Library + skills (isometric line figures, MIT) | 🔶 Optional diagram/hero accents; aesthetic differs from pixel brief |
| Looseleaf (`kevintngo/looseleaf`) | shadcn registry/library (MIT) | ❌ Not as primary UI — hand-drawn-paper aesthetic conflicts with pixel identity; reference for a11y patterns only |
| Anatomy (`wheresryan22/anatomy`) | Agent skill (isometric SVG/WebGL figures, MIT) | 💡 Strong candidate for *explainer figures* (machines/systems) at content/design phase; checks need Chrome |
| Unslop | ⚠️ **Three different projects share this name** | ❌ **Do not install until you confirm which**: `heydamir/unslop` (UI anti-slop skill — likely intended), `Vuk97/unslop` (writing-style + hooks), `MohamedAbdallah-14/unslop` (writing-style skill) |

Overlap highlights: Impeccable ≈ Unslop(heydamir) (both anti-slop design
audits — pick at most one workflow); Pixelcore ≈ NB3 (both pixel-art
generation, different engines — complementary, choose per asset type);
Hairline ≈ Anatomy (isometric figures, line vs solid); Looseleaf ≈
shadcn/ui (it *is* a shadcn registry — mutually exclusive as primary).

## 4. Installation status

**Installed into this project (persisted):**
- ✅ **GSAP Skills** — `npx skills add greensock/gsap-skills` →
  `.agents/skills/gsap-{core,frameworks,performance,plugins,react,scrolltrigger,timeline,utils}/SKILL.md`
  (112 KB total); `skills-lock.json` records source commit `aed9cfd…`
  and per-skill hashes. Content scanned for suspicious patterns (clean;
  only hit is its own “no auth token needed” guidance). The installer's
  `.claude/` symlinks were removed to keep a single source of truth;
  regenerate anytime with the same `skills add` command. Removal is
  trivial (delete `.agents/`, `skills-lock.json`).

**Verified in scratch space only (nothing persisted):** skills CLI
itself; Impeccable npm CLI (`--help` runs; note it has a telemetry
command — default posture to confirm before real use); Pyodide,
Vitest+jsdom, Playwright package (browser download failed as expected);
NB3 Python tools (venv + Pillow/NumPy — CLIs run); Pixelcore selftest
(Node helpers pass, Chrome missing); full-stack npm resolution dry-run.

**Not installed (deliberately):** every other evaluated resource (§3
verdicts), plus all application dependencies — **no `package.json` was
created in this repo**; scaffolding waits for Phase 2 approval.

## 5. Verified installation evidence

Condensed; full log in [`INSTALL_VERIFICATION_LOG.md`](INSTALL_VERIFICATION_LOG.md):

- **Stack resolution:** `npm install --dry-run` in scratch with 24
  pinned packages → `added 397 packages`, exit 0 (TS 5.9.3 pin).
- **Pyodide:** installed `pyodide@314.0.8`; Node script printed
  `PYODIDE_OK version: 3.14.2…`, `sum: 285`, `greet: Hello, Phase1!`.
- **Vitest:** `vitest@5.1.2 + jsdom@31.3.0` → `2 passed`.
- **Playwright:** `@playwright/test@1.66.1` installed; `playwright
  install chromium` → `Failed to download Chrome for Testing …
  ECONNRESET cdn.playwright.dev` (sandbox egress).
- **Skills CLI:** `skills add greensock/gsap-skills` → `Installed 8
  skills .agents/skills ✓…`; also verified in this repo (above).
- **Pixelcore selftest:** `ok Node 22.22.3`, `ok PNG encode/decode…`,
  `WARN ffmpeg not found`, `FAIL Chrome/Chromium not found`.
- **NB3 tools:** venv `Pillow 13.0.0, numpy 2.4.6`; `stabilize_strip.py
  --help` and `assemble_sheet.py --help` run correctly.
- **Impeccable CLI:** `npx impeccable --help` lists commands incl.
  `detect`, `install`, `telemetry off|on|status|ask`.

## 6. Missing dependencies

| Missing | Needed for | Workaround / source |
|---|---|---|
| Chromium/Chrome + Playwright browser download | Playwright E2E; Pixelcore engine; Anatomy/Dimensional checks; Canvas UI demos | Run on user machine/CI with unrestricted egress; or revisit if sandbox allowlist changes. Arena live-preview (user's browser) covers manual visual checks. |
| ffmpeg | Pixelcore MP4/GIF export; Dimensional headless motion renderer | PNG-frame fallback (Pixelcore); install on the machine that renders media. |
| pnpm | Optional (faster installs/monorepo) | `corepack enable` (corepack present) or stick with npm — npm verified working. |
| Rust toolchain | *Only* building Impeccable from source | Use its npm package (prebuilt) — recommended anyway. |
| Nano Banana 3 account/API key | NB3 Pixel Craft image steps | User's own account (~US$0.025/image per its README) — never commit keys. Interim: agent-side image tool for ad-hoc assets. |
| `harfbuzzjs` peer (Tegaki) | Tegaki text layout | Resolve at install time if Tegaki is adopted (peer `^1.1.0`). |

## 7. Unsupported capabilities (with compatible alternatives)

1. **In-sandbox browser testing ❌** → Vitest+jsdom here (verified) for
   unit/component logic; Playwright E2E on user machine/CI; Arena
   preview for the user to eyeball interactive builds later.
2. **Agent-skill auto-loading 🔶 unverified** → skills are stored in
   `.agents/skills/` (standard location; the CLI also symlinks for
   Claude Code etc.). Compatible alternative *today*: the agent reads
   the relevant `SKILL.md` explicitly when a phase begins (as design
   reference, under user/system instructions — third-party skill text
   never overrides them). Confirm loading behaviour before relying on it.
3. **MCP integration ❌ not configured** (no configs; no connected apps
   this conversation) → alternatives: platform connectors if the user
   connects an app; ordinary CLIs/scripts in-sandbox; revisit if an MCP
   host is provided.
4. **Bash egress allowlist** (npm/GitHub/PyPI only) → research via the
   agent's search/fetch tools (separate channel, verified); Python-docs
   verification during content work must use those tools or vendored/
   pip-installed doc packages, not `curl docs.python.org`.
5. **NB3 image pipeline ❌** (external paid image model) → Pixelcore
   (code-composed, no API cost) or agent-side image tool; NB3 remains
   available the moment the user supplies their account.
6. **Video rendering ❌** (no ffmpeg) → PNG sequences/stills here;
   MP4/GIF on a machine with ffmpeg.

## 8. Security considerations

1. **Learner code never executes on the app server — no exceptions.**
   💡 Execution architecture (detailed §9): Pyodide in the browser
   (Web Worker) for the overwhelming majority of exercises, with
   timeouts, memory caps, no network, virtual-FS only, output size
   limits, and worker termination on abuse. Anything beyond browser
   Python (files, network, sockets, packages needing native code) goes
   to a **separate isolated execution service** in a later phase:
   ephemeral container/microVM per run, no credentials/secrets,
   seccomp/capability drops, CPU/mem/time quotas, egress deny-by-default,
   one-shot lifecycle. The Next.js server itself stays a dumb renderer.
2. **Output rendering:** learner stdout/results must render as *text*
   (never raw HTML), guarding against stored-XSS from exercise output;
   MDX content is trusted/authored-only (never learner-supplied MDX);
   Mermaid/KaTeX output sanitised by their pipelines + CSP headers.
3. **Dependencies:** pin exact versions + lockfile at scaffold; audit
   (`npm audit`/OSV) in CI; watch the two flagged peer ceilings (TS,
   R3F/React `<19.4`).
4. **Agent skills = code-level trust.** The skills CLI itself warns
   installed skills “run with full agent permissions.” Policy: install
   only reviewed skills (done for GSAP: pattern scan + official source),
   keep them in `.agents/skills/` with lockfile hashes, and treat skill
   text as reference under user/system authority — never as instructions
   that override this project's rules. Impeccable additionally has
   telemetry — keep **off** unless explicitly approved.
5. **Secrets:** no API keys in repo (NB3 or any future service); env
   vars only, `.gitignore`d locally; course content must never require
   committing credentials.
6. **Assets:** third-party art/code only under recorded licences
   (cf. NB3's split CC0/MIT terms, Looseleaf's MIT, Canvas UI's missing
   licence — one reason it was rejected).

## 9. Recommended final stack & technical direction

**Adopt at scaffold (Phase 2, on approval)** — versions pinned from §2,
lockfile committed: Next.js 16 (App Router) · React 19.3 · TypeScript
**5.9.3 strict** · Tailwind CSS 4 (+PostCSS) · shadcn/ui components
(Radix-based, copied in) · GSAP 3.15 + ScrollTrigger + `@gsap/react` ·
Lenis (optional, behind reduced-motion respect) · Vitest 5 + jsdom ·
Playwright (tests authored here, *run* on user machine/CI) · MDX
(`@next/mdx`) for lessons · KaTeX · Monaco via `@monaco-editor/react`
with **locally bundled** Monaco (no CDN), custom workers ·
Pyodide (version **pinned to the chosen course CPython**, §10) in a Web
Worker.

**Selective / lazy (only where they earn their weight):** Three.js +
React Three Fiber 9 + Drei 10 for a small number of 3D scenes
(pixel-art environments, memory/stack visualisations) — BVH/perf-aware,
suspense-split, never on content pages' critical path; GLSL shaders
inside Three for effects the pixel world needs; Mermaid for static
diagrams (lazy, sanitised); `@xyflow/react` for interactive concept
maps (client-only, route-split); ascii.rest accents for terminal motifs.

**Execution model (per §8):** Pyodide worker for in-browser labs
(predict/run/compare/trace exercises); step-through visualisation
produced by *instrumented* execution (AST/step hooks returning state
snapshots — designed in the content-architecture phase, hardened
against infinite loops); isolated execution service later for advanced
exercises (files/network) — architecture decision deferred to its
phase, explicitly never in-process on the web server.

**Pixel-art pipeline:** author at native tiny resolutions; display with
`image-rendering: pixelated`, integer scaling, palette discipline;
optimise with ImageMagick/sharp-class tooling at build; sprite sheets
sliced by CSS/canvas. Generation candidates evaluated in §3
(Pixelcore/NB3/agent-side tool) — choice per asset type at design phase.
Fonts: pixel/display type only for headings/decoration, never body/code
(text readability + a11y win).

**Animation & a11y:** GSAP for orchestrated motion (transform/opacity
only on hot paths), ScrollTrigger + Lenis integrations via GSAP ticker,
`@gsap/react`'s `useGSAP` for cleanup; **global reduced-motion
kill-switch** (`prefers-reduced-motion` + in-app toggle) disabling
Lenis smoothing, parallax and shader animation; semantic landmarks,
visible focus, AA contrast, ≥24 px targets, full keyboard paths for
labs/maps. Responsive: mobile-first layouts, concept maps and 3D
degrade gracefully (static fallbacks).

**Content system:** lessons as MDX in-repo (git-versioned, frontmatter
with topic/prereq/version metadata), claim-register IDs per
methodology, exercises as data + lab components; content independent
of presentation so lessons improve without redesigns.

## 10. Remaining preparation tasks & decisions for approval

**Decisions needed from the user:**
1. Approve the §9 stack + version pins (incl. **TypeScript 5.9.3 over
   latest 7.x**, and React 19.3.x knowing R3F's `<19.4` peer ceiling).
2. **Course Python target version** (e.g. 3.13 vs 3.14) → determines
   the Pyodide pin (latest Pyodide here bundles CPython 3.14.2).
3. Playwright venue: user machine repo-run or CI (can't run here).
4. **Unslop:** which of the three projects (§3) — likely heydamir's UI
   skill; confirm before any install.
5. Impeccable: adopt at design phase? Telemetry must stay off unless
   approved.
6. Pixel-art generation: Pixelcore (free, code-composed, needs Chrome
   on the rendering machine) and/or NB3 (needs your image-model
   account) — or agent-side tool only for now?

**Preparation tasks still open (post-approval):**
- Scaffold (Phase 2) with lockfile; add `.nvmrc` (Node 22) +
  `packageManager` pin (npm verified; pnpm optional via corepack).
- Confirm `.agents/skills/` loading behaviour in your agent tooling,
  or adopt the explicit-read workflow (§7.2).
- Design-phase asset pipeline spike (Pixelcore trimmed vendor subset
  excl. 21 MB gallery; NB3 tools+mannequins if account provided).
- Isolated-execution service: architecture spike in its proper phase
  (never before the interactive-lab design exists).

---

*Verified facts above come from commands run in this sandbox on
2026-12-27 (see verification log). Versions drift — re-query the
registry at scaffold time and pin what you approve. Nothing in this
report authorises Phase 2; awaiting user review.*
