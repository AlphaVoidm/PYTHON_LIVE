# Reference visual specification — Pixel Python Learning Adventure Dashboard

Stage 1 (analysis) per the user's fidelity workflow. The reference image
(`Pixel Python Learning Adventure Dashboard.png`, 1536×1024) is the visual
specification for the desktop lesson experience. Pixel-art laws applied
(from the Pixelcore skill, engine deferred — no Chrome in sandbox):
spec-before-code (this document), integer-pixel coordinates, computed
light (moon/torch are the light causes inside scenes), look rounds via
screenshots where the environment allows.

## A. Global layout (measured from the 1536×1024 reference)

- **Canvas:** 1536×1024 (3:2). App fills the canvas edge-to-edge with a
  ~14px outer margin showing the near-black background.
- **Header:** full width, ~64px tall (6.25% of height), one bordered bar.
  Contains: logo block (left, bordered), gear-in-box, breadcrumb panel,
  right cluster (streak/XP ceiling ~150px each, avatar+level, gear).
- **Three columns** below the header, gaps ~14px:
  - Left sidebar ≈ 270px (17.6%) — learning path, landscape art, progress.
  - Centre column ≈ 800px (52%) — banner, tabs, content, prev/next, console.
  - Right rail ≈ 360px (23.4%) — stacked tool panels.
- **Centre column vertical stack:** scene+banner (~230px), tab bar (~44px),
  "Big Idea" heading/text, diagram panel (~210px), tip line, prev/next bar
  (~64px), Python console (~110px).
- **Right rail stack (top→bottom):** Code Example (~210px), Output
  (~110px), Memory Diagram (~190px), Key Takeaways (~170px), Quick Check
  (~190px, wizard bottom-right overlapping the panel corner).

## B. Design system (sampled from reference pixels)

| Token | Sampled / estimated | Use |
|---|---|---|
| Outer bg | `#030309`–`#05050F` | page background |
| Panel bg | `#070A19`–`#0D1329` (dark navy) | windows/cards |
| Panel inset | `#05070F`–`#000000` | code/output wells |
| Border | purple `#5B4396`–`#6D4FC2` | 2px panel outlines |
| Accent purple | `#9B7BFF` / `#7C5CD6` | active tab, links, highlights |
| Green (run/correct) | `#1F5B3F` button, `#4ADE80` bright | Run buttons, correct answers |
| Gold | `#FFB02E` | XP, stars, warnings |
| Parchment | `#DFB77B` base, ink `#3A2A12` | lesson banner |
| Text / muted | `#EFE9FF` / `#A99BD1` | body / secondary |

- **Typography:** pixel display face (Silkscreen, loaded weights 400/700)
  for logo, panel titles (small caps), banner title; highly legible sans
  (Atkinson Hyperlegible) for body; JetBrains Mono for code/console.
  Reference body text is a rounded humanist sans — Atkinson is the
  approved accessible stand-in (documented substitution).
- **Borders/shadows:** 2px solid purple outlines, hard offset shadows
  (no blur), bevelled top-light edges on panels, window-control squares
  top-right of panel headers.
- **Texture:** stepped sky bands + star pixels in scenes; parchment has
  woven horizontal striping; panels are flat dark with subtle top bevel.
- **Spacing:** 4px base; panel padding 12–16px; column gaps ~14px.

## C. Component inventory → implementation map

