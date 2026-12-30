# Level 02 lessons — the authoritative content

These Markdown files are the educational content for the Git course. The Next.js
pages under `app/git/lesson/[id]/` render them; nothing on the site keeps a second
copy of a lesson's text.

## Naming

    L01-<slug>.md      core lesson 1
    L25-<slug>.md      core lesson 25
    A1-<slug>.md       optional appendix

The identifier is the filename prefix, because that is what
`scripts/git/build-curriculum.py` reads. Slugs are generated from the lesson
title; if a file exists, its slug wins, so a title can be edited later without
breaking a URL.

## What a lesson file contains

Plain Markdown, with the site's MDX components available when prose is not enough
(`<BigIdea>`, tables rendered as `LessonTable`, code fences). No front matter:
titles, units, source sections and status come from `docs/level-02-git/curriculum.json`,
which is generated from the audit inventory — one place to correct, not two.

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

* `PG p. 129` — printed page of *Pro Git* (printed page = PDF page − 6).
* `LG PDF p. 453` — *Learning Git* has no printed numbering; the PDF page is the citation.
* Claims are labelled **PG**, **LG**, **synthesis** (both books merged) or **own
  knowledge** (neither book states it). No page number is ever invented; if a claim
  is not on the cited page, the citation is wrong and gets fixed.

## Status

`curriculum.json` reports `written: true` only for files that exist here. A lesson
that exists but has not passed the nine-point gate is still listed as planned in the
curriculum page until it is promoted, so the site never claims more than the file
delivers.
