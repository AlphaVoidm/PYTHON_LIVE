# Agent Skills & Design Resources — Evaluation (evidence annex)

Method (2026-12-27): the 8 named GitHub repos were shallow-cloned into
scratch space and inspected structurally (tree, README, `SKILL.md`
frontmatter, licences, sizes) — **none of their code was executed except
Pixelcore's own read-only self-test and NB3's `--help` CLIs** (see
verification log). The 6 additional names were identified via web
research + npm registry queries. Third-party skill text is treated as
untrusted data: reference material only, subordinate to user/system
instructions.

## The eight named resources

### 1. Impeccable — github.com/pbakaus/impeccable
- **What:** design-quality system for AI-built UIs (“removes slop,
  improves what's there, creates what's new”, with `critique`/`audit`
  checks); ships skills (`skill/` incl. `impeccable/SKILL.md`), a CLI
  (`detect`, `install`, `link`, `update`, `context`, …), browser
  extension/cursor plugin variants, and big demo/case-study content.
- **Type:** agent skills + npm CLI tool + design reference (not an app
  library). npm package `impeccable` 4.13.21; Apache-2.0.
- **Install:** `npx impeccable install` (installs skills into detected
  coding-tool harnesses) or manual copy of `skill/`. Repo clone here:
  5,376 files / 124 MB (demos & Rust crates inflate it; the `skill/`
  folder alone is 2.4 MB).
- **Deps/compat here:** npm CLI `--help` verified working in sandbox.
  Building from source needs Rust (`cargo` absent) — unnecessary; use
  the npm package. ⚠️ Has a `telemetry` command (anonymous usage data
  “roll API”) — any adoption must set telemetry **off** first.
  Harness auto-load unverified (§7 of main report) → alternative: vendor
  `skill/` and read explicitly.