| # | Reference component | Our component |
|---|---|---|
| 1 | Header + branding | `TopBar`/`Logo` (AppShell) |
| 2 | Learning-path sidebar | `RailNav` (AppShell) |
| 3 | Module/lesson entries | RailNav rows (icon square + status) |
| 4 | Progress indicators | Rail progress card + top XP/level chips |
| 5 | Environment illustration | `PixelLandscape` (PixelArt.tsx) |
| 6 | Central lesson header | Parchment banner in `LessonShell` |
| 7 | Learn/Visualize/Code/Practice/Quiz nav | Lesson tab bar (anchor nav) |
| 8 | Lesson content | MDX body + BigIdea card |
| 9 | Interactive diagrams | `StepperFrame` visualisations |
| 10 | Code editor | `CodeLab` (Monaco) |
| 11 | Python output panel | Right-rail Output + lab output |
| 12 | Memory visualization | Right-rail Memory Diagram (final-step mini) + full stepper |
| 13 | Key takeaways | Right-rail Key Takeaways |
| 14 | Quick assessment | Right-rail Quick Check + inline `CheckExercise` |
| 15 | Bottom Python console | `MiniConsole` (real Pyodide REPL line) |
| 16 | Characters | `PixelWizard`, `PixelAvatar`, explorer in landscape |

## Fidelity decisions & honest substitutions

- **Streak flame:** not reproduced — we have no activity data; showing a
  fake streak would be a lie. XP/Level are derived from real completions.
- **Tabs:** anchor navigation into one continuous lesson (preserves the
  explanation→figure→lab narrative and §13 teaching order) rather than
  five separate pages hiding content.
- **Right-rail Code Example/Output/Memory Diagram:** live-derived from
  the lesson's visualisation truth model final step (marked as preview;
  the real run happens in the Code Lab). No duplicated hand-typed code.
- **Screenshots:** Stage 5 requires a headless browser. None exists in
  this sandbox and Playwright's CDN is unreachable here (verified in
  Phase 1); attempt an npm-bundled Chromium (`@sparticuz/chromium` from
  the allowed npm registry) at implementation time, else fall back to
  served-HTML checks + user screenshots.
- **Daylight theme:** retained as the light variant of the same system;
  the reference defines the dark (canonical) theme.

## Stage 5/6 — Screenshot comparison log (1536×1024, headless Chromium)

Method: production build served locally; screenshots captured with
Puppeteer + an npm-bundled Chromium (`@sparticuz/chromium`, libs from
its bundled tarball — system mirrors/browsers are unreachable in the
sandbox). Archived captures: `docs/reviews/screenshots/`
(`lesson12-top.png`, `lesson12-viz.png`, `lesson12-lab-run.png`,
`lesson12-console-run.png`, `home.png`).

**Round 1 findings → fixes applied**
- Code blocks collapsed to one line (`whitespace-nowrap` from the inline
  `code` component leaked into block code) → block/inline code split on
  the `language-` class.
- Lesson MDX `#` title rendered as unstyled text → styled accent heading
  (reference "Big Idea" treatment).
- Castle/torch/explorer hidden behind the parchment; sky bands stripy;
  trees blobby → landscape recomposed (castle left hill, explorer on
  path left-of-parchment, layered tree right, softer hill layers),
  parchment narrowed to reference proportion.
- Monaco stuck on "Loading…" (loader raced to a CDN before local config;
  CDN unreachable here) → module-load local init + local editor worker +
  textarea fallback on init failure. Verified fixed: editor renders,
  Run executes real Pyodide, output check passes; mini-console REPL
  echo verified in the same browser session.

**Remaining known deltas (honest list)**
- Our landscape art is simpler/flatter than the reference's painted
  scenery (fewer texture layers in trees/hills).
- Parchment title wraps to 3 lines for long lesson titles (reference
  title fits one line); font is Silkscreen pixel caps vs the reference's
  heavier serif-pixel face.
- Tabs are anchor navigation, not separate pages (see decisions above).
- No streak flame (no activity data to be truthful with).
- Right-rail Code Example is a truthful preview; the live editor is the
  Code Lab in the content column.


### Stage 6, round 2 — user feedback on ac57142 (landing 7/10, computer sprite 10/10, characters 4/10, "too slow")

