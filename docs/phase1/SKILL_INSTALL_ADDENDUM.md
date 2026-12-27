# Skill Installation Addendum — six extra resources + design skills

**Date:** 2026-12-27 · **Authorisation:** user approved the six extra
resources (“install what is suitable for our design”) upon entering the
development phase. Phase 1 report verdicts are in
[`SKILLS_AND_RESOURCES.md`](SKILLS_AND_RESOURCES.md); this addendum
records what was actually installed now, what was deferred/rejected,
and the one assumption made.

## Installed into this project (`.agents/skills/`)

Via the skills CLI (`npx skills add … -y`; entries + commit hashes in
`skills-lock.json`):

| Skill | Source | Size | Note |
|---|---|---|---|
| `ascii-rest` | bas3line/ascii (`c0db8a4b`) | 588 KB | Skill installed; the **library** (`npm ascii.rest`) installs at scaffold. Catalogue-verified piece names for this project: `python`, `snake`, `terminal`, `donut`. |
| `unslop` | **heydamir/unslop** (`86c7e48a`) | 1.5 MB | ⚠️ **Assumption flagged:** of the three “Unslop” projects, the UI anti-slop skill was installed, per the design-resource context. **CC BY 4.0 — credit Damir Sokolovsky retained** (skill files carry it). If a writing-style Unslop was meant, say so and it will be swapped. |
| `hairline-adopt`, `hairline-create` | lucasmarkes/hairline (`034f4bf9`) | 176 KB | Skills installed as optional diagram tooling; the `@lucasmarkes/hairline` **library** is deferred (not in slice). |

Manually vendored (CLI installer for Impeccable downloads from
impeccable.style, unreachable from this sandbox — verified failure;
the GitHub-built variant was copied instead):

| Skill | Source | Size | Note |
|---|---|---|---|
| `impeccable` | pbakaus/impeccable `plugin/skills/impeccable/` (built variant, 62 files) | 2.3 MB | Telemetry set **off** beforehand (`npx impeccable telemetry off` → `~/.impeccable/config.json`, sandbox-local). Apache-2.0. Network refs in its launcher are update/status only. Manual copies are not in `skills-lock.json` (CLI-only file) — provenance recorded here. |
| `anatomy` | wheresryan22/anatomy (trimmed copy) | 1.5 MB | Copied: `SKILL.md`, `LICENSE`, `kit/`, `references/`, `scripts/`. **Excluded:** `examples/` (25 MB) and media — fetch the needed example from GitHub when a figure is commissioned. MIT. Checks need Chrome (absent here) when figures are built. |

Total `.agents/skills/` after this phase: 14 skills
(8 GSAP from Phase 1 + ascii-rest, unslop, hairline×2, impeccable,
anatomy), ≈6.1 MB. Suspicious-pattern scan over the newly installed
skill texts: clean. Installer-created `.claude/` symlinks were removed
again (single source of truth in `.agents/skills/`; regenerate via the
skills CLI). 🔶 Auto-loading by this harness remains unverified —
workflow is explicit reading of the relevant `SKILL.md` per phase.

## Approved, deferred (not installed now — reasons recorded)

- **Tegaki** (library): optional handwriting-marginalia accent; decide
  at design/build if a use case survives the pixel-identity test.
  `harfbuzzjs` peer to resolve if adopted.
- **Pixelcore** (skill+engine): its laws/spec method are *applied* in
  the design direction now; vendoring the trimmed engine (≈21 MB with
  gallery) waits for the Chrome-capable asset spike.
- **NB3 Pixel Craft**: tools verified Phase 1; install waits for the
  user's Nano Banana 3 account + its own pilot-gate protocol (4-question
  onboarding, cost approval, pilot direction before batch).
- **Dimensional Drawing**: methodology absorbed into the design system
  (variables/formulas/slots); full skill install unnecessary unless
  spec-sheet artifacts are commissioned (motion variant needs
  Playwright + ffmpeg regardless).
- **Liquid Glass / CSS Doodle**: reference-only for now (identity/scope
  discipline); revisit if a specific effect is approved.

## Rejected for this project (evaluated, unsuitable)

- **Looseleaf**: hand-drawn-paper shadcn registry conflicts with the
  pixel-art identity as primary UI (reference patterns only).
- **Canvas UI skill**: no licence found in repo + heavy WebGL overlap
  with Three/R3F.

## Libraries (install at scaffold, Phase 2 — not now)

Approved-for-scaffold when their feature lands: `ascii.rest` (lab
motifs/loaders), GSAP + `@gsap/react` (already in the Phase 1 stack),
shadcn components (copy-in). No `package.json` exists in this repo yet —
by design, pending milestone approval.
