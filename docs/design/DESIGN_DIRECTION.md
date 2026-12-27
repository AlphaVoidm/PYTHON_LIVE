# Design Direction — Visual Identity & Design System (Proposal)

**Status:** Proposal for user approval — 2026-12-27. Nothing here is
implemented yet. Companion: [`FIRST_MILESTONE_PROPOSAL.md`](FIRST_MILESTONE_PROPOSAL.md)
(vertical slice + lesson scope awaiting approval).

This direction was built by *reading* the approved skills' actual
instructions and applying the parts that fit this product (source
notes per rule below). Skills are references under the user's brief —
the vision wins where they conflict.

## 0. Direction in five lines (Unslop method, skill installed this phase)

Unslop (heydamir/unslop, CC BY 4.0 — credit retained) requires, before
any editing: an audit, then a five-line direction shown to the user,
then fixes in nine passes (spacing → copy → type → layout → details →
visuals → motion last), keeping chrome quiet and richness in one or
two moments. Applied here:

- **Product:** a personal, game-like workshop where one learner builds
  deep Python understanding through lessons, a live code lab, and
  truthful visualisations of execution.
- **Character:** tactile, exact, a little mischievous. (Not “clean /
  modern / sleek” — the skill bans those template words.)
- **World:** a night-time pixel workshop/lab bench — ink-navy room,
  warm lamp pools, equipment you can touch. This sets the neutrals'
  tint (blue-ink, never neutral grey) and one warm accent family.
- **Moments (the richness budget):** (1) the living pixel environment
  (hero/world scenes), (2) the Code Laboratory bench with the
  memory/execution visualisation. Everything else stays quiet.
- **Signature:** the **whole-pixel block cursor** (Python-yellow) —
  used consistently as focus ring, text caret, progress marker and
  “current step” indicator. One detail, everywhere it means “you are
  here / this is live”.

Impeccable framing (vendored this phase): lesson pages are **Read**
mode (comprehension first), the Code Lab and curriculum browser are
**Operate** mode (task completion, scanability), the home/world page
is **Experience** mode (the environment leads). “The brief wins” —
pixel identity is brief-pinned, so generic-saturation warnings yield
to it; shipped-size verification replaces tool-claims.

## 1. Colour system (token-first; two themes)

All colour is semantic tokens (`--bg`, `--surface`, …) so the light
theme is a remap, never a repaint. Night Lab (canonical) + Daylight
Bench (light). Python's own blue/yellow appear as accents, refined —
not pasted.

| Token | Night Lab | Daylight Bench | Use |
|---|---|---|---|
| `--bg` | `#0A0E17` | `#F6F1E4` | page ground (warm paper in light) |
| `--surface` | `#121A2A` | `#FFFDF4` | panels/cards |
| `--surface-2` | `#182238` | `#F1E9D2` | raised/inset wells (code, viz stage) |
| `--line` | `#2B3955` | `#D9CDB0` | hard borders (pixel-crisp 1–2 px) |
| `--text` | `#E9EEF8` | `#1E2432` | body/headings |
| `--muted` | `#A7B3CC` | `#5A6378` | secondary text (AA on both grounds) |
| `--python-blue` | `#5EA9E6` | `#2470B8` | primary accent, links, “object” highlights |
| `--python-yellow` | `#FFD43B` | `#9A7B00` (text-safe) / `#E8B900` (fills) | signature cursor, focus, current-step |
| `--good` | `#4ADE80` | `#177245` | correct/success |
| `--warn` | `#FFB020` | `#8A5A00` | caution |
| `--bad` | `#FF7A7A` | `#B3261E` | errors/misconception flags |
| `--viz-object` | `#8FB8FF` family | `#1D4ED8` family | visualisation object bodies |
| `--viz-name` | `#FFD43B` family | `#7A5E00` family | visualisation name tags |
| `--viz-type` | `#C4B5FD` family | `#5B21B6` family | type labels in visualisations |

Rules: colour never encodes alone (viz uses labels/icons/text too);
yellow is decorative/focus on dark, darkened for text on light; accent
use follows Unslop's “one bright element per screen” — lesson pages'
bright element is the visualisation/lab, not the chrome.