- **Characters redrawn chunkier** to the computer sprite's quality bar: `PixelWizard` v3 (160x200 — bent starry hat with gold band, strand-shaded beard, star robe, belt, orb staff), shown larger (96px) in QUICK CHECK; `PixelAvatar` v2 spiky-hero; hero-landscape explorer shifted fully clear of the parchment footprint (verified in `lesson12-top.png`).
- **Reference components reproduced:** sidebar rail landscape now a dedicated scene (`PixelSidebarScene` 300x200 — castle, river, explorer, portal, signpost); lesson rail rows use icon squares (terminal/link/layers) with "1.1 Understanding…" numbered titles; header **settings gear popover** (Motion Full/Reduced + Theme, outside-click close) wired to the same toggles as the header buttons.
- **Performance:** Monaco now lazy-mounts when a lab approaches the viewport (600px margin) instead of three editors parsing up front; MiniConsole warms Pyodide on first focus, not on mount; `optimizePackageImports` for lucide-react; README documents production build as the fast path (dev "Compiling…" is on-demand uncaching) and the one-time ~11 MB Pyodide download.
- Verified at 1536x1024 in headless Chromium: lesson top, lab end-to-end (lazy Monaco -> Run -> `[1, 2, 3, 4]`/True + "Exactly right"), wizard sprite, settings popover, home. Captures updated in `docs/reviews/screenshots/`.
- Remaining known deltas unchanged: landscape art flatter than the reference painting; long parchment titles wrap to 3 lines; tabs are anchors; no streak flame (no truthful data yet).


### Stage 6, round 3 — wizard 10/10 applied to every character; Lesson 1.1 foundations; perf round 2

- **Skill installed:** `nb3-pixel-craft` cloned to `.agents/skills/nb3-pixel-craft` (nested `.git` and heavy sample/doc imagery pruned; laws, references, tools, mannequins and starters kept). Its transferable laws were applied to our SVG sprite system rather than NB3 raster sheets (the site needs crisp, themeable, tiny-footprint sprites): chunky cozy proportions (~2.2 heads), layered light/shade bands like the wizard, jewel eyes with catchlights at larger sizes, strict 2x3 dark eyes at small sizes, no mouth-line on small figures, props (backpack, stick, lantern, bedroll) protruding outside the body silhouette, one consistent cast palette.
- **Characters upgraded to wizard standard:** hero-landscape explorer v2 (cap with brim/button, backpack, walking stick, belted jacket bands, boots); sidebar explorer v2 (larger: bedroll, gold scarf, lantern); `PixelAvatar` v2 (outline row, shaded hoodie, blush, no mouth); workshop snake v2 (banded coil, bigger head, forked tongue); **new `PixelDino`** header mascot matching the reference logo (gold spikes, cream jaw, catchlight eye) with green LIVE wordmark. Wizard and computer sprites unchanged (both user-rated 10/10).
- **Lesson 1.1 foundations rewrite (user: "you got into python without explaining what is a programming language and how the machine understand it"):** new prefix before any code — program = instructions followed exactly; programming language (machine code → assembly → high-level, syntax); compiler vs interpreter and CPython's hybrid (source → bytecode/__pycache__ → PVM loop, labelled implementation detail; speed trade-off); what Python is (Guido/Monty Python, general-purpose, readability, honest limits); script mode vs REPL with transcript; how the course works. Grounded in local-copy-verified chapters: Lutz B9 ch.1-2, Ceder B5 ch.1 §1.3.1, Sweigart B7 Introduction; added to Sources. Also added the third error kind (semantic/logic) with runnable example, two foundation misconceptions, review expanded to six sentences. `verify-lessons.py` 18/18.
- **Performance round 2:** GSAP removed from the root bundle (providers drive Lenis with a plain rAF loop; GSAP now only in the home route chunk); the Monaco lazy-gate moved into `CodeLabLazy` so the editor chunk is not even *downloaded* until a lab is within 600px of the viewport (wrapper carries the `data-lesson-section="code"` anchor so tab jumps still work pre-mount). Browser-verified: 36 requests at load with zero editor code; scroll → Monaco mounts → Run passes.
- Captures: `lesson11-top.png`, `lesson11-foundations.png`, `home.png`, `sidebar-scene.png`, `dino-header.png` in `docs/reviews/screenshots/`.