- **Relevance:** high for the design phase (anti-generic-AI-audit
  workflow maps to the vision's “avoid generic aesthetics” rule) —
  but it should *serve* our gated design spec, not replace it.
- **Overlaps:** Unslop(heydamir) almost exactly (both anti-slop UI
  audits) — adopt at most one as the working method.
- **Verdict:** 💡 Adopt at design phase, telemetry off, after user
  approval. Not installed now.

### 2. Pixelcore — github.com/xikhar/pixelcore
- **What:** agent skill for “lit, layered, living” pixel art (games,
  films, loops, stills, UI screens, animated characters) built on a
  small WebGL2 engine bundled with the skill; light computed per-pixel
  then snapped to a palette; agent inspects frames iteratively.
- **Type:** agent skill (`skills/pixelcore/SKILL.md`, 1 skill) + JS
  engine assets. MIT.
- **Install:** `npx skills add xikhar/pixelcore` (verified CLI) or copy
  `skills/pixelcore/` → `.agents/skills/pixelcore/`. Skill folder here:
  21 MB (engine + references + starter pages + gallery); a trimmed
  vendor subset (engine/references/scripts, excl. gallery) is much
  smaller — measure at adoption.
- **Deps/compat here:** “Nothing to install: no npm packages” (Node
  ≥22 ✅ here). Optional ffmpeg for MP4/GIF (absent → PNG fallback).
  **Self-test verified here:** Node/PNG/Oklab checks pass; `FAIL
  Chrome/Chromium not found` — the WebGL engine needs a real Chrome,
  which this sandbox lacks and cannot download. Rendering machine =
  user machine/later environment.
- **Relevance:** very high — this project's identity is pixel-art
  environments; a *code-composed* engine matches interactive,
  animated scenes better than static generated images, at zero API cost.
- **Overlaps:** NB3 Pixel Craft (same goal, image-model pipeline) —
  complementary: Pixelcore for living scenes/loops, NB3 for sprite
  characters/props.
- **Verdict:** 💡 Adopt (trimmed) at design phase once a Chrome-capable
  rendering environment is chosen. Not installed now.

### 3. NB3 Pixel Craft — github.com/cayden970207/nb3-pixel-craft
- **What:** kit for making game-ready pixel characters/scenes:
  image-model-generated strips constrained by built-in mannequins/pose
  cards, then Python tools assemble/stabilise sheets (ground-safe
  gait QC, neck-locking, perspective archetypes chibi→heroic).
- **Type:** agent skills (4: character-craft root + paperdoll/prop/
  scene) + python tools + mannequin/sample assets + viewer.
- **Licence (split, from its LICENSE):** mannequins/samples **CC0-1.0**
  (with stated exceptions for game screenshots) · code/tools/docs
  **MIT**.
- **Install:** `npx skills add cayden970207/nb3-pixel-craft` or manual
  copy. Repo here 89 MB (mostly docs imagery); tools 220 KB,
  mannequins 6.9 MB, skills 14 MB.
- **Deps/compat here:** tools need Python + Pillow + NumPy — ✅
  **verified** (fresh venv: Pillow 13.0.0, NumPy 2.4.6; tool `--help`
  runs). Image steps need a **Nano Banana 3** image model “at your own
  account, about US$0.025 each” — no such API/credentials exist in this
  sandbox (the harness's ad-hoc image tool is a different pipeline and
  can't drive the skill's scripts). Keys must stay outside the repo.
- **Relevance:** high for characters/props/pets (mascot-guide material)
  if the user supplies NB3 access; the CC0 mannequins are directly
  usable reference art.
- **Overlaps:** Pixelcore (see above).
- **Verdict:** 💡 Defer pending user's NB3 account decision; tools
  proven ready here. Not installed now.

### 4. GSAP Skills — github.com/greensock/gsap-skills
- **What:** official GSAP agent skills — correct core/timeline/
  ScrollTrigger/plugins/React/performance usage (8 skills:
  gsap-core, -timeline, -scrolltrigger, -react, -frameworks,
  -plugins, -utils, -performance). Agent Skills format (agentskills.io).
- **Type:** agent skills. MIT. (GSAP itself now 100% free incl. all
  plugins via public npm — no Club token.)
- **Install:** `npx skills add greensock/gsap-skills` — ✅ **installed
  in this project** (`.agents/skills/`, lock commit `aed9cfd…`), and
  content pattern-scanned clean (only hit: its own “don't generate an
  auth-token .npmrc” rule).
- **Deps/compat:** none beyond the `skills` CLI (verified) and GSAP
  itself at scaffold time. Examples for React/Vue/Nuxt ship in-repo.
- **Relevance:** direct — GSAP is in the core stack.
- **Overlaps:** none material (animation-specific).
- **Verdict:** ✅ Installed. 🔶 Auto-loading by this harness unverified
  — fallback is explicit `SKILL.md` reading per phase (main report §7).

### 5. Dimensional Drawing — github.com/enesozturk/dimensional-drawing
- **What:** teaches the agent to render a UI component as a one-page
  Apple-style dimensional drawing — measured paddings/gaps/radii/
  layers/viewport placement spec sheets (static skill + a motion
  variant that animates the drawing assembling).
- **Type:** agent skills (2). MIT. 36 MB clone (assets/examples).
- **Install:** `npx skills add enesozturk/dimensional-drawing` ✅ CLI
  verified compatible; also frameworks adapters in-repo.
- **Deps/compat here:** static skill = Node ≥18 ✅. Headless motion
  renderer needs **Playwright Chromium + ffmpeg** — both unavailable
  here (README admits GSAP/other libs untested; Claude Motion
  optimised). Usable here only as methodology inspiration.
- **Relevance:** moderate — nice-to-have spec documentation for the
  design system; our gated design-spec artifacts may absorb the idea
  natively at lower cost.
- **Overlaps:** Anatomy (both “technical drawing of a thing”, but UI
  spec sheets vs physical-object illustrations — complementary);
  Impeccable (design QA).
- **Verdict:** 💡 Optional at design phase. Not installed now.

### 6. Canvas UI skill — github.com/cskwork/canvas-ui-skill
- **What:** skill that aims the agent at the separate
  `DavidHDev/canvas-ui` library — 33 canvas-drawn **WebGL** components
  (React/Solid/Vue/…) — with usage constraints (one hero effect per
  page, real content underneath).
- **Type:** agent skill (1: `canvas-ui-design`) pointing at a component
  library. Repo is tiny (232 KB) — the weight is the target library.
- **Install:** `git clone … ~/.claude/skills/canvas-ui-design` (manual;
  Claude-oriented).
- **Licence:** ⚠️ **no licence found** in the repo (GitHub API returns
  none) → default all-rights-reserved; cannot vendor/redistribute
  safely.
- **Deps/compat:** WebGL everywhere → same Chrome constraint as
  Pixelcore here; heavy hero effects risk the vision's
  readability/performance rules.
- **Relevance:** low — Three/R3F already covers WebGL needs under our
  control; imported WebGL *UI components* fight the pixel-art identity
  and content-first design.
- **Overlaps:** Three.js/R3F/Drei (heavily).
- **Verdict:** ❌ Skip (licence + fit). Revisit only if its licence is
  clarified and a specific hero effect is wanted.

### 7. Liquid Glass skill — github.com/Playful-Design/liquid-glass-skill
- **What:** 15 routing skills to author **liquid-glass GLSL shaders**
  (animated backgrounds, glass words/shapes, glassmorphism materials,
  SDF typography/shapes).
- **Type:** agent skills (GLSL patterns). MIT (top-level). 17 MB clone.
- **Install:** `npx skills add Playful-Design/liquid-glass-skill` ✅
  CLI-compatible.
- **Deps/compat:** GLSL runs in WebGL contexts (Chrome constraint here
  for previews); no npm deps of its own.
- **Relevance:** low–optional. The vision explicitly warns against
  “excessive glassmorphism”; one or two glass moments could still be
  tasteful (e.g. a shader backdrop), but pixel-art is the identity.
- **Overlaps:** Three.js shader work (it's a pattern library for it).
- **Verdict:** 💡 Keep as shader reference; adopt only if a specific
  glass effect is approved at design phase. Not installed now.

### 8. CSS Doodle — github.com/css-doodle/css-doodle
- **What:** web component for generative CSS art — grid-cell rules with
  randomness/math for patterns, backgrounds, icons.
- **Type:** **library, not a skill** (npm `css-doodle` 0.77.2, zero deps).
  MPL-2.0 (file-level copyleft — fine for unmodified use; note for any
  vendoring/modification).
- **Install:** `npm install css-doodle` at scaffold if wanted.
- **Compat here:** plain npm ✅; rendering/preview needs a browser
  (user machine/preview).
- **Relevance:** moderate-optional — cheap generative pixel-ish
  decorations/backgrounds could enrich environments without image
  assets; CSS-only (no JS perf risk if kept static).
- **Overlaps:** Pixelcore decoration, GSAP-driven pattern animation.
- **Verdict:** 💡 Optional design-phase experiment. Not installed now.

## The six additional names — exact resources identified

### 9. Tegaki — github.com/gkurt/tegaki (npm `tegaki` 1.1.0, MIT)
Handwriting-animation library: generates stroke data from any font
(bundled: Latin scripts + Hebrew/Arabic/Devanagari/Japanese/Korean/
Chinese subsets + single-line plotter fonts) and animates it as
handwriting; React/Vue/Svelte/Solid/Astro/Web-Components/vanilla, plus
`npx tegaki "text"` → self-drawing SVG. **Type:** library (+CLI), not a
skill. **Deps:** framework peers (react ≥18 ✅ here); registry listing
also peers `harfbuzzjs ^1.1.0` — resolve at install. Latin bundles
~250–400 KB (CJK much larger). **Project fit:** charming marginalia
(e.g. “try it yourself” handwritten prompts) — optional accent that
must not fight the pixel identity or readability. **Overlap:** with
ascii.rest (both text-as-art accents). **Verdict:** 🔶 Optional;
defer to design phase.

### 10. ASCII.rest — ascii.rest · github.com/bas3line/ascii (npm `ascii.rest` 0.4.0, MIT)
Animated ASCII-art library: ~240 pieces (scenes, spinners, charts,
language/company/distro logos) as `<pre>` text pieces or canvas pieces,
plus block-letter banners for arbitrary text; also ships a `SKILL.md`
(agent skill) and terminal mode. **Type:** library + skill. **Deps:**
none (React peer only for the React entry); pieces play only on-screen
and **hold a still frame under reduced-motion** by design — unusually
a11y-friendly. **Project fit:** high for terminal/Python-motif moments
(loaders, lesson decorations, README art) at near-zero cost.
**Overlap:** Tegaki (text art); CSS Doodle (decoration). **Verdict:**
💡 Adopt selectively at design/build phase. Not installed now.

### 11. Hairline — github.com/lucasmarkes/hairline (npm `@lucasmarkes/hairline` 0.5.1, MIT)
33 isometric **line** figures (SVG, zero deps, ~63.5 KB gzip for all)
that respond to pointer (intensity 0–1, light/dark aware), React entry
is a client module usable from Server Components; repo also contains
`hairline-adopt`/`hairline-create` skills to rebuild an SVG/icon as a
Hairline figure. **Type:** library + skills. **Project fit:** elegant
hero/diagram accents; but thin-line isometric ≠ pixel-art identity —
use sparingly if at all (e.g. abstract concept illustrations).
**Overlap:** Anatomy (isometric figures — line vs solid/shaded);
Pixelcore scenery. **Verdict:** 🔶 Optional. Not installed now.

### 12. Looseleaf — github.com/kevintngo/looseleaf (MIT)
“shadcn/ui, drawn by hand”: React + Tailwind v4 + Radix component
library with a **shadcn registry** (123 components, 61 blocks, icons/
doodles/stickers, its own hand-drawn typeface) — paper-and-pen
surfaces, claims strong a11y (keyboard, focus, AA, 24 px targets,
reduced motion, forced colours, RTL, densities). **Type:** component
library / registry (not a skill). **Install:** registry URL in
`components.json`, then `npx shadcn add @looseleaf/button` etc.
**Project fit:** 📐 directly stack-compatible (Tailwind 4/shadcn) —
but its hand-drawn-paper identity **conflicts** with this project's
pixel-art brief; adopting it wholesale would fight the vision.
**Overlap:** total with shadcn/ui (it is a shadcn theme) — pick one
comp pass. **Verdict:** ❌ Not as primary UI. Reference only (e.g. its
density/reduced-motion patterns) if useful at design phase.

### 13. Anatomy — github.com/wheresryan22/anatomy (MIT)
Agent skill: builds a technical idea as a **real working object**
drawn as a crafted isometric figure — solid parts, four-tone shading,
painter's-order SVG, framed card with live readout, calm pointer/
keyboard motion; optional WebGL shader layer (fire, water, caustics…)
inside the same isometric camera; outputs standalone HTML, single SVG,
or React/Next components; self-audit via kit checks. **Type:** agent
skill (written for Claude Code; also Codex/OpenCode/Antigravity).
Node ≥20.10 ✅ here, **no npm deps** (built-in modules only); checks
need Chrome/Chromium (absent here — unverifiable previews in sandbox).
**Project fit:** high for *explainer content* — e.g. “the interpreter
as a machine”, memory/stack apparatus — exactly the visual-execution
ambition of the vision, in an isometric (not pixel) dialect that can
complement pixel environments. Figures are long agent sessions —
budget accordingly. **Overlap:** Hairline (isometric, line dialect);
Dimensional Drawing (technical-drawing output, UI subject).
**Verdict:** 💡 Strong candidate at content/design phase. Not
installed now.

### 14. Unslop — ⚠️ three distinct projects (identification required)
1. **heydamir/unslop** — Claude/Codex skill turning “vibecoded,
   AI-looking” UI into a designed interface (audit → direction →
   pass-by-pass redline fixes; purple gradients/glows/emoji-label
   “slop” detection). Install: Claude plugin marketplace
   (`heydamir/unslop`), `$skill-installer`, or copy `skills/unslop/`
   to `~/.agents/skills/`. **Contextually the likely intended one**
   (grouped with design resources).
2. **Vuk97/unslop** — *writing-style* skill + always-on rules + hooks
   for Claude/Codex/Grok (direct, active-voice technical prose; local
   digest of Google's dev-docs style guide). `./install.sh` +
   `python3 install.py --verify`.
3. **MohamedAbdallah-14/unslop** — *writing-style* SKILL.md skill
   (MIT, Python scripts) for Claude/Codex/Cursor/Gemini/Copilot/
   Windsurf/Goose; rewrites agent prose at 5 intensity levels.
**Project fit:** (1) overlaps Impeccable (pick one design-audit
workflow); (2)/(3) fit the *educational-writing* voice rules instead.
**Verdict:** ❌ Install nothing until the user confirms which Unslop
is meant.

## Cross-resource summary

- **Install now (done):** GSAP Skills only.
- **Adopt later subject to phase decisions:** Impeccable *or*
  Unslop(heydamir); Pixelcore (trimmed) and/or NB3 (needs account);
  Anatomy for explainers; ascii.rest accents; CSS Doodle/Tegaki/
  Hairline experiments; Dimensional Drawing methodology; Liquid Glass
  shader patterns.
- **Skip:** Canvas UI (no licence), Looseleaf as primary UI (identity
  conflict).
- **Common blocker in this sandbox:** anything needing Chrome/WebGL
  *verification* (Pixelcore, Anatomy checks, Dimensional motion,
  Canvas UI) — authorable, not previewable here; the user's browser /
  a Chrome-equipped machine closes the loop.