## 2. Typography

| Role | Face | Notes |
|---|---|---|
| Logo / micro-labels / chapter tags | **Silkscreen** | The only pixel face; short strings, ≥12 px, letter-spaced. Never body/code. |
| Headings | **Space Grotesk** 500/700 | Geometric character without novelty-font illegibility. |
| Body / UI | **Atkinson Hyperlegible** | Letterforms designed for low-vision readers; also signals a11y intent. |
| Code / data | **JetBrains Mono** | Lab, inline code, readouts. |

Scale on the 4 px grid (Unslop pass 1): 12/14/16/20/24/32/44, line-heights
1.5 body / 1.25 headings; lesson measure ≈ 66–72 ch. Load via
`@fontsource` packages (npm-reachable, self-hosted) rather than a
runtime Google-Fonts fetch — sandbox/CI-friendly and CSP-clean.
Verification: rendered at shipped sizes (Impeccable rule), not assumed.

## 3. Spacing system (Dimensional-Drawing discipline)

Dimensional Drawing's core idea adopted: **variables with formulas,
never scattered numbers**; anything undecided is `[TBD]`, not invented.

| Code | Variable | Value / formula |
|---|---|---|
| S1 | unit | 4 px |
| S2 | inline gap | 2·S1 = 8 |
| S3 | stack gap | 4·S1 = 16 |
| S4 | section gap | 8·S1 = 32 (mobile) → 12·S1 = 48 (desktop) |
| S5 | page gutter | max(16, 4vw) capped 32 |
| P1 | panel padding | 2·S3 = 24 (mobile S3) |
| H1 | header height | 14·S1 = 56 |
| W1 | lesson measure | 72ch max |
| W2 | rail width | 72·S1 = 288 [TBD at build measurement] |
| R1 | panel radius | 0 (pixel-crisp) with notched corners (§4) |
| B1 | border weight | 2 px (`--line`), 3 px for focus (`--python-yellow`) |

Component specs use HUG (content-sized) / FLEX (takes remaining space) /
FILL (parent width) slot language from that skill, e.g. CodeLab =
[header HUG · editor FLEX · output HUG]; MemoryViz stage = FILL with
controls HUG.

## 4. Component design language

Pixel-*crafted*, not pixel-*clip-art*: shadcn/Radix primitives restyled
so structure is modern, surface is tactile.

- **Panels (“machines”):** 2 px hard border, solid offset shadow
  (no blur — `4px 4px 0 var(--line)` steps), optional notched corners
  via `clip-path` (cut 6 px corners). Panels look bolted-on, like
  equipment — echoing Anatomy's “real object” framing for viz cards.
- **Buttons:** chunky, hard shadow that *compresses* on `:active`
  (`translate(2px,2px)`, shadow shrinks) — a physical press; primary =
  Python-blue fill, signature actions = yellow. Focus: 3 px yellow
  block outline offset 2 px (the signature cursor, visible).
- **Cards/tags:** module = “cartridge” label (Silkscreen micro-type),
  lesson rows = path nodes on a map line.
- **Code editor:** Monaco themed to tokens (editor bg = `--surface-2`,
  caret = signature yellow block), framed as lab equipment with a
  chunky RUN lever-button, status lamp (dot + text, never colour alone).
- **Viz stage:** Anatomy-style card frame — figure title top-right,
  interaction hint bottom-left, **live readout bottom-right**, words
  out of the illustration itself. Every readout number is derived from
  the same state model that draws the figure (Anatomy: “truth first”).

## 5. Navigation structure

- **Top shell (all pages):** logo mark + wordmark, theme toggle,
  motion toggle, progress indicator (X of Y lessons — text + bar).
- **Left rail (desktop, lesson & curriculum pages):** the curriculum
  as a **world path** — modules as districts, lessons as glowing nodes
  on a route line (locked/current/done states with icons + labels,
  not colour alone). Prerequisite edges visible between nodes.
- **Mobile:** top shell + bottom tab bar (Home / Path / Lab /
  Progress) with ≥44 px targets; rail becomes a slide-over “map”.