### Stage 6, round 4 — user audit ("are you sure you applied the components correctly", "still renders slowly")

Verified against 3x-cropped screenshots of the user's three crops (`workshop-fixed.png`, `explorer-fixed.png`):
- **Workshop scene had real grounding bugs:** keyboard floated below the desk front, plant pot hung in mid-air past the desk edge, lamp glow rendered as a translucent slab. Fixed: keyboard and pot now sit *on* the desk surface (bottom edge = desk top), glow reduced to a small halo.
- **Explorer:** eyes were present (user crop resolution hid them) but backpack was buried behind the torso and the stick read as detached blocks. Fixed: backpack + red bedroll protrude clear of the shoulder, stick is one continuous gripped diagonal, eyes enlarged to 4x5.
- **Dino:** eye enlarged; header display w-11 -> w-14 for legibility at real size.
- **Performance measured, not guessed:** production lesson/home pages transfer ~744 KB JS total (decoded) with **0 KB of Monaco before scroll** (the 3-4 MB chunks are the lazy editor). The perceived slowness is the webpack *dev* server (unminified, compile-on-demand — worst on Windows). Tried to unlock Turbopack dev properly this round (mdxRs + conditional remark plugins): still blocked — Next 16.5's `@next/mdx` loader (both JS and Rust variants) fails Turbopack's option-serialization check. Config reverted untouched; production build is the fast path (`npm run build && npm start`), Pyodide prewarms on lab mount.


### Stage 6, round 5 — sprite-forge pilot (generated explorer) + lesson-load diagnosis

- **Decision:** user directed one proper attempt via agent-sprite-forge before parking character design. Installed to `.agents/skills/agent-sprite-forge` (302 MB clone pruned to 16 MB: all binary sample media and nested `.git` removed; skills/shared/tools/docs kept). Method followed: approve one master still -> chroma-key -> pixel finish to planned display height (`pixel_look` by-size route, simplified finish script with PIL: magenta-key + despill, premultiplied downscale, 48-colour quantize, binary alpha, NEAREST to 72 rows).
- **Pilot character:** explorer master generated with the host image tool (red cap, teal toggle jacket, yellow scarf, bedrolls, walking stick), finished to `public/sprites/explorer.png` (46x72, 5 KB), embedded via SVG `<image>` in both `PixelLandscape` (hero, feet on path, clear of parchment) and `PixelSidebarScene` (riverbank). Source master kept at `pixel_chars/explorer/raw/explorer-master.png` with the generation prompt in this log's commit. Screenshot-verified at 1536x1024 (`lesson12-sprite-top.png`, `sidebar-sprite.png`): the generated sprite reads far closer to the reference's painted characters than the hand-drawn rect explorer at every size. **Pilot succeeded — pending user rating before extending the same pipeline to avatar, dino and snake; if rejected, design parks here and content takes focus (per user instruction).**
- **Lesson-load diagnosis (measured):** production lesson TTFB 0.017s, ~136 KB HTML, ~744 KB JS total, 0 KB Monaco pre-scroll. Webpack **dev** cold first hit on a lesson route: **29.6s** (home 4.0s; warm hits 0.29s) — dev compiles the MDX + Monaco module graph on demand, worst on Windows. This matches the user's repeated "lesson takes a lot of time to load". Turbopack remains blocked by `@next/mdx` loader serialization (round 4). Guidance: production build (`npm run build && npm start`) is the fast path; README updated with measured numbers.


### Stage 6, round 6 — bundle-wide sprite pipeline (user: explorer 100/10, "apply that to any other components")

