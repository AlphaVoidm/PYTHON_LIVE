// Copies the pinned Pyodide runtime (CPython 3.13.2 via pyodide@0.29.5)
// into public/pyodide so the app serves it same-origin — no CDN at runtime.
// Runs automatically on `npm install` (postinstall); safe to re-run.
import { copyFileSync, existsSync, mkdirSync, statSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const root = join(dirname(fileURLToPath(import.meta.url)), "..");
const src = join(root, "node_modules", "pyodide");
const dest = join(root, "public", "pyodide");

if (!existsSync(src)) {
  console.warn("[pyodide] node_modules/pyodide not found — skipping copy (run npm install first).");
  process.exit(0);
}

const files = [
  "pyodide.mjs",
  "pyodide.js",
  "pyodide.asm.js",
  "pyodide.asm.wasm",
  "python_stdlib.zip",
  "pyodide-lock.json",
];

mkdirSync(dest, { recursive: true });
let total = 0;
for (const f of files) {
  const from = join(src, f);
  if (!existsSync(from)) {
    console.warn(`[pyodide] missing ${f}, skipping`);
    continue;
  }
  copyFileSync(from, join(dest, f));
  total += statSync(from).size;
}
console.log(`[pyodide] copied ${(total / 1024 / 1024).toFixed(1)} MB to public/pyodide`);
