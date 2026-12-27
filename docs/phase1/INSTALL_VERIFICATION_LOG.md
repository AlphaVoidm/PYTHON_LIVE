# Installation & Verification Log (evidence annex)

All commands run in this sandbox on **2026-12-27**. Scratch installs
were performed under `/tmp/…` (outside the repo; nothing persisted
there). The single persisted install is flagged §E. Tool outputs below
are trimmed to the probative lines.

## A. Environment inspection (raw results)

```
OS: Debian GNU/Linux 12 (bookworm), Linux 6.1 x86_64 · 2 CPUs · 3.8 GiB RAM · ~20 GB disk free
node v22.22.3 · npm 10.9.8 · yarn 1.22.22 · pnpm/bun/deno: NOT FOUND (corepack 0.34.6 present)
python3 Python 3.11.2 · pip 23.0.1 · venv module OK · sqlite3 module 3.40.1 (no sqlite3 CLI)
git 2.39.5 · gh 2.23.0 · make/gcc/g++ 12.2 · cargo/rustc: NOT FOUND
convert (ImageMagick) 6.9.11 · magick/ffmpeg: NOT FOUND
browsers: chromium/chrome/firefox: none · ~/.cache/ms-playwright: absent
home skill dirs (~/.agents/skills, ~/.claude/skills, …): none existed pre-install
network (bash): registry.npmjs.org 200 · api.github.com 200 · github.com 200 · pypi.org 200
                docs.python.org FAIL · google FAIL   (sandbox egress allowlist)
MCP configs (~/.claude.json, claude_desktop_config, .cursor/mcp.json, .mcp.json): all absent; no MCP env vars
repo write/read/delete probe: OK (persistent filesystem confirmed)
```

## B. Full-stack resolution dry-run (scratch `/tmp/phase1-resolve`)

24 pinned packages (see matrix annex for the list; TypeScript pinned
5.9.3, all else latest-queried):

```
added 397 packages in 58s   EXIT:0
```

No peer conflicts. (Dry-run = metadata resolution only; actual
installs of representative subsets were then executed — §C/§D.)

## C. Real installs executed in scratch

**Pyodide** (`pyodide@314.0.8`, Node host):
```
added 3 packages in 9s
PYODIDE_OK version: 3.14.2 (main, Nov 13 2026, 20:18:53) [Clang 23.0.0git …]
PYODIDE_OK sum: 285
PYODIDE_OK greet: Hello, Phase1!
(EXIT 0)
```
→ Browser-Python engine works without a browser (Node WASM host);
course-version pinning still required (bundled CPython is 3.14.2).

**Vitest + jsdom** (`vitest@5.1.2`, `jsdom@31.3.0`, `--environment jsdom`):
```
added 63 packages in 12s
 ✓ smoke.test.mjs (2 tests) 12ms
 Test Files  1 passed (1) · Tests 2 passed (2) · Duration 646ms
```

**Playwright** (`@playwright/test@1.66.1`):
```
added 3 packages in 6s
Error: Failed to download Chrome for Testing 161.0.8219.4 (playwright chromium v1260)
  code: 'ECONNRESET', host: 'cdn.playwright.dev', port: 443
Failed to install browsers
~/.cache/ms-playwright: still absent afterwards
```
→ Package fine; browser binaries cannot be fetched through the
sandbox egress allowlist. Direct CDN probes also failed
(`cdn.playwright.dev`, `playwright.azureedge.net`,
`storage.googleapis.com` → 000/FAIL).

## D. Skill/resource verification in scratch

**All 8 named GitHub repos cloned** (`git clone --depth 1`):
impeccable 5,376 files · pixelcore 457 · nb3-pixel-craft 843 ·
gsap-skills 69 · dimensional-drawing 45 · canvas-ui-skill 37 ·
liquid-glass-skill 84 · css-doodle 231. Structural inventory
(SKILL.md counts/licenses/sizes/install methods) is in
`SKILLS_AND_RESOURCES.md`.