- **User-uploaded bundle** (`pixel-python-components-bundle.zip`, branch commit 2fab4b5) pulled in: manifest/CSS sprite classes, 4-frame sprite strips + GIFs (wizard states idle/blink/talk/explain, hero walk, dino, CRT, portal, torch), mascots, props, 12 icons. Extracted refs kept at `pixel_chars/refs/`; zip stays tracked at repo root as uploaded.
- **Pixel-finish processing for web weight:** every used asset downscaled to ~2x display size, 64-colour quantized, binary alpha — bundle PNGs drop from 100-750 KB to 4-18 KB each (wizard GIF kept animated at 304 KB, one panel only).
- **Applied:** bundle green dino -> header logo; bundle CRT mascot -> MiniConsole (replaces SVG computer); bundle wizard GIF (blink/talk states) -> QuickCheck panel (replaces SVG wizard); bundle pine + lit torch -> hero landscape; bundle treasure chest -> sidebar scene foreground; icons -> XP diamond, settings gear, rail checkmark/purple lock, KEY TAKEAWAYS gold star, BigIdea lightbulb. Bundle portal frames proved to be scroll+portal composites (unusable), so the portal was **generated** via the round-5 pipeline instead and placed in the sidebar scene.
- **Generated with bundle hero as style reference:** header avatar portrait (same boy, bust) -> Lv chip; workshop desk snake sprite -> replaces rect snake, grounded on the desk surface. Masters kept in `pixel_chars/{avatar,snake,portal}/raw/`.
- **Backgrounds managed with the art:** scenes keep their gradient skies/hills (legibility + parchment space) but every character/prop in them is now painted sprite art in one style — explorer, pine, torch, portal, chest, snake. Screenshot-verified at 1536x1024 (`home.png`, `lesson12-top.png`, `sidebar-scene.png`, `wizard-quickcheck.png`, `console-crt.png`). Unused bundle pieces remain available for later rounds (hero_walk animation, flame streak — deliberately not shown until streak data is truthful).


### Stage 6, round 7 — painted hero background, crop fixes, dead tabs fixed (user estimate: 75%)

- **Background behind the character (user's main point):** generated a true 4:1 panoramic painted plate (4096x1024 source; castle on left hill, winding path to foreground, calm empty center for the parchment, big pine right, moon top-right), pixel-finished to `public/assets/bundle/landscape-plate.png` (960x240, 61 KB) and layered under the sprites in `PixelLandscape`. Rect sky/hills/castle/path/tree removed. Explorer repositioned to stand on the painted path with feet grounded; bundle pine/torch inset from edges onto the foreground grass. Screenshot-verified (`home.png`, `lesson12-top.png`): character, path, castle, pine and torch now share one painted art direction.
- **Weak cropping fixed:** home hero set to ~4:1 (`sm:h-[288px]`) so `slice` no longer eats the left/right edges where pine/torch sat; elements also moved inward as belt-and-braces.
- **Dead tabs fixed:** Visualize and Practice had no `[data-lesson-section]` targets (MDX-rendered components). `mdx-components.tsx` now wraps viz figures (`visualize`) and checks (`practice`) in sectioned divs. Browser-verified click test: Visualize 0->2702px, Practice ->4783px, Code ->3866px, each landing its target in view.
- **Upload check:** fetched branch + main — no newer bundle than `pixel-python-components-bundle.zip` (2fab4b5) exists in git; everything in it is now integrated. Remaining bundle pieces in reserve: hero_walk animation, flame streak (awaits truthful streak data), sprite strips/GIFs for portal/torch/dino/CRT if animation is wanted in scenes.
- User's self-assessment noted: ~75% of reference reached; remaining deltas are polish-grade (sidebar scene still composed rects under sprites, plate moon is small, rect grass tufts over painted foreground).

- Round 7 addendum: user's newest upload `Gemini_Generated_Image (1).jpeg` (painted
  pixel-art enchanted library grove, 2688x1512) pixel-finished to
  `public/assets/bundle/library-grove.png` (1024x192, 56-colour, 90KB) and placed as
  the Learning Path (`/curriculum`) hero banner plate — same painted-plate treatment
  as the home hero. Master kept at `pixel_chars/landscape/raw/library-grove-master.jpg`.
  Screenshot: `docs/reviews/screenshots/curriculum-grove.png`.

