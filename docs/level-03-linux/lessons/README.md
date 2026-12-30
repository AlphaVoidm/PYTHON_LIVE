# Level 03 lessons — the authoritative content

These Markdown files are the educational content for the Linux / command-line
course. The Next.js pages under `app/linux/lesson/[id]/` render them; nothing on
the site keeps a second copy of a lesson's text.

## Naming

    L01-<slug>.md      core lesson 1
    L38-<slug>.md      core lesson 38
    A1-<slug>.md       optional appendix

The identifier is the filename prefix, because that is what
`scripts/linux/build-curriculum.py` reads. Slugs are generated from the lesson
title; if a file exists, its slug wins, so a title can be edited later without
breaking a URL.

## What a lesson file contains

Plain Markdown — and **only** Markdown. The files are `.md`, so the site's MDX
pipeline parses them in markdown mode: raw HTML and JSX are *stripped*, leaving
their text inline. Use headings, paragraphs, lists, block quotes, tables and
fenced code. No front matter: titles, units, source sections and status come from
`docs/level-03-linux/curriculum.json`, which is generated from the audit
inventory — one place to correct, not two.

Every lesson follows the same shape, because that is what "depth" was defined to mean:

1. **what it is** — the concept, defined before it is used;
2. **why it exists** — the problem it solves, and what people did before;
3. **how it works, step by step** — including what is written to disk and why;
4. **why it works** — the mechanism or the arithmetic behind the behaviour;
5. **how it is used** — worked examples with real commands and their real output;
6. **when to use it, and when not to**;
7. **limits and failure modes**;
8. **connections** — what it presupposes and what it unlocks.

## Citation rules

* `TLC p. 129` — the printed page of *The Linux Command Line*, 2nd edition. The
  printed number is the book's own: arabic in the body, roman in the front
  matter (`TLC p. xxvi`). Both resolve through the PDF's page labels, so no
  arithmetic offset is typed by hand.
* `HLW PDF p. 305` — *How Linux Works*, 3rd edition, has no printed page numbers
  in its text layer at all, so the PDF page **is** the citation.
* Claims are labelled **TLC**, **HLW**, **synthesis** (both books merged) or
  **own knowledge** (neither book states it; used only for this repository's
  environment, and always shown with a transcript). No page number is ever
  invented; if a claim is not on the cited page, the citation is wrong and gets
  fixed.

**Both books are 2nd/3rd editions on disk, and the lessons cite what is on disk.**
The level's reading list names newer printings; page numbers are not portable
between editions, so every lesson states which edition it quotes.

## Checks a lesson must pass

    python3 scripts/linux/verify-lesson-citations.py <file>    # quotes + page numbers
    npx tsc --noEmit && npm run build && npm test              # site still builds
    python3 scripts/linux/build-curriculum.py                  # written: true

The citation checker reads the lesson's final **claims table** (a row per claim,
naming `TLC p. N`, `TLC p. xxvi` or `HLW PDF p. N` and quoting the page),
normalises typography, and fails if a quote is not on the page it names, if the
prose cites a page with no evidence row, or if an evidence row is never cited.

Depth is not machine-checkable, so each lesson also has an entry in
`docs/level-03-linux/lesson-status.json`: the nine-point gate (sources examined,
concepts found, explained not mentioned, details preserved, both books used,
commands explained, citations verified, omissions listed, standalone) plus the
omissions that were deliberate. `scripts/linux/build-audit-doc.py` merges that
file into `LEDGER.json` and `AUDIT.md`; nothing infers a status on its own.

## Status

`curriculum.json` reports `written: true` only for files that exist here. A
lesson that exists but has not passed the nine-point gate is still listed as
planned on the curriculum page until it is promoted, so the site never claims
more than the file delivers.