- **Inside lessons:** breadcrumb (Module › Lesson), previous/next
  footer on the path, in-page objectives checklist. No dead links:
  navigation only exposes what the milestone implements (no fake
  buttons — per brief).

## 6. Page layouts

- **Home (Experience):** living pixel environment hero (layered planes:
  sky/back-wall/bench/foreground per Pixelcore's plane discipline,
  computed-consistent lamp light direction, whole-pixel motion),
  one primary action (“Continue: Lesson …”), curriculum district
  preview, lab teaser with a *working* mini-runner only if it fits.
- **Curriculum (Operate):** module districts on the path map; each
  module card shows objectives, lesson count, prerequisites, status.
- **Lesson (Read + Operate):** three zones at ≥1280 px —
  rail (path) · content column (objectives → explanation → examples →
  experiments → misconceptions → exercises → recap, §13 structure) ·
  sticky right column hosting the lesson's visualisation and/or lab
  (stays visible while reading — the “bright element”). Below 1280 px
  the viz/lab stacks inline at its teaching moment, not buried at the
  end where feasible (experiments sit beside the text they test).

## 7. Responsive behaviour

Breakpoints: <768 (single column, bottom tabs), 768–1279 (content +
inline lab), ≥1280 (three-zone). Visualisations must remain truthful
and operable at 360 px (controls wrap, stage scales by integer-friendly
transforms, data-table equivalent available — §10). Pixel art scales
by whole multiples where decorative; UI never distorts.

## 8. Animation principles (GSAP skills applied specifically)

- `gsap-react`'s `useGSAP` for every React-driven animation (cleanup
  or it didn't happen); GSAP ticker drives Lenis; ScrollTrigger only
  for restrained reveals (no scroll-jacking, no parallax on text
  columns).
- **Purposeful motion only:** state transitions inside visualisations
  (name→object binding, mutation), step-through choreography, panel
  entrances on the home scene. Nothing animates “because GSAP”.
- Pixel assets move in **whole pixels, held steps** (Pixelcore law 9):
  `steps()` easings for sprites; UI motion uses the project's
  ease tokens (fast-out decel ≤300 ms, no bounce except the pressable
  button metaphor).
