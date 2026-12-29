#!/usr/bin/env node
/**
 * Precompile every route once so the first visit to a lesson is a cache hit
 * instead of an on-demand Next dev compilation. Runs against a dev server
 * that is already listening (default http://127.0.0.1:3000).
 *
 *   npm run warm               # all lessons + the report pages
 *   BASE=http://127.0.0.1:3100 npm run warm
 */
import { readFileSync } from "node:fs";

const BASE = process.env.BASE ?? "http://127.0.0.1:3000";
const CONCURRENCY = Number(process.env.CONCURRENCY ?? 2);

const curriculum = readFileSync(new URL("../lib/curriculum.ts", import.meta.url), "utf8");
const lessons = [...curriculum.matchAll(/lesson\(\s*"([a-z-]+)",\s*\d+,\s*"([a-z0-9-]+)"/g)].map(
  (m) => `/learn/${m[1]}/${m[2]}`,
);
const pages = ["/", "/curriculum", "/atlas", "/roadmap", ...lessons];

async function hit(path) {
  const started = Date.now();
  try {
    const response = await fetch(BASE + path, { redirect: "manual" });
    const body = await response.text();
    const ms = Date.now() - started;
    const rate = response.ok ? "ok " : `HTTP ${response.status} `;
    console.log(`${rate}${String(ms).padStart(6)}ms ${String(body.length).padStart(7)}B ${path}`);
    return response.ok;
  } catch (error) {
    console.log(`fail          ${path} ${error.message}`);
    return false;
  }
}

let cursor = 0;
let failures = 0;
const started = Date.now();
await Promise.all(
  Array.from({ length: CONCURRENCY }, async () => {
    while (cursor < pages.length) {
      const path = pages[cursor++];
      if (!(await hit(path))) failures += 1;
    }
  }),
);
console.log(`\n${pages.length} routes in ${((Date.now() - started) / 1000).toFixed(1)}s, ${failures} failure(s)`);
process.exit(failures ? 1 : 0);
