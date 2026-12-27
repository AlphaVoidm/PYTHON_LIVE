#!/usr/bin/env node
/**
 * One-command clean install: `npm run setup`
 *
 * Remedy for the classic npm failure
 *   ENOTEMPTY: directory not empty, rmdir '.../node_modules/@swc/helpers/esm'
 * which happens when a previous install was interrupted (or a dev server
 * is still holding files) and npm cannot replace a half-written
 * node_modules tree. This script deletes node_modules outright, runs a
 * pristine lockfile install (`npm ci`), and makes sure the Pyodide
 * runtime landed in public/pyodide/ (the root postinstall normally does
 * this; the check below covers --ignore-scripts installs).
 *
 * Usage: node scripts/clean-install.mjs [--dry-run]
 */
import { spawnSync } from "node:child_process";
import { existsSync, rmSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const root = join(dirname(fileURLToPath(import.meta.url)), "..");
const dryRun = process.argv.includes("--dry-run");
const npmCmd = process.platform === "win32" ? "npm.cmd" : "npm";
const npmOpts = {
  cwd: root,
  stdio: "inherit",
  shell: process.platform === "win32",
};

function run(args) {
  if (dryRun) {
    console.log(`[dry-run] ${npmCmd} ${args.join(" ")}`);
    return 0;
  }
  const result = spawnSync(npmCmd, args, npmOpts);
  return result.status ?? 1;
}

const nodeModules = join(root, "node_modules");
if (dryRun) {
  console.log(`[dry-run] remove ${nodeModules}`);
} else if (existsSync(nodeModules)) {
  console.log("Removing stale node_modules/ …");
  // maxRetries helps on Windows, where editors/antivirus may briefly
  // hold file handles (a common ENOTEMPTY cause there).
  rmSync(nodeModules, { recursive: true, force: true, maxRetries: 5, retryDelay: 500 });
}

const ciStatus = run(["ci"]);
if (ciStatus !== 0) {
  console.error(
    "\nnpm ci failed. If the error is still ENOTEMPTY, stop any running " +
      "`npm run dev`/node processes (and close file-sync tools), then retry `npm run setup`.",
  );
  process.exit(ciStatus);
}

if (!dryRun && !existsSync(join(root, "public", "pyodide", "pyodide.mjs"))) {
  console.log("Pyodide runtime missing — copying it into public/pyodide/ …");
  const prepStatus = run(["run", "prepare:pyodide"]);
  if (prepStatus !== 0) process.exit(prepStatus);
}

console.log("\nReady. Start the app with:  npm run dev");