- Performance (gsap-performance skill): transform/opacity only,
  `will-change` sparingly, pause offscreen (`IntersectionObserver` —
  also ascii.rest's built-in behaviour), respect the sandbox-class
  device budget (no heavy filters on scroll paths).
- **Reduced motion is a system, not an afterthought:** media query +
  in-app toggle kill Lenis smoothing, parallax, scene loops (static
  frame shown) and viz auto-play; steppers remain fully usable manually.

## 9. Interaction patterns

- **Predict → Run:** labs ask for a prediction (or a “what will
  print?” choice) before enabling Run on prediction exercises —
  commitment before reveal (brief §5).
- **Stepper pattern (shared by all tracing viz):** Play/Pause, Step,
  Back, Reset, speed control, keyboard (arrows/space when stage
  focused), `aria-live` narration of each step, and a text/table view
  of the same state.
- **Experiment pattern:** editable code with marked “change me”
  regions, Run, and a *comparison* readout (your output vs expected)
  with explanation — never bare pass/fail.
- **Exercise pattern:** mixed types (predict, trace-order, fix-the-bug,
  explain-in-choice, write-the-line); feedback explains *why*, and
  wrong answers route back to the exact paragraph/step (deep link).

## 10. Pixel-art asset guidelines (Pixelcore + NB3, as read)

Adopted laws for any pixel scene/sprite in the product:
1. **One art pixel = one internal pixel**, integer scaling only;
   `image-rendering: pixelated`, SVG `shape-rendering: crispEdges`
   where vector-drawn. Never smooth-scale (NB3: “never enlarge, turn
   or smooth a finished pixel picture”).
2. **Spec before code:** every scene gets a frame spec (Pixelcore
   `DECISIONS.md` fields: frame, planes, shapes/forms/materials,
   light cause, motion, palette, named check regions) — numbers
   decided up front, in this repo under `assets/specs/`.
3. **Light has causes:** one key direction, lamps are real emitters;
   albedo flat, shade computed — no painted fake gradients.
4. **Clusters ≥2 px**, silhouettes read at 1× (characters ≥14 px tall
   at display size, acting not T-posing), ~70/30 calm/detail per plane.
5. **Motion in whole pixels**, held steps, seeded RNG (deterministic),
   loops close exactly.
6. **Look rounds:** inspect at 1× and 4× crops; checks are a floor,
   not a pass (Pixelcore: “a frame can pass every band and be wrong” —
   honest handover notes required).

Production routes (per asset type, gated): living scenes → Pixelcore
engine (needs a Chrome-capable machine — asset spike after slice);
character/pet sprites → NB3 **pilot-gated** (its protocol: 4-question
onboarding, state picture count/cost ≈US$0.025×n, verify ref1 + one
direction *before* batch) — only with the user's NB3 account;
UI chrome (borders, icons, nodes) → hand-authored CSS/SVG (crisp,
themeable); concept mockups → agent image tool, *never shipped as
final pixel art* unless they pass the 1×/4× look round.

## 11. Accessibility requirements (gating, not polish)

WCAG 2.2 AA target. Body ≥16 px Atkinson; muted text AA on both
themes; focus = yellow block (never outline:none without replacement);
all interactive viz keyboard-operable with visible status text;
every visualisation ships a **text equivalent** (step narration +
state table) usable without seeing the stage; colour never sole
encoder (labels/icons/patterns accompany hues); reduced-motion system
(§8); touch targets ≥44 px; skip-link; landmarks; lab errors in plain
language with the Python error *type* named. Audit before milestone
review (Impeccable `audit` playbook adapted; tooling limits noted in
the milestone test plan).

## 12. Theme strategy

Token-first (§1). **Night Lab is the canonical identity theme** and
the default; Daylight Bench is a full token remap (warm paper, deepened
accents) — both designed for shell, lesson prose, lab and the slice's
visualisations from day one, toggled in the shell and persisted
(localStorage; `prefers-color-scheme` only seeds the first-visit
choice between the two designed themes — never an undesigned auto look).
Charts/viz palettes tokenise per theme (state colours checked on both
grounds at QA).

## Skill application map (what was actually read & where it lands)

| Skill (installed) | Rules actually applied in this direction |
|---|---|
| Unslop (heydamir) | Five-line direction (§0); quiet chrome / one bright element (§§1,6); spacing-first 4 px grid (§3); visuals+motion last (§8) |
| Impeccable (vendored) | Modes per surface (§0); brief-wins over pattern warnings; verify at shipped sizes; DESIGN.md-as-contract (this file) |
| GSAP Skills (installed P1) | `useGSAP` cleanup, ticker+Lenis integration, performance rules (§8) |
| Pixelcore (read; engine deferred) | Laws 1–10 → §10; plane/layer composition → §6 hero; spec-before-code |
| NB3 Pixel Craft (read; tools deferred) | Pilot-gate + true-pixel discipline → §10; onboarding questions reserved for any sprite commission |
| Dimensional Drawing (read) | Variable codes/formulas/`[TBD]` (§3); HUG/FLEX/FILL slots (§§3–4); monochrome-spec idea reserved for component sheets if needed |
| Anatomy (installed trimmed) | Truth-first single state model; card frame title/hint/readout (§4); full figures deferred to later concept machines |
| ascii.rest (installed) | `python`/`snake`/`terminal` pieces as candidate lab/loader motifs (exact catalogue names, on-screen-only + reduced-motion stills built in) — library at scaffold |
| Hairline (skills installed) | Deferred: line-isometric accents optional later; not in slice |
| Tegaki / Looseleaf / Liquid Glass / CSS Doodle / Canvas UI | Evaluated; **not** in slice (identity conflict / licence / scope) — see Phase 1 annex |

**Open design decisions for approval** (in the milestone proposal):
theme default handling, hero-scene route for the slice (hand-authored
SVG/CSS planes vs first Pixelcore spike), and any palette/font swaps.