**Skills CLI** (`npx -y skills`, from npm registry — reachable):
```
Usage: skills <command> [options] … add <package> … use … list … update …
```
Test install in scratch project:
```
◇ Installation complete
◆ Installed 8 skills → .agents/skills ✓ gsap-core … ✓ gsap-utils
  universal (57) … symlinked: Claude Code … skipped (20): … (project directory not found)
└ Done! Review skills before use; they run with full agent permissions.
```
→ The CLI's own warning is adopted as policy in the main report (§8.4).

**GSAP skill safety scan** (grep for curl/wget/rm -rf/eval/exec/tokens/
secrets/URLs across installed SKILL.md files): single hit — gsap-plugins
instructing *not* to create an auth-token `.npmrc`. No exfiltration or
destructive patterns found. Total installed size 112 KB / 1,854 lines.

**Impeccable CLI** (`npx -y impeccable --help`, npm `impeccable`
4.13.21): runs; commands include `detect`, `install`, `link`, `update`,
`check`, `telemetry off|on|status|ask`, `context`, `status`. Installer
itself **not** run (interactive harness-picker; telemetry posture
undecided; `~/.impeccable/` config dir was created in ephemeral $HOME
by the `--help` run — outside the repo, nothing persisted).

**Pixelcore self-test** (`node skills/pixelcore/scripts/selftest.mjs`):
```
ok    Node 22.22.3 (global WebSocket)
ok    PNG encode/decode round-trip, Oklab, resize
WARN  ffmpeg not found … Without it record.mjs writes PNG sequences instead of MP4/GIF …
FAIL  Chrome/Chromium not found: install it or set CHROME=/path/to/chrome
```
→ Node-side machinery verified; WebGL engine unverifiable here (no
Chrome, CDN blocked).

**NB3 tools** (fresh venv `/tmp/nb3venv`):
```
pip install pillow numpy → PIL 13.0.0, numpy 2.4.6
stabilize_strip.py --help → runs ("Ground-Safe Stabilizer & Gait Physics QC…")
assemble_sheet.py --help → runs (perspective/archetype options listed)
```
→ Python tooling verified; NB3 image-model step not exercisable
(no account/API in sandbox).

## E. The one persisted installation (this repo)

```
$ npx -y skills add greensock/gsap-skills -y
◆ Installed 8 skills → .agents/skills (gsap-core, gsap-frameworks,
  gsap-performance, gsap-plugins, gsap-react, gsap-scrolltrigger,
  gsap-timeline, gsap-utils)
$ ls .agents/skills → 8 dirs, each with SKILL.md (112 KB total)
$ head skills-lock.json → source "greensock/gsap-skills", commit aed9cfd3277740755f6bfc1155c7aa645403b760, per-skill computedHash recorded
$ rm -rf .claude   (installer-created symlinks removed; regenerate via the same skills add command)
```
No `package.json`, `node_modules`, or app code was created in the repo
during Phase 1.

## F. Registry evidence snapshot (2026-12-27)

`npm view` latest versions used in the matrix annex: next 16.5.3 ·
react/react-dom 19.3.1 · typescript 7.1.2 (dist-tags inspected; 5.9.3
exists and was pinned) · tailwindcss 4.3.5 · gsap 3.15.1 · @gsap/react
2.1.2 · lenis 1.3.32 · three 0.188.0 · @react-three/fiber 9.8.2 ·
@react-three/drei 10.7.9 · monaco-editor 0.58.0 · @monaco-editor/react
4.7.0 · pyodide 314.0.8 · vitest 5.1.2 · @playwright/test 1.66.1 ·
@next/mdx 16.5.3 · mermaid 13.0.0 · @xyflow/react 13.1.0 · katex
0.19.4 · shadcn (CLI) 4.24.1 · tegaki 1.1.0 · ascii.rest 0.4.0 ·
@lucasmarkes/hairline 0.5.1 · css-doodle 0.77.2. Peers/engines/sizes
per package are tabulated in `STACK_COMPATIBILITY_MATRIX.md`.
