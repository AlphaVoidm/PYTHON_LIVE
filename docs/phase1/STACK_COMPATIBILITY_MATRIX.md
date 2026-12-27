# Stack Compatibility Matrix (evidence annex)

Queried live from `registry.npmjs.org` in this sandbox on 2026-12-27
(`npm view <pkg>`). “Latest” = registry `latest` dist-tag that day.
Sandbox host: Node v22.22.3, Debian 12, 2 CPU / 3.8 GB RAM.
A 24-package dry-run resolution with the 💡 pins below succeeded
(397 packages, exit 0) — see `INSTALL_VERIFICATION_LOG.md`.

| Technology | Latest queried | Engines (node) | Peer / compat notes | Unpacked size | Verdict for this project |
|---|---|---|---|---|---|
| Next.js (App Router) | 16.5.3 | ≥20.9.0 | peers React ^18.2 ‖ ^19.0.0 (19.3.1 ✅), optional sass/@playwright/test/@opentelemetry/api, babel-plugin-react-compiler | 189.6 MB | ✅ Core. App Router, SSR/SSG for lessons. |
| React | 19.3.1 | ≥0.10.0 | react-dom@19.3.1 peers react ^19.3.1 exactly-ish — keep react/react-dom in lockstep | 0.2 MB | ✅ Core (pin 19.3.1). |
| TypeScript (strict) | 7.1.2 | ≥16.20.0 | 🔴 `typescript-eslint@8.77.0` requires `<6.1.0` → 💡 pin **5.9.3** (verified resolvable). Strict mode unaffected. | — | ✅ Core at 5.9.3; revisit TS 6/7 when eslint plugin moves. |
| Tailwind CSS 4 | 4.3.5 | — | v4: use `@tailwindcss/postcss` 4.3.5; no autoprefixer step | — | ✅ Core. |
| Custom CSS | — | — | design tokens/ pixel-art utilities live here; v4 `@theme` + plain CSS layers | — | ✅ Core. |
| shadcn/ui | CLI 4.24.1 | ≥20.18.1 | 🟡 Not a runtime dep: CLI copies Radix-based components into the repo (`radix-ui` 1.10.1 peers React ^19 ✅; `tailwind-merge` 3.7.3, `clsx` 2.1.1). Version = generated code in-tree. | — | ✅ Core pattern; generate per-component as needed. |
| GSAP | 3.15.1 | — | All plugins free incl. formerly-Club (per GSAP's own skills README); public npm, no private registry/token | 6.0 MB | ✅ Core. |
| ScrollTrigger | (in gsap pkg) | — | import from `gsap/ScrollTrigger` | — | ✅ Core. |
| @gsap/react | 2.1.2 | — | peers gsap ^3.12.5, react ≥17 ✅; provides `useGSAP` cleanup | — | ✅ Core. |
| Lenis | 1.3.32 | — | peers react ≥17 (optional vm frameworks); integrate with GSAP ticker; gate behind reduced-motion | 0.6 MB | ✅ Core (optional-feeling; keep disable path). |
| Three.js | 0.188.0 | — | no peers | 18.3 MB | 🟡 Selective/lazy. |
| React Three Fiber | 9.8.2 | — | peers: `react >=19 <19.4`, `three >=0.156` 🟡 ceiling — React 19.3.1 ✅ today, watch minor bumps; RN/expo peers irrelevant on web | — | 🟡 Selective scenes only. |
| Drei | 10.7.9 | — | peers react ^19, fiber ^9.0.0, three ≥0.159 ✅ | 1.7 MB | 🟡 With Fiber. |
| GLSL | — | — | Language, not a package: `ShaderMaterial`/raw shaders via Three; liquid-glass skill (§3 of main report) authors patterns | — | 🟡 Per-scene. |
| Next.js Image | (in next) | — | built-in optimisation; pixel-art needs `unoptimized`/custom loader care + `image-rendering: pixelated` (optimiser must never blur/smooth sprites) | — | ✅ Core, with pixel caveats. |
| Monaco Editor | monaco-editor 0.58.0; @monaco-editor/react 4.7.0 | — | wrapper peers react ^16–^19 ✅, monaco `>=0.25 <1` ✅. 💡 Bundle locally (loader), custom workers (json/ts/css off or local), never CDN-at-runtime for reliability/CSP | 76.4 MB (editor core — lazy-load route chunk!) | ✅ Core for labs; route-split mandatory. |
| Pyodide | 314.0.8 | ≥18.0.0 | bundles **CPython 3.14.2** (verified execution in Node). 💡 Pin Pyodide release whose CPython == course target version; don't float. Runs in Web Worker; virtual FS only. | 13.2 MB | ✅ Core for in-browser labs. |
| Vitest | 5.1.2 | ^22.12 ‖ ^24 ‖ ≥26 ✅ (host 22.22.3) | peers vite ^6‖^7‖^8 (vite 8.4.6 latest), jsdom *, @types/node ^22… | — | ✅ Core (jsdom verified). |
| Playwright | @playwright/test 1.66.1 | ≥20 | package installs ✅; **browser download blocked in sandbox** (cdn.playwright.dev unreachable) — run E2E on user machine/CI | — | 🟡 Author here, execute elsewhere. |
| MDX | @next/mdx 16.5.3; @mdx-js/react 3.1.1; @mdx-js/loader 3.1.1 | — | peers @mdx-js/react ≥0.15 ✅. Add `remark-gfm` 4.0.1, `rehype-katex` 7.0.1 as needed | — | ✅ Core for lessons (trusted content only). |
| Mermaid | 13.0.0 | ≥20 | no peers | 16.0 MB | 🟡 Lazy client-only; sanitise output. |
| React Flow | @xyflow/react 13.1.0 | ≥20 | peers react ≥18 ✅ (package renamed from react-flow) | 1.3 MB | 🟡 Concept maps, route-split. |
| KaTeX | 0.19.4 | — | + `rehype-katex` for MDX math | 3.9 MB | ✅ Core (CSS/fonts lazy). |

Dry-run pin set (all resolved together, exit 0): next 16.5.3, react
19.3.1, react-dom 19.3.1, typescript 5.9.3, typescript-eslint 8.77.0,
tailwindcss/@tailwindcss/postcss 4.3.5, gsap 3.15.1, @gsap/react 2.1.2,
lenis 1.3.32, three 0.188.0, @react-three/fiber 9.8.2,
@react-three/drei 10.7.9, @monaco-editor/react 4.7.0, monaco-editor
0.58.0, pyodide 314.0.8, vitest 5.1.2, jsdom 31.3.0, @types/react
19.3.4, @types/node 22 (→22.20.8), mermaid 13.0.0, @xyflow/react
13.1.0, katex 0.19.4 — **397 packages**.

General cautions: (1) Next 16's 190 MB unpacked footprint + 2 CPU/3.8 GB
sandbox → expect slow first builds here; keep pages lean and prefer
production builds on the user's machine/CI. (2) All “latest” values are
2026-12-27 snapshots — re-query and pin at scaffold. (3) Optional peers
(sass, @opentelemetry/api, babel-plugin-react-compiler, @napi-rs/canvas
for jsdom) only if the corresponding feature is used.
