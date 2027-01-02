/**
 * Compile lesson Markdown through the site's own MDX pipeline before Next does.
 *
 * The site renders lessons with @next/mdx + remark-gfm, so a lesson is not readable
 * until it compiles. Two prose traps bite every course:
 *
 *   {  }   MDX reads a bare brace group as a JavaScript expression. `2^{h+1}` in a
 *          table cell compiles and then throws at prerender ("h is not defined"),
 *          which fails the build rather than the lesson. Escape it: 2^\{h+1\}.
 *   <      a bare `<` before a letter or slash starts a JSX tag.
 *
 * Fenced code is untouched by MDX, so only prose and table cells need escaping —
 * and a backslash escape leaves the normalised text identical, which is why
 * scripts/data/verify-lesson-citations.py still matches the quoted page.
 *
 * Usage:  node scripts/check-lesson-mdx.mjs [docs/level-05-data-structures/lessons]
 * Exit status is 1 if any lesson fails to compile.
 */
import { compile } from "@mdx-js/mdx";
import remarkGfm from "remark-gfm";
import fs from "node:fs";
import path from "node:path";

const dir = process.argv[2] ?? "docs/level-05-data-structures/lessons";
const files = fs
  .readdirSync(dir)
  .filter((f) => /^[LA]\d+.*\.md$/.test(f))
  .sort();

if (!files.length) {
  console.error(`no lesson files found in ${dir}`);
  process.exit(1);
}

let failed = 0;
for (const file of files) {
  const source = fs.readFileSync(path.join(dir, file), "utf8");
  try {
    await compile(source, { remarkPlugins: [remarkGfm] });
  } catch (error) {
    failed += 1;
    const where = /\{(\d+):(\d+)/.exec(String(error.message));
    const at = where ? ` at ${where[1]}:${where[2]}` : "";
    console.log(`FAIL ${file}${at} — ${String(error.message).split("\n")[0]}`);
  }
}

console.log(`${files.length} lesson(s) compiled, ${failed} failed`);
process.exit(failed ? 1 : 0);