- Round 8 (user critique of round 7): old rect overlays still sat ON the painted
  hero plate (grass tufts/bushes) and the plate's harsh quantization + pixelated
  scaling read as chunky pixels; Night Lab and sidebar scenes were still rect
  furniture with sprites pasted in; lesson footer (orphan book icon, floating
  NEXT) was weak. Fixes: hero plate re-finished smoother (1440px, 160 colours,
  smooth scaling) with ALL rect overlays deleted; workshop and sidebar scenes
  redesigned from scratch as generated painted plates (desk left-center left
  bare for the snake; meadow clearing for the portal) with sprites grounded on
  the painted surfaces; footer rebuilt (spellbook + module chip, progress
  squares, open-tome NEXT). Found `lit-torch.png` was a chest+torch composite —
  cropped to the torch half; torch/pine moved inside the slice-safe zone after
  measuring actual rendered geometry (svg 1100x284 at 1536px: visible x 15..945).
  New bundle (`python_adventurer_game_assets.zip`) banked: flame_streak now
  shows a REAL streak (lib/progress records completion days; streakDays counts
  consecutive days) in the sidebar progress panel; open_tome/brown_spellbook/
  crossed_swords/terminal_prompt placed (footer, exercises header, lab header).
  Discard pass per user rule: deleted unused PixelWizard/PixelAvatar/
  PixelComputer/PixelDino SVG components, unused home/parchment-scroll/
  wizard.png assets, and the superseded duplicate bundle zip. Character-creator
  sheets (bases/hairstyles/concept) kept in the zip for a future avatar picker;
  explorer sprite untouched (user-rated). Screenshots: home.png, workshop.png,
  sidebar-scene.png, lesson-footer.png.

- Round 9 (profile + UX audit): user asked for a local profile/character from the
  new zip, following the site design, and an audit so every button has a logical
  purpose or is discarded. Honest finding on the zip: `hairstyles_6_grid.png`
  actually contains the library-grove painting (pixel-identical), and
  `base_bodies_4_skin_tones.png` is one character in 8 walk poses (identical skin
  sampled in all cells) — so tones/styles were DERIVED from the provided base:
  skin pixels remapped to 4 tones, hair flood-mask (§ head zone, eyes safe)
  recolored to 6 styles, shipped as layered `public/assets/creator/base-{0..3}.png`
  + `hair-{0..5}.png` (paper-doll stack). `concept_idle_se.png` is a 3x3 icon
  sheet (gem/lock/scroll/sparkle/brush+tunic/backpack/lantern/magnifier) — banked
  in the zip, not placed (no purposeful slot yet). Profile (`lib/profile.ts`):
  name/skin/hair in localStorage, instant save; header Lv chip is now the profile
  button with the composed avatar (generated `avatar.png` discarded); ProfileModal
  (name, tone swatches, hair head-crops, Lv/XP/streak stats) rendered via portal
  (header backdrop-filter broke fixed centering — caught in screenshots). Gear
  popover: duplicate Motion/Theme rows discarded (header toggles remain the single
  source); now character summary -> modal, two-step Reset progress, device note.
  Locked rail lessons no longer navigate (aria-disabled, tabIndex -1, click
  prevented, cursor-not-allowed) — lock affordance now matches behaviour.
  Sidebar scene: regenerated plate v2 with edge margins (castle/moon inset,
  wide empty clearing) after user reported cropping; verified at 1536px and
  1280px — nothing touches an edge. Screenshots: profile.png, gear-popover.png,
  home.png, sidebar-scene.png.
